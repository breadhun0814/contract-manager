import io
import json
import os
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime
from tempfile import TemporaryDirectory
from threading import Event
import unittest
from unittest.mock import patch
from uuid import uuid4
from zoneinfo import ZoneInfo

from alembic import command
from alembic.config import Config
from docx import Document
from fastapi.testclient import TestClient
from pypdf import PdfWriter
from pypdf.generic import DecodedStreamObject, DictionaryObject, NameObject
from sqlalchemy import select, text
from sqlalchemy.engine import make_url

from api import create_app
from calendar_export import render_schedule
from deadlines import calculate
from documents import parse
from manage import create_user, purge, seed
from store import configure, evidence_files, jobs, obligations, sessions, transaction, versions

class DeadlineTests(unittest.TestCase):
    def test_calendar_text_escapes_and_folds_utf8(self):
        row = {"id":3,"title":"가상 계약, 설명;\n이번 회차","action":"보고서 제출" * 20,
               "date":"2033-05-15","progress":"todo","explanation":"원문에 명시"}
        rendered = render_schedule([row])
        self.assertIn("DTSTART;VALUE=DATE:20330515", rendered)
        self.assertTrue(all(len(line.encode("utf-8")) <= 75 for line in rendered.split("\r\n")))
        unfolded = rendered.replace("\r\n ", "")
        self.assertIn(r"SUMMARY:가상 계약\, 설명\;\n이번 회차 · " + row["action"], unfolded)
    def test_calendar_and_events(self):
        calendar = {"holidays":["2032-03-01"], "weekend":[5,6]}
        rule = {"kind":"relative","event":"납품","days":2,"unit":"business","inclusive":True,"adjust":"none"}
        self.assertEqual(calculate(rule, {}, calendar)[0], [])
        self.assertEqual(calculate(rule, {"납품":"2032-02-27"}, calendar)[0], ["2032-03-02"])
        self.assertEqual(calculate(dict(rule,inclusive=False), {"납품":"2032-02-27"}, calendar)[0], ["2032-03-03"])
        adjusted = dict(rule, days=2, unit="calendar", adjust="next")
        self.assertEqual(calculate(adjusted, {"납품":"2032-02-27"}, calendar)[0], ["2032-03-02"])
        monthly = {"kind":"monthly","start":"2031-12-31","count":3,"short_month":"last"}
        self.assertEqual(calculate(monthly, {}, calendar)[0], ["2031-12-31","2032-01-31","2032-02-29"])
        self.assertEqual(calculate(dict(monthly,short_month="skip"), {}, calendar)[0], ["2031-12-31","2032-01-31"])

    def test_document_formats_and_blank_scan(self):
        doc = Document()
        doc.add_paragraph("가상 계약")
        table = doc.add_table(rows=1, cols=2)
        table.cell(0, 0).text, table.cell(0, 1).text = "대상", "품목"
        raw = io.BytesIO()
        doc.save(raw)
        self.assertEqual([b["text"] for b in parse("sample.docx", raw.getvalue())[0]], ["가상 계약","대상 | 품목"])
        writer = PdfWriter()
        writer.add_blank_page(100,100)
        raw = io.BytesIO()
        writer.write(raw)
        self.assertEqual(parse("scan.pdf", raw.getvalue()), ([], "ocr_required"))
        with self.assertRaises(ValueError):
            parse("fake.txt", raw.getvalue())

class SimulatedModel:
    name = "test-model"
    def embed(self, texts):
        return [[1.0, float("대금" in text)] for text in texts]
    def generate(self, prompt):
        if "citations" in prompt:
            return '{"quote":"대금을 지급한다.","citations":[1]}'
        return json.dumps({"obligations":[{"party":"구매자","action":"대금 지급",
            "refs":[{"id":1,"quote":"구매자는 2032-02-29까지 대금을 지급한다."}]}]}, ensure_ascii=False)

class WorkflowTests(unittest.TestCase):
    def postgres_schema(self, postgres):
        base = configure(postgres)
        self.addCleanup(base.dispose)
        schema = "contract_test_" + uuid4().hex
        with base.begin() as connection:
            connection.execute(text(f'CREATE SCHEMA "{schema}"'))
        def drop_schema():
            with base.begin() as connection:
                connection.execute(text(f'DROP SCHEMA "{schema}" CASCADE'))
        self.addCleanup(drop_schema)
        url = make_url(postgres).update_query_dict({"options": f"-csearch_path={schema}"})
        return url.render_as_string(hide_password=False)

    def setUp(self):
        self.directory = TemporaryDirectory()
        self.addCleanup(self.directory.cleanup)
        folder = Path(self.directory.name)
        postgres = os.getenv("CONTRACT_TEST_POSTGRES_URL")
        if postgres:
            self.url = self.postgres_schema(postgres)
        else:
            self.url = f"sqlite:///{(folder/'db.sqlite').as_posix()}"
        self.engine = configure(self.url)
        self.addCleanup(self.engine.dispose)
        with patch.dict(os.environ, DATABASE_URL=self.url):
            command.upgrade(Config("alembic.ini"), "head")
        patches = patch.dict(os.environ, AI_CHECKPOINT_PATH=str(folder/"graph.sqlite"),
                             AI_INDEX_PATH=str(folder/"qdrant"), AI_LOCAL_MODEL="", AI_ALLOW_OPENAI="0")
        patches.start()
        self.addCleanup(patches.stop)
        with transaction(self.engine) as connection:
            create_user(connection,"owner","secret","reviewer")
            create_user(connection,"other","secret","reviewer")
        self.client = TestClient(create_app(self.engine))
        self.addCleanup(self.client.close)
        self.owner = self.auth("owner")
        self.other = self.auth("other")
        self.raw = "구매자는 2032-02-29까지 대금을 지급한다."
        response = self.client.post("/api/contracts",headers=self.owner,
            data={"info":json.dumps({"title":"가상 지급 계약"})},files={"file":("spec.txt",self.raw.encode())})
        self.assertEqual(response.status_code,200,response.text)
        self.contract, self.version = response.json().values()
        self.base = {"party":"구매자","action":"대금 지급","rule":{"kind":"fixed","date":"2032-02-29"},
                     "refs":[{"id":1,"quote":self.raw}]}

    def auth(self, name):
        value = self.client.post("/api/login",json={"name":name,"password":"secret"})
        self.assertEqual(value.status_code,200)
        return {"Authorization":"Bearer "+value.json()["token"]}

    def post(self, path, payload, headers=None):
        return self.client.post("/api"+path, json=payload, headers=headers or self.owner)

    def test_persistent_mvp(self):
        route = f"/versions/{self.version}/obligations"
        bad = self.post(route, dict(self.base, refs=[{"id":1,"quote":"없는 원문"}]))
        self.assertEqual(bad.status_code,422)
        mismatch = self.post(route, dict(self.base, rule={"kind":"fixed","date":"2032-03-01"}))
        self.assertEqual(mismatch.status_code,422)
        result = self.post(route,self.base)
        self.assertEqual(result.status_code,200,result.text)
        identifier = result.json()["id"]
        self.assertEqual(self.client.get("/api/agenda",headers=self.owner).json(),[])
        revised = self.client.put(f"/api/obligations/{identifier}",headers=self.owner,json={
            **self.base,"revision":1,"assignee":"가상 담당","reason":"근거 확인"})
        self.assertEqual(revised.status_code,200,revised.text)
        approval = f"/obligations/{identifier}/review"
        for _ in range(2):
            result = self.post(approval, {"state":"approved","revision":2,"note":"원문 확인"})
            self.assertEqual(result.status_code,200,result.text)
        self.assertEqual(len(result.json()["history"]),3)
        self.assertEqual(self.client.get("/api/agenda",headers=self.owner).json()[0]["date"],"2032-02-29")
        self.assertIn("20320229",self.client.get("/api/agenda.ics",headers=self.owner).text)
        missing = self.post(f"/obligations/{identifier}/progress", {"state":"done","revision":3,"note":"검토"})
        self.assertEqual(missing.status_code,422)
        done = self.post(f"/obligations/{identifier}/progress",{"state":"done","revision":3,"note":"지급 확인","evidence":"전표 1"})
        self.assertEqual(done.status_code,200,done.text)
        second = self.client.post(f"/api/contracts/{self.contract}/versions",headers=self.owner,
            files={"file":("v2.txt",b"Fictional new version.")})
        retry = self.client.post(f"/api/contracts/{self.contract}/versions",headers=self.owner,
            files={"file":("renamed.txt",b"Fictional new version.")})
        self.assertEqual(second.json(),retry.json())
        with TestClient(create_app(self.engine)) as restarted:
            detail = restarted.get(f"/api/contracts/{self.contract}",headers=self.owner).json()
            self.assertEqual(detail["versions"][0]["obligations"],[])
            self.assertEqual(detail["versions"][1]["obligations"][0]["history"][-1]["evidence"],"전표 1")
        self.assertEqual(self.post(f"/obligations/{identifier}/progress",{"state":"doing","revision":4,
            "note":"증빙 재확인"}).status_code,200)

    def test_graph_resume_search_and_access(self):
        with patch("ai_routes.provider",return_value=SimulatedModel()) as factory, patch(
                "ai_routes.settings", return_value={"provider": "local","ready": True,"external": False}):
            for route in (f"/contracts/{self.contract}", f"/versions/{self.version}/original"):
                self.assertEqual(self.client.get("/api"+route,headers=self.other).status_code,404)
            self.assertEqual(self.post(f"/versions/{self.version}/ask",{"text":"지급 근거"},self.other).status_code,404)
            factory.assert_not_called()
            self.assertEqual(self.post(f"/versions/{self.version}/analyze",{}).status_code,200)
            self.assertEqual(self.post(f"/versions/{self.version}/analyze",{}).json()["state"],"waiting")
            result = self.post(f"/versions/{self.version}/ask",{"text":"대금 조항"})
            self.assertEqual(result.status_code,200,result.text)
            self.assertTrue(result.json()["verified_answer"])
            self.assertEqual(result.json()["answer"],"대금을 지급한다.")
            self.assertEqual(result.json()["refs"][0]["text"],self.raw)
        finish = f"/versions/{self.version}/finish-review"
        self.assertEqual(self.post(finish,{}).status_code,409)
        with TestClient(create_app(self.engine)) as restarted:
            detail = restarted.get(f"/api/contracts/{self.contract}",headers=self.owner).json()
            item, = detail["versions"][0]["obligations"]
            approved = restarted.post(f"/api/obligations/{item['id']}/review",headers=self.owner,
                json={"state":"approved","revision":1,"note":"수동 근거 확인"})
            self.assertEqual(approved.status_code,200)
            self.assertEqual(restarted.post("/api"+finish,headers=self.owner).json()["state"],"finished")
            self.assertIsNone(restarted.get("/api/agenda",headers=self.owner).json()[0]["date"])

        today = datetime.now(ZoneInfo("Asia/Seoul")).date().isoformat()
        payment = f"구매자는 {today}까지 대금을 지급한다."
        delivery = "공급자는 교환 부품을 직접 납품한다."
        upload = self.client.post(f"/api/contracts/{self.contract}/versions", headers=self.owner,
            files={"file": ("next.txt", f"{payment}\n{delivery}".encode())})
        upload.raise_for_status()
        version = upload.json()["version"]
        ask = f"/versions/{version}/ask"
        comparison = self.post(ask, {"text": "새 버전에서 달라진 납품 조건"}).json()
        self.assertIn("v1 → v2", comparison["answer"])
        self.assertEqual([ref["text"] for ref in comparison["refs"]], [delivery])
        draft = self.post(f"/versions/{version}/obligations", dict(
            self.base, rule={"kind": "fixed", "date": today}, refs=[{"id": 1, "quote": payment}]))
        draft.raise_for_status()
        month = {"text": "이번 달 지급 의무"}
        self.assertEqual(self.post(ask, month).json()["items"], [])
        review = self.post(f"/obligations/{draft.json()['id']}/review",
                           {"state": "approved", "revision": 1, "note": "원문 확인"})
        review.raise_for_status()
        due, = self.post(ask, month).json()["items"]
        self.assertEqual(due["date"], today)
        self.assertEqual(due["refs"][0]["quote"], payment)
        self.assertEqual(self.post(ask, month, self.other).status_code, 404)

    def test_no_model_and_no_external_consent(self):
        path = f"/versions/{self.version}/analyze"
        self.assertEqual(self.post(path,{}).status_code,503)
        with patch.dict(os.environ,AI_ALLOW_OPENAI="1",OPENAI_API_KEY="fake-not-used"):
            self.assertEqual(self.post(path,{}).status_code,403)
            result = self.post(f"/versions/{self.version}/ask", {"text": "대금"})
            self.assertEqual(result.status_code, 200)
            self.assertEqual(result.json()["mode"], "keyword")

    def test_chunked_upload_limit(self):
        def stream():
            for _ in range(3):
                yield b"x" * (4 * 1024 * 1024)
        result = self.client.post("/api/contracts", headers=self.owner, content=stream())
        self.assertEqual(result.status_code, 413)

    def test_concurrent_manual_registration_is_idempotent(self):
        route = f"/versions/{self.version}/obligations"
        headers = {**self.owner,"Idempotency-Key":"test-registration-key-original"}
        with ThreadPoolExecutor(max_workers=4) as pool:
            futures = [pool.submit(self.post, route, self.base, headers) for _ in range(4)]
            responses = [future.result(timeout=10) for future in futures]
        self.assertTrue(all(r.status_code == 200 for r in responses))
        self.assertEqual(len({response.json()["id"] for response in responses}), 1)
        changed = self.post(route, {**self.base,"action":"다른 의무"}, headers)
        self.assertEqual(changed.status_code, 409)
        doc = self.client.get(f"/api/contracts/{self.contract}",headers=self.owner).json()["versions"][0]
        self.assertEqual(len(doc["obligations"]),1)

    def test_analysis_recovers_unpublished_checkpoint_with_partial_result(self):
        raw = self.raw + "\n이 문장은 참고 사항이다.\n정기 점검이 권장된다.\n그 밖의 조항은 별표를 확인한다."
        version = self.upload_version("partial.txt", raw.encode())
        path = f"/versions/{version}/analyze"
        from unittest.mock import Mock
        model = Mock(spec=SimulatedModel, wraps=SimulatedModel())
        model.name = "mock-partial"
        model.generate.side_effect = [SimulatedModel().generate(""), "malformed!"]
        with patch("ai_routes.provider", return_value=model):
            self.assertEqual(self.post(path, {}).status_code, 200)
            with transaction(self.engine) as connection:
                details = connection.scalar(select(jobs.c.details).where(jobs.c.version_id == version))
                running_details = {key: details[key] for key in ("model", "prompt", "model_key")}
                connection.execute(jobs.update().where(jobs.c.version_id == version)
                                   .values(state="running", details=running_details))
                connection.execute(obligations.delete().where(obligations.c.version_id == version))
            self.assertEqual(self.post(path, {}).status_code, 200)
            self.assertEqual(model.generate.call_count, 2)
        document = self.client.get(f"/api/contracts/{self.contract}", headers=self.owner).json()["versions"][0]
        self.assertEqual(document["job"]["details"]["issues"][0]["blocks"], [4])
        item, = document["obligations"]
        self.assertEqual(self.post(f"/obligations/{item['id']}/review",
                                   {"state":"approved","revision":1,"note":"원문 검토"}).status_code, 200)
        finish = f"/versions/{version}/finish-review"
        self.assertEqual(self.post(finish, {}).status_code, 409)
        self.assertEqual(self.post(finish, {"acknowledge_partial": True}).json()["state"], "finished")

    def test_background_analysis_persists_state_and_deduplicates(self):
        started, release = Event(), Event()
        class SlowModel(SimulatedModel):
            def generate(self, prompt):
                started.set()
                if not release.wait(10):
                    raise RuntimeError("Test inference was not released")
                return super().generate(prompt)
        query = f"/versions/{self.version}"
        with patch("ai_routes.provider", return_value=SlowModel()), ThreadPoolExecutor(max_workers=1) as pool:
            request = pool.submit(self.post, query + "/analyze", {"background":True})
            try:
                self.assertTrue(started.wait(8))
                status = self.client.get("/api"+query+"/analysis-status", headers=self.owner)
                self.assertEqual(status.json()["job"]["state"], "running")
                self.assertTrue(status.json()["active"])
                forbidden = self.client.get("/api"+query+"/analysis-status", headers=self.other)
                self.assertEqual(forbidden.status_code, 404)
                duplicate = self.post(query+"/analyze", {"background": True})
                self.assertEqual(duplicate.json(), {"state":"running","active":True})
            finally:
                release.set()
            self.assertEqual(request.result(timeout=10).status_code, 202)
        status = self.client.get("/api"+query+"/analysis-status", headers=self.owner).json()
        self.assertEqual(status["job"]["state"], "waiting")
        self.assertFalse(status["active"])

    def upload_version(self, filename, raw):
        response = self.client.post(f"/api/contracts/{self.contract}/versions", headers=self.owner,
                                    files={"file": (filename, raw)})
        self.assertEqual(response.status_code, 200, response.text)
        return response.json()["version"]

    def make_approved(self, version, payload):
        created = self.post(f"/versions/{version}/obligations", payload)
        self.assertEqual(created.status_code, 200, created.text)
        identifier = created.json()["id"]
        result = self.post(f"/obligations/{identifier}/review",
                           {"state": "approved", "revision": 1, "note": "원문과 일치함",
                            "confirm_clause_qualifiers": True})
        self.assertEqual(result.status_code, 200, result.text)
        return result.json()

    def test_recurring_evidence_is_atomic_and_scoped(self):
        raw = "가상 대행업체는 2031-12-31부터 매월 세 차례 비용 보고서를 제출한다."
        version = self.upload_version("recurring.txt", raw.encode())
        item = self.make_approved(version, {
            **self.base, "refs": [{"id": 1, "quote": raw}],
            "rule": {"kind": "monthly", "start": "2031-12-31", "count": 3, "short_month": "last"},
        })
        identifier = item["id"]
        progress = {"state": "done", "revision": item["revision"], "note": "1월 보고서 제출"}
        per_date = {"occurrence": "2032-01-31", **progress}
        self.assertEqual(self.post(f"/obligations/{identifier}/progress", {**progress, "evidence": "번호"}).status_code, 422)
        path = f"/api/obligations/{identifier}/progress-with-file"
        evidence = "가상 회차 처리 확인서".encode()
        self.assertEqual(self.client.post(path, headers=self.owner, data={"info": json.dumps(per_date)},
            files={"file": ("fake.pdf", b"not pdf")}).status_code, 422)
        results = [self.client.post(path, headers=self.owner, data={"info": json.dumps(per_date)},
            files={"file": ("제출.txt", evidence)}) for _ in range(2)]
        for result in results:
            self.assertEqual(result.status_code, 200, result.text)
        self.assertEqual(results[0].json(), results[1].json())
        saved = results[0].json()
        attachment = saved["history"][-1]["attachment"]
        download = f"/api/obligations/{identifier}/evidence/{attachment['id']}"
        self.assertEqual(self.client.get(download, headers=self.other).status_code, 404)
        proof = self.client.get(download, headers=self.owner)
        self.assertEqual(proof.content, evidence)
        self.assertIn("attachment", proof.headers["Content-Disposition"])
        agenda = self.client.get("/api/agenda", headers=self.owner).json()
        self.assertEqual({row["date"]: row["progress"] for row in agenda},
                         {"2031-12-31": "todo", "2032-01-31": "done", "2032-02-29": "todo"})
        exported = self.client.get("/api/agenda.ics", headers=self.owner).text
        self.assertNotIn("20320131", exported)
        self.assertIn("20320229", exported)
        reopen = self.post(f"/obligations/{identifier}/progress", {
            **per_date, "state": "doing", "revision": saved["revision"], "note": "추가 검증"})
        self.assertEqual(reopen.status_code, 200)
        self.assertEqual(self.client.get(download, headers=self.owner).content, evidence)

    def test_replace_and_retire_preserve_old_record(self):
        old = self.make_approved(self.version, self.base)
        raw = "구매자는 2032-03-07까지 대금을 지급한다."
        version = self.upload_version("replacement.txt", raw.encode())
        new = self.post(f"/versions/{version}/obligations", {**self.base,
            "refs": [{"id": 1, "quote": raw}], "previous_id": old["id"],
            "rule": {"kind": "fixed", "date": "2032-03-07"}}).json()["id"]
        payload = {"revision": 1, "state": "approved", "replace_previous": True, "note": "갱신 합의 대조"}
        for _ in range(2):
            result = self.post(f"/obligations/{new}/review", payload)
            self.assertEqual(result.status_code, 200, result.text)
        details = self.client.get(f"/api/contracts/{self.contract}", headers=self.owner).json()
        old_row = next(row for v in details["versions"] for row in v["obligations"] if row["id"] == old["id"])
        self.assertEqual(old_row["state"], "superseded")
        self.assertEqual(old_row["schedule"]["dates"], ["2032-02-29"])
        self.assertEqual(old_row["history"][-1]["replacement_id"], new)
        self.assertEqual([row["date"] for row in self.client.get("/api/agenda", headers=self.owner).json()],
                         ["2032-03-07"])
        retired = self.post(f"/obligations/{new}/review", {"revision": 2, "state": "retired", "note": "종료 확인"})
        self.assertEqual(retired.status_code, 200, retired.text)
        self.assertEqual(retired.json()["schedule"]["dates"], ["2032-03-07"])
        self.assertEqual(self.client.get("/api/agenda", headers=self.owner).json(), [])

    def test_version_diff_keeps_duplicate_clause_positions(self):
        version = self.upload_version("repeat.txt", (self.raw + "\n" + self.raw).encode())
        path = f"/api/versions/{version}/comparison"
        self.assertEqual(self.client.get(path, headers=self.other).status_code, 404)
        result = self.client.get(path, headers=self.owner).json()
        self.assertEqual(result["previous"]["id"], self.version)
        self.assertEqual([(op["kind"], op["after"][0]["id"]) for op in result["ops"]], [("added", 2)])

    def test_calendar_revision_impact_requires_reapproval(self):
        with transaction(self.engine) as connection:
            create_user(connection, "admin", "secret", "admin")
        admin = self.auth("admin")
        route = "/admin/calendars"
        definition = {"name":"업무 달력", "weekend":[5,6], "holidays":[]}
        self.assertEqual(self.post(route, definition).status_code, 403)
        created = self.post(route, definition, admin)
        self.assertEqual(created.status_code, 200, created.text)
        first = created.json()
        raw = "정산팀은 접수일 다음 날부터 2영업일 이내에 자료를 전달한다."
        version = self.upload_version("calendar.txt", raw.encode())
        payload = {"action":"정산 자료 전달","events":{"접수":"2032-03-01"},"refs":[{"id":1,"quote":raw}],
                   "calendar_id":first["id"],"rule":{"kind":"relative","event":"접수","days":2,
                         "inclusive":False,"unit":"business","adjust":"none"}}
        item = self.make_approved(version, payload)
        self.assertEqual(item["schedule"]["dates"], ["2032-03-03"])
        new = self.post(route, {**definition,"holidays":["2032-03-02"],"previous_id":first["id"]}, admin)
        self.assertEqual(new.status_code, 200, new.text)
        self.assertEqual(new.json()["revision"], 2)
        self.assertEqual(self.post(route, {**definition,"previous_id":first["id"]}, admin).status_code, 409)
        impact = self.client.get(f"/api/admin/calendars/{new.json()['id']}/impact", headers=admin).json()
        self.assertEqual([(entry["before"],entry["after"]) for entry in impact["items"]], [(["2032-03-03"],["2032-03-04"])])
        selected = self.client.put(f"/api/obligations/{item['id']}", headers=self.owner,
            json={**payload,"revision":item["revision"],"calendar_id":new.json()["id"]})
        self.assertEqual(selected.status_code, 200, selected.text)
        self.assertEqual(self.client.get("/api/agenda", headers=self.owner).json()[0]["date"], "2032-03-03")
        approved = self.post(f"/obligations/{item['id']}/review",
            {"state":"approved","revision":selected.json()["revision"],"note":"새 공휴일 대조"})
        self.assertEqual(approved.status_code, 200, approved.text)
        self.assertEqual(approved.json()["schedule"]["dates"], ["2032-03-04"])

    def test_review_queue_reports_unresolved_approved_items(self):
        queued = self.make_approved(self.version, {"action":"증표 전달",
            "refs":[{"id":1,"quote":self.raw}], "condition":"물리 검수 완료"})
        candidate = self.post(f"/versions/{self.version}/obligations", self.base).json()["id"]
        result = self.client.get("/api/review-queue", headers=self.owner)
        self.assertEqual(result.status_code, 200, result.text)
        by_id = {row["id"]:row for row in result.json()}
        self.assertIn("기한 미정", by_id[queued["id"]]["reasons"])
        self.assertIn("조건 충족 확인 필요", by_id[queued["id"]]["reasons"])
        self.assertIn("의무 주체 확인", by_id[queued["id"]]["reasons"])
        self.assertIn("승인 대기", by_id[candidate]["reasons"])
        self.assertEqual(self.client.get("/api/review-queue", headers=self.other).json(), [])

    def test_qualifier_marker_outside_quote_requires_audited_review(self):
        raw = self.raw + " 다만 면제 대상은 지급 의무에서 제외한다."
        version = self.upload_version("exceptions.txt", raw.encode())
        draft = self.post(f"/versions/{version}/obligations", self.base)
        draft.raise_for_status()
        item = draft.json()["id"]
        reasons = self.client.get("/api/review-queue", headers=self.owner).json()
        entry, = [row for row in reasons if row["id"] == item]
        self.assertIn("인용 문단의 조건·예외 표현 확인", entry["reasons"])
        path = f"/obligations/{item}/review"
        approval = {"state": "approved", "revision": 1, "note": "면제 대상 적용 여부 확인"}
        self.assertEqual(self.post(path, approval).status_code, 409)
        approval["confirm_clause_qualifiers"] = True
        for _ in range(2):
            result = self.post(path, approval)
            result.raise_for_status()
            self.assertTrue(result.json()["history"][-1]["clause_qualifiers_checked"])
            self.assertEqual(result.json()["revision"], 2)

    def test_timezone_and_compound_events(self):
        raw = "운영자는 2032-02-29 22:30 UTC까지 접근 내역을 전달한다."
        version = self.upload_version("utc.txt", raw.encode())
        target = {"action":"접근 내역 전달","refs":[{"id":1,"quote":raw}],
                  "rule":{"kind":"fixed","date":"2032-02-29","local_time":"22:30","time_zone":"UTC"}}
        bad = self.post(f"/versions/{version}/obligations", {**target,"rule":{**target["rule"],"time_zone":"Asia/Seoul"}})
        self.assertEqual(bad.status_code, 422)
        timed = self.make_approved(version, target)
        self.assertEqual(timed["schedule"]["dates"], ["2032-03-01"])
        self.assertEqual(timed["schedule"]["local_time"], "07:30")
        self.assertIn("DTSTART:20320229T223000Z", self.client.get("/api/agenda.ics", headers=self.owner).text)
        winter = "2032-11-07 01:30 뉴욕 시간에 보고한다."
        version = self.upload_version("fold.txt", winter.encode())
        ambiguous = self.post(f"/versions/{version}/obligations", {**target,"refs":[{"id":1,"quote":winter}],
                             "rule":{"kind":"fixed","date":"2032-11-07","local_time":"01:30","time_zone":"America/New_York"}})
        self.assertEqual(ambiguous.status_code, 422)
        basis = "검수와 입고가 모두 완료된 날 중 더 늦은 날의 다음 날에 정산한다."
        version = self.upload_version("compound.txt", basis.encode())
        relative = {"action":"정산","refs":[{"id":1,"quote":basis}], "events":{"검수":"2032-03-03"},
                    "rule":{"kind":"relative","event_policy":"all_latest","event_options":["검수","입고"],
                            "days":1,"unit":"calendar","inclusive":False,"adjust":"none"}}
        pending = self.make_approved(version, relative)
        self.assertEqual(pending["schedule"]["dates"], [])
        relative["events"]["입고"] = "2032-03-07"
        later = self.make_approved(version, relative)
        self.assertEqual(later["schedule"]["dates"], ["2032-03-08"])

    @unittest.skipUnless(os.getenv("CONTRACT_TEST_POSTGRES_URL"), "격리된 PostgreSQL 필요")
    def test_sqlite_upgrade_transfer_preserves_records(self):
        from transfer import sqlite_to_postgres

        folder = Path(self.directory.name)
        sqlite_path = folder / "이전 계약.sqlite"
        sqlite_url = f"sqlite:///{sqlite_path.as_posix()}"
        target = self.postgres_schema(os.environ["CONTRACT_TEST_POSTGRES_URL"])
        with patch.dict(os.environ, DATABASE_URL=sqlite_url):
            command.upgrade(Config("alembic.ini"), "0001")
        origin = configure(sqlite_url)
        self.addCleanup(origin.dispose)
        with transaction(origin) as connection:
            seed(connection)
            raw = connection.scalar(select(versions.c.raw).where(versions.c.id == 1))
        with patch.dict(os.environ, DATABASE_URL=sqlite_url):
            command.upgrade(Config("alembic.ini"), "head")
        with transaction(origin) as connection:
            connection.execute(evidence_files.insert().values(
                obligation_id=1, filename="샘플.txt", sha="example", raw=b"sample", created="2026-11-23"))
        with patch.dict(os.environ, DATABASE_URL=target):
            command.upgrade(Config("alembic.ini"), "head")
        database = configure(target)
        self.addCleanup(database.dispose)
        counts = sqlite_to_postgres(sqlite_path, database)
        self.assertEqual(counts["rows"]["versions"], 9)
        with database.connect() as connection:
            self.assertEqual(connection.scalar(select(versions.c.raw).where(versions.c.id == 1)), raw)
            self.assertEqual(connection.scalar(select(evidence_files.c.raw)), b"sample")
            self.assertIsNone(connection.scalar(select(sessions.c.id)))
        with self.assertRaises(ValueError):
            sqlite_to_postgres(sqlite_path, database)
        with TestClient(create_app(database)) as app:
            login = app.post("/api/login", json={"name":"reviewer","password":"Demo-Contract-2026!"})
            prep = {"Authorization":"Bearer " + login.json()["token"]}
            created = app.post("/api/contracts", headers=prep,data={"info":json.dumps({"title":"새 가상 계약"})},
                               files={"file":("new.txt",self.raw.encode())})
            self.assertEqual(created.status_code, 200, created.text)
            self.assertEqual(created.json(), {"id": 9, "version": 10})

    @unittest.skipUnless(os.getenv("OCR_TEST_REAL") == "1", "한국어 Tesseract 통합 설정 필요")
    def test_korean_tesseract_preserves_raw_and_citations(self):
        from PIL import Image, ImageDraw, ImageFont
        image = Image.new("RGB", (1350, 900), "white")
        font = ImageFont.truetype(os.environ["OCR_TEST_FONT"], 59)
        ImageDraw.Draw(image).text((85, 190), "가상 수급인은 계약 서류를 제출한다.", font=font, fill="black")
        buffer = io.BytesIO()
        image.save(buffer, format="PDF", resolution=160)
        raw = buffer.getvalue()
        version = self.upload_version("scanned-contract.pdf", raw)
        path = f"/versions/{version}/ocr"
        self.assertEqual(self.post(path, {}, self.other).status_code, 404)
        for _ in range(2):
            result = self.post(path, {})
            self.assertEqual(result.status_code, 200, result.text)
            self.assertEqual(result.json()["state"], "parsed_ocr")
        detail = self.client.get(f"/api/contracts/{self.contract}", headers=self.owner).json()["versions"][0]
        self.assertEqual(self.client.get(f"/api/versions/{version}/original", headers=self.owner).content, raw)
        block = next(b for b in detail["blocks"] if "계약서류" in b["text"].replace(" ", ""))
        self.assertEqual(block["source"], "ocr")
        self.assertEqual(block["page"], 1)
        self.assertEqual(self.client.get(f"/api/versions/{version}/regions/{block['id']}", headers=self.owner).status_code, 200)
        draft = self.make_approved(version, {"action": "서류 제출", "refs": [{"id": block["id"], "quote": block["text"]}]})
        self.assertEqual(draft["data"]["refs"][0]["source"], "ocr")
        corrections = f"/versions/{version}/ocr/{block['id']}/corrections"
        amended = "가상 수급인은 계약 서류를 제출한다."
        if amended == block["text"]:
            amended = amended.replace("계약 서류", "계약  서류")
        correction = {"text":amended,"reason":"원본 이미지와 글자를 대조함"}
        self.assertEqual(self.post(corrections, correction, self.other).status_code, 404)
        record = self.post(corrections, correction)
        self.assertEqual(record.status_code, 200, record.text)
        self.assertEqual(self.post(corrections, correction).json()["id"], record.json()["id"])
        replacement = self.make_approved(version, {"action":"보정 대조","refs":[{
            "id":block["id"],"quote":amended,"correction_id":record.json()["id"]}]})
        self.assertEqual(replacement["data"]["refs"][0]["source"], "ocr_corrected")
        saved = self.client.get(f"/api/contracts/{self.contract}", headers=self.owner).json()["versions"][0]
        latest = next(item for item in saved["blocks"] if item["id"] == block["id"])
        self.assertEqual(latest["text"], block["text"])
        self.assertEqual(latest["corrections"][0]["text"], amended)

    def test_timed_deadline_and_reapproval(self):
        raw = "구매자는 2032-02-29 오후 3시 30분까지 목록을 제출한다."
        response = self.client.post(f"/api/contracts/{self.contract}/versions",headers=self.owner,
            files={"file":("clock.txt",raw.encode())})
        version = response.json()["version"]
        payload = {"party":"구매자","action":"목록 제출", "condition":"요청 접수",
                   "rule":{"kind":"fixed","date":"2032-02-29","local_time":"15:30"},
                   "refs":[{"id":1,"quote":raw}]}
        route = f"/versions/{version}/obligations"
        self.assertEqual(self.post(route,{**payload,"rule":{**payload["rule"],"local_time":"03:30"}}).status_code,422)
        response = self.post(route,payload)
        self.assertEqual(response.status_code,200,response.text)
        item = response.json()["id"]
        endpoint = f"/obligations/{item}/review"
        result = self.post(endpoint,{"state":"approved","revision":1,"note":"조건 발생 확인 대기",
                                     "confirm_clause_qualifiers":True})
        self.assertEqual(result.json()["schedule"]["dates"],[])
        result = self.client.put(f"/api/obligations/{item}",headers=self.owner,json={
            **payload,"revision":2,"condition_confirmed":True})
        self.assertEqual(result.status_code,200,result.text)
        self.assertIsNone(self.client.get("/api/agenda",headers=self.owner).json()[0]["date"])
        self.assertEqual(result.json()["history"][-1]["schedule_proposed"],["2032-02-29"])
        result = self.post(endpoint,{"state":"approved","revision":3,"note":"조건 발생 확인",
                                     "confirm_clause_qualifiers":True})
        self.assertEqual(result.status_code,200,result.text)
        self.assertEqual(self.client.get("/api/agenda",headers=self.owner).json()[0]["local_time"],"15:30")
        self.assertIn("DTSTART:20320229T063000Z", self.client.get("/api/agenda.ics",headers=self.owner).text)

    def test_pdf_region_and_scope(self):
        writer = PdfWriter()
        page = writer.add_blank_page(300,200)
        name = NameObject
        page[name("/Resources")] = DictionaryObject({name("/Font"):DictionaryObject({
            name("/F1"):DictionaryObject({name("/Type"):name("/Font"),name("/Subtype"):name("/Type1"),
                                         name("/BaseFont"):name("/Helvetica")})})})
        stream = DecodedStreamObject()
        stream.set_data(b"BT /F1 14 Tf 30 130 Td (Fictional payment obligation.) Tj ET")
        page.replace_contents(stream)
        raw = io.BytesIO()
        writer.write(raw)
        result = self.client.post(f"/api/contracts/{self.contract}/versions",headers=self.owner,
            files={"file":("evidence.pdf",raw.getvalue())})
        self.assertEqual(result.status_code,200,result.text)
        region = "/api/versions/"+str(result.json()["version"])+"/regions/1"
        self.assertEqual(self.client.get(region,headers=self.other).status_code,404)
        result = self.client.get(region,headers=self.owner)
        self.assertEqual(result.status_code,200,result.text if result.status_code != 200 else "")
        self.assertTrue(result.content.startswith(b"\x89PNG"))
        stream.set_data(b"BT /F1 14 Tf 30 130 Td (Fictional payment due 2032-02-29.) Tj ET")
        page.replace_contents(stream)
        annotated = io.BytesIO()
        writer.write(annotated)
        processed = self.client.post(f"/api/contracts/{self.contract}/versions",headers=self.owner,data={"ocr":"true"},
                                     files={"file":("scanned-copy.pdf",annotated.getvalue())})
        self.assertEqual(processed.status_code,200,processed.text)
        version = processed.json()["version"]
        draft = self.post(f"/versions/{version}/obligations", {
            **self.base,"refs":[{"id":1,"quote":"Fictional payment due 2032-02-29."}]})
        self.assertEqual(draft.status_code,200,draft.text)
        route = f"/obligations/{draft.json()['id']}/review"
        review = {"state":"approved","revision":1,"note":"원본 이미지와 날짜 대조"}
        self.assertEqual(self.post(route, review).status_code,409)
        confirmed = self.post(route,{**review,"confirm_ocr_numbers":True})
        self.assertEqual(confirmed.status_code,200,confirmed.text)
        self.assertIs(confirmed.json()["history"][-1]["ocr_numbers_checked"],True)

    def test_admin_scope_and_purge(self):
        with transaction(self.engine) as connection:
            create_user(connection,"admin","secret","admin")
        admin = self.auth("admin")
        result = self.client.get("/api/admin/users",headers=admin)
        other_id = next(user["id"] for user in result.json() if user["name"]=="other")
        self.assertEqual(self.client.get("/api/admin/activity",headers=self.other).status_code,403)
        self.assertEqual(self.client.get("/api/admin/activity",headers=admin).status_code,200)
        access = f"/api/admin/contracts/{self.contract}/access/{other_id}"
        self.assertEqual(self.client.put(access,headers=self.other).status_code,403)
        self.assertEqual(self.client.put(access,headers=admin).status_code,200)
        self.assertEqual(self.client.get(f"/api/contracts/{self.contract}",headers=self.other).status_code,200)
        self.assertEqual(self.client.delete(access,headers=admin).status_code,200)
        with patch("ai_routes.provider",return_value=SimulatedModel()):
            self.assertEqual(self.post(f"/versions/{self.version}/analyze",{}).status_code,200)
        self.assertEqual(self.client.get("/api/admin/activity",headers=admin).json()["analyses"][0]["state"],"waiting")
        with transaction(self.engine) as connection:
            result = purge(connection,self.contract,str(self.contract))
        self.assertEqual(result["qdrant_collections"],1)
        self.assertEqual(self.client.get(f"/api/contracts/{self.contract}",headers=self.owner).status_code,404)


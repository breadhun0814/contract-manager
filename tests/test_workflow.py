import io
import json
import os
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

from docx import Document
from fastapi.testclient import TestClient
from pypdf import PdfWriter
from pypdf.generic import DecodedStreamObject, DictionaryObject, NameObject

from api import create_app
from deadlines import calculate
from documents import parse
from manage import create_user, purge
from store import configure, metadata, transaction

class DeadlineTests(unittest.TestCase):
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
            return '{"answer":"지급 근거를 확인했습니다.","citations":[1]}'
        return json.dumps({"obligations":[{"party":"구매자","action":"대금 지급",
            "refs":[{"id":1,"quote":"구매자는 2032-02-29까지 대금을 지급한다."}]}]}, ensure_ascii=False)

class WorkflowTests(unittest.TestCase):
    def setUp(self):
        self.directory = TemporaryDirectory()
        self.addCleanup(self.directory.cleanup)
        folder = Path(self.directory.name)
        self.url = f"sqlite:///{(folder/'db.sqlite').as_posix()}"
        self.engine = configure(self.url)
        self.addCleanup(self.engine.dispose)
        metadata.create_all(self.engine)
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
        with patch("ai_routes.provider",return_value=SimulatedModel()) as factory:
            for route in (f"/contracts/{self.contract}", f"/versions/{self.version}/original"):
                self.assertEqual(self.client.get("/api"+route,headers=self.other).status_code,404)
            self.assertEqual(self.post(f"/versions/{self.version}/ask",{"text":"지급 근거"},self.other).status_code,404)
            factory.assert_not_called()
            self.assertEqual(self.post(f"/versions/{self.version}/analyze",{}).status_code,200)
            self.assertEqual(self.post(f"/versions/{self.version}/analyze",{}).json()["state"],"waiting")
            result = self.post(f"/versions/{self.version}/ask",{"text":"대금 조항"})
            self.assertEqual(result.status_code,200,result.text)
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

    def test_no_model_and_no_external_consent(self):
        path = f"/versions/{self.version}/analyze"
        self.assertEqual(self.post(path,{}).status_code,503)
        with patch.dict(os.environ,AI_ALLOW_OPENAI="1",OPENAI_API_KEY="fake-not-used"):
            self.assertEqual(self.post(path,{}).status_code,403)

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
        result = self.post(endpoint,{"state":"approved","revision":1,"note":"조건 발생 확인 대기"})
        self.assertEqual(result.json()["schedule"]["dates"],[])
        result = self.client.put(f"/api/obligations/{item}",headers=self.owner,json={
            **payload,"revision":2,"condition_confirmed":True})
        self.assertEqual(result.status_code,200,result.text)
        self.assertIsNone(self.client.get("/api/agenda",headers=self.owner).json()[0]["date"])
        self.assertEqual(result.json()["history"][-1]["schedule_proposed"],["2032-02-29"])
        result = self.post(endpoint,{"state":"approved","revision":3,"note":"조건 발생 확인"})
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


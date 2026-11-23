import hashlib
import io
import json
import re
import zipfile
from datetime import date, datetime, timedelta, timezone
from pathlib import Path
from typing import Literal
from zoneinfo import ZoneInfo

from fastapi import FastAPI, File, Form, HTTPException, Request, UploadFile
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse, Response
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field, ValidationError
from sqlalchemy import func, select

from deadlines import calculate
from documents import MAX_BYTES, citations, parse
from security import identity, login, password_hash, require_contract, require_role, scope
from store import access, configure, contracts, jobs, now, obligations, transaction, users, versions

CALENDAR = {"version": "사용자 달력 v1", "weekend": [5, 6], "holidays": []}
SEOUL = ZoneInfo("Asia/Seoul")

class Credentials(BaseModel):
    name: str = Field(min_length=1, max_length=100)
    password: str = Field(min_length=1, max_length=256)

class ContractInfo(BaseModel):
    title: str = Field(min_length=1, max_length=150)
    counterparty: str = ""
    start: date | None = None
    end: date | None = None
    assignee: str = ""

class Rule(BaseModel):
    kind: Literal["unknown", "fixed", "relative", "monthly"] = "unknown"
    date: str | None = None
    local_time: str | None = Field(None, pattern=r"^(?:[01][0-9]|2[0-3]):[0-5][0-9]$")
    event: str | None = None
    days: int | None = Field(None, ge=1, le=366)
    inclusive: bool | None = None
    unit: Literal["calendar", "business"] | None = None
    adjust: Literal["none", "next", "previous"] | None = None
    start: str | None = None
    count: int | None = Field(None, ge=1, le=60)
    short_month: Literal["last", "skip"] | None = None

class Draft(BaseModel):
    party: str = ""
    beneficiary: str = ""
    action: str = Field(min_length=1, max_length=2000)
    target: str = ""
    condition: str = ""
    condition_confirmed: bool = False
    exception: str = ""
    deadline_text: str = ""
    assignee: str = ""
    reason: str = ""
    rule: Rule = Field(default_factory=Rule)
    events: dict[str, date] = Field(default_factory=dict)
    holidays: list[date] = Field(default_factory=list)
    refs: list[dict] = Field(min_length=1, max_length=30)
    previous_id: int | None = None

class Edit(Draft):
    revision: int

class Transition(BaseModel):
    revision: int
    state: Literal["review", "approved", "rejected"]
    note: str = Field(min_length=1, max_length=2000)

class Progress(BaseModel):
    revision: int
    state: Literal["todo", "doing", "done", "hold"]
    note: str = Field(min_length=1, max_length=4000)
    evidence: str = Field(default="", max_length=5000)

class AccountInput(Credentials):
    password: str = Field(min_length=12, max_length=256)
    role: Literal["admin", "reviewer", "assignee", "viewer"]

def mapping(connection, table, identifier):
    row = connection.execute(select(table).where(table.c.id == identifier)).mappings().first()
    if row is None:
        raise HTTPException(404, "항목을 찾을 수 없습니다.")
    return dict(row)

def change(user, action, note="", evidence=""):
    return {"at": now(), "by": user["name"], "action": action, "note": note, "evidence": evidence}

def checked(data, version, connection):
    data = dict(data)
    data.pop("revision", None)
    data["refs"] = citations(version["blocks"], data["refs"])
    rule = data["rule"]
    if rule.get("kind") in ("fixed", "monthly"):
        value = rule.get("date") if rule["kind"] == "fixed" else rule.get("start")
        if value:
            day = date.fromisoformat(value)
            forms = [day.isoformat(), f"{day.year}년 {day.month}월 {day.day}일",
                     f"{day.year}.{day.month}.{day.day}", f"{day.year}.{day.month:02d}.{day.day:02d}"]
            if not any(re.search(r"(?<!\d)" + re.escape(form) + r"(?!\d)", ref["quote"])
                       for form in forms for ref in data["refs"]):
                raise ValueError("선택한 인용문에서 연도가 포함된 시작일 또는 고정일을 확인하세요.")
            time_pattern = r"(?:(오전|오후)\s*)?(?:(\d{1,2}):(\d{2})|(\d{1,2})\s*시\s*(?:(\d{1,2})\s*분|(?!\d)))"
            times = set()
            for ref in data["refs"]:
                for match in re.finditer(time_pattern, ref["quote"]):
                    half, h1, m1, h2, m2 = match.groups()
                    hour, minute = int(h1 or h2), int(m1 or m2 or 0)
                    if half:
                        if not 1 <= hour <= 12:
                            raise ValueError("오전·오후 시각의 원문을 확인하세요.")
                        hour = hour % 12 + (12 if half == "오후" else 0)
                    times.add(f"{hour:02d}:{minute:02d}")
                if times and re.search(r"\d{1,2}:\d{2}:\d{2}|\b(?:UTC|GMT|PST|EST|CET)\b|표준시",
                                       ref["quote"].replace("한국 표준시", ""), re.IGNORECASE):
                    raise ValueError("서울 시각의 분 단위 기한만 확정할 수 있습니다.")
            local_time = rule.get("local_time")
            if times and (rule["kind"] != "fixed" or times != {local_time}):
                raise ValueError("인용문에서 한 가지 확정 시각을 확인하거나 기한 유형을 미정으로 선택하세요.")
            if local_time and not times:
                raise ValueError("선택한 인용문에서 마감 시각을 확인하세요.")
    if rule.get("local_time") and (rule["kind"] != "fixed" or not rule.get("date")):
        raise ValueError("확정 시각에는 원문에서 확인된 고정일이 필요합니다.")
    if data.get("previous_id"):
        former = mapping(connection, obligations, data["previous_id"])
        prior = mapping(connection, versions, former["version_id"])
        if (prior["contract_id"] != version["contract_id"] or prior["number"] >= version["number"]
                or former["state"] != "approved"):
            raise ValueError("이전 버전의 승인 의무만 연결할 수 있습니다.")
    return data

def plan(data):
    holidays = sorted(set(data.get("holidays", [])))
    calendar = {**CALENDAR, "holidays": holidays,
                "version": CALENDAR["version"] + "-" + hashlib.sha256(str(holidays).encode()).hexdigest()[:12]}
    rule = data["rule"]
    if data["condition"].strip() and not data.get("condition_confirmed") and rule["kind"] != "relative":
        dates, reason = [], "조건 충족 확인 필요"
    else:
        try:
            dates, reason = calculate(rule, data["events"], calendar)
        except OverflowError as exc:
            raise ValueError("계산 결과가 지원하는 날짜 범위를 벗어납니다.") from exc
    return {"dates": dates, "explanation": reason, "calendar": calendar,
            "local_time": rule.get("local_time") if dates else None,
            "published": {"action": data["action"], "assignee": data["assignee"]}}

def add_version(connection, identifier, filename, raw, blocks, state):
    sha = hashlib.sha256(raw).hexdigest()
    previous = connection.execute(select(versions.c.id).where(
        versions.c.contract_id == identifier, versions.c.sha == sha)).scalar()
    if previous:
        return previous
    number = connection.execute(select(func.max(versions.c.number)).where(
        versions.c.contract_id == identifier)).scalar() or 0
    result = connection.execute(versions.insert().values(
        contract_id=identifier, number=number + 1, filename=filename, raw=raw,
        sha=sha, blocks=blocks, state=state, created=now()))
    return result.inserted_primary_key[0]

async def upload(file):
    filename = (file.filename or "").replace("\\", "/").rsplit("/", 1)[-1][:255]
    raw = await file.read(MAX_BYTES + 1)
    try:
        blocks, state = parse(filename, raw)
    except ImportError:
        raise HTTPException(503, "문서 처리 패키지를 설치하세요.")
    except (ValueError, OSError, zipfile.BadZipFile):
        raise
    except Exception as exc:
        raise ValueError("문서가 손상됐거나 읽을 수 없습니다.") from exc
    return filename, raw, blocks, state

def create_app(engine=None):
    engine = engine or configure()
    app = FastAPI(title="계약 의무 관리")

    @app.exception_handler(ValueError)
    @app.exception_handler(zipfile.BadZipFile)
    def invalid(_, error):
        detail = "입력 형식과 날짜를 확인하세요." if isinstance(error, (ValidationError, zipfile.BadZipFile)) else str(error)
        return JSONResponse({"detail": detail}, status_code=422)

    @app.exception_handler(RequestValidationError)
    def invalid_request(_, error):
        return JSONResponse({"detail": "필수 입력 값과 형식을 확인하세요."}, status_code=422)

    @app.middleware("http")
    async def limit_body(request, call_next):
        size = request.headers.get("content-length")
        if size and (not size.isascii() or not size.isdecimal() or len(size) > 12
                     or int(size) > MAX_BYTES + 131_072):
            return JSONResponse({"detail": "요청 크기 제한을 넘었습니다."}, status_code=413)
        return await call_next(request)

    @app.post("/api/login")
    def sign_in(data: Credentials):
        with transaction(engine) as connection:
            return login(connection, data.name, data.password)

    @app.post("/api/logout")
    def sign_out(request: Request):
        from security import digest
        from store import sessions
        with transaction(engine) as connection:
            identity(connection, request)
            token = request.headers["authorization"][7:]
            connection.execute(sessions.delete().where(sessions.c.digest == digest(token)))
        return {"ok": True}

    @app.get("/api/contracts")
    def list_contracts(request: Request):
        with engine.connect() as connection:
            user = identity(connection, request)
            result = [dict(row) for row in connection.execute(select(contracts).where(scope(user))
                                                             .order_by(contracts.c.id.desc())).mappings()]
            pending = connection.execute(select(versions.c.contract_id, func.count()).join(
                obligations, obligations.c.version_id == versions.c.id).join(
                contracts, versions.c.contract_id == contracts.c.id).where(
                scope(user), obligations.c.state.in_(("candidate", "review"))).group_by(
                versions.c.contract_id)).all()
            due = {}
            for entry in agenda(connection, user):
                if entry["date"] and entry["progress"] != "done" and entry["status"] != "기한 초과":
                    due.setdefault(entry["contract_id"], entry["date"])
            counts = dict(pending)
            return [{**row, "pending": counts.get(row["id"], 0), "next_due": due.get(row["id"])}
                    for row in result]

    @app.get("/api/admin/users")
    def accounts(request: Request):
        with engine.connect() as connection:
            require_role(identity(connection, request))
            return [dict(row) for row in connection.execute(
                select(users.c.id, users.c.name, users.c.role).order_by(users.c.name)).mappings()]

    @app.get("/api/admin/activity")
    def activity(request: Request):
        with engine.connect() as connection:
            require_role(identity(connection, request))
            runs = connection.execute(select(jobs.c.id, jobs.c.state, jobs.c.details, versions.c.number,
                contracts.c.info).join(versions, jobs.c.version_id == versions.c.id).join(
                contracts, versions.c.contract_id == contracts.c.id).order_by(jobs.c.id.desc()).limit(30)).mappings()
            summaries = [{"id": row["id"], "title": row["info"]["title"], "version": row["number"],
                          "state": row["state"], "model": row["details"].get("model", ""),
                          "error": row["details"].get("error", "")} for row in runs]
        report = Path(__file__).with_name("evaluation") / "smoke.json"
        scores = None
        if report.is_file():
            try:
                snapshot = json.loads(report.read_text(encoding="utf-8"))
                scores = {"count": snapshot["splits"]["test"],
                          "base": snapshot["extraction"]["base"]["metrics"]["obligation"]["f1"],
                          "lora": snapshot["extraction"]["lora"]["metrics"]["obligation"]["f1"]}
            except (OSError, KeyError, ValueError, TypeError):
                pass
        return {"analyses": summaries, "evaluation": scores, "calendar": CALENDAR}

    @app.post("/api/admin/users")
    def add_account(data: AccountInput, request: Request):
        with transaction(engine) as connection:
            require_role(identity(connection, request))
            if not data.name.strip() or data.name != data.name.strip():
                raise ValueError("앞뒤 공백 없이 계정명을 입력하세요.")
            if connection.execute(select(users.c.id).where(users.c.name == data.name)).scalar():
                raise HTTPException(409, "같은 이름의 계정이 있습니다.")
            value = connection.execute(users.insert().values(
                name=data.name, password=password_hash(data.password), role=data.role))
            return {"id": value.inserted_primary_key[0]}

    @app.put("/api/admin/contracts/{identifier}/access/{member}")
    @app.delete("/api/admin/contracts/{identifier}/access/{member}")
    def membership(identifier: int, member: int, request: Request):
        with transaction(engine) as connection:
            admin = identity(connection, request)
            require_role(admin)
            contract = require_contract(connection, admin, identifier, lock=True)
            user = mapping(connection, users, member)
            if user["role"] == "admin" or member == contract["owner"]:
                raise HTTPException(409, "관리자와 계약 소유자는 기본 접근 권한을 가집니다.")
            criteria = (access.c.contract_id == identifier) & (access.c.user_id == member)
            if request.method == "DELETE":
                connection.execute(access.delete().where(criteria))
            elif not connection.execute(select(access.c.id).where(criteria)).scalar():
                connection.execute(access.insert().values(contract_id=identifier, user_id=member))
            return {"ok": True}

    @app.get("/api/admin/contracts/{identifier}/access")
    def members(identifier: int, request: Request):
        with engine.connect() as connection:
            admin = identity(connection, request)
            require_role(admin)
            contract = require_contract(connection, admin, identifier)
            return {"owner": contract["owner"], "members": list(connection.execute(
                select(access.c.user_id).where(access.c.contract_id == identifier)).scalars())}

    @app.post("/api/contracts")
    async def register(request: Request, info: str = Form(), file: UploadFile = File()):
        with engine.connect() as connection:
            require_role(identity(connection, request), "reviewer")
        data = ContractInfo.model_validate_json(info)
        if data.start and data.end and data.start > data.end:
            raise ValueError("종료일을 시작일 이후로 입력하세요.")
        args = await upload(file)
        with transaction(engine) as connection:
            user = identity(connection, request)
            require_role(user, "reviewer")
            identifier = connection.execute(contracts.insert().values(
                owner=user["id"], info=data.model_dump(mode="json"), created=now())).inserted_primary_key[0]
            return {"id": identifier, "version": add_version(connection, identifier, *args)}

    @app.get("/api/contracts/{identifier}")
    def detail(identifier: int, request: Request):
        with engine.connect() as connection:
            contract = require_contract(connection, identity(connection, request), identifier)
            columns = [column for column in versions.c if column.name != "raw"]
            rows = connection.execute(select(*columns).where(versions.c.contract_id == identifier)
                                      .order_by(versions.c.number.desc())).mappings()
            result = []
            for row in rows:
                items = connection.execute(select(obligations).where(
                    obligations.c.version_id == row["id"]).order_by(obligations.c.id)).mappings()
                job = connection.execute(select(jobs).where(jobs.c.version_id == row["id"])).mappings().first()
                result.append({**row, "obligations": [dict(item) for item in items],
                               "job": dict(job) if job else None})
            return {**contract, "versions": result}

    def version_for(connection, request, identifier, mutate=False):
        user = identity(connection, request)
        version = mapping(connection, versions, identifier)
        require_contract(connection, user, version["contract_id"], lock=mutate)
        return user, version

    @app.post("/api/contracts/{identifier}/versions")
    async def new_version(identifier: int, request: Request, file: UploadFile = File(), ocr: bool = Form(False)):
        with engine.connect() as connection:
            user = identity(connection, request)
            require_role(user, "reviewer")
            require_contract(connection, user, identifier)
        args = await upload(file)
        if ocr:
            filename, raw, blocks, state = args
            if not filename.lower().endswith(".pdf") or state != "parsed":
                raise ValueError("별도 OCR 처리본은 모든 페이지에 읽을 수 있는 텍스트가 있는 PDF여야 합니다.")
            args = (filename, raw, blocks, "parsed_ocr")
        with transaction(engine) as connection:
            user = identity(connection, request)
            require_role(user, "reviewer")
            require_contract(connection, user, identifier, lock=True)
            return {"version": add_version(connection, identifier, *args)}

    @app.get("/api/versions/{identifier}/original")
    def original(identifier: int, request: Request):
        from urllib.parse import quote
        with engine.connect() as connection:
            _, version = version_for(connection, request, identifier)
            return Response(version["raw"], media_type="application/octet-stream", headers={
                "Content-Disposition": "attachment; filename*=UTF-8''" + quote(version["filename"]),
                "X-Content-Type-Options": "nosniff"})

    @app.get("/api/versions/{identifier}/regions/{block_id}")
    def pdf_region(identifier: int, block_id: int, request: Request):
        import pdfplumber
        with engine.connect() as connection:
            _, version = version_for(connection, request, identifier)
            block = next((b for b in version["blocks"] if b["id"] == block_id and b["box"]), None)
            if not block:
                raise HTTPException(404, "원문 문장 영역이 없습니다.")
        with pdfplumber.open(io.BytesIO(version["raw"])) as pdf:
            page = pdf.pages[block["page"] - 1]
            x0, top, x1, bottom = block["box"]
            bounds = (max(page.bbox[0], x0 - 15), max(page.bbox[1], top - 14),
                      min(page.bbox[2], x1 + 15), min(page.bbox[3], bottom + 14))
            if bounds[2] - bounds[0] > 1500 or bounds[3] - bounds[1] > 400:
                raise HTTPException(422, "미리보기 크기 제한을 넘었습니다.")
            image = page.crop(bounds).to_image(resolution=108)
            image.draw_rect(block["box"], fill=(218, 247, 218, 85), stroke="#277a57")
            buffer = io.BytesIO()
            image.save(buffer, format="PNG")
        return Response(buffer.getvalue(), media_type="image/png", headers={"Cache-Control":"no-store"})

    @app.post("/api/versions/{identifier}/obligations")
    def draft(identifier: int, data: Draft, request: Request):
        with transaction(engine) as connection:
            user, version = version_for(connection, request, identifier, True)
            require_role(user, "reviewer")
            document = checked(data.model_dump(mode="json"), version, connection)
            return {"id": connection.execute(obligations.insert().values(
                version_id=identifier, state="candidate", progress="todo", data=document,
                schedule={}, history=[change(user, "수동 등록")], revision=1)).inserted_primary_key[0]}

    def obligation_for(connection, request, identifier):
        row = mapping(connection, obligations, identifier)
        user, version = version_for(connection, request, row["version_id"], True)
        return user, version, mapping(connection, obligations, identifier)

    def update(connection, row, revision, audit, **values):
        if revision != row["revision"]:
            raise HTTPException(409, "다른 변경 사항이 있습니다. 새로고침한 후 다시 시도하세요.")
        saved = {**values, "history": [*row["history"], audit], "revision": revision + 1}
        connection.execute(obligations.update().where(obligations.c.id == row["id"]).values(**saved))
        return {**row, **saved}

    @app.put("/api/obligations/{identifier}")
    def edit(identifier: int, data: Edit, request: Request):
        with transaction(engine) as connection:
            user, version, row = obligation_for(connection, request, identifier)
            require_role(user, "reviewer")
            if row["progress"] == "done":
                raise HTTPException(409, "완료한 의무는 다시 연 후 수정하세요.")
            document = checked(data.model_dump(mode="json"), version, connection)
            document.update({key: row["data"][key] for key in ("source", "model", "prompt") if key in row["data"]})
            previous = row["schedule"]
            if previous and "published" not in previous:
                previous = {**previous, "published": {k: row["data"][k] for k in ("action", "assignee")}}
            preview = plan(document)
            audit = change(user, "수정 및 재검토", data.reason)
            audit["schedule_before"] = previous.get("dates", [])
            audit["schedule_proposed"] = preview["dates"]
            audit["changes"] = {key: {"before": row["data"].get(key), "after": value}
                                for key, value in document.items() if row["data"].get(key) != value}
            return update(connection, row, data.revision, audit, data=document,
                          state="review", schedule=previous)

    @app.post("/api/obligations/{identifier}/review")
    def review(identifier: int, data: Transition, request: Request):
        with transaction(engine) as connection:
            user, _, row = obligation_for(connection, request, identifier)
            require_role(user, "reviewer")
            if row["state"] == data.state and data.revision in (row["revision"], row["revision"] - 1):
                return row
            if row["progress"] == "done":
                raise HTTPException(409, "완료한 의무는 다시 연 후 검토하세요.")
            schedule = (plan(row["data"]) if data.state == "approved"
                        else row["schedule"] if data.state == "review" else {})
            return update(connection, row, data.revision, change(user, data.state, data.note),
                          state=data.state, schedule=schedule)

    @app.post("/api/obligations/{identifier}/progress")
    def progress(identifier: int, data: Progress, request: Request):
        with transaction(engine) as connection:
            user, _, row = obligation_for(connection, request, identifier)
            require_role(user, "reviewer", "assignee")
            if user["role"] == "assignee" and row["data"].get("assignee") != user["name"]:
                raise HTTPException(403, "내부 담당자에게만 이행 기록 권한이 있습니다.")
            if row["state"] != "approved":
                raise HTTPException(409, "승인 후 이행을 기록할 수 있습니다.")
            if data.state == "done" and not data.evidence.strip():
                raise ValueError("완료 증빙을 입력하세요.")
            if row["progress"] == data.state and data.revision == row["revision"] - 1:
                return row
            return update(connection, row, data.revision, change(user, data.state, data.note, data.evidence),
                          progress=data.state)

    def agenda(connection, user):
        query = select(obligations, versions.c.number, contracts.c.info, contracts.c.id.label("contract_id")).join(
            versions, obligations.c.version_id == versions.c.id).join(
            contracts, versions.c.contract_id == contracts.c.id).where(
            scope(user), obligations.c.state.in_(("approved", "review")))
        current = datetime.now(SEOUL)
        today = current.date().isoformat()
        upcoming = (date.fromisoformat(today) + timedelta(days=7)).isoformat()
        result = []
        for row in connection.execute(query).mappings():
            if "dates" not in row["schedule"]:
                continue
            published = row["schedule"].get("published", row["data"])
            local_time = row["schedule"].get("local_time")
            for day in row["schedule"]["dates"] or [None]:
                status = "기한 미정" if day is None else "확정일"
                if day and row["progress"] != "done":
                    if day < today or (day == today and local_time and local_time < current.strftime("%H:%M")):
                        status = "기한 초과"
                    elif day == today:
                        status = "오늘 마감"
                    elif day <= upcoming:
                        status = "7일 이내"
                result.append({"id": row["id"], "title": row["info"]["title"], "version": row["number"],
                               "contract_id": row["contract_id"], "version_id": row["version_id"],
                               "action": published["action"], "assignee": published["assignee"],
                               "date": day, "local_time": local_time, "status": status, "progress": row["progress"],
                               "explanation": row["schedule"]["explanation"]})
        return sorted(result, key=lambda item: (item["date"] is None, item["date"] or "", item["id"]))

    @app.get("/api/agenda")
    def get_agenda(request: Request):
        with engine.connect() as connection:
            return agenda(connection, identity(connection, request))

    @app.get("/api/agenda.ics")
    def ics(request: Request):
        with engine.connect() as connection:
            rows = agenda(connection, identity(connection, request))
        lines = ["BEGIN:VCALENDAR", "VERSION:2.0", "PRODID:-//Contract Manager//KO"]
        stamp = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ")
        for row in rows:
            if not row["date"] or row["progress"] == "done":
                continue
            day = row["date"].replace("-", "")
            if row["local_time"]:
                explicit = datetime.fromisoformat(row["date"] + "T" + row["local_time"])
                utc = explicit.replace(tzinfo=SEOUL).astimezone(timezone.utc).strftime("%Y%m%dT%H%M%SZ")
                start = f"DTSTART:{utc}"
            else:
                start = f"DTSTART;VALUE=DATE:{day}"
            lines += ["BEGIN:VEVENT", f"UID:{row['id']}-{day}@contract-manager", f"DTSTAMP:{stamp}",
                      start, "SUMMARY:계약 의무 " + str(row["id"]), "END:VEVENT"]
        return Response("\r\n".join(lines + ["END:VCALENDAR", ""]), media_type="text/calendar",
                        headers={"Content-Disposition": "attachment; filename=obligations.ics"})

    from ai_routes import register_ai
    register_ai(app, engine, version_for, checked, change)
    dist = Path(__file__).with_name("dist")
    if dist.is_dir():
        app.mount("/", StaticFiles(directory=dist, html=True), name="ui")
    return app

app = create_app()


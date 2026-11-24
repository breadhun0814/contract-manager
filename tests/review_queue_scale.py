"""Exercise scoped review of many obligations using an isolated synthetic database."""
import statistics
import time
from pathlib import Path
from tempfile import TemporaryDirectory

from fastapi.testclient import TestClient

from api import Draft, add_version, create_app
from documents import parse
from manage import create_user
from store import configure, contracts, metadata, now, obligations, transaction


def main():
    documents, obligations_per_document, requests = 40, 12, 5
    payment = "제1조 (지급) 구매자는 2032-02-29까지 정산서를 제출한다."
    exception = "제2조 (제외) 제1조에도 불구하고 면제 대상은 지급 절차에서 제외한다."
    implicit = "제3조 (정산 보류) 구매자는 검수 미완료 시 정산서 제출을 보류한다."
    raw = "\n".join((payment, exception, implicit) + ("기타 업무 절차는 별도의 서면 통지로 확인한다.",) * 150).encode()
    blocks, state = parse("synthetic.txt", raw)
    expected = documents * obligations_per_document
    with TemporaryDirectory() as directory:
        database = (Path(directory) / "synthetic.sqlite").as_posix()
        engine = configure(f"sqlite:///{database}")
        try:
            metadata.create_all(engine)
            with transaction(engine) as connection:
                reviewer = create_user(connection, "synthetic-reviewer", "synthetic-password", "reviewer")
                create_user(connection, "unassigned-reviewer", "synthetic-password", "reviewer")
                for index in range(documents):
                    contract = connection.execute(contracts.insert().values(
                        owner=reviewer, created=now(),
                        info={"title": f"가상 검토 {index}", "counterparty": "가상 상대방"},
                    )).inserted_primary_key[0]
                    version = add_version(connection, contract, "synthetic.txt", raw, blocks, state)
                    connection.execute(obligations.insert(), [
                        {"version_id": version, "state": "candidate", "progress": "todo", "revision": 1,
                         "data": Draft(action=f"가상 검토 의무 {number}",
                                       refs=[{"id": 1, "quote": payment}]).model_dump(mode="json"),
                         "schedule": {}, "history": []}
                        for number in range(obligations_per_document)
                    ])
            with TestClient(create_app(engine)) as client:
                def sign_in(name):
                    response = client.post("/api/login", json={"name": name, "password": "synthetic-password"})
                    response.raise_for_status()
                    return {"Authorization": "Bearer " + response.json()["token"]}

                denied = client.get("/api/review-queue", headers=sign_in("unassigned-reviewer"))
                denied.raise_for_status()
                assert denied.json() == []
                headers = sign_in("synthetic-reviewer")
                durations = []
                for _ in range(requests):
                    started = time.perf_counter()
                    response = client.get("/api/review-queue", headers=headers)
                    response.raise_for_status()
                    items = response.json()
                    durations.append(time.perf_counter() - started)
                    assert len(items) == expected
                    assert all(item["review_types"] == ["qualifier", "deadline"] for item in items)
                    assert all("명시적 참조 없는 조건·예외 후보 1건" in item["reasons"] for item in items)
            print(f"PASS: {documents} documents, {expected} review entries, {requests} requests. "
                  f"Explicit and implicit candidates present. Median {statistics.median(durations):.3f}s.")
        finally:
            engine.dispose()


if __name__ == "__main__":
    main()

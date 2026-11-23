# 계약 의무 관리

법무팀과 계약 담당자가 계약 원문에서 이행 의무를 찾고 검토한 뒤 날짜와 증빙을 관리하는 로컬 프로그램입니다. 한국어 화면에서 계약상 의무 주체와 내부 담당자를 별도로 관리합니다.

## 데이터와 구조

React·TypeScript·Vite 화면과 FastAPI·Pydantic·SQLAlchemy 백엔드를 사용합니다. 로컬에는 SQLite를 사용하고 Alembic으로 스키마를 적용합니다. 원문 파일, SHA-256, 버전, 기록 시각, 인용과 문자 위치를 저장합니다. PDF의 문장 영역 좌표를 이용해 가능한 경우 이미지로 표시합니다. 완성된 프런트엔드는 FastAPI가 같은 주소에서 제공합니다.

- `api.py`, `security.py`, `store.py`에 등록, 권한, 검토, 이행 API와 저장소가 있습니다.
- `documents.py`, `deadlines.py`에 문서 파싱·근거 검증과 결정적 기한 계산이 있습니다.
- `ai_routes.py`는 LangGraph 검토 중단·재개, Qdrant 검색, 제공자 동의와 오류 처리를 담당합니다.
- `sample_data.py`는 가상 계약 8건의 샘플 분석을 제공합니다. [examples](examples/)에서 텍스트 원문과 정답을 내려받을 수 있습니다. 별도 학습 자료 `ml_data.py`는 수작업 표기한 합성 조항입니다.
- `ml.py`는 지시형 LoRA 학습, 어댑터 추론 및 추출·RAG 비교를 실행합니다.

## Windows PowerShell에서 실행

Python 3.12와 Node.js 22.12 이상 및 npm이 필요합니다. 압축을 푼 후 `contract-manager` 폴더에서 실행합니다. 설치 시 공개 Python 및 npm 저장소에 접속합니다.

```powershell
powershell -NoProfile -ExecutionPolicy Bypass -File .\setup-demo.ps1
```

이전에 설치했다면 `powershell -NoProfile -ExecutionPolicy Bypass -File .\start-demo.ps1`으로 다시 시작할 수 있습니다. 브라우저에서 [http://127.0.0.1:8000](http://127.0.0.1:8000)을 열고 데모 계정 **demo / Demo-Contract-2026!**로 로그인합니다. 데모 스크립트는 `demo.sqlite`와 별도 분석 저장소를 사용합니다. 모델 설정 없이 원문과 수동 검토 흐름을 이용할 수 있습니다.

직접 실행하려면 다음 명령을 사용합니다.

```powershell
py -3.12 -m venv .venv
$ContractPython = '.\.venv\Scripts\python.exe'
& $ContractPython -m pip install -r requirements.lock
npm.cmd ci
npm.cmd run build
$env:DATABASE_URL = 'sqlite:///demo.sqlite'
$env:ENABLE_DEMO = '1'
& $ContractPython manage.py upgrade
& $ContractPython manage.py seed-demo
& $ContractPython -m uvicorn api:app --host 127.0.0.1 --port 8000
```

## Linux에서 실행

```bash
python3.12 -m venv .venv
. .venv/bin/activate
python -m pip install -r requirements.lock
npm ci
npm run build
export DATABASE_URL=sqlite:///demo.sqlite ENABLE_DEMO=1
python manage.py upgrade
python manage.py seed-demo
python -m uvicorn api:app --host 127.0.0.1 --port 8000
```

의존성 잠금 파일은 Windows x64와 Python 3.12를 기준으로 생성했습니다. 이 작업에서는 Linux 설치를 실행하지 않았습니다. 개발 화면이 필요하면 백엔드를 8000번 포트에 실행한 상태에서 `npm run dev`를 사용할 수 있습니다.

## 5분 시연

1. 가상 유리별 공급을 열고 **대금 지급** 후보를 선택합니다. 의무 상세의 문단 버튼을 누르면 왼쪽 원문이 강조됩니다.
2. 내부 담당자나 확인 사유를 수정하고 저장합니다. 검토 메모를 입력하고 **승인**을 누릅니다.
3. **일정**에서 표와 월간 달력을 전환하고 2027년 1월을 확인합니다. 일정 표의 의무를 열어 완료 상태, 메모와 증빙 번호를 기록합니다.
4. 가상 은하 검수에서는 기준 사건 발생일 없이 승인하면 기한이 미정으로 남습니다. 가상 별빛 관리와 돌담 설치에서 연도 누락과 조항 충돌 사례를 확인합니다.
5. 가상 구름 납품 개정에는 이전 승인 의무와 새 버전의 변경 후보가 있습니다. 스캔 PDF를 올리면 OCR 필요 상태가 표시됩니다. 모델 미연결 시 일반 계약은 수동 등록으로 진행합니다.

업로드는 PDF·DOCX·UTF-8 TXT, 8 MiB, PDF 100페이지, 텍스트 50만 자까지 지원합니다. 증빙에는 사내 전표 ID, 파일의 관리번호 또는 링크를 텍스트로 기록합니다. 문서 원본 받기, 수동 근거 연결, 승인·기각, 기한 알림, 일정 ICS 다운로드, 업무 재열기, 계정과 계약 접근 권한 관리를 제공합니다.

### 기한 처리 기준

- 고정일과 고정 시각은 근거에 포함된 값만 사용할 수 있습니다. 날짜만 있는 일정은 날짜 단위로 ICS에 저장합니다. 명시적 마감 시각은 서울 시간으로 검토하고 ICS에 UTC로 기록합니다.
- 상대 기한은 실제 발생일, 초일 포함 여부, 달력일/영업일, 휴일 조정 정책을 사용합니다. 사용자 달력은 토·일과 지정 휴일을 기준으로 합니다. 한국 공휴일이나 법정 영업일 목록을 자동 적용하는 방식은 아직 지원하지 않습니다.
- 매월 반복은 원래 시작일의 일자를 유지합니다. 해당 일이 없는 달은 월말로 맞추거나 그 달을 건너뜁니다. 횟수는 시작 월부터 검사할 개월 수입니다. 이행 상태는 의무 단위로 기록합니다.
- 승인된 건의 날짜를 수정하면 이전 일정이 검토 중에도 유지됩니다. 변경 이력에서 이전 날짜와 제안을 볼 수 있으며 재승인할 때 새 일정이 반영됩니다. 기각하면 게시 일정이 제거됩니다.
- 상대 시각, 시각이 있는 반복, 복수 시간대, 여러 선행 사건 조합은 수동 검토 대상으로 남겨 둡니다.

### OCR

텍스트가 없는 PDF 페이지를 감지합니다. 인식은 선택 사항입니다. 별도로 Tesseract의 한국어 언어팩과 OCRmyPDF를 설치한 환경에서 `ocrmypdf -l kor+eng --skip-text input.pdf output-ocr.pdf`로 사본을 만들 수 있습니다. Windows에서는 도구를 지원하는 Linux 또는 WSL 설치 지침을 따릅니다. 원문을 먼저 등록하고, 새 버전 업로드에서 **별도 OCR 처리본**을 선택하면 인식 사본으로 표시됩니다. 이 환경에서는 OCR 실행과 인식 정확도 검증을 수행하지 않았습니다.

## 모델 연결

설정 변수는 [.env.example](.env.example)에 있습니다. 현재 셸에서 값을 지정하고 서버를 다시 시작합니다. 모델이 없을 때도 데모 분석 결과와 수동 의무가 작동합니다.

### 로컬 모델

모델 파일과 선택적인 어댑터 경로를 설정합니다. 135M CPU 실험은 메모리 여유가 있는 64비트 Python 환경을 전제로 합니다. 더 큰 체크포인트는 별도의 메모리·처리시간 검증이 필요합니다. 실제 생성 품질과 운영 적합성은 아래 평가 기록을 확인하세요.

```powershell
$ContractPython = '.\.venv\Scripts\python.exe'
& $ContractPython -m pip install -r requirements.lock -r requirements-ml.lock
& $ContractPython -c "from huggingface_hub import snapshot_download; snapshot_download('HuggingFaceTB/SmolLM2-135M-Instruct', revision='ee72e5415c002e8fc0566a191a07c0b2b708875a', allow_patterns=['*.json','*.safetensors','*.txt','*.jinja'], local_dir='runs/smollm2')"
$env:AI_LOCAL_MODEL = (Resolve-Path 'runs/smollm2').Path
$env:AI_ALLOW_OPENAI = '0'
$env:DATABASE_URL = 'sqlite:///demo.sqlite'
$env:ENABLE_DEMO = '1'
$env:AI_CHECKPOINT_PATH = 'runs/demo-analysis.sqlite'
$env:AI_INDEX_PATH = 'runs/demo-qdrant'
& $ContractPython manage.py upgrade
& $ContractPython manage.py seed-demo
& $ContractPython -m uvicorn api:app --host 127.0.0.1 --port 8000
```

로컬 RAG는 기본 체크포인트의 평균 은닉 벡터와 키워드 점수를 함께 사용합니다. 임베딩은 기반 모델을 사용하므로 어댑터 비교에서 검색 조건이 동일합니다. RAG가 인용 형식을 검증하지 못하면 검증 가능한 원문 후보를 표시합니다. 질문이 이번 달 승인 일정 또는 직전 문서 버전 비교에 해당하면 SQL 또는 원문 대조 결과를 사용합니다.

실제 후보 생성 시연에는 0.5B 모델을 사용할 수 있습니다. 다운로드는 약 1 GB이며, CPU와 여유 RAM이 있는 Windows x64에서 합성 조항 한 문단을 검증했습니다. 이 모델의 가중치는 프로젝트에 포함되지 않습니다. [Qwen2.5-0.5B-Instruct 모델 카드](https://huggingface.co/Qwen/Qwen2.5-0.5B-Instruct)

```powershell
& $ContractPython -c "from huggingface_hub import snapshot_download; snapshot_download('Qwen/Qwen2.5-0.5B-Instruct', revision='7ae557604adf67be50417f59c2c2f167def9a775', allow_patterns=['*.json','*.safetensors','*.txt'], local_dir='runs/qwen')"
$env:AI_LOCAL_MODEL = (Resolve-Path 'runs/qwen').Path
$env:AI_LOCAL_ADAPTER = ''
```

앞선 로컬 설정의 DB 변수를 그대로 두고 서버를 다시 시작합니다. 새 가상 TXT를 등록해 **모델 분석**을 누르고 후보를 원문과 대조합니다. 검토 후 승인하거나 기각하고 **분석 검토 마치기**로 LangGraph 검토를 종료합니다. 앱의 후보 생성 프롬프트와 LoRA 비교 평가의 프롬프트 버전은 결과 파일에 각각 기록했습니다.

### OpenAI

`AI_ALLOW_OPENAI=1`, `OPENAI_API_KEY`, 선택적으로 `AI_CHAT_MODEL`·`AI_EMBED_MODEL`을 서버에 설정합니다. `AI_LOCAL_MODEL`과 `AI_LOCAL_ADAPTER`는 비웁니다. 화면의 동의 선택 후 선택한 버전의 문단, 위치와 질문만 연결된 제공자로 전송할 수 있습니다. 인덱스를 만들 때 분석 범위의 문단을 임베딩 제공자에게 전달합니다. 외부 제공자 키를 사용할 수 없어 이 경로의 실제 호출은 미실행입니다.

## 테스트 및 평가

```powershell
& $ContractPython -m unittest discover -s tests -v
npm.cmd run build
npx.cmd playwright install chromium
& $ContractPython tests/run_browser.py
& $ContractPython ml.py validate
& $ContractPython ml.py train --model runs/smollm2 --adapter runs/adapter --steps 12 --cpu --output runs/training.json
& $ContractPython ml.py evaluate --model runs/smollm2 --adapter runs/adapter --output runs/smoke.json
& $ContractPython ml.py infer --model runs/smollm2 --adapter runs/adapter --clause '가상의 공급자가 2035-07-21까지 부품을 납품한다.'
```

브라우저 테스트는 임시 SQLite DB와 임의의 로컬 포트를 사용합니다. 이미 설치된 크롬을 사용하려면 `TEST_BROWSER_PATH`에 실행 파일의 전체 경로를 넣습니다. 모델 API 실험을 다시 실행하려면 프로젝트 디렉터리를 `PYTHONPATH`에 포함한 뒤 `python tests/model_smoke.py --model runs/smollm2 --adapter runs/adapter --output runs/model-api.json`을 사용합니다.

CPU에서 12스텝 학습과 시험 5건의 모델 평가를 수행했습니다. 기본 모델과 LoRA의 의무 추출 F1은 각각 0.00이었고, RAG 응답 정답률은 세 조건 모두 0%였습니다. 두 모델 모두 모든 시험 케이스에서 응답 형식 또는 근거 검증을 통과하지 못했습니다. 정답으로 지정한 규칙을 직접 넣은 계산 모듈은 5건 모두 일치했습니다. 이 수치는 모델이 기한을 정확히 추출했다는 뜻으로 해석할 수 없습니다.

- [학습 기록](evaluation/training.json)에는 12스텝 손실과 검증 손실이 있습니다.
- [비교 및 실패 케이스](evaluation/smoke.json)에는 필드별 지표, 근거, 판단 보류, 지연시간, RAG 비교가 있습니다.
- [SmolLM2 실제 모델 API 결과](evaluation/model-api.json)에는 인덱스 생성, 원문 후보 반환, 추출 스키마 오류가 있습니다.
- [Qwen 실제 모델 API 결과](evaluation/qwen-api.json)에는 실제 후보 1건, 사용자가 주체·조건·날짜를 보완한 뒤 승인된 일정, 완료된 그래프 검토가 있습니다. 모델의 RAG 답변은 검증에 실패해 검색된 원문을 표시했습니다. 이 단일 통합 사례는 추출 성능 평가에 포함하지 않았습니다.
- [실행 확인 기록](evaluation/VERIFICATION.md)에서 시나리오별 통과와 제한을 확인할 수 있습니다.

## 데이터 관리와 전환

일반 사용 시 `ENABLE_DEMO=0`으로 두고, `python manage.py create-user <name> admin`으로 운영용 초기 관리자를 만듭니다. 이후 앱의 **설정**에서 계정 및 계약 접근을 관리합니다. PostgreSQL 전환 시 `python -m pip install -r requirements-postgres.txt`를 실행하고 `DATABASE_URL=postgresql+psycopg://...`을 설정해 새 데이터베이스에 `python manage.py upgrade`를 실행합니다. PostgreSQL용 마이그레이션 SQL을 오프라인으로 생성해 확인했습니다. 기존 SQLite 데이터 이전과 실제 PostgreSQL 통합 테스트는 별도 작업입니다.

- 별도 데모 DB를 초기화하려면 서버를 중지하고 `ENABLE_DEMO=1` 상태에서 `python manage.py reset-demo --yes`를 실행합니다. 일반 제목의 계약이나 일반 계정이 있는 DB는 초기화할 수 없습니다.
- 계약 데이터 삭제는 서버를 중지하고 같은 DB·인덱스·체크포인트 설정으로 `python manage.py purge-contract 123`을 먼저 실행해 범위를 확인합니다. 실제 삭제는 `python manage.py purge-contract 123 --confirm 123`으로 실행합니다. 원문, 계약별 이력·일정, 인덱스 컬렉션, 분석 체크포인트를 대상으로 합니다. 복제본과 백업은 해당 저장소에서 별도로 관리합니다.
- 각 데이터베이스에 전용 `AI_CHECKPOINT_PATH`와 `AI_INDEX_PATH`를 지정합니다. 현재 앱은 프로세스 하나를 기준으로 검증했습니다.
- 버전 비교는 원문 문단의 추가·삭제와 이전 승인 의무의 수동 연결을 제공합니다. 여러 버전의 활성 의무를 자동으로 대체하거나 병합하는 기능은 후속 작업입니다.
- 조직 SSO, 운영 환경의 접근 토큰 갱신, 업로드 프록시 제한, 데이터 암호화·백업과 대규모 처리 성능 검증이 필요합니다.

자세한 인계 항목은 [HANDOFF.md](HANDOFF.md)를 확인하세요.


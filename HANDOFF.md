# 다른 컴퓨터에서 이어받기

**GitHub 보존용 실험 브랜치입니다. 사용자 요청으로 소스·실패 기록을 게시했으며 실행 보류는 유지합니다. 기본 실행은main 검증본을 사용합니다. 아래 미업로드/로컬 전용 표현은15시40분 당시 기록입니다. 최신 인계는 [main의 실험 인계](https://github.com/breadhun0814/contract-manager/blob/main/evaluation/EXPERIMENTAL_1540_HANDOFF_20261126.md)를 따릅니다.**

**15시40분 인계 보류: 추가 개발 반례에서 질문의 확인 행위와 원문의 제출 행위를 혼동하는 후보를 발견했습니다. 이 브랜치는 실험용이며 검증 완료 개선으로 사용하지 않습니다. 기존 검증본 codex/money-claims-20261126을 유지합니다. 상세: evaluation/RELEASE_HOLD_1540_20261126.md.**

## 오후3시40분 최신 로컬 작업

앱 `0eb190b1077dcae0b8e3efa8f83a2c4fad48574c`, 브랜치 `codex/question-exception-1540-20261126`의 로컬 작업입니다. GitHub에는 올리지 않았습니다. **고정60건의 실제 로컬 모델 API는54/60·정답 인용24/30·보류6·오인용0으로15시와 같습니다. 요청한 기존 질문 해석2건·조건/예외2건의 해결을 입증하지 못했습니다.** 새 합성 자료의 개선을 그4건의 해결로 표시하지 않습니다.

새 합성 두 단계의 개발/확인은 각각48/48·16/16, 마지막 앱의 보호된 확인은568/568입니다. 빌드·실제 OCR 활성 SQLite326/328(PG 전용2건 제외)·PostgreSQL328/328·자동 Chrome44개 흐름·합성 복원·새 표현의 보정/버전/권한72질의를 확인했습니다. 합성 결과는 독립 기업 정확도가 아닙니다.

[최신 직접 실행과 남은 문제](evaluation/QUERY_SCOPE_ACCURACY_1540_20261126.md) · [최신 해시·집계](evaluation/query-scope-1540-20261126.json)

소스 일치는 `evaluation/verify_handoff.py --manifest evaluation/handoff-1540-20261126.json`으로 확인합니다. 목록의 checkpoint_commit과 앱 커밋을 구분합니다. 아래15시 검증과 이전 전달 묶음은 역사 기록이며 최신 앱 검사로 세지 않습니다.

## 15시 인계 설명과 공통 설치 절차

2026-11-26 금액 답변의 근거 대조를 로컬에서 보완했습니다. **이번 후속 코드는 미업로드이며 사용자가 다시 요청할 때만 GitHub에 올립니다.** 확인한 원격 `main`은 `ce4b0d822fd4609531cb42ad644b263d7035479c`입니다. 다른 컴퓨터에서 main만 복제하면11월25일 게시본을 받으며 아래 새 로컬 변경은 포함되지 않습니다. 설치·모델·복원 절차는 양쪽에 공통입니다.

- 저장소: https://github.com/breadhun0814/contract-manager
- 로컬 브랜치: `codex/money-claims-20261126` (이전 로컬 브랜치도 보존)
- 최신 앱 검증 기준: `a5ab938f0b30d89e00db73a7fe16297949a9692e`
- 직접 실행 소스: 자동 Chrome·복원·실제 API `44a32ef`, 핵심 회귀 `a5ab938` (런타임15개 파일은 모두 위 앱과 같음)
- 이전 게시 앱 검증 기준: `146886526d210c2f5db597892e3023fa12c0cf8a`
- 업로드 전 로컬 마감 인계: `e3b24af59d1600ab876ab37badb1d4ea90c6dd97`
- 이전 GitHub 인계: `bd213b3654e998d2fe883fb485b575c49836043b`
- 새 Codex에 전달할 내용: [CONTINUE_PROMPT.md](CONTINUE_PROMPT.md)
- 최신 결과·실패 기록·한계: [11월26일 작업 인계](evaluation/WORK_SESSION_20261126.md), [최신 정확도·통합 검증](evaluation/FINAL_ACCURACY_20261126.md), [기계 판독 기록](evaluation/final-accuracy-20261126.json), [전체 검증 이력](evaluation/VERIFICATION.md)

**정확도 개선이 최우선입니다.** 고정60건의 기존 엄격 채점은53→54/60, 정답 인용24→25/30, 보류6→5건·오인용1→0건입니다. 기존 정답1건이 답변 없는 검토 근거 형태로 바뀌어 엄격 채점상 오답이며, 이를 허용하는 보조 집계55/60은 기존 점수를 대체하지 않습니다. 남은 보류5건은 미해결입니다. 보호된 합성 확인17계열504/504(인용230·보류274)이며 독립·실제 기업 계약 정확도가 아닙니다. [최신 정확도·직접 검증·남은 원인](evaluation/FINAL_ACCURACY_20261126.md)


**실제 로컬 모델을 사용한 앱 API 경로(TestClient)에서도 보류6건·오인용0건, 정답 인용24/30건입니다.** 게시 main 대비 오인용1건은 줄었으나 이 경로의 보류6건은 해결하지 못했습니다. 검색 결과 전용 평가에서의 보류6→5를 실제 앱의 개선으로 일반화하지 않습니다. 전체 원문 함수 시뮬레이션도 보류6건입니다.

## 1. 저장소와 기존 작업 확인

새 컴퓨터에서는 비공개 저장소에 접근할 수 있는 계정으로 Git 인증을 준비하고, Git과 Windows x64용 Python3.12를 설치합니다. 기본 데모는 포함된 화면 빌드를 사용하므로 Node.js·모델·OCR 없이 시작할 수 있습니다.

```powershell
git clone --branch main https://github.com/breadhun0814/contract-manager.git
Set-Location contract-manager
git status --short --branch
git log -1 --oneline
```

이미 저장소가 있다면 먼저 상태·브랜치·로컬 커밋을 확인합니다. 미저장 변경과 로컬 후속 작업을 보존한 뒤 원격 변경을 검토합니다. **작업 내용이 없는 main에서만** 다음 갱신을 사용합니다. 다른 브랜치나 로컬 커밋이 있으면 별도 브랜치·복제본에서 통합하고 초기화하거나 덮어쓰지 않습니다.

```powershell
git status --short --branch
git log -3 --oneline
git fetch origin main
# 작업 내용 없는 main임을 확인한 뒤 실행
git merge --ff-only origin/main
```

AGENTS.md, 이 문서, CONTINUE_PROMPT.md, PLAN.md, README.md, evaluation/VERIFICATION.md, evaluation/WORK_SESSION_20261126.md를 먼저 읽습니다. 이후 앱 코드가 달라졌다면 과거 검사 결과를 현재 코드의 검사로 간주하지 않습니다. 최신15개 런타임 파일 해시는 `evaluation/final-accuracy-20261126.json`의 `runtime_files_sha256_lf`에 있으며 CRLF를 LF로 정규화한 값입니다.11월25일 게시본의 해시는 이전 `evaluation/accuracy-1600-20261125.json`에 있습니다.

## 2. 합성 데모부터 설치

```powershell
$env:PYTHONUTF8 = '1'
$env:PYTHONIOENCODING = 'utf-8'
powershell -NoProfile -ExecutionPolicy Bypass -File .\setup-demo.ps1
```

[로컬 앱](http://127.0.0.1:8000)에서 **demo / Demo-Contract-2026!**로 로그인합니다. 처음에는 합성 계약8건이 준비됩니다. 종료는 서버 창에서 Ctrl+C, 재실행은 다음 명령을 사용합니다.

```powershell
powershell -NoProfile -ExecutionPolicy Bypass -File .\start-demo.ps1
```

설치만 먼저 할 때는 `setup-demo.ps1 -SetupOnly`를 사용합니다. Python 런처가 없으면 `setup-demo.ps1 -PythonPath '설치된 Python3.12 실행 파일의 전체 경로' -SetupOnly`로 지정합니다. 기존 `.venv`의 Python 버전·용도가 다르면 삭제하지 말고 별도 새 복제본에서 설치합니다.

데모에서 계약 등록 → 원문 인용 → 수동 의무 저장 → 승인 → 일정 → 증빙 기록을 확인합니다. **기본 데모의 모델 분석은 미연결 상태가 정상**이며, 다음 단계에서 실제 모델을 연결합니다.

## 3. 로컬 Qwen·E5와 한국어 OCR 연결

GitHub에는 내려받은 기본 모델·ML 가상환경·Tesseract 실행 파일과 언어팩이 없습니다. Qwen v3 LoRA 어댑터는 `evaluation/adapter-qwen-ko-v3`에 있습니다. 기본 공개 모델은 Qwen2.5-0.5B-Instruct와 multilingual-e5-small이며 `download_models.py`가 고정 리비전으로 내려받습니다. 모델 다운로드에는 인터넷과 약1.4GB가 필요하며 ML 패키지 공간은 별도입니다.

서버를 종료하고 프로젝트 루트에서 아래를 실행합니다. Windows 경로 길이 문제를 줄이도록 ML 환경을 짧은 별도 경로에 만듭니다. 같은 경로에 다른 환경이 있으면 먼저 용도를 확인하거나 새 이름을 사용합니다.

```powershell
$ContractMlEnv = Join-Path $env:LOCALAPPDATA 'cm-ml'
if (-not (Test-Path -LiteralPath (Join-Path $ContractMlEnv 'Scripts\python.exe'))) {
    py -3.12 -m venv $ContractMlEnv
}
$ContractMlPython = Join-Path $ContractMlEnv 'Scripts\python.exe'
& $ContractMlPython -m pip install -r requirements.lock -r requirements-ml.lock
& $ContractMlPython download_models.py
$env:AI_LOCAL_MODEL = (Resolve-Path 'runs/models/qwen').Path
$env:AI_LOCAL_EMBED_MODEL = (Resolve-Path 'runs/models/e5').Path
$env:AI_LOCAL_ADAPTER = (Resolve-Path 'evaluation/adapter-qwen-ko-v3').Path
$env:AI_LOCAL_DEVICE = 'cpu'
$env:AI_EXTRACTION_MODE = 'spans'
$env:AI_ALLOW_OPENAI = '0'
```

Tesseract와 `kor`·`eng` 데이터를 설치한 뒤 실제 설치 경로로 지정합니다. 세부 설치·화면 대조는 [README의 한국어 OCR](README.md#한국어-ocr)을 따릅니다.

```powershell
$env:OCR_TESSERACT = 'C:\Program Files\Tesseract-OCR\tesseract.exe'
$env:OCR_TESSDATA = 'C:\Program Files\Tesseract-OCR\tessdata'
$env:OCR_LANGUAGES = 'kor+eng'
& $env:OCR_TESSERACT --tessdata-dir $env:OCR_TESSDATA --list-langs
```

`kor`·`eng`가 보이는지 확인합니다. 다음은 **합성 데모 DB**를 실제 모델과 함께 실행하는 명령입니다. 실제 백업을 복원했다면 이 데모 경로 대신 다음 절의 복원 경로를 사용하고 `seed-demo`를 실행하지 않습니다.

```powershell
$env:DATABASE_URL = 'sqlite:///demo.sqlite'
$env:ENABLE_DEMO = '1'
$env:AI_CHECKPOINT_PATH = 'runs/demo-analysis.sqlite'
$env:AI_INDEX_PATH = 'runs/demo-qdrant'
& $ContractMlPython manage.py upgrade
& $ContractMlPython manage.py seed-demo
& $ContractMlPython -m uvicorn api:app --host 127.0.0.1 --port 8000
```

**실제 모델 실행에는 start-demo.ps1을 쓰지 않습니다.** 그 스크립트는 합성 데모용으로 모델 설정을 비웁니다. 모델 환경을 설정한 셸에서 위 Uvicorn 명령을 사용합니다. `.env`는 자동 로드되지 않으며 새 셸에서는 DB·모델·OCR 환경 변수를 다시 지정해야 합니다. GPU는 선택 사항이고 [README의 모델 연결](README.md#로컬-모델-연결)에서 별도로 안내합니다. v4는 비교용이며 기본은 v3입니다.

합성 TXT의 모델 분석 → 후보의 원문 대조 → 검토 마치기 → 질문의 날짜와 출처 대조를 확인합니다. 합성 스캔 PDF에서는 OCR → 원본 PDF 영역 대조 → 숫자·날짜 보정 → 보정 번호가 붙은 근거를 확인합니다. 모델 사용 여부는 단순히 질문에 응답했다는 사실로 판단하지 말고 설정·실행 기록과 `verified_answer`·출처를 확인합니다.

## 4. 실제 데이터를 이어갈 때만 백업 복원

실제 계약 백업을 별도로 받지 않았다면 합성 데이터로 진행합니다. **실제 계약·DB·백업·API 키는 저장소에 없습니다.** 백업에는 원문·증빙·계정이 포함되므로 권한 있는 별도 경로로 전달하고 GitHub에 올리지 않습니다.

기존 컴퓨터에서 앱을 완전히 종료하고, 기존 앱의 세 저장 경로를 지정한 셸에서 백업합니다. 아래 예시는 합성 데모 경로이며 실제 데이터 경로와 혼동하지 않습니다.

```powershell
$ContractPython = '.\.venv\Scripts\python.exe'
$env:DATABASE_URL = 'sqlite:///demo.sqlite'
$env:AI_CHECKPOINT_PATH = 'runs/demo-analysis.sqlite'
$env:AI_INDEX_PATH = 'runs/demo-qdrant'
& $ContractPython manage.py backup-sqlite '..\demo.contract-backup.zip'
```

새 컴퓨터에서 기본 설치를 마친 뒤 **존재하지 않는 새 폴더**로 복원합니다. 원본·백업은 복원 확인을 마칠 때까지 보존합니다.

```powershell
$ContractPython = '.\.venv\Scripts\python.exe'
& $ContractPython manage.py restore-sqlite '..\demo.contract-backup.zip' '.\restored-demo'
$ContractRestored = (Resolve-Path '.\restored-demo').Path
$env:DATABASE_URL = 'sqlite:///' + ($ContractRestored -replace '\\','/') + '/database.sqlite'
$env:AI_CHECKPOINT_PATH = Join-Path $ContractRestored 'analysis.sqlite'
$env:AI_INDEX_PATH = Join-Path $ContractRestored 'qdrant'
$env:ENABLE_DEMO = '0'
$env:AI_ALLOW_OPENAI = '0'
$env:AI_EXTRACTION_MODE = 'spans'
& $ContractPython manage.py upgrade
```

모델·OCR 환경은 새 컴퓨터의 실제 설치 경로로 설정합니다.

실제 모델을 연결했다면 위에서 만든 `$ContractMlPython`으로 서버를 실행합니다. 연결하지 않았다면 `$ContractPython`으로 수동 검토·키워드 검색을 실행할 수 있습니다.

```powershell
& $ContractMlPython -m uvicorn api:app --host 127.0.0.1 --port 8000
```

복원한 계정으로 **다시 로그인 → 계약 건수·원문·증빙 → 승인 일정·검토 대기함 → 모델 분석 재개·검색** 순서로 대조합니다. 이전 로그인 토큰은 복원 후 사용할 수 없습니다. 세션을 비운 복원 앱 DB의 파일 해시는 백업 DB와 다를 수 있으며 원본 DB·백업은 수정하지 않습니다. 비밀번호를 모르면 기존 관리자와 확인합니다. 복원 앱에서 `start-demo.ps1`·`seed-demo`를 실행하면 다른 데모 경로를 사용할 수 있으므로 위 복원 환경을 유지합니다. PostgreSQL 백업·이전은 [README의 운영 DB](README.md#운영-db)를 따릅니다.

## 5. 설치 진단과 새 컴퓨터의 확인 기록

서버를 종료한 상태에서 현재 DB 경로와 모델·OCR 환경을 유지하고 실행합니다. 진단은 DB·모델을 만들거나 변경하지 않으며 실제 추론·앱 실행을 대신하지 않습니다.

```powershell
& $ContractMlPython doctor.py --check-ocr --output runs/new-pc-installation-check.json
```

기본 데모만 설치했으면 `$ContractPython = '.\.venv\Scripts\python.exe'`를 선언하고 그 Python으로 `--check-ocr` 없이 실행합니다. 이때 모델 미설정·OCR 미실행 경고는 실제 모델·OCR 검사 성공을 뜻하지 않습니다. WAL·저널이 남아 진단을 보류하면 앱 종료 상태와 DB 경로를 확인합니다. 이전 진단 출력은 덮어쓰지 않으므로 새 이름을 사용합니다.

받은 소스의 일치는 `.\.venv\Scripts\python.exe evaluation/verify_handoff.py --manifest evaluation/handoff-1540-20261126.json --output runs/new-pc-source-integrity.json`으로 확인할 수 있습니다. 기본 모델·E5를 별도로 준비한 뒤에는 `--check-models`도 선택할 수 있습니다. 텍스트 줄바꿈은 허용하고 바이너리는 정확히 비교합니다. 이 검사는 목록에 적힌 파일의 일치만 확인하며 설치·추론·OCR 검사를 대신하지 않습니다. [인계 일치 검사와 최초 실패](evaluation/HANDOFF_INTEGRITY_20261126.md)

| 확인 단계 | 확인할 결과 |
| --- | --- |
| 기본 설치 | Python3.12, 합성 데모8건, 로그인·등록·수동 의무·일정·증빙 |
| 실제 모델 | Qwen·E5 설정, 모델 분석·검토 재개, 날짜 구절과 해당 버전 출처 |
| OCR | kor+eng, 원본 PDF 영역·인식·최신 보정 숫자와 보정 번호 |
| 복원 | 재로그인, 원문·증빙·일정·대기함·분석 재개 대조 |
| 기록 | 이번 PC의 명령·환경·관측·실패·미실행과 이전 기록 구분 |

## 6. 인계한 코드의 검증 범위

최신 앱 `a5ab938`에서 빌드·실제 OCR 활성 SQLite323건 중321건 통과(PG 전용2건 제외)·격리 PostgreSQL323건 모두 통과/서버 종료를 확인했습니다. 실제 Qwen v3/E5/Tesseract의 자동 Chrome44개 흐름·합성 백업 복원/분석 재개, 시간 질문 API270질의와 다른8묶음 각45질의, 원문 경계5건을 통과했습니다. API OCR은 합성 상태이며 실제 OCR 검사와 구분합니다. 핵심 회귀는 앱 커밋, 자동 Chrome·복원·API는 `44a32ef`에서 실행했고 런타임15개 내용이 같습니다. [최신 직접 실행·실패·한계](evaluation/FINAL_ACCURACY_20261126.md)

최신 앱의 새 소스 폴더에서도 오늘 앞 단계에서 새로 설치한 핵심 환경과 기존 Tesseract를 재사용해 실제 OCR 활성321/323(PG 전용2건 제외), HTTP 데모8→등록9→재시작 후9건 보존을 확인했습니다. 모델 미연결·verified_answer=false입니다. 앞 단계 c52의 새 핵심 환경 설치·setup-demo.ps1·pip check와 구분하며 최신 앱에서 새 환경을 다시 설치한 결과가 아닙니다. 새 ML 설치/다른 물리 PC 검증은 아닙니다. 원래 환경의 Python 경로 복구·핵심82개/ML95개 패키지 보존도 이전 기록에 남겼습니다.

아래는11월25일의 이전 게시 코드 기록입니다. 앱 `1468865`에서 SQLite222건 중220건 통과·PG 전용2건 제외, PostgreSQL222건 모두 통과, 실제 모델·OCR Chrome11개 흐름과 합성 백업 복원·분석 재개, 실제 API45질의(인용20·보류25)를 확인했습니다.

직전 `cb436e3`의 실제 모델240건과 최종 `1468865`의240건 규칙 검사·비의무42건 실제 모델 검사를 구분합니다. 이번 GitHub 인계의 새 설치·게시 확인은 [게시 인계 기록](evaluation/GITHUB_HANDOFF_20261125.md)에 따로 적습니다. **다른 물리 PC·실제 기업 계약·독립 OCR 정확도·외부 OpenAI·Linux·SSO·TLS·운영 배포는 미검증**입니다. 합성 자료는 같은 작성자·관련 구조 계열이며 독립 성능 평가가 아닙니다.

기본 개발 검사는 Node.js22.12 이상과 npm을 준비한 뒤 실행합니다. OCR을 실제로 검사하려면 위 OCR 경로 외에 `OCR_TEST_REAL=1`, `OCR_TEST_FONT`의 한국어 글꼴 경로도 설정합니다. 설정하지 않은 검사를 통과로 세지 않습니다.

```powershell
npm.cmd ci
npm.cmd run build
$ContractPython = '.\.venv\Scripts\python.exe'
& $ContractPython -m unittest discover -s tests -v
```

실제 모델·보정·권한·버전 검사는 ML 환경에서 다음처럼 실행합니다. 검사마다 새 출력 이름을 사용합니다.

```powershell
& $ContractMlPython -m tests.model_smoke --model $env:AI_LOCAL_MODEL --adapter $env:AI_LOCAL_ADAPTER --embed-model $env:AI_LOCAL_EMBED_MODEL --output runs/new-pc-model.json
& $ContractMlPython -m tests.date_role_rehearsal --object-spacing --cycles 2 --output runs/new-pc-object-api.json
& $ContractMlPython -m tests.amount_evidence_rehearsal --cycles 5 --output runs/new-pc-amount-api.json
& $ContractMlPython -m tests.money_notation_rehearsal --cycles 5 --output runs/new-pc-notation-api.json
& $ContractMlPython -m tests.money_units_rehearsal --cycles 5 --output runs/new-pc-unit-api.json
& $ContractMlPython -m tests.contract_amount_kinds_rehearsal --cycles 5 --output runs/new-pc-contract-amount-api.json
& $ContractMlPython -m tests.money_net_questions_rehearsal --cycles 5 --output runs/new-pc-adjusted-amount-api.json
& $ContractMlPython -m tests.date_question_forms_rehearsal --cycles 5 --output runs/new-pc-time-questions-api.json
& $ContractMlPython -m tests.money_source_soak --cycles 2 --output runs/new-pc-source-api.json
& $ContractMlPython -m tests.restore_rehearsal --real-model
```

전체 원문 대조의 추가 보류1건은 연결된 조건·예외 검증 분기로 확인했습니다. 실제 API의 보류6건은 검색 결과 전용의5건과 이 추가1건으로 구분하며, 원문 조건을 무시해 강제 인용하지 않았습니다.

## 7. 다음 개발 우선순위

1. 정확도: 실제 앱 API 경로의 보류6건과 전체 원문 대조의 추가 보류 원인을 진단합니다. 새 합성 자료에서 알려지지 않은 비용명·조직명·어순·긴 생략·복합 조건을 진단합니다. 문단 간 답변 결합·기준 없는 계산·환산은 구현돼 있다고 가정하지 않습니다. 검색 누락·질문 해석·후보 생성·모델 선택을 분리하고 불필요한 보류와 오인용을 함께 줄입니다. **남은 보류5건과 빈 답변/검토 근거의 엄격 채점 차이1건은 미해결입니다.** 주체2건의 관계·대상/행위2건·조건1건을 새 개발 자료로 진단하고 정답 주석 검토와 제품 개선을 구분합니다.
2. 보호된 평가: 기존 고정60건·이전 확인66건/32건·확인40건/21건과11월26일 확인17계열504건은 규칙 맞춤 자료로 사용하지 않습니다. evaluation/evaluate_money_matrix.py는 집계 회귀 전용입니다. 신규 확인의 최초 원자료는 앱 고정 후 보존했으며 이미 보호된 자료의 후속 회귀에서는 개별 사례를 출력·저장하지 않습니다. 새 개발 자료로 수정한 뒤 앱을 고정하고 별도 확인을 실행합니다. 과거보다 나빠진 점·실패도 보존합니다. 문단 변형 자료는 개발용 회귀이며 독립 최종 평가가 아닙니다.
3. 자료 범위: 단순한 당사자·행위·목적어·달력 기한의 대조를 보완했지만 지원 밖 조직명·약칭·어순·상대 기한과 복합 조건은 남아 있습니다. 원문/모델 출력의 지시를 실행하지 않고 당사자·버전·보정 번호와 인용을 대조합니다.
4. 실제 자료: 권한 있는 계약을 별도로 받은 경우 [평가 절차](evaluation/REAL_CONTRACT_REVIEW.md)를 따르고 합성 성적과 분리합니다. 운영 적용 전의 인증·백업·보존·보안 검증도 별도입니다.

| 다음 개발 때 볼 파일 | 역할 |
| --- | --- |
| evidence.py | 기한·금액 질문·당사자·목적어·조건·부정·비의무 후보 및 인용 선택 |
| ai_routes.py | 버전/권한·최신 OCR·검색·전체 원문 범위·조회 중 변경 대조 |
| clause_links.py | 같은 버전의 조항 참조·인접 조건 후보 |
| evaluation/evaluate_date_roles.py, evaluate_compound_deadlines.py, evaluate_object_identity.py, evaluate_nonbinding.py | 해당 새 합성 묶음의 전후 비교; Git checkout 필요 |
| tests/test_object_identity.py, test_nonbinding.py, test_workflow.py | 목적어·조건/부정·버전·권한·OCR 보정 회귀 |
| tests/date_role_rehearsal.py | 실제 모델과 합성 OCR 메타데이터의 API 반복 |
| evaluation/evaluate_amount_evidence.py, evaluate_fixed60_paired.py | 새 합성 금액 전후 비교와 기존 고정60건의 집계 전용 짝 비교 |
| tests/test_amount_evidence.py, amount_evidence_rehearsal.py | 금액 근거 회귀와 실제 Qwen·E5의 최신 보정·버전·권한 반복 |
| evaluation/evaluate_money_matrix.py, evaluate_fixed60_paired.py | 보호된 확인·고정 자료의 개별 사례를 노출하지 않는 집계 회귀 |
| evaluation/evaluate_money_composition.py, evaluate_money_composition_v2.py | 개발 자료의 다른 당사자 문단 혼합 회귀; 독립 정확도 아님 |
| tests/money_notation_rehearsal.py, money_units_rehearsal.py, contract_amount_kinds_rehearsal.py | 실제 모델과 합성 OCR 보정·버전·권한 반복 |
| tests/money_source_soak.py | 400문단 반복, 원본·버전·외래 키·계약/컬렉션 정리·자원 관측 |

## 8. 이전 인계와 업로드 상태

11월25일 사용자 요청으로 당시 후속 코드와 문서를 main에 반영했습니다.11월26일의 새 금액 개선과 최신 문서는 로컬에만 있습니다. 과거 보고서와 JSON의 “로컬 전용/미업로드”는 각 개발 시점의 기록으로 보존합니다. **이후 GitHub 업로드는 사용자가 다시 요청한 때만 진행합니다.**

기존 `contract-manager-1600-20261125.zip`은 `e3b24af` 기준의 이전 앱 코드와 업로드 전 문서를 담은 보존본입니다. 이전 ZIP/패치/전달 목록은 수정하지 않습니다. 로컬 후속 변경이 전달되지 않은 다른 PC에서는 게시 main의 설치 안내를 따릅니다. [이전 HANDOFF 원문](https://github.com/breadhun0814/contract-manager/blob/e3b24af59d1600ab876ab37badb1d4ea90c6dd97/HANDOFF.md), [이전 단계 상세](evaluation/DEADLINE_QUERY_ACCURACY_20261125.md), [전체 검증 이력](evaluation/VERIFICATION.md)을 보존합니다.

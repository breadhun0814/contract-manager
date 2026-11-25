# 다음 작업 인계

계약 의무 관리 프로젝트를 다른 컴퓨터에서 실행하고 이어서 개발하기 위한 문서입니다.

이번 작업에서 확인한 비공개 GitHub 저장소 `main`의 기준은 `a13090e3c66b1262774957eab1bf654c08279920`입니다. 11월 25일 최신 후속 코드는 로컬 브랜치 `codex/coordinated-duty-scope-20261125`에 있습니다. 받은 커밋과 추가 변경은 `git log -1 --oneline`과 `git status --short`로 확인합니다. 이전 인계 `78b09ad`의 검사 결과는 아래 역사 기록과 구분합니다.

**처음에는 아래 합성 데모로 설치를 확인하고, 기존 실제 데이터를 이어갈 때는 별도로 전달받은 백업을 복원하세요.** 실제 계약·로컬 DB·백업·API 키·내려받은 Qwen/E5 기본 모델은 저장소에 없습니다. 모델은 새 컴퓨터에서 다시 내려받고, 백업과 키는 권한이 있는 별도 경로로 옮깁니다. 공개 기본 모델 다운로드에는 인터넷 연결과 약 1.4 GB가 필요합니다. 로컬 학습 어댑터는 저장소에 포함돼 있습니다.

다음 Codex 작업에는 [CONTINUE_PROMPT.md](CONTINUE_PROMPT.md)를 사용합니다. 원격 업로드는 이후에도 사용자가 요청한 시점에만 합니다.

## 2026-11-25 이어진 의무의 날짜·인용 범위 개선

최신 로컬 전달본은 `contract-manager-coordination-20261125.zip`입니다. 앱 검증 코드 `42cd9ca4d39dc0d95af7665654dd91551c3872ea`와 실제 API 검사 도구 `6de607a`를 포함합니다. 이전 활용형 전달본과 브랜치는 보존했습니다. GitHub에는 올리지 않았으며, 이번 읽기 전용 확인의 원격 main도 `a13090e`입니다.

- 명확한 `하고`·`하며` 절의 당사자·목적어·행위·날짜를 대조해, 다른 의무의 날짜를 빌려 인용하지 않습니다. 조건·예외·전체 버전 충돌과 부정 검사를 유지합니다.
- 새 합성 개발32건과 별도 확인32건 각각17→32건 일치, 불필요한 보류13→0건·잘못된 인용2→0건입니다. 같은 작성자·구조 계열이므로 독립 정확도 평가가 아닙니다. 기존 고정60건은52/60·정답 인용23/30·보류7·오인용1로 이전 단계와 같아 전반적 정확도 개선은 입증하지 못했습니다.
- 실제 OCR 활성 SQLite182건 중180건 통과·PG 전용2건 제외, PostgreSQL182건 모두 통과했습니다. 실제 모델·OCR Chrome11개 흐름, 합성 백업 복원·분석 재개도 통과했습니다. 새 실제 API 반복은5주기40질의(인용15·보류25)이며 OCR 메타데이터는 합성입니다. 같은 Windows의 기존 환경 검사로, 새 설치나 다른 PC 검사를 뜻하지 않습니다.
- 전체 전달 커밋과 파일 해시는 함께 받은 `COORDINATION_DELIVERY-20261125.json`에 기록합니다. 외부 목록이 없으면 ZIP 안 `evaluation/coordination-accuracy-20261125.json`의 `code_commit`과 `runtime_files_sha256_lf`로 앱 소스를 대조합니다. Git 없이도 아래 합성 데모 설치·실행을 진행할 수 있습니다.

[이번 개선·검증·남은 한계](evaluation/COORDINATION_ACCURACY_20261125.md) · [원문·결과·코드 해시](evaluation/coordination-accuracy-20261125.json)

다음 작업은 새 자료에서 목적어 내부 명사·행위 구분과 공통·상대 기한을 점검하는 것입니다. 확인32건·이전 확인66건·기존 고정60건으로 규칙을 맞추지 않습니다. 실제 기업 계약과 독립 평가는 남아 있습니다.

## 2026-11-25 이전 단계: 답변 활용형 개선

원격 기준은 `a13090e`이며, 오후1시 인계 `a01f411` 이후 작업은 `codex/synthetic-answer-accuracy-20261125`에 저장했습니다. 앱 코드의 검증 기준은 `8c9be01958f3c975abb2541f3c22e130c402dee5`, 새 활용형 반복 검사 도구는 `02ef5ce`입니다. GitHub에는 올리지 않았습니다.

- `등록합니다`·`등록해야한다`·`등록하여야한다`와 `등록해야하나요?` 같은 질문을 기존 행위와 대조합니다. 붙여 쓴 의무 부정·금지와 검색 밖 충돌 날짜도 같은 버전에서 확인합니다. `등록번호` 같은 명사·인용된 행위 문구·과거 이행 문장은 현재 의무로 추정하지 않습니다.
- 사전에 작성한 새 합성 개발88건의 기대 결과 일치는36→88건, 별도 확인66건은33→66건입니다. 같은 작성자·유사한 템플릿 자료이며 독립 정확도 평가가 아닙니다. 기존 고정60건은 전후52/60, 정답 인용23/30·불필요한 보류7건·오답 인용1건으로 같았습니다. **계약 질의 전반의 정확도 개선을 입증하지 못했습니다.** 최종8c9be01 집계 뒤 정책을 조정하지 않았습니다.
- 실제 OCR 활성 SQLite171건 중169건 통과·PostgreSQL 전용2건 제외, PostgreSQL171건 모두 통과입니다. 실제 Qwen·E5·Tesseract Chrome11개 흐름, 실제 모델의 합성 백업 복원·분석 재개와 새 활용형 보정·질의10주기/80회 호출을 통과했습니다. 반복 검사의 OCR 상태는 합성 메타데이터입니다. 같은 Windows 컴퓨터의 기존 환경을 사용했으며 이 단계에서 새 환경 설치나 물리적으로 다른 PC 검사를 다시 수행하지 않았습니다.
- 앞선 조항 간 조건·예외, 부호를 보존하는 OCR 숫자 대조, 복원 후 로그인 세션 정리도 포함합니다. 이전 코드의 새 설치·장기 반복 결과는 [검증 기록](evaluation/VERIFICATION.md)의 역사 절에서 구분합니다.

[이번 개선·검증·남은 한계](evaluation/ANSWER_FORM_ACCURACY_20261125.md) · [사례별 결과와 코드 해시](evaluation/answer-form-accuracy-20261125.json)

이전 활용형 단계의 전달 파일은 `contract-manager-accuracy-20261125.zip`입니다. 오후1시의 기존 ZIP(`contract-manager-local-20261125.zip`, 커밋 `a01f411`)은 이 후속 개선을 포함하지 않는 보존본입니다. 최신 소스 ZIP을 사용하면 아래 복제 명령을 생략합니다. main만 복제하면 아직 이 로컬 후속 코드를 받을 수 없습니다.

ZIP에는 Git 이력이 없습니다. 함께 받은 `ACCURACY_DELIVERY-20261125.json`의 전달 커밋과 SHA-256으로 확인합니다. 외부 전달 목록이 없으면 ZIP 안 `evaluation/answer-form-accuracy-20261125.json`의 `code_commit`과 `runtime_files_sha256_lf`로 앱 소스를 대조합니다. 해당 해시는 CRLF를 LF로 정규화한 값입니다. Git 이력이나 외부 전달 목록 없이도 합성 데모 설치·앱 실행을 진행할 수 있습니다.

패치는 기준 `a13090e`의 작업 내용이 없는 별도 개발 브랜치에서 `git apply --check` 후 적용합니다. 기존 변경이 있는 폴더에 ZIP을 덮어 풀지 않습니다. 받은 커밋 뒤 앱 소스가 달라졌다면 이번 결과를 그대로 현재 코드의 검사로 간주하지 않습니다.

다음 개발은 새로운 자료에서 당사자·목적어·조건 관계와 과도한 보류를 함께 점검하는 것입니다. 확인66건·기존 고정60건을 규칙 맞춤 자료로 사용하지 않습니다. 지원하지 않는 활용형이나 전체가 인용된 조항은 보류될 수 있습니다. 실제 기업 계약·독립 OCR 정확도 평가는 권한 있는 별도 자료가 필요합니다.

## 다른 Windows 컴퓨터에서 시작

1. 비공개 저장소에 접근할 수 있는 GitHub 계정으로 인증하고 Git과 Python 3.12를 준비합니다.
2. PowerShell에서 저장소를 복제하고 데모를 실행합니다.

```powershell
git clone --branch main https://github.com/breadhun0814/contract-manager.git
Set-Location contract-manager
git log -1 --oneline
$env:PYTHONUTF8 = '1'
$env:PYTHONIOENCODING = 'utf-8'
powershell -NoProfile -ExecutionPolicy Bypass -File .\setup-demo.ps1
```

로컬 ZIP을 받았다면 압축 안의 `contract-manager` 폴더를 열고 위 환경 변수 두 줄과 `setup-demo.ps1` 명령만 실행합니다. 복제·폴더 이동·`git log` 명령은 생략합니다. Git 이력이 필요할 때는 기존 ZIP 폴더를 보존한 채 별도 폴더에 저장소를 복제해 패치를 적용합니다.

3. [로컬 앱](http://127.0.0.1:8000)을 열어 `demo` / `Demo-Contract-2026!`로 로그인합니다. 합성 계약 8건이 준비됩니다. 서버를 닫은 후 다시 시작할 때는 `start-demo.ps1`을 사용합니다.
4. 실제 로컬 AI가 필요하면 README의 **로컬 모델 연결**을 따라 Qwen과 E5를 새 컴퓨터에 내려받습니다. Windows에서 PyTorch 설치 경로가 너무 길면 같은 절의 짧은 가상환경 경로를 사용합니다. v3 LoRA 어댑터는 저장소의 `evaluation/adapter-qwen-ko-v3`에 있습니다. 한국어 OCR은 Tesseract와 `kor`·`eng` 언어 데이터를 새 컴퓨터에 설치한 뒤 경로를 설정합니다.
5. 코드를 수정할 때는 이 폴더를 Codex 작업 폴더로 열고 [AGENTS.md](AGENTS.md), [PLAN.md](PLAN.md), 이 문서를 읽습니다. 화면을 다시 빌드할 때는 Node.js 22.12 이상과 npm을 준비하고 `setup-demo.ps1 -BuildFrontend -SetupOnly`를 실행합니다.

이미 복제한 폴더는 먼저 `git status`로 미저장 변경을 확인합니다. 작업 내용이 없는 `main`에서 `git pull --ff-only origin main`으로 갱신하세요. 로컬 변경이 있으면 별도 보관하거나 개발 브랜치에 커밋한 뒤 통합하며 덮어쓰지 않습니다. ZIP을 사용하는 경우 GitHub의 최신 `main` 소스 ZIP을 풀고 위 복제 명령만 생략합니다. 기본 데모는 포함된 화면 빌드를 사용하므로 Node.js·OCR·모델 설치 없이 시작할 수 있습니다.

## 설치 사전 진단

앱을 정상 종료한 뒤 실행 환경을 설정하고 `.\.venv\Scripts\python.exe doctor.py --check-ocr --output runs/installation-check.json`을 실행합니다. 별도 ML 가상환경을 사용하면 그 Python 경로를 지정합니다. OCR을 설치하지 않은 기본 데모는 `--check-ocr`를 생략합니다. 데모는 `DATABASE_URL=sqlite:///demo.sqlite`, 복원한 앱은 아래 복원 경로를 사용합니다. 코어·ML 패키지, 화면 파일, SQLite 스키마, 모델 파일 존재, OCR 언어팩을 확인합니다. DB를 만들거나 갱신하지 않고 WAL·저널이 남아 있으면 보류합니다. `passed`와 함께 경고를 확인하세요. 기존 진단 파일은 덮어쓰지 않으므로 다시 실행할 때는 새 출력 파일명을 사용합니다. 실제 앱 실행·모델 추론을 대신하는 검사는 아닙니다. [상세 사용법](README.md#설치-사전-진단)

## 기존 계약 데이터 이어서 사용

기존 컴퓨터에서 앱을 중지하고 README의 [SQLite 백업과 복원](README.md#sqlite-백업과-복원) 명령으로 만든 백업을 별도 보관 경로로 옮깁니다. 백업할 때 기존 앱의 `DATABASE_URL`·`AI_CHECKPOINT_PATH`·`AI_INDEX_PATH`를 사용해야 DB·분석 체크포인트·검색 인덱스가 함께 보존됩니다. 백업 ZIP에는 계약 원문·증빙·계정이 포함되므로 GitHub에 올리지 않습니다. PostgreSQL은 대상 서버의 백업 절차를 사용합니다. 서비스 API 키는 새 컴퓨터의 실행 환경에 따로 설정합니다. `.env` 파일은 자동 로드되지 않으므로 실행 셸에 환경 변수를 설정합니다.

다른 Windows 컴퓨터에서 프로젝트를 복제하고 `setup-demo.ps1 -SetupOnly`를 실행한 뒤, 기존 앱이 사용하던 백업을 새 폴더에 복원합니다.

```powershell
$env:PYTHONUTF8 = '1'
$env:PYTHONIOENCODING = 'utf-8'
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
& $ContractPython -m uvicorn api:app --host 127.0.0.1 --port 8000
```

복원한 DB의 계정으로 다시 로그인하고 원문·증빙 다운로드, 승인 일정, 검토 대기 분석 재개, 원문 검색을 확인합니다. `start-demo.ps1`은 데모 경로를 설정하므로 위 복원에는 Uvicorn 명령을 사용합니다. 모델 경로·어댑터·OCR 설정은 필요한 경우 새 컴퓨터의 값으로 지정합니다. 가상 데이터 검증은 `python -m tests.restore_rehearsal`로 재현할 수 있습니다.

`restored-demo`는 존재하지 않는 새 폴더여야 합니다. 복원한 앱에서 모델 분석을 재개하려면 README의 로컬 모델 설치를 먼저 마치고, 위 Uvicorn 실행 전에 `AI_LOCAL_MODEL`·`AI_LOCAL_EMBED_MODEL`·`AI_LOCAL_ADAPTER`를 새 컴퓨터의 경로로 설정합니다. `AI_EXTRACTION_MODE=spans`, `AI_ALLOW_OPENAI=0`을 사용합니다. 셸을 새로 열면 복원 DB·체크포인트·인덱스와 모델/OCR 환경 변수를 다시 지정하세요. 로그인 세션은 이전하지 않으며 계정 비밀번호를 모르면 관리자와 복구 절차를 확인합니다.

복원 확인 순서는 **계정 로그인 → 계약 건수·원문·증빙 대조 → 승인 일정·검토 대기함 대조 → 모델 분석 재개·검색**입니다. 확인이 끝나기 전에는 기존 컴퓨터의 원본과 백업을 보관합니다. `doctor.py` 진단은 앱을 종료한 뒤 실행합니다.

최신 로컬 복원 명령은 체크섬 검사를 통과한 앱 DB 복사본의 로그인 세션만 비웁니다. 이전 토큰은 사용할 수 없고 같은 계정·비밀번호로 다시 로그인합니다. 원본 DB와 백업 ZIP은 수정하지 않습니다. 세션 정리 후 복원 앱 DB의 파일 해시는 백업 값과 달라질 수 있으므로 계약·원문·증빙·일정과 분석 재개를 위 순서로 대조합니다.

## 실행과 데이터

- 저장소와 출시용 ZIP에 프로덕션 프런트엔드 빌드가 포함돼 있습니다.
- 로컬 데모 계정과 운영 계정을 분리합니다. SQLite 기본 실행, PostgreSQL 구성 및 이전, 로컬 OCR과 모델 설정은 [README.md](README.md)에 있습니다.
- Alembic 변경은 `0002` 증빙 파일과 `0003` 영업일 달력 버전입니다. 데이터 이전은 SQLite 원본을 읽기 전용으로 열고 빈 PostgreSQL 스키마에 복사합니다. 세션은 새로 로그인할 때 발급됩니다.
- 기존 DB에서 `python manage.py upgrade`를 적용하기 전에는 DB와 일치하는 LangGraph 체크포인트·Qdrant 경로를 함께 확인합니다. 스키마 이외의 저장소는 설정 경로에 따라 유지됩니다.

## 구현해 검증한 흐름

- 계약 등록, PDF 원문 영역과 정확한 인용 범위, 한국어 OCR 및 별도 보정 이력
- 복합 사건, 원문 시간대, 반복 회차별 이행과 파일 증빙
- 승인 일정의 명시적 버전 대체·종료, 영업일 달력 버전과 재승인 영향 표시
- 계약별 접근 검증, SQLite→PostgreSQL 이전, 로컬 분석 백그라운드 실행과 재시작 복구
- 실제 Qwen 후보 추출, E5·Qdrant 원문 검색, 정확한 출처 구절 반환, LangGraph 검토 종료
- 조건·예외 대조 사유, 승인 전 확인 및 감사 이력. 같은 버전 내 명시적 조항 참조 후보를 열어 근거를 추가하거나, 연결하지 않은 판단을 검토 메모로 남길 수 있습니다.
- 명시적 참조 없는 인접 조건 문단과 같은 당사자·업무 표현의 조건 문단을 검토 후보로 제시합니다. 근거·필드·일정에는 자동 반영하지 않으며, 미연결 후보의 당시 이유도 승인 이력에서 볼 수 있습니다.
- OCR 원본 영역과 인식 결과·최신 보정·현재 근거로 선택한 이전 보정의 숫자 대조. 해당 버전의 원문과 최신 보정을 검색할 수 있습니다.
- 조항 제목에 의한 참조 탐색과 중복 제목 보류. 예외 적용 상태를 일정에 반영하고 반복 회차의 이행을 이력에서 복원합니다.
- 조건·예외, 기한, OCR, 모델 분석 검토 유형과 검색. 선택한 버전의 승인 기록에서 기한 미정과 예외로 일정에서 제외된 의무를 조회합니다.
- 로컬 원문 구절 추출의 문단별 재시도와 재시도 건수 표시. 검증 실패 문단은 분석 상태에 남아 수동 검토할 수 있습니다.
- 명시적 달력 날짜 질의에서 원문의 연·월·일 인용을 확인합니다. 상대 기한 날짜는 사건 발생일을 등록한 승인 일정에서 확인합니다.
- 로컬 SQLite·LangGraph·Qdrant 백업과 체크섬 검사 후 새 경로 복원. 실제 계약 데이터 백업은 별도로 보관합니다.
- 최신 OCR 보정본의 키워드·모델 질의와 출처 번호, 보정 시 인덱스 갱신, 조회 중 변경 보류.
- 미완료 승인 의무의 OCR 보정 갱신 재검토. 확인한 보정 번호와 당시 근거를 감사 이력에 남기며 기존 근거·일정은 검토 중 유지합니다.
- 계약 목록에서도 승인 후 OCR 재검토 의무를 대기 건수에 포함하며 별도 표시합니다. 보정 대조·재확인 후에는 이 표시가 해제됩니다.
- 흰색 빈 페이지 처리와 OCR 시작 페이지 선택. 읽지 못한 페이지를 남기고 원본 PDF를 보존합니다.
- OCR 보정 갱신을 확인하기 전 새 완료 기록을 차단하고, 이전 완료 기록의 동일 재전송과 진행·보류·다시 열기는 유지합니다.

- OCR 확인 후 이전 버전을 대체할 때 확인 번호와 동일 요청 재시도를 보존하며, 새 대조와 기존 확인 유지를 감사 이력에서 구분합니다. 수정·재검토·추가 보정에는 다시 확인이 필요합니다.
- 백업 ZIP의 암호화·압축 형식과 파일·폴더 충돌을 복사 전에 검사합니다.

- 읽기 전용 설치 진단 `doctor.py`: 패키지·화면·DB·모델 파일·OCR 언어팩의 상태와 미실행 항목을 계약 내용·키 없이 기록합니다.

- OCR 실행은 앱 인스턴스당 2건으로 제한합니다. 같은 문서의 중복 실행과 초과 요청은 보류하고 완료·실패 후 재시도할 수 있습니다.

## 모델과 평가

인계 이후 별도 Windows 복제본에서 수행한 검사와 개발 사례는 [해당 검증 기록](evaluation/VERIFICATION.md#2026-11-24-인계-후-로컬-검증과-합성-개발)에 있습니다. 이 절에는 두 단어 팀명, 반납·반환 및 송부·발송, 주체 없는 조건 후보, OCR 날짜·금액 차이와 한글 경로 설치 진단을 기록합니다.

같은 계약 버전의 조건·예외와 복합 대상명 대조 및 한글 날짜·혼합 금액 OCR의 검증 결과는 [후속 검증](evaluation/VERIFICATION.md#2026-11-24-후속-기한-질의-검증)에 있습니다. 저장소 루트에서 위 모델 경로와 v3 어댑터를 환경 변수에 지정한 후 모델 의존성이 설치된 Python 3.12로 아래 명령을 실행합니다. 비교 스크립트에는 인계 커밋을 포함한 Git 이력이 필요합니다. 새 저장 경로를 쓰면 이전 결과를 보존할 수 있습니다.

```powershell
python evaluation/evaluate_followup_context.py --output runs/followup-context-reproduce.json
python evaluation/check_followup_variations.py --output runs/followup-variations-reproduce.json
```

계약 분석, 승인, 보정 후 재검토, 검색, 증빙과 삭제를 합성 계약으로 반복 실행하려면 같은 모델 환경에서 아래 명령을 사용합니다. 실행 결과의 `stop_reason`, `completed_cycles`, `remaining_contracts_collections_checkpoints`와 `runtime_files_sha256`을 확인합니다.

```powershell
python -m tests.runtime_soak --model $env:AI_LOCAL_MODEL --adapter $env:AI_LOCAL_ADAPTER --embed-model $env:AI_LOCAL_EMBED_MODEL --cycles 8 --max-seconds 480 --retain-contracts 4 --replace-previous --output runs/followup-soak-reproduce.json
```

이전 인계 당시 전체 검사는 실제 OCR을 포함해 SQLite 113건 중 111건 통과·PostgreSQL 전용 2건 건너뜀, 격리된 PostgreSQL 17.12에서 113건 모두 통과였습니다. TypeScript·Vite 7.3.8 빌드와 실제 Qwen·E5·Tesseract를 함께 사용한 Chrome 검사도 포함했습니다. [검증 기록](evaluation/VERIFICATION.md)

최신 앱 코드의 ZIP을 새 폴더에 풀어 설치·화면 재빌드·데모 실행을 확인했습니다. 합성 계약 13건의 원문 16개·증빙 1개 해시, 계약 상세·일정·대기함이 중지 백업·새 경로 복원 전후 같았습니다. Git 없는 ZIP 코드의 실제 모델 Chrome과 백업 복원·분석 검토 재개도 통과했습니다. 같은 Windows 컴퓨터의 별도 폴더 검사이며 물리적으로 다른 PC에서 수행한 검사는 아닙니다. [ZIP 설치·복원](evaluation/fresh-source-zip-20261124.json)

이전 고정 코드에서는 실제 분석 중 시험 서버를 강제 종료한 뒤 Chrome의 **분석 이어서 실행**으로 후보 중복 없이 승인·검토 종료·날짜 질의를 확인했습니다. 초기 단계와 인덱스 저장 이후를 각각 검사했습니다. 활성 분석 8건의 초과 요청 보류와 중복 요청, 완료 후 재접수로 총 9건도 처리했습니다. OS 전원 차단·운영 서비스 장애 시험은 아닙니다.

최신 ZIP과 주요 런타임·검사 도구 해시가 같은 고정 코드의 실제 Qwen·E5 반복은 396회·3603.486초를 통과했습니다. 계약 50건을 유지하며 이전 버전 대체와 추가 OCR 보정 후 재승인 재시도를 매 주기에 확인했습니다. 끝에는 계약·검색 컬렉션·분석 체크포인트가 각각 0건이고 임시 경로도 제거됐습니다. 같은 합성 원문의 생명주기·자원 검사이며 기업 계약 정확도·처리량 지표는 아닙니다. [최신 반복](evaluation/runtime-soak-latest-zip-cpu-20261124.json)

이전 고정 코드의 95분 722회 반복과 OCR 한도 전후의 추가 반복은 각 코드 해시·검사 범위를 구분해 [검증 기록](evaluation/VERIFICATION.md)에 보존했습니다.

기한 질의는 당사자·업무·대상과 조건 분기를 대조합니다. 고정 합성 RAG 회귀 60건에서 오답 인용은 3→1건으로 줄었지만 정답 인용도 28→24건, 전체 정답은 55→53건으로 바뀌었습니다. 답할 수 있는 질문을 보류하는 경우가 늘어 전체 정확도가 개선됐다고 볼 수 없습니다. 기존 최종 자료로 규칙을 다시 조정하지 않았습니다. [질의 비교](evaluation/rag-cpu-comparison-20261124.json)

별도 합성 조건 후보 20건은 완전 일치 17건, 연결 정밀도 0.889·재현율 0.800·F1 0.842입니다. 동일 작성자의 합성 자료이며 외부 평가자나 실제 기업 계약의 독립 평가가 아닙니다. 별도 OCR 스캔 8건은 글자 오류율 14.24%, 숫자열 일치 4/7입니다. 새 24쪽 혼합 PDF와 100쪽 빈 PDF 검사는 처리 흐름·원문 보존·자원 경계를 확인한 것이며 다양한 스캔의 정확도로 일반화하지 않습니다.

기본 어댑터는 실제 API·Chrome에서 확인한 v3이며 v4 체크포인트는 개발 비교용입니다. CPU·이전 GPU 실험과 학습·검증·최종 시험을 [실행 기록](evaluation/VERIFICATION.md)에서 구분합니다. Qwen·E5·v3 모델 파일 14개의 SHA-256도 기존 재현 기록과 일치했습니다. [파일 무결성](evaluation/runtime-artifact-integrity-20261124.json)

복합 계약 질의와 OCR 숫자는 원본 대조·사람 승인이 필요합니다. 실제 기업 계약, 외부 OpenAI 실호출, Linux 설치와 조직 인증·운영 배포 평가는 남아 있습니다.

실제 계약 평가를 준비할 때는 [기록 절차](evaluation/REAL_CONTRACT_REVIEW.md)와 [합성 양식](examples/review-session.synthetic.json)을 사용합니다. 최초 모델 결과와 사람이 수정한 승인 결과를 분리하고 미실행·미확정 사례를 통과로 세지 않습니다. 양식은 평가를 실행하거나 실계약 성적을 제공하지 않습니다.

## 운영 전 확인이 남은 항목

1. 개인정보가 포함된 실제 계약으로 평가하려면 데이터 접근 권한과 비식별 기준을 확정하고, 합성 시험과 별도 평가를 수행합니다. 기존 시험 분할은 프롬프트·학습 예시로 사용하지 않습니다.
2. 회사 인증·SSO, TLS 프록시, 백업·암호화·파일 보존 정책을 대상 환경에 맞게 설정하고 검증합니다. 현재 로컬 분석 실행기는 단일 Uvicorn 프로세스를 기준으로 검증했습니다.
3. 필요한 경우 사내 휴일 원본과 달력 버전을 승인합니다. 24쪽 합성 혼합 PDF의 두 차례 OCR과 흰색 빈 페이지 처리는 확인했으며, 실제 대량·혼합 방향 문서의 인식 정확도와 운영 절차는 별도 평가합니다.
4. 실제 OpenAI 사용 시 전송 동의를 포함한 검사, Linux 설치 명령 검증, 운영 PostgreSQL 환경 테스트를 진행합니다.

소스 변경 후 기본 검사는 `npm run build`, `python -m unittest discover -s tests -v`, `python tests/run_browser.py`입니다.

다음 개발 작업은 실제 계약의 독립 평가, 보류로 놓치는 질의의 별도 개발 자료 점검, OCR 숫자 대조의 실제 문서 평가입니다. 주체가 생략되거나 동의어를 쓰는 조건은 현재 후보 탐색에서 놓칠 수 있습니다. 인접 문단도 무관한 후보일 수 있으므로 적용 여부는 사람이 확인합니다. 서로 다른 당사자가 같은 의무 명칭을 사용하는 사례와 날짜·금액이 혼재한 스캔을 새 개발 자료로 준비합니다. 당사자 탐지는 규칙에 포함된 조직명·담당자 표현에 한정되고, 조건 표현이 있는 문단은 적용 가능해도 기한 인용을 보류할 수 있습니다. 기존 최종 시험은 결과 비교용으로 보관합니다.


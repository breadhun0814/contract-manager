# 다음 작업 인계

계약 의무 관리 프로젝트를 다른 컴퓨터에서 실행하고 이어서 개발하기 위한 문서입니다.

소스 ZIP으로 전달받았다면 아래 GitHub 복제 단계는 생략하고, Python 3.12를 준비한 뒤 압축을 푼 `contract-manager` 폴더에서 `setup-demo.ps1`을 실행합니다. 전달된 코드의 기준 커밋과 원격 반영 여부는 함께 받은 작업 기록을 확인합니다.

## 다른 Windows 컴퓨터에서 시작

1. 비공개 저장소에 접근할 수 있는 GitHub 계정으로 인증하고 Git과 Python 3.12를 준비합니다.
2. PowerShell에서 저장소를 복제하고 데모를 실행합니다.

```powershell
git clone https://github.com/breadhun0814/contract-manager.git
Set-Location contract-manager
powershell -NoProfile -ExecutionPolicy Bypass -File .\setup-demo.ps1
```

3. [로컬 앱](http://127.0.0.1:8000)을 열어 `demo` / `Demo-Contract-2026!`로 로그인합니다. 합성 계약 8건이 준비됩니다. 서버를 닫은 후 다시 시작할 때는 `start-demo.ps1`을 사용합니다.
4. 실제 로컬 AI가 필요하면 README의 **로컬 모델 연결**을 따라 Qwen과 E5를 새 컴퓨터에 내려받습니다. Windows에서 PyTorch 설치 경로가 너무 길면 같은 절의 짧은 가상환경 경로를 사용합니다. v3 LoRA 어댑터는 저장소의 `evaluation/adapter-qwen-ko-v3`에 있습니다. 한국어 OCR은 Tesseract와 `kor`·`eng` 언어 데이터를 새 컴퓨터에 설치한 뒤 경로를 설정합니다.
5. 코드를 수정할 때는 이 폴더를 Codex 작업 폴더로 열고 [AGENTS.md](AGENTS.md), [PLAN.md](PLAN.md), 이 문서를 읽습니다. 화면을 다시 빌드할 때는 Node.js 22.12 이상과 npm을 준비하고 `setup-demo.ps1 -BuildFrontend -SetupOnly`를 실행합니다.

## 기존 계약 데이터 이어서 사용

앱을 중지하고 README의 **SQLite 백업과 복원** 명령으로 만든 백업을 별도 보관 경로로 옮깁니다. PostgreSQL은 대상 서버의 백업 절차를 사용합니다. 서비스 API 키는 새 컴퓨터의 실행 환경에 따로 설정합니다.

다른 Windows 컴퓨터에서 프로젝트를 복제하고 `setup-demo.ps1 -SetupOnly`를 실행한 뒤, 기존 앱이 사용하던 백업을 새 폴더에 복원합니다.

```powershell
$ContractPython = '.\.venv\Scripts\python.exe'
& $ContractPython manage.py restore-sqlite '..\demo.contract-backup.zip' '.\restored-demo'
$ContractRestored = (Resolve-Path '.\restored-demo').Path
$env:DATABASE_URL = 'sqlite:///' + ($ContractRestored -replace '\\','/') + '/database.sqlite'
$env:AI_CHECKPOINT_PATH = Join-Path $ContractRestored 'analysis.sqlite'
$env:AI_INDEX_PATH = Join-Path $ContractRestored 'qdrant'
$env:ENABLE_DEMO = '0'
& $ContractPython manage.py upgrade
& $ContractPython -m uvicorn api:app --host 127.0.0.1 --port 8000
```

복원한 DB의 계정으로 다시 로그인하고 원문·증빙 다운로드, 승인 일정, 검토 대기 분석 재개, 원문 검색을 확인합니다. `start-demo.ps1`은 데모 경로를 설정하므로 위 복원에는 Uvicorn 명령을 사용합니다. 모델 경로·어댑터·OCR 설정은 필요한 경우 새 컴퓨터의 값으로 지정합니다. 가상 데이터 검증은 `python -m tests.restore_rehearsal`로 재현할 수 있습니다.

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

## 모델과 평가

2026-11-24 후속 작업에서는 기한 질의의 소유격 당사자 대조, 같은 문장의 복수 주체 보류, 질문·후보 문단의 조건 분기 보류를 추가했습니다. 새 개발용 회귀 검사 10건과 API 검사 1건을 추가했고, Windows Chrome 검사 후 서버 자식 프로세스와 임시 SQLite를 정리하는 오류도 수정했습니다. 이 변경의 검증 범위는 [후속 기록](evaluation/VERIFICATION.md#2026-11-24-당사자조건-질의-후속-검증)에 있습니다. 실제 모델·기존 최종 시험의 정확도를 다시 측정한 결과는 아닙니다.

의존성 감사에서 발견한 Vite 보안 경고는 7.3.8로 갱신하고 배포 빌드를 다시 만들어 해소했습니다. 갱신 뒤 npm 감사 0건, 빌드와 Chrome 검사 통과를 확인했습니다.

이어서 명시적 참조 없는 조건 후보를 추가했습니다. 이 단계의 검사는 전체 57건 중 55건 통과·2건 건너뜀, 빌드와 Chrome 통과였습니다. 시연은 `examples/implicit-clause-review.txt`로 재현합니다.

추가 작업의 최신 검사는 SQLite 93건 중 92건 통과·PostgreSQL 전용 1건 건너뜀, 실제 OCR을 포함한 PostgreSQL 93건 모두 통과입니다. 승인·이행 메모의 공백 입력 거부와 정상 메모 재전송, 시간대 변환의 지원 날짜 경계도 확인했습니다. 실제 로컬 Qwen·E5의 API·백업 복원과 Tesseract·모델을 함께 사용한 Chrome 흐름도 통과했습니다. 검토 대기함 480건의 후속 조회 중앙값은 0.106초였습니다. [최신 검증 기록](evaluation/VERIFICATION.md#2026-11-24-실제-cpuocrpostgresql-후속-확인)에 과도한 보류 증가와 합성 평가의 한계를 함께 기록했습니다.

새 폴더의 가상환경 생성·잠금 설치·화면 재빌드와 `start-demo.ps1` 실행도 확인했습니다. 합성 계약을 CLI로 중지 후 백업·복원하고, 원문 14개·증빙 1개의 해시와 일정·대기함·화면을 대조했습니다. 같은 Windows 컴퓨터의 새 작업 폴더 검사이며 물리적으로 다른 PC에서 수행한 검사는 아닙니다. [설치·복원 후속 기록](evaluation/VERIFICATION.md#2026-11-24-새-windows-설치복원-및-계약-목록-재검토-표시)

실제 로컬 분석 중 시험용 서버를 강제 종료한 뒤 재시작해, Chrome의 `분석 이어서 실행`으로 중복 없는 후보·승인·검토 종료·날짜 질의를 확인했습니다. 초기 단계와 검색 인덱스 저장 이후를 각각 검사했습니다. [중단·복구 기록](evaluation/VERIFICATION.md#2026-11-24-실제-분석-중단재시작-및-감사-메모-검증)

평가 결과는 [실행 확인 기록](evaluation/VERIFICATION.md)에서 조회할 수 있습니다. CPU 초기 실험 결과와 RTX 4060 후속 실험을 구분합니다. 앱 설정은 실제 API·Chrome 확인을 마친 v3 어댑터를 사용합니다. v4 체크포인트는 개발 검증 비교용입니다. 데이터 스키마는 [corpus.schema.json](examples/corpus.schema.json)에 있습니다.

외부 OpenAI 제공자 실호출, Linux 설치, 실제 기업 계약 평가는 실행하지 않았습니다. 한국어 OCR과 모델 추출에서 날짜나 숫자가 틀릴 수 있으므로 원본 대조와 승인을 업무 흐름에 유지합니다. 문단 간 근거가 멀리 떨어진 경우와 복합 조항의 모델 정확도는 추가로 검증할 수 있습니다.

## 운영 전 확인이 남은 항목

1. 개인정보가 포함된 실제 계약으로 평가하려면 데이터 접근 권한과 비식별 기준을 확정하고, 합성 시험과 별도 평가를 수행합니다. 기존 시험 분할은 프롬프트·학습 예시로 사용하지 않습니다.
2. 회사 인증·SSO, TLS 프록시, 백업·암호화·파일 보존 정책을 대상 환경에 맞게 설정하고 검증합니다. 현재 로컬 분석 실행기는 단일 Uvicorn 프로세스를 기준으로 검증했습니다.
3. 필요한 경우 사내 휴일 원본과 달력 버전을 승인합니다. 24쪽 합성 혼합 PDF의 두 차례 OCR과 흰색 빈 페이지 처리는 확인했으며, 실제 대량·혼합 방향 문서의 인식 정확도와 운영 절차는 별도 평가합니다.
4. 실제 OpenAI 사용 시 전송 동의를 포함한 검사, Linux 설치 명령 검증, 운영 PostgreSQL 환경 테스트를 진행합니다.

소스 변경 후 기본 검사는 `npm run build`, `python -m unittest discover -s tests -v`, `python tests/run_browser.py`입니다.

다음 개발 작업은 실제 계약의 독립 평가, 보류로 놓치는 질의의 별도 개발 자료 점검, OCR 숫자 대조의 실제 문서 평가입니다. 주체가 생략되거나 동의어를 쓰는 조건은 현재 후보 탐색에서 놓칠 수 있습니다. 인접 문단도 무관한 후보일 수 있으므로 적용 여부는 사람이 확인합니다. 서로 다른 당사자가 같은 의무 명칭을 사용하는 사례와 날짜·금액이 혼재한 스캔을 새 개발 자료로 준비합니다. 당사자 탐지는 규칙에 포함된 조직명·담당자 표현에 한정되고, 조건 표현이 있는 문단은 적용 가능해도 기한 인용을 보류할 수 있습니다. 기존 최종 시험은 결과 비교용으로 보관합니다.


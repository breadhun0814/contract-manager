# 다음 작업 인계

계약 의무 관리 프로젝트를 다른 컴퓨터에서 실행하고 이어서 개발하기 위한 문서입니다.

## 다른 Windows 컴퓨터에서 시작

1. 비공개 저장소에 접근할 수 있는 GitHub 계정으로 인증하고 Git과 Python 3.12를 준비합니다.
2. PowerShell에서 저장소를 복제하고 데모를 실행합니다.

```powershell
git clone https://github.com/breadhun0814/contract-manager.git
Set-Location contract-manager
powershell -NoProfile -ExecutionPolicy Bypass -File .\setup-demo.ps1
```

3. [로컬 앱](http://127.0.0.1:8000)을 열어 `demo` / `Demo-Contract-2026!`로 로그인합니다. 합성 계약 8건이 준비됩니다. 서버를 닫은 후 다시 시작할 때는 `start-demo.ps1`을 사용합니다.
4. 실제 로컬 AI가 필요하면 README의 **로컬 모델 연결**을 따라 Qwen과 E5를 새 컴퓨터에 내려받습니다. v3 LoRA 어댑터는 저장소의 `evaluation/adapter-qwen-ko-v3`에 있습니다. 한국어 OCR은 Tesseract와 `kor`·`eng` 언어 데이터를 새 컴퓨터에 설치한 뒤 경로를 설정합니다.
5. 코드를 수정할 때는 이 폴더를 Codex 작업 폴더로 열고 [AGENTS.md](AGENTS.md), [PLAN.md](PLAN.md), 이 문서를 읽습니다. 화면을 다시 빌드할 때는 Node.js 22.12 이상과 npm을 준비하고 `setup-demo.ps1 -BuildFrontend -SetupOnly`를 실행합니다.

기존 계약 데이터까지 이전하려면 먼저 앱을 중지합니다. SQLite DB, LangGraph 체크포인트 및 Qdrant 인덱스를 함께 백업하거나 PostgreSQL 백업 절차를 사용합니다. 접근 권한이 있는 경로로 별도 이전하고 새 컴퓨터에서 원래 설정에 맞게 복원합니다. 계정 비밀번호와 API 키는 각 컴퓨터에서 따로 설정합니다.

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
- 조건·예외 대조 사유, 승인 전 확인 및 감사 이력. 인용한 구절을 포함하는 문단의 표현을 검사하며 문단 간 조건 연결은 추가 평가 항목입니다.

## 모델과 평가

평가 결과는 [실행 확인 기록](evaluation/VERIFICATION.md)에서 조회할 수 있습니다. CPU 초기 실험 결과와 RTX 4060 후속 실험을 구분합니다. 앱 설정은 실제 API·Chrome 확인을 마친 v3 어댑터를 사용합니다. v4 체크포인트는 개발 검증 비교용입니다. 데이터 스키마는 [corpus.schema.json](examples/corpus.schema.json)에 있습니다.

외부 OpenAI 제공자 실호출, Linux 설치, 실제 기업 계약 평가는 실행하지 않았습니다. 한국어 OCR과 모델 추출에서 날짜나 숫자가 틀릴 수 있으므로 원본 대조와 승인을 업무 흐름에 유지합니다. 문단 간 근거가 멀리 떨어진 경우와 복합 조항의 모델 정확도는 추가로 검증할 수 있습니다.

## 운영 전 확인이 남은 항목

1. 개인정보가 포함된 실제 계약으로 평가하려면 데이터 접근 권한과 비식별 기준을 확정하고, 합성 시험과 별도 평가를 수행합니다. 기존 시험 분할은 프롬프트·학습 예시로 사용하지 않습니다.
2. 회사 인증·SSO, TLS 프록시, 백업·암호화·파일 보존 정책을 대상 환경에 맞게 설정하고 검증합니다. 현재 로컬 분석 실행기는 단일 Uvicorn 프로세스를 기준으로 검증했습니다.
3. 필요한 경우 사내 휴일 원본과 달력 버전을 승인하고, 20쪽을 넘는 스캔 PDF 및 혼합 방향 페이지에 대한 OCR 운영 절차를 확정합니다.
4. 실제 OpenAI 사용 시 전송 동의를 포함한 검사, Linux 설치 명령 검증, 운영 PostgreSQL 환경 테스트를 진행합니다.

소스 변경 후 기본 검사는 `npm run build`, `python -m unittest discover -s tests -v`, `python tests/run_browser.py`입니다.

다음 개발 작업은 조건·예외가 다른 문단에 있을 때의 근거 연결입니다. 새 합성 개발 자료를 준비해 원문 대조 표시와 승인 이력을 확인하고, 이미 실행한 최종 시험 세트는 수정 기준으로 사용하지 않습니다.


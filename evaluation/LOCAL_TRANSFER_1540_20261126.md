# 15시40분 로컬 전달 안내

GitHub에는 올리지 않았습니다. 전달 ZIP의 bundle과 이 안내를 같은 폴더에 풉니다. 기존 작업 폴더에 덮어쓰지 말고 새 폴더에 복제합니다.

```powershell
git clone --branch codex/question-exception-1540-20261126 .\contract-manager-local-1540-20261126.bundle .\contract-manager-1540
Set-Location .\contract-manager-1540
git status --short --branch
git log -1 --oneline
```

앱 코드는0eb190b이며 문서/증명 커밋과 구분합니다. HANDOFF.md 순서로 Python3.12·합성 데모·로컬 모델·OCR을 준비하고 CONTINUE_PROMPT.md를 새 Codex에 전달합니다. 원격origin은 로컬 묶음을 가리킵니다. GitHub 업로드는 사용자가 요청할 때만 합니다.

실제 앱 고정60건은 보류6·오인용0으로 기존4건의 해결을 입증하지 못했습니다. 새 합성 자료의 개선과 구분합니다. 기본 모델·ML 환경·Tesseract는 별도로 준비하며 실제 백업을 받지 않았다면 합성 데이터로 진행합니다.

설치 후 evaluation/verify_handoff.py --manifest evaluation/handoff-1540-20261126.json으로 파일을 대조합니다. 파일 일치 검사는 설치·추론·정확도를 대신하지 않습니다. 이 전달 확인은 같은 물리 Windows의 새 폴더 복제이며 다른 물리 PC나 새 ML 설치 검증이 아닙니다.

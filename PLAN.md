# 구현 단계

| 단계 | 범위 | 검증 |
| --- | --- | --- |
| 1 | 계약과 버전, 원문 인용, 수동 의무, 승인, 일정, 이행 | 브라우저 등록부터 완료 증빙까지 검증 |
| 2 | 로컬 모델, Qdrant 검색, LangGraph 영속 검토, 새 버전 변경 대조 | 실제 모델과 가상 모델을 구분해 API·브라우저 검증 |
| 3 | 합성 데이터 분리, CPU 및 GPU LoRA, 기한과 근거 비교 평가 | 학습 로그, 독립 시험과 실패 결과 보존 |
| 4 | 한국어 OCR 보정, 달력 버전, 반복 회차와 증빙, PostgreSQL 이전 | Windows와 SQLite·PostgreSQL에서 통합 테스트 |

실행한 검사와 미검증 사항은 [실행 확인 기록](evaluation/VERIFICATION.md)과 [HANDOFF.md](HANDOFF.md)에 있습니다.


TMD Claude의 2단계 승인이다. 04 보고서를 검토했다. 사용자는 2026-12-24에 "이제 v8 진행해", "모두가 같은 규칙·같은 엔진으로 정렬", "멈추지 말고 끝까지"라고 지시했고 경계 15개를 직접 정했다. 네트워크는 막혀 있다.

## 승인 내용

- status: APPROVED
- install_plan_sha256: e274040ea30d40f16de510d65d022988e0ec717ffa662bfc6eb64d79995e58c5 (04 보고서 2절의 값. 네가 다시 계산한 값과 다르면 설치하지 말고 멈춘다)
- 일자 스커트 통합 이름은 네 제안대로 `column_skirt`로 한다. 사용자가 이름을 고르지 않았으므로 TMD가 네 제안을 받아들인 것이고, 사용자에게 그렇게 알린다.
- 보아와 곱슬 퍼를 가르는 문장은 "사용자 확인 전 가안" 표시를 유지한 채 설치한다. 3단계 블라인드로 확인받는다.
- 정확히 무릎에서 끝나는 코트는 문장을 추가하지 않는다. 3단계 표본에서 나오면 사용자에게 묻는다.
- TMD 묶음표: `fleece_jacket`은 재킷형, `wide_leg_pants`는 와이드, `wide_leg_jeans`는 데님 묶음에 넣도록 TMD 생성기를 고쳐 두었다. staging 기준표로 돌렸을 때 새 미배정은 0이다. 설치 뒤 TMD가 고정·적재한다.

## 할 일

1. 저장소 절차대로 2단계 승인 문서를 만들고, `code.patch` 적용 → `label-standard-v8-install` dry-run → PASS면 `--apply`. 한 거래로 원천·기준표·compiled·후보·규칙과 스코트 SM→SK 156행, flight→bomber 33행, sheath→column 1,576행을 반영한다. 검증기가 실패하면 거래가 원래 바이트로 복구된 것을 확인하고 멈춘다.
2. 설치 뒤 pipeline validate, engine audit, design policy, 테스트를 운영 파일로 다시 돌린다. AGENTS·가이드·키트 텍스트를 함께 반영하고 저장소 규칙대로 로컬 커밋한다. 푸시는 하지 않는다.
3. 공개(S3·CloudFront)와 Snowflake 동기화는 하지 않는다. TMD가 네트워크가 열린 실행에서 따로 진행한다. 그때 쓸 명령(공개, 검증, Snowflake 동기화)을 그대로 실행할 수 있게 순서대로 적어라. 공개 전 폐기 용어 게이트(topcoat 3행 등)가 공개를 막는지, 막는다면 4단계 사진 재판정이 먼저여야 하는지도 적어라.
4. 3단계 블라인드 80행 판정 준비물(대상 목록, 사진 위치, 판정 묶음)을 갱신된 운영 기준표 SHA로 다시 고정한다. 판정은 이번에 하지 않는다.
5. 무신사·Brand·RedNote·TMD가 고정할 새 SHA 목록(기준표, compiled, 후보 index, 규칙 v8, `vlm_flow.py`, pipeline, engine)과 각 소비자에게 알릴 변경 요약을 `handoff/2026-12-24_label-standard-v8/06_v8_consumer_notice.md`로 쓴다.

## 보고

`handoff/2026-12-24_label-standard-v8/05_codex_report.md`: 설치 결과(거래 ID, 반영 행 수), 새 운영 SHA, 검증·테스트, 로컬 커밋, 공개·적재 명령, 3단계 준비물 경로, 남은 문제. 핵심만 짧게 답하고 멈춘다.

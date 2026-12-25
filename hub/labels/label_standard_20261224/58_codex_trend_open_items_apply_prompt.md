# Trend — 남은 라벨 항목 결정 반영 (후보 커밋과 dry-run까지)

`open_items_review.json`에서 `proposal`이 값으로 적힌 9행만 그 값으로 바꾼다. 사용자가 이 항목을 총괄 권고에 맡겼고, 이것이 총괄 권고다.

- 거래 보류 4행: `FD / fleece_jacket`. 검증기가 요구한 가방 분리 근거는 11번 보고서에 적은 대로 넣는다.
- 폐기 속성 `baggy` 5행: 제안 값(`silhouette.peg`, `silhouette.wide_leg`, `silhouette.straight`).
- `proposal`이 "사용자 확인"인 8행은 바꾸지 않는다.
- 대상 밖 행의 변경·추가·삭제는 0이어야 한다. 테스트와 검증을 돌리고 후보 커밋을 만든다. 공개와 Snowflake 적재는 하지 않는다.
- `handoff/2026-12-24_label-standard-v8/12_codex_report.md`에 행별 전후 값, 검증 결과, 후보 커밋, TMD가 실행할 공개·적재 명령을 적는다. `sync_trend_snowflake.py`는 `--dry-run`과 `--kind adhoc`을 함께 쓸 수 없으니 따로 적는다.

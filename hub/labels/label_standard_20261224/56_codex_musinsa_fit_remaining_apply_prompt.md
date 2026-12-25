# 무신사 MLB 핏 — OP·TO·VT `fit.relaxed`를 `Comfortable`로 (dry-run까지)

결정: OP·TO·VT의 `fit.relaxed` 146상품에 `FIT_INFO1` = `Comfortable`을 넣고 상태를 `mapped`로 바꾼다. 사용자가 이 항목을 총괄 권고에 맡겼고, 이것이 총괄 권고다. 승인 설정에 세 조합을 고정하고, 출처를 "총괄 권고(2026-12-25)"로 적는다.

- 기존에 값이 있는 `FIT_INFO1` 4,016행과 다른 칼럼은 바꾸지 않는다. 추가·삭제는 0행이어야 한다.
- dry-run, 테스트, Snowflake 읽기 검증까지 한다. 실제 적재는 하지 않는다.
- `handoff/2026-12-24_mlb-label-load/10_codex_report.md`에 변경·추가·삭제 행 수, 검증 결과, TMD가 실행할 적재 명령을 적는다.

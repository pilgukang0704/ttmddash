TMD Claude의 지시다. 사용자가 CELINE 2행을 정했다(`12_user_decisions_brand_culottes.md` 3차).

- `71996070d78973a6` → `WP / wide_leg_pants`
- `143b7f34ec22a489` → `WP / wide_leg_pants`

## 할 일

1. 두 행을 저장소 절차대로 반영해 공개 후보를 만든다. 직전 공개본은 `output/brand_rounds/2026-12-25-verified-v8-admissions/staged/admissions`다.
2. 오늘 낮 수집(`scripts/brand_nightly_collection.ps1` 실행)이 끝났다. 수집 결과를 집계한다: 브랜드별 목록 완료 여부, 신규 후보 수, 사이트 사정으로 멈춘 곳과 이유. 스테이징된 사진 판정(`photo_review_stage.json`, `photo_decisions_staged.json`)이 있으면 검증해 같은 공개 후보에 넣는다. 판정이 애매한 행은 억지로 정하지 말고 보류 목록에 둔다.
3. 구조·관문·투영 검사와 dry-run을 돌린다. 공개와 Snowflake 적재는 하지 않는다. TMD Claude가 검토한 뒤 실행할 명령을 순서대로 적는다. 사후 허브 대조가 `WARNING`이어도 검토한 조합과 건수 한도 안이면 통과로 본다.
4. `handoff/LABEL_STATUS.json`을 고친다.

## 보고

`handoff/2026-12-24_crawl-settings/06_codex_report.md`: CELINE 2행 반영, 수집 집계, 새로 넣은 행 수와 보류 수, 검사 결과, 공개·적재 명령, 새로 넣은 행 목록 파일(사진 로컬 경로 포함) 경로. 핵심만 짧게 답하고 멈춘다.

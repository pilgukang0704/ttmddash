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

## 추가 — sports_bra 보류 15건

09 보고서는 Alo Yoga 15건을 "Trend v8에서 `sports_bra` 키 미확인"으로 보류했다. `design_type.top_shirt.sports_bra`는 Trend 기준표가 아니라 Brand 확장 용어(`data/taxonomy/catalog_sports_bra_optical_glasses_extension.json`, 허용 품목 TO)에 있고, 허브 `ONTOLOGY_TERM`과 `LABEL_MAP`(TO, 묶음 `top_shirt.sleeveless`)에도 들어 있다. 이 15건은 Brand 확장 용어의 정의로 사진을 판정해 넣는다. 정의에 맞지 않는 행(브라가 내장된 긴 탱크 등)은 그 구조의 용어로 적는다.

## 추가 — 낮 수집 결과 (14:14 종료)

수집 로그는 `sent=793`, `PHOTO_REVIEW staged=314 pending=0`으로 끝났다. 스테이징된 사진 판정 314건을 검증해 넣되, 아래를 지킨다.

- 겉이 플리스·보아이고 앞이 끝까지 열리면 FD, 풀오버는 MT·HD. 긴 무광 보아 코트는 `FD / teddy_bear_coat`. 털 가닥이나 광택이 보이면 퍼(힙 길이까지 `fur_jacket`, 분명히 허벅지 중간 아래면 `fur_coat`).
- 단서가 안 보이는 행은 억지로 정하지 말고 보류 목록에 둔다.
- 새로 넣는 행의 목록 파일에 사진 로컬 경로, 아이템, 디자인, 근거 한 줄을 넣는다. TMD Claude가 표본을 열어 본다.

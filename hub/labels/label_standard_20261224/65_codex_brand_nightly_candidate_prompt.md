# Brand — 12/25 밤 수집분으로 공개 후보 만들기, 이어서 자동 공개 실행기 (2026-12-25)

보내는 곳: Brand_crawling Codex. 공개와 Snowflake 적재는 하지 않는다. 총괄(TMD)이 후보를 검토한 뒤 직접 실행한다.

## 상황

- 정기 수집 세션 `ed827a1c167d4496b9d7aa48d8fdec88`이 2026-12-25 19:43에 시작해 23:39에 끝났다. 로그 마지막 줄은 `PHOTO_REVIEW staged=68 pending=0`, `END NO_READY_CAPTURE sent=407 chrome_cleanup=CLOSED codex_exit=0`이다. 로그: `output/brand_daily_collection/nightly/2026-12-25.log`.
- 지금 공개본은 `output/brand_rounds/2026-12-25-v8-half-zip/staged/half-zip`(65,935행)이다.
- 사용자 지시(12/25): "브랜드 수집 끝났는지 확인하고 공개까지 진행해", "자동으로 잘 돌아가게 만들고".

## 1단계 — 이번 수집 결과 요약과 공개 후보

1. 이번 세션이 무엇을 모았는지 센다: 브랜드별 요청 수, 새 상품 수, 갱신 상품 수, 사진을 받은 수, 멈춘 브랜드와 이유(403·429·챌린지·로그인 화면). `END NO_READY_CAPTURE`가 무슨 뜻인지, 그 때문에 공개에 못 쓰는 자료가 있는지 적는다.
2. 사진 판정 스테이징 68건을 검토한다. 라벨은 Trend v8 기준표(SHA `5359cb4339d31e0ba500f92b51412cf694b2a9686247e91d6487d15b782f6f6d`)로 정한다. 사진으로 정할 수 없거나 기준표에 용어가 없는 행은 억지로 가까운 값을 넣지 말고 `review_hold.json`에 사유와 함께 뺀다.
3. 기준 공개본에 이번 수집의 신규·갱신 상품을 더해 새 후보 폴더를 만든다(`output/brand_rounds/2026-12-26-nightly/staged/<이름>`). 신규 상품은 85% 관문 미달이어도 넣는다(사용자 12/24 결정). 지금까지 정한 용어 결정(스키 바지 보류, `half_zip_top` → `top_shirt.half_zip_sweatshirt`, 큐롯·보아·퍼 결정 등)을 그대로 따른다.
4. 후보에 직전 공개 때와 같은 검사를 돌린다: finalize와 투영 검사, `publish_brand_catalog_site.py --release-dir <후보>` 로컬 검증, `sync_brand_catalog_snowflake.py --dry-run`(`DRY_RUN_PASS`, `predicted_gap_combinations` 0). 실제 공개(`--publish`)와 적재(`--kind release`)는 하지 않는다.
5. 더할 것이 없으면(새 상품 0, 갱신 0) 후보를 만들지 말고 그렇게 보고한다.

## 2단계 — 자동 공개 실행기

`C:\Users\AC1122\Desktop\FNF_DATA\Total_Merchandising_Dashboard\hub\labels\label_standard_20261224\64_codex_brand_auto_release_prompt.md`를 읽고 그대로 한다. 1단계에서 손으로 한 순서를 실행기로 옮기면 된다. 모의 실행까지만 하고, 스위치 파일 `output/brand_daily_collection/auto_release.on`은 만들지 않는다.

## 지킬 것

- 사이트에 새 요청을 보내지 않는다(수집은 끝났다). Chanel·Adidas·Salomon·TTUDEMENT·DESCENTE는 요청하지 않는다. 차단을 우회하지 않는다.
- 예약 작업 `Brand_Nightly_Collection`의 이름·계정·시각은 바꾸지 않는다. 밤 00:00 실행과 부딪히지 않게, 잠금이 잡혀 있으면 그 파일들은 건드리지 않는다.
- 비밀 값을 파일·로그·보고서에 쓰지 않는다. PowerShell 5.1 스크립트의 비교 조건에 한글 글자를 넣지 않는다.
- 공개본, S3, Snowflake는 읽기만 한다.

## 보고

`handoff/2026-12-24_label-standard/16_codex_report.md`에 쉬운 한국어로 적는다. 숫자에는 무엇의 숫자인지 붙인다.

- 수집 결과: 브랜드별 표, 멈춘 브랜드와 이유
- 후보: 폴더 전체 경로, 기준본 대비 상품 수 변화, 새 상품·갱신 상품 수, 빼 둔 행 수와 `review_hold.json` 경로, 검사별 결과
- 총괄이 공개·적재 때 돌릴 명령을 순서대로
- 실행기: 만든 파일, 모의 실행 결과, 테스트 결과, 스위치 파일을 만드는 명령 한 줄
- 사용자가 정해야 하는 애매한 행이 있으면 목록과 사진 경로

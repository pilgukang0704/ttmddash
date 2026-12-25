# Brand — 밤 수집 뒤 공개·적재까지 자동으로 이어지는 실행기 (2026-12-25)

보내는 곳: Brand_crawling Codex. 총괄(TMD)이 검토한 뒤 첫 실행은 총괄이 직접 돌린다.

## 사용자 지시

2026-12-25 사용자: "라벨링 완벽하게 싱크 맞추고, 자동으로 잘 돌아가게 만들고, 모든 일들이 완벽하게 완수할 수 있게 세팅해."

지금 밤 12시 예약 작업(`Brand_Nightly_Collection`, `scripts/brand_nightly_collection.ps1`)은 수집과 사진 판정 스테이징까지만 한다. 공개 후보 작성, 검증, S3 공개, Snowflake 적재는 총괄이 그때마다 지시서를 써서 손으로 돌렸다. 이 손작업을 실행기 하나로 묶는다.

## 만들 것

`scripts/brand_nightly_release.ps1`(또는 같은 일을 하는 파이썬 진입점 하나). 인자 없이 돌리면 아래를 순서대로 한다. 어느 단계든 조건이 어긋나면 그 자리에서 멈추고, 공개본과 Snowflake는 건드리지 않는다.

1. **시작 조건.** 수집 잠금이 풀려 있어야 한다. 잠금이 잡혀 있으면 `BUSY`로 끝낸다. 마지막 수집 세션의 종료 줄이 `TIME_WINDOW_COMPLETE` 또는 정상 종료여야 한다. `INTERRUPTED`이면 멈춘다.
2. **기준본 확인.** 지금 공개본(가장 최근 `release_receipt.json`의 `live_release`)과 CloudFront의 `index.html` SHA-256이 같아야 한다. 지금 기준은 `output/brand_rounds/2026-12-25-v8-half-zip/staged/half-zip`(65,935행)이다.
3. **후보 작성.** 기준본에 이번 수집의 신규·갱신 상품을 더해 새 후보 폴더를 만든다. 폴더 이름에는 날짜를 넣는다. 신규 상품의 라벨은 지금까지와 같은 방식(Codex 사진 판정, Trend v8 기준표 `5359cb43…` 고정)으로 정한다.
4. **애매한 행은 빼 둔다.** 사진으로 정할 수 없는 행, 기준표에 용어가 없는 행, 85% 관문 미달 브랜드의 기존 상품 갱신은 후보에 넣지 않고 `review_hold.json`에 사유와 함께 적는다. 억지로 가까운 값을 넣지 않는다. 신규 상품은 85% 미달이어도 공개한다(사용자 12/24 결정).
5. **자동 관문.** 모두 통과해야 공개한다.
   - 로컬 검증(`publish_brand_catalog_site.py --release-dir <후보>`)과 자체 감사 통과
   - 투영 검사 통과
   - `sync_brand_catalog_snowflake.py --dry-run` 이 `DRY_RUN_PASS`, `hub_alignment.status` 가 `PASS`, `predicted_gap_combinations` 가 0
   - 상품 수가 기준본보다 줄지 않음. 줄었다면 줄어든 상품이 단종 확인 목록에 있는 것만 허용
   - 한 번에 바뀌는 기존 상품 라벨이 300행 이하. 넘으면 멈춘다(대량 변경은 사람이 본다)
   - 새 행의 아이템·Design Type 조합이 허브 `LABEL_MAP`에 모두 있음
6. **공개와 적재.** S3 공개(`--publish --replace-index --expected-index <기준본 index>`), CloudFront 바이트 대조(`--verify-live`), Snowflake `--kind release`, 영수증 작성. 적재 뒤 허브 경고는 지금 한도(폐기 속성 118행, 새 행 0)를 넘으면 실패로 적는다. 한도 숫자는 스크립트에 박지 말고 영수증의 직전 값을 읽어 비교한다.
7. **기록.** `output/brand_daily_collection/nightly/<날짜>_release.md` 에 결과를 적는다. 통과면 상품 수 변화, 새 상품 수, 브랜드별 수, 빼 둔 행 수와 파일 경로를 적는다. 멈췄으면 멈춘 단계와 이유, 사람이 볼 파일을 적는다. 문장은 쉬운 한국어로 쓴다.

## 예약 작업과 잇기

- `scripts/brand_nightly_collection.ps1` 은 수집이 정상 종료하면 끝에서 이 실행기를 부른다. 스위치 파일 `output/brand_daily_collection/auto_release.on` 이 있을 때만 부른다. 지금은 이 파일을 만들지 않는다. 총괄이 첫 실행을 직접 돌려 확인한 뒤 만든다.
- 예약 작업 자체(이름, 계정 `PILGUKANG\pilgukang`, 시각 00:00)는 바꾸지 않는다.
- 수집 중에는 실행기가 돌지 않게 같은 잠금을 쓴다.

## 지킬 것

- 지금 수집이 돌고 있다(세션 `ed827a1c167d4496b9d7aa48d8fdec88`). 수집이 쓰는 파일과 잠금을 건드리지 않는다. 이번 작업에서는 실행기를 만들고 `-WhatIf` 같은 모의 실행(공개·적재 없이 1~5단계만)으로 확인하는 데까지만 한다. 실제 공개·적재는 하지 않는다.
- 사이트 차단을 우회하지 않는다. Chanel·Adidas·Salomon·TTUDEMENT·DESCENTE는 요청하지 않는다.
- 비밀 값을 파일·로그·보고서에 쓰지 않는다.
- PowerShell 5.1 스크립트에 한글 글자를 비교 조건으로 넣지 않는다(인코딩 문제로 어긋난 적이 있다).
- 테스트를 더한다: 잠금이 잡혀 있으면 멈춤, 관문 하나가 실패하면 공개 명령을 부르지 않음, 스위치 파일이 없으면 수집 실행기가 부르지 않음.

## 보고

`handoff/2026-12-24_label-standard/16_codex_report.md` 에 적는다: 만든 파일, 단계별 명령, 모의 실행 결과, 테스트 결과, 총괄이 첫 실행 때 돌릴 명령 한 줄, 스위치 파일을 만드는 명령 한 줄.

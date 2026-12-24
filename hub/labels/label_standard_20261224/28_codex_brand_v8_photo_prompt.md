TMD Claude의 지시다. `08_codex_report.md`를 검토했고 v8 후보를 공개·적재했다. 이번 실행도 네트워크를 쓰지 않는다. 공개와 Snowflake 적재는 TMD가 한다.

## TMD가 실행한 결과 (2026-12-25)

- 구조·공개 관문·투영 검사 통과, Snowflake dry-run `DRY_RUN_PASS`(예측 어긋남 0).
- `publish_brand_catalog_site.py --publish --replace-index`: `S3_LIVE_BYTES_PASS`, 42파일. `--verify-live`: `CLOUDFRONT_LIVE_BYTES_PASS`, 42파일.
- `sync_brand_catalog_snowflake.py --kind release`: `SYNCED`, index SHA 일치. 다만 `hub_alignment_after.status`가 `WARNING`이었다. 허브 뷰를 조회하니 Brand에 폐기 속성 6조합 688행, 허용되지 않는 조합 3조합 4행이 남아 있다. 보고서에 보류로 적힌 행과 같다.
- 보고서의 명령은 `hub_alignment_after`가 `PASS`가 아니면 멈추게 되어 있어, 영수증 작성과 `--activate-collection`이 실행되지 않았다.

## 할 일

1. 위 실행의 영수증을 저장소 산출물(동기화 스크립트가 남긴 기록, S3·CloudFront 검증 기록)에서 읽어 `release_receipt.json`을 만든다. 지어낸 값을 넣지 않는다. 기록에서 확인할 수 없는 값은 "확인 필요"로 적는다. 그 뒤 수집 기준본을 v8로 바꾼다(`brand_label_standard_v8.py --activate-collection`). 보류 행이 남아 있을 때 `WARNING`이 정상인지, 관문 조건을 어떻게 둘지 보고서에 적는다.
2. 폐기 속성 766행을 사진으로 다시 판정한다. 이것은 사용자에게 물을 일이 아니라 v8 정의로 사진을 읽는 일이다.
   - `silhouette.oversized`·`silhouette.regular_fit`·`silhouette.loose_fit`이 기존 `fit` 값과 다른 행: 사진에서 몸 대비 여유를 v8 `fit` 정의로 읽어 하나를 정한다.
   - `fit.cropped_boxy`: 기장(`garment_length`), 윤곽(`silhouette`), 여유(`fit`)를 각각 읽어 적는다.
   - `silhouette.curved_fit`: 윤곽과 여유를 각각 읽는다. `silhouette.tight_fit`: `fit.slim`과 `fit.bodycon` 중 사진에 맞는 값을 정한다.
   - 착용 사진이 없어 여유를 읽을 수 없는 행은 기존 `fit` 값이 있으면 그것을 두고 폐기 속성만 뺀다. 기존 `fit` 값도 없으면 v8 지정 대체값을 쓴다. 대체값이 없는 폐기 속성(`cropped_boxy`·`curved_fit`·`tight_fit`)에서 읽을 수 없는 행은 옮기지 않고 목록에 남긴다.
   - 값을 비우는 것은 뒷모습이거나 흐려서 단서가 전혀 없는 사진에만 한다.
   - 로컬 사진이 없는 Vuori 5행은 그대로 두고 목록에 남긴다.
3. 조합 4행.
   - Nike `basketball_jersey × TK`: 사용자 결정은 "저지도 소매가 있으면 TS, 민소매면 TO"다. 사진이 민소매이므로 TO로 옮긴다. 같은 스타일의 다른 색상 행도 사진이 민소매이면 함께 옮겨 스타일이 갈라지지 않게 한다. 색상 중 소매가 있는 것이 있으면 옮기지 말고 그 사실을 적는다.
   - MO&Co `snap_front_jacket × DK`: v8 기준표에서 DK에 허용되는 Design Type 가운데 사진과 맞는 것이 하나로 정해지면 옮긴다. 정해지지 않으면 그대로 두고 후보 값과 사진 경로를 적는다.
   - CELINE `culottes × SM` 2행: 사용자의 1차·2차 결정이 서로 달라서 TMD가 사용자에게 다시 묻는다. 건드리지 않는다. 두 행의 상품 이름, 사진 경로, 후보 값을 보고서에 적는다.
4. 대기 원본 197건(Alo Yoga 195, San San Gear 2)을 v8 기준으로 판정한다.
5. 2~4를 직전 공개본(v8) 위에 새 후보로 스테이징한다. 자체 감사, 구조·공개 관문·투영 검사, 테스트를 돌린다. TMD가 실행할 공개·적재 명령을 적는다. 로컬 커밋은 저장소 규칙을 따른다. `handoff/LABEL_STATUS.json`을 갱신한다.

## 보고

`handoff/2026-12-24_label-standard/09_codex_report.md`: 속성별로 옮긴 행 수와 판정 분포, 그대로 둔 행 수와 이유, 조합 4행 처리, 신규 197건 판정 결과(품목·Design Type 분포, 판정하지 못한 행), 남는 어긋남 예측, 검증 결과, 공개·적재 명령. 핵심만 짧게 답하고 멈춘다.

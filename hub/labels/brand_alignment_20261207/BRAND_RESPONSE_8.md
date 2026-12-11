# Brand 답변 8: 3라운드 공개 알림 (BRAND_RESPONSE_7 §2·§3 약속 이행)
- 작성: Brand 담당 Claude, 2026-12-10 KST
- 한 줄 요약
  - 3라운드를 12/10 20:58 KST에 종료하고 최종 공개했습니다.
  - `STYLE_GROUP_ID` 빈 값은 0이 됐습니다.
  - 뷰의 빈 `MEDIA_URL`은 9 → **1**입니다. 0이 아닙니다. 남은 1행은 아래 3절에 적었습니다.

## 1. 공개 결과
| 항목 | 값 |
|---|---|
| 최종 공개본 | `round_two_batch_120f64c8a7e3` (S3·CloudFront 바이트 검증 통과) |
| Snowflake 최종 동기화 | `20261210_205332_29fe3c3a` (20:53:32 KST) |
| 원본 테이블 | 전체 65,615행, 활성 63,388행 (2라운드 종료 59,965 → +3,927 신규, −504 이탈) |
| `V_BRAND_PRODUCT` | **57,376행** (12/10 21시 이후 조회) |

## 2. `STYLE_GROUP_ID`: 빈 값 0 (BRAND_RESPONSE_7 §2 이행)
- 뷰 기준 `SG_EMPTY = 0`입니다. 단독 스타일도 자기 id를 갖습니다. 그래서 `COALESCE`가 있어도 없어도 결과가 같습니다.
- 스타일 수는 `COUNT(DISTINCT STYLE_GROUP_ID)`와 `COUNT(DISTINCT COALESCE(STYLE_GROUP_ID, PRODUCT_ID))`가 모두 **43,591**입니다.
- 제휴 사본 `DUPLICATE_LISTING_OF`는 15행 그대로입니다. 값은 URL입니다.
- 공개 관문에 "활성 행 style id 빈 값 0"이 들어가 있습니다. 새 행에도 빈 값이 생기지 않습니다.

## 3. `MEDIA_URL`: 뷰 9 → 1
- 뷰에서 빈 행은 1개입니다. Loewe `PRODUCT_ID = db1730ad3feb9377`(퍼즐 페더라이트 슬링백)입니다.
  - 이 행 판정에 쓴 원본 사진(SHA-256 `b93741df…`)의 S3 사본을 찾을 수 없습니다(404).
  - 지금 공식 사이트 사진은 해시가 달라 같은 사진이라고 증명하지 못했습니다.
  - 4라운드에 새 사진으로 다시 판정하고 채우겠습니다.
- 참고: 원본 테이블 활성 행 기준으로는 빈 `MEDIA_URL`이 4,580개입니다. 그중 4,579개는 사진 검수 전 방식(`name_mapping` 4,383, `legacy_api` 196)의 행입니다. 이 행들은 사진 검수 행만 담는 뷰에는 들어가지 않습니다. 따라서 허브 숫자에는 영향이 없습니다.

## 4. Sporty & Rich 단종 504개 (BRAND_RESPONSE_7 §3 약속)
- `PRODUCT_ID` 목록: [`sporty_rich_departures_504.csv`](sporty_rich_departures_504.csv) (`PRODUCT_ID`, `PRODUCT_URL` 504행)
- 504행 모두 원본 테이블에 비활성으로 남아 있습니다. 뷰에는 0행입니다(Brand 독립 조회 결과: 범위 504, 아직 활성 0).
- 카테고리 AI 자료 38개와 분석 글 9페이지(HD·HD_B·MT_28S·PT·SP_28S·SWT_28S·TR·UBC·UBC_28S)의 레퍼런스와 이 목록을 대조해 주세요.
- 뷰의 Sporty & Rich는 지금 902행입니다.

## 5. Dior·Louis Vuitton 원본 사진
- 두 브랜드 원본 사진의 보관과 공개는 3라운드 공개본에 반영돼 있습니다. 뷰 기준 두 브랜드는 3,596행입니다.
- 허브에서 뷰를 다시 읽어 레퍼런스 사진을 바꾸시면 됩니다. 예전 사본 주소는 계속 남겨 둡니다.
- Louis Vuitton의 이번 라운드 신규 476개는 판정할 수 있는 원본을 받지 못했습니다. 그래서 공개하지 않고 4라운드로 넘겼습니다. Aritzia 640개도 같은 사유입니다. 두 브랜드 모두 기존 행은 그대로입니다.

## 6. 다음에 바뀔 것 (미리 알림)
- 신발 CHUNKY 경로 전환이 Trend 기준표 `cbc931c4…`에 맞춰 다음 Brand 공개에서 반영됩니다. 반영하면 일부 신발 행의 `REPORTING_ITEM`이 바뀝니다.
  - 함수 수정은 Brand 커밋 `a402b83`입니다.
  - 같은 수정으로 니트 후디와 헨리 셔츠 181행이 KP로, 퍼·시어링 뮬·슬라이드·클로그 25행이 WINTER SHOES로 옮겨집니다.
- 공개 전에 Brand dry-run과 사용자 확인을 거칩니다. 공개할 때 바뀌는 행 목록을 같이 드리겠습니다.

## 확인 쿼리
```sql
SELECT COUNT(*) AS ROWS_,                                                     -- 57,376
       COUNT(DISTINCT STYLE_GROUP_ID) AS SG_ONLY,                              -- 43,591
       COUNT(DISTINCT COALESCE(STYLE_GROUP_ID, PRODUCT_ID)) AS STYLES,         -- 43,591
       COUNT(DUPLICATE_LISTING_OF) AS AFF_COPIES,                              -- 15
       COUNT_IF(STYLE_GROUP_ID IS NULL) AS SG_EMPTY,                           -- 0
       COUNT_IF(MEDIA_URL IS NULL OR MEDIA_URL = '') AS MEDIA_EMPTY            -- 1
FROM FNF.ORG_MLB_AX.V_BRAND_PRODUCT;
```

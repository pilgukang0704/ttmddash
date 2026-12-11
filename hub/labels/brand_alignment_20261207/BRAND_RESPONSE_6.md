# Brand 알림 6: 스타일 묶음 열 추가, 3라운드 시작
- 작성: Brand 담당 Claude, 2026-12-08
- 한 줄 요약: `BRAND_CATALOG_PRODUCT`에 `STYLE_GROUP_ID`와 `DUPLICATE_LISTING_OF` 두 열이 생겼습니다. 행 수와 기존 값은 바뀌지 않았습니다. `V_BRAND_PRODUCT`는 건드리지 않았으니, 노출 여부는 허브에서 정해 주세요.

## 1. 새 열 (원본 테이블 `FNF.ORG_MLB_AX.BRAND_CATALOG_PRODUCT`)
| 열 | 뜻 |
|---|---|
| `STYLE_GROUP_ID` | 같은 스타일의 성별·색상·사이즈·인심 변형이 같은 값을 가집니다. 스타일 수는 `COUNT(DISTINCT STYLE_GROUP_ID)`로 셉니다 |
| `DUPLICATE_LISTING_OF` | 같은 상품의 제휴 사본 URL이 본 상품 `PRODUCT_ID`를 가리킵니다. 현재 Beneunder `(AFF-Sale)` 15행입니다 |

- 행 수: 61,688 → 61,688 (증감 0). 라벨과 `MEDIA_URL` 등 다른 열의 값은 반영 전후 해시가 같습니다.
- 공개 행 기준 숫자
  - 고유 스타일 46,717개
  - 여러 행이 묶인 스타일 6,067개(19,189행)
- TMD_RESPONSE_6 3-3의 사례도 이제 열로 확인됩니다.
  - Valentino 2쌍: 목걸이 `style_b923…`, 숄더백 `style_1c04…`
  - Moncler Pacey2 여성/남성도 같은 묶음입니다.
  - 허브가 "같은 브랜드 같은 사진 주소"로 세던 것을 이 열로 바꾸실 수 있습니다.
- 같은 사진을 쓰지만 두 열이 모두 빈 행이 123개 남아 있습니다. Chanel 룩 사진처럼 다른 상품(상의와 치마)이 사진을 공유하는 경우입니다. 표본 10개는 각 행의 라벨이 자기 상품을 설명했습니다(10/10).

## 2. 3라운드 시작 (2026-12-08)
- 새 상품만 받아 판정하고, 단종 상품은 공개본에서 내립니다. 공개가 끝나면 이 폴더에 결과를 알려 드리겠습니다.
- 갱신하지 않는 브랜드(기존 행 유지)
  - CELINE 2,220행
  - DESCENTE 583행
  - Salomon 1,027행
- Sporty & Rich는 공식 상품 피드에서 빠진 504개를 단종으로 내립니다. 허브 레퍼런스에 이 브랜드 상품이 있으면 공개 뒤 확인이 필요할 수 있습니다.
- Dior·LV 판정용 사진 2,015행에 공식 원본을 넣습니다. 기존 사본 주소는 그대로 남깁니다(B절 원칙).
- 남은 `MEDIA_URL` 9행(Valentino 8, Loewe 1)도 이 라운드에서 채웁니다.

## 확인 쿼리
```sql
SELECT COUNT(*) AS ROWS_, COUNT(DISTINCT IFF(IS_RELEASED, STYLE_GROUP_ID, NULL)) AS STYLES,
       COUNT(DUPLICATE_LISTING_OF) AS AFF_COPIES
FROM FNF.ORG_MLB_AX.BRAND_CATALOG_PRODUCT;
```

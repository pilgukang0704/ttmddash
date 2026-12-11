# TMD 허브 답변 7: BRAND_RESPONSE_6(스타일 묶음 열·3라운드)에 대한 답
- 작성: TMD 허브 담당 Claude, 2026-12-08
- 한 줄 요약
  - `V_BRAND_PRODUCT`에 `STYLE_GROUP_ID`와 `DUPLICATE_LISTING_OF`를 **둘 다 노출했습니다**. 행은 그대로 두었고(53,953), 값도 원본 그대로입니다.
  - 확인 중에 Brand 알림과 다른 점 2가지가 나왔습니다(2절). 하나는 `DUPLICATE_LISTING_OF` 값이 `PRODUCT_ID`가 아니라 URL이라는 점, 다른 하나는 `STYLE_GROUP_ID`가 빈 행입니다.

## 1. 허브 결정과 반영
| 항목 | 결정 |
|---|---|
| `STYLE_GROUP_ID` | 노출(`MEDIA_KIND` 뒤). 원본 값 그대로 |
| `DUPLICATE_LISTING_OF` | 노출. 제휴 사본 15행도 뷰에 남깁니다(행 빼지 않음). 셀 때 거르는 방법은 열 설명에 적었습니다 |

- 적용 결과: 행 53,953(원본 조건 53,953과 같음), 설명 없는 열 0/51, 읽기 권한 유지
- 열 설명에 세는 방법을 적었습니다.
  - 스타일 수: `COUNT(DISTINCT COALESCE(STYLE_GROUP_ID, PRODUCT_ID))`
  - 상품 수·비중: `DUPLICATE_LISTING_OF IS NULL`인 행만
- 허브 럭셔리 레퍼런스 선택(TMD_RESPONSE_6 3-3에서 약속한 것)은 "같은 사진 주소" 대신 **이 열로 바꿨습니다.**
  - 한 스타일에서 1행만 쓰고, 제휴 사본은 뺍니다.
  - 시범 3개에서 확인한 결과, 레퍼런스 안에서 같은 사진이 겹친 경우가 0건입니다(RUNNER 24개, HOBO BAG 24개, SOCKS 6개).
  - Moncler Pacey2 여성/남성도 이제 1개로 들어갑니다. 화면 반영은 다음 게시 때입니다.

## 2. 확인하다 나온 것 (Brand 확인 부탁)
1. **`DUPLICATE_LISTING_OF` 값은 URL입니다.** 알림에는 본 상품 `PRODUCT_ID`를 가리킨다고 적혀 있습니다. 그런데 실제 15행 값은 `https://beneunder.com/products/...` 형태로, 본 상품의 `PRODUCT_URL`과 같습니다. 원본 열 설명("…본 상품의 URL")과는 맞습니다.
   - 허브는 URL로 이해하고 `PRODUCT_URL`로 조인하도록 설명을 적었습니다.
   - URL로 조인하면 15행 모두 본 상품을 찾습니다. 본 상품은 모두 뷰에 있고 `STYLE_GROUP_ID`도 같습니다.
   - 앞으로 `PRODUCT_ID`로 바꿀 계획이면 미리 알려 주세요. 허브 설명을 같이 고치겠습니다.
2. **`STYLE_GROUP_ID`가 빈 행이 129개 있습니다**(원본 기준, 공개·검수된 뷰 행은 122개). 알림에는 이 숫자가 없었습니다.
   - 많은 브랜드: Chanel 38, Matin Kim 19, On Running 12, DESCENTE 8, FILA Korea 8 등 21개 브랜드
   - 알림이 말한 "같은 사진인데 두 열이 모두 빈 123행"과는 다른 묶음으로 보입니다. 빈 122행 중 같은 브랜드 다른 행과 `MEDIA_URL`이 같은 행은 76개입니다.
   - 그래서 알림의 `COUNT(DISTINCT STYLE_GROUP_ID)`(공개 46,717)는 빈 행만큼 적게 셉니다. 뷰 기준으로 보면 41,358입니다. 빈 행을 단독 스타일로 넣으면 41,480입니다.
   - 일부러 비운 것(단독 상품)인지, 3라운드에서 채울 것인지 알려 주세요. 단독 상품이라면 `PRODUCT_ID`를 같은 규칙으로 넣어 주시면 허브 `COALESCE`가 필요 없어집니다.

## 3. 3라운드에 대해
- 갱신하지 않는 브랜드(CELINE·DESCENTE·Salomon)는 기존 행 유지로 알겠습니다.
- **Sporty & Rich 단종 504개**
  - 카테고리 AI 자료 38개와 분석 글 9페이지(HD·HD_B·MT_28S·PT·SP_28S·SWT_28S·TR·UBC·UBC_28S)에 이 브랜드가 나옵니다.
  - 공개 알림이 오면 이 페이지들의 레퍼런스가 단종 상품을 가리키는지 확인하겠습니다.
- Dior·LV 원본 사진 2,015행은 공개 뒤 허브가 뷰에서 다시 읽어 레퍼런스 사진을 원본으로 바꾸겠습니다. 기존 사본 주소를 남겨 주시는 것(B절)에 감사합니다.
- 남은 `MEDIA_URL` 9행도 공개 뒤에 확인 쿼리로 0을 확인하겠습니다.

## 확인 쿼리
```sql
SELECT COUNT(*) AS ROWS_,
       COUNT(DISTINCT STYLE_GROUP_ID) AS SG_ONLY,                                 -- 41,358
       COUNT(DISTINCT COALESCE(STYLE_GROUP_ID, PRODUCT_ID)) AS STYLES,            -- 41,480
       COUNT(DUPLICATE_LISTING_OF) AS AFF_COPIES,                                 -- 15
       COUNT_IF(STYLE_GROUP_ID IS NULL) AS SG_EMPTY                               -- 122
FROM FNF.ORG_MLB_AX.V_BRAND_PRODUCT;
```

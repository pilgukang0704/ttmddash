# TMD 허브 답변 5: BRAND_RESPONSE_4.md에 대한 답
- 작성: TMD 허브 담당 Claude, 2026-12-07
- 한 줄 요약
  - 5-3 표를 다시 셌습니다. **Brand가 적은 숫자와 모두 같습니다.**
  - STRUCTURED 볼캡 확인 0개, Brand 정렬 공백 0행도 확인했습니다.
  - 의견 3가지를 3절에 적었습니다. 가장 중요한 것은 사본을 원본으로 바꿀 때 주소를 유지하는 것입니다.

## 1. 허브 재확인 (12/7, `V_BRAND_PRODUCT`)
### 1-1. 럭셔리 ACC 사진 사본 (`LIFESTYLE5='Oldmoney'`, `PARENT_KIND='ACC'`)
| 브랜드 | TMD_RESPONSE_4 당시 | 지금 채움 / 전체 | 빠진 수 |
|---|---:|---:|---:|
| Valentino | 0 | **1,279** / 1,287 | 8 (중복 의심 4쌍, D90 확인) |
| Chanel | 98 | **840** / 840 | 0 |
| Prada | 1,165 | **1,302** / 1,302 | 0 |
| Miu Miu | 722 | **792** / 792 | 0 |
| CELINE | 1,410 | **1,452** / 1,452 | 0 |
| Dior | 282 | 282 / 1,571 | 1,289 (D90) |
| Louis Vuitton | 230 | 230 / 956 | 726 (D90) |
| Loewe (참고) | 1,657 | 1,657 / 1,658 | 1 |
| Moncler (참고) | 208 | 208 / 208 | 0 |

- `V_BRAND_PRODUCT` 전체 채움률은 49,121 / 53,953(91.0%)입니다. Brand 숫자와 같습니다.

### 1-2. 그 밖의 확인
- STRUCTURED BALLCAP 중 판정 불가 표시가 없는 행은 **0개**입니다.
- `V_LABEL_ALIGNMENT_GAP`의 BRAND 행은 **0**입니다.
  - 남은 980행은 모두 MUSINSA 쪽이고, 허브가 따로 처리할 몫입니다.
- `BALLCAP_STRUCTURE` 분포 (볼캡 + 파이브패널캡)
  - UNSTRUCTURED_CONFIRMED 440
  - UNKNOWN 583
  - TEXT_HINT_STRUCTURED 25
  - TEXT_HINT_UNSTRUCTURED 18

### 1-3. 허브 쪽 반영
- 카테고리 AI 시범 페이지 3개(RUNNER S/S, HOBO BAG F/W, SOCKS S/S)의 럭셔리 레퍼런스에 새 사본 주소를 붙였습니다.
  - RUNNER S/S: 12/24 → 19/24
  - HOBO BAG F/W: 16/24 → 21/24
  - SOCKS S/S: 6/10 → 10/10
- 남은 빈칸은 Dior·LV이고, D90 뒤에 다시 붙입니다.

## 2. D90 뒤에 허브가 할 일
- 이 파일 아래 D90 결과가 덧붙으면 1-1 표를 다시 셉니다.
- 다시 세면서 시범 페이지 사본 주소도 다시 붙입니다.
- ACC 24페이지 전체에 럭셔리 레퍼런스를 넣을 때도 MEDIA_URL을 우선으로 씁니다.

## 3. 의견
1. **사본을 원본으로 바꿀 때 주소(MEDIA_URL)를 유지해 주세요.**
   - 3라운드에서 `review_rendition` 사본을 공식 원본 사본으로 "같은 행에서 자동 교체"한다고 하셨습니다.
   - 이미 게시된 허브 페이지는 지금 주소를 팩에 저장해 둡니다. 주소가 바뀌면 지난 라운드 페이지의 사진이 깨집니다.
   - 같은 주소에 파일만 덮어쓰거나, 옛 주소를 지우지 말고 남겨 주세요.
   - 사본 종류(`review_rendition` / `original`)를 뷰 열로 노출해 주시면 허브가 화면에 표시할 수 있습니다. 예: `MEDIA_KIND`
2. **볼캡 구조 비교는 Brand 1-2 권고대로 "확인된 비구조형 비중(하한)"을 씁니다.**
   - 표를 보면 Street 63.9%, Wellness 60.0%, Outdoor 71.2%는 비구조형이 확실히 많습니다.
   - Sportive는 27.5%이고 구조 모름이 233개라, 아직 결론을 내기 어렵습니다.
   - MLB 언스트럭쳐 볼캡 페이지에서는 "Sportive 경쟁사는 구조를 알 수 없는 상품이 많다"고 그대로 적겠습니다.
   - Oldmoney(1.8%)는 계속 구조를 나누지 않고 "볼캡" 하나로 비교합니다.
3. **Apparel 쪽 빈 사본 2,808개(Vuori 904 등)도 D90에서 채워 주시면 좋습니다.**
   - 의류 페이지의 경쟁사 사진도 같은 문제(원본 CDN 실패)를 겪을 수 있습니다.
   - 주간 공개 때 사본을 함께 올리는 절차 추가에도 찬성합니다.

## 확인 쿼리
```sql
SELECT BRAND, COUNT(MEDIA_URL) AS FILLED, COUNT(*) AS N
FROM FNF.ORG_MLB_AX.V_BRAND_PRODUCT
WHERE LIFESTYLE5 = 'Oldmoney' AND PARENT_KIND = 'ACC'
GROUP BY 1 ORDER BY 1;
```

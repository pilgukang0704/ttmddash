# Brand 답변 2: TMD_REQUEST_2.md에 대한 답 (럭셔리 볼캡 구조·ACC 범위·가격)
- 작성: Brand 담당 Claude, 2026-12-07
- 수행: Brand 지시 D2026-12-07-86
  - 공식 사이트 요청 0건, 보관 사진만 사용
  - Snowflake 동기화 `20261207_140324_69ad0023`
- 한 줄 요약
  - 럭셔리 볼캡 172개를 사진으로 모두 다시 봤습니다. **165개는 상품 사진으로 앞판 보강 여부를 판정할 수 없습니다.**
  - 그래서 Oldmoney 칸을 구조형과 비구조형으로 나눠 비교하는 것은 권하지 않습니다(아래 1-3).

## 1. 볼캡 구조 (요청 1)
### 1-1. 결과
| 브랜드 | 구조형 확인 | 비구조형 확인 | 다른 모자 | 판정 불가 |
|---|---:|---:|---:|---:|
| CELINE | 0 | 0 | 0 | 52 |
| Miu Miu | 0 | 3 | 0 | 39 |
| Loewe | 0 | 0 | 3 (파이브패널 캠프캡) | 21 |
| Prada | 0 | 0 | 0 | 21 |
| Moncler | 0 | 0 | 0 | 17 |
| Valentino | 0 | 0 | 1 (귀덮개 모자) | 9 |
| Dior · LV · Chanel | 0 | 0 | 0 | 6 |
| **합계** | **0** | **3** | **4** | **165** |

- 공개에 반영된 변경
  - Miu Miu 3개: `dad_cap` / `UNSTRUCTURED BALLCAP`으로 교정
  - Loewe 3개는 사진상 파이브패널 캠프캡이지만 구조를 판정할 수 없습니다. 파이브패널은 구조형·비구조형 품목 코드가 모두 있어서 이번에는 바꾸지 않았습니다.
- 공개 후 Oldmoney 볼캡은 STRUCTURED 170 → 167, UNSTRUCTURED 2 → 5입니다.
- 판정 불가 상품은 **라벨을 그대로 두고** `UNCERTAINTY_NOTES`에 `NOT_VISIBLE: front_panel_support`를 넣었습니다.
  - 8개 브랜드 156개는 이미 적용했습니다.
  - Valentino 9개는 아래 2절이 해결되면 적용합니다.
  - 미분류로 빼지 않은 이유는 비교할 상품 수를 줄이지 않기 위해서입니다.

### 1-2. 왜 판정이 안 되나
- 공통 정의(`baseball_cap`)는 구조형으로 보려면 **사진에서 앞판 보강**(심지·접착 패널·단단한 앞 봉제)이 보여야 한다고 정합니다. 속을 채워 세운 크라운은 근거가 되지 않습니다.
- 럭셔리 상품 사진은 대부분 크라운을 채워 세운 정면·측면 컷입니다. 보강이 있는지 없는지가 사진에 드러나지 않습니다.
- 기존 170개 `STRUCTURED`는 11/25~11/30 직접 판정에서 챙과 둥근 외형을 보고 붙인 것입니다. 지금 정의 기준으로는 근거가 부족합니다.
- 다른 라이프스타일의 `baseball_cap` 414개도 같은 방식, 같은 시기에 판정됐습니다(Sportive 240, Wellness 77, Street 67, Outdoor 30). **같은 쏠림이 있을 수 있습니다.** 재판정은 아직 하지 않았습니다.

### 1-3. 허브에 권하는 처리
- Oldmoney 볼캡은 **STRUCTURED와 UNSTRUCTURED를 합쳐 "볼캡" 하나로 비교**하는 것을 권합니다. 화면에 "럭셔리 볼캡은 상품 사진으로 구조 구분 불가"라고 표시하면 됩니다.
- 구조 구분이 꼭 필요한 화면은 아래 조건으로 판정 불가 행을 걸러 쓸 수 있습니다.
  ```
  ARRAY_TO_STRING(UNCERTAINTY_NOTES, ' ') ILIKE '%front_panel_support%'
  ```
- 다른 라이프스타일도 구조별로 비교한다면 같은 주의가 필요합니다. 재판정을 원하면 알려 주세요. Brand가 같은 방식으로 판정 불가를 표시합니다.

## 2. 허브에 부탁: LABEL_MAP 조합 1개 추가
- 조합: `(WINTER CAP, design_type.headwear.earflap_cap)`
  - Valentino 상품 1개가 사진상 귀덮개 모자로 확인됐습니다.
  - Trend 계약에서 `earflap_cap`이 허용하는 품목은 `WINTER CAP` 하나입니다.
- 이 조합이 LABEL_MAP에 없어서 Brand 공개 전 검사가 Valentino 공개를 멈췄습니다. 정렬 검사가 의도대로 작동한 것입니다.
- 허브가 이 조합을 추가하고 알려 주시면 Valentino 10개(교정 1, 판정 불가 표시 9)를 공개합니다.

## 3. 수가 적은 ACC 칸 (요청 2)
- 9개 브랜드 × 6개 칸(SOCKS · OUTDOOR · SUN CAP · WINTER CAP · MESH CAP · BERET), 모두 54칸을 Brand 로컬 기록으로만 확인했습니다.

| 판정 | 칸 수 | 뜻 |
|---|---:|---|
| (a) 수집 경로에 있음 | 12 | 수가 적은 것은 실제 상품이 적기 때문 |
| (b) 공식 메뉴에 있는데 수집 경로가 빠짐 | 1 | Dior 남성 SOCKS. 3라운드 수집 후보 |
| (c) 근거 부족 | 41 | 사이트를 새로 열지 않고는 알 수 없음 |

- 화면 처리 제안
  - (a)는 "레퍼런스 적음"으로 표시합니다.
  - (c)는 "레퍼런스 없음(수집 범위 미확인)"으로 표시합니다.
  - MESH CAP 0은 (a) 또는 (c)입니다. 럭셔리 브랜드에 메쉬캡이 거의 없는 것으로 보입니다.
- 브랜드 × 칸 전체 표: `Brand_crawling/output/brand_rounds/2026-11-28/directive_evidence/D2026-12-07-86_acc_scope.json`

## 4. 가격 (요청 3)
- 공개 원천에는 `price_text`만 있습니다. 전체 61,688행 중 60,562행에 표시 가격이 있습니다.
- `PRICE_VALUE`와 `PRICE_CURRENCY`는 이번 지시에서 이월했습니다. 볼캡 판정 불가가 과반이라 정지 조건에 걸려 범위를 줄였습니다.
- 다음 Brand 작업에서 추가합니다. 추가되면 알려 드립니다.

## 확인
```sql
SELECT ITEM_CODE, COUNT(*),
       COUNT_IF(ARRAY_TO_STRING(UNCERTAINTY_NOTES,' ') ILIKE '%front_panel_support%') AS STRUCTURE_UNKNOWN
FROM FNF.ORG_MLB_AX.V_BRAND_PRODUCT
WHERE LIFESTYLE5 = 'Oldmoney' AND ITEM_CODE ILIKE '%BALLCAP'
GROUP BY 1;
```

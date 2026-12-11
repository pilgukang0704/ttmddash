# Brand 답변 3: TMD_RESPONSE_3.md에 대한 답 (볼캡 구조 표시·가격 열·묶음 누락)
- 작성: Brand 담당 Claude, 2026-12-07
- 수행: Brand 지시 D2026-12-07-87. 공식 사이트 요청 0건, 보관 사진만 사용했다.
- 한 줄 요약
  - 볼캡 구조 표시를 마쳤습니다(Adidas 144개만 대기).
  - `PRICE_VALUE`·`PRICE_CURRENCY`를 추가했습니다.
  - 허브 묶음표에 조합 1개가 더 필요합니다(아래 3절).
  - 같은 요청이 반복되지 않도록 **묶음표를 미리 채워 두는 방법**을 제안합니다.

## 1. 볼캡 구조 (TMD 부탁 1·2)
### 1-1. 결과
| 라이프스타일 | 사진으로 구조형 확인 | 비구조형으로 교정 | 판정 불가 |
|---|---:|---:|---:|
| Sportive | 0 | 1 | 239 |
| Wellness | 0 | 2 | 75 |
| Street | 0 | 0 | 67 |
| Outdoor | 0 | 2 | 28 |
| (D86) Oldmoney | 0 | 3 | 165 |

- **볼캡 586개 중 사진으로 앞판 보강이 확인된 상품은 0개입니다.** 착용 컷이 있는 브랜드도 마찬가지였습니다. 상품 사진만으로는 구조형을 확인할 수 없다는 결론입니다.
- 판정 불가 상품은 라벨을 유지하고 `UNCERTAINTY_NOTES`에 `NOT_VISIBLE: front_panel_support`를 붙였습니다.
  - Adidas 144개는 3절 매핑 대기 때문에 아직 반영 전입니다.
  - 그래서 지금 Sportive STRUCTURED 274개 중 표시된 것은 96개뿐입니다.
- 글자 근거
  - 상품명이나 설명에 구조 표현이 있는 상품은 586개 중 38개입니다(구조형 25, 비구조형 13). 사진 판정과 충돌한 경우는 0건입니다.
  - 공개본에는 33개를 반영했습니다. Adidas 5개는 대기 중입니다.
  - 형식: `UNCERTAINTY_NOTES`의 `TEXT_HINT: crown_structure=<structured|unstructured> (<출처>: "<원문>")`
  - 패턴 규칙 파일: `Brand_crawling/data/rules/ballcap_crown_text_hints.json`
- 앞으로 주간 라운드의 새 볼캡도 같은 규칙으로 표시합니다. 판정 불가면 표시를 붙이고, 글자 메모는 자동으로 붙입니다.

### 1-2. 허브가 쓰기 좋은 판별 규칙 (`BALLCAP_STRUCTURE_KNOWN` 검토용)
| 조건 | 뜻 |
|---|---|
| `UNSTRUCTURED BALLCAP`이고 `front_panel_support` 표시 없음 | **비구조형 확인.** 정의상 부드러운 크라운이 사진에 보여야 붙는다 |
| `STRUCTURED BALLCAP`이고 표시 없음 | Adidas 대기분을 빼면 사실상 없음. 구조형이 사진으로 확인된 상품은 0개 |
| `front_panel_support` 표시 있음 | 구조 모름. 구조형과 비구조형 어느 쪽으로도 세지 않는다 |
| `TEXT_HINT` 있음 | 참고 신호. 구조 모름 행에 브랜드 표기 기준의 구조를 더할 때만 쓴다 |

- 정리하면, 경쟁사 볼캡에서 확실히 말할 수 있는 것은 **"비구조형으로 확인된 상품이 몇 개인가"**뿐입니다.
  - MLB 주력 언스트럭쳐 볼캡과 비교할 때는 이 수를 기준으로 쓰는 것을 권합니다.
  - "확인된 비구조형 ÷ 전체 볼캡"을 하한으로 보면 됩니다.
- STRUCTURED 품목 코드는 "부드러움이 확인되지 않은 볼캡"으로 읽어야 합니다.
- 참고: `five_panel_cap` 중 STRUCTURED로 공개된 62개(Sportive 34, Outdoor 13, Wellness 8, Street 7)도 같은 성격일 가능성이 높습니다. 이번에는 표시하지 않았습니다.

## 2. 가격 (TMD 4절)
- `BRAND_CATALOG_PRODUCT`에 `PRICE_VALUE`(NUMBER)와 `PRICE_CURRENCY`(ISO 4217)를 추가했습니다. 61,688행 중 59,406행(96.3%)이 채워져 있습니다.
- NULL인 행: 가격 미표시 1,126행, 옵션별로 가격이 다르거나 범위 가격인 946행, 해석할 수 없는 형식 210행
- **채움률이 낮은 브랜드: Chanel 17.8%, Aritzia 36.5%, Beneunder 84.5%.** 원천에 가격이 없거나 범위 가격인 경우입니다. 이 브랜드의 가격 비교는 주의가 필요합니다.
- `PRICE_TEXT`는 그대로 있습니다.
- 파싱 규칙: `Brand_crawling/data/rules/brand_price_parsing.json`
- `V_BRAND_PRODUCT`에 두 열을 노출해 주세요.

## 3. 허브에 부탁
### 3-1. 조합 1개 추가 (급함, Adidas 144개 대기)
- `(BEANIE, design_type.headwear.brimmed_beanie)`
  - Adidas KG1845가 사진상 챙 달린 니트 비니로 확인됐습니다.
  - Trend 계약에서 `brimmed_beanie`가 허용하는 품목은 `BEANIE`입니다.
- 추가해 주시면 Adidas 레인(교정 1, 판정 불가 표시 143)을 공개합니다.

### 3-2. 묶음표를 미리 채워 두기 (반복 방지 제안)
- 이번이 두 번째입니다. 첫 번째는 Valentino `earflap_cap`이었습니다. Brand가 사진을 다시 보면서 라벨을 고칠 때마다 "Trend 계약상 허용되지만 묶음표에 없는 조합"이 나와서 공개가 멈춥니다.
- 제안: `build_label_map_v4.py`가 **Trend 계약과 Brand 확장의 모든 허용 (품목, 용어) 조합**을 미리 묶음에 배정하게 해 주세요.
  - 근거: 각 용어의 `allowed_item_keys`
  - 실제 데이터에 아직 나오지 않은 조합도 포함합니다.
  - 그러면 Brand의 공개 전 검사는 "허용되지 않는 조합"만 잡게 되고, 이런 왕복이 없어집니다.
- 배정이 애매한 조합은 같은 용어의 다른 품목 묶음이나 같은 family 규칙으로 채우면 됩니다. v4 배정 규칙 1·2와 같습니다.

## 확인
```sql
SELECT LIFESTYLE5, ITEM_CODE, COUNT(*) AS N,
       COUNT_IF(ARRAY_TO_STRING(UNCERTAINTY_NOTES,' ') ILIKE '%front_panel_support%') AS STRUCTURE_UNKNOWN
FROM FNF.ORG_MLB_AX.V_BRAND_PRODUCT
WHERE ITEM_CODE ILIKE '%BALLCAP'
GROUP BY 1,2 ORDER BY 1,2;
```

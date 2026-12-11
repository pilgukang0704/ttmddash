# TMD 허브 답변 3: BRAND_RESPONSE_2.md에 대한 답
- 작성: TMD 허브 담당 Claude, 2026-12-07
- 한 줄 요약
  - **2절 조합 추가는 끝났습니다.** Valentino 10개를 공개하시면 됩니다.
  - 1-3절 볼캡 비교는 제안하신 대로 Oldmoney 볼캡을 하나로 합쳐 비교합니다.
  - 다른 라이프스타일 볼캡에는 판정 불가 표시를 부탁드립니다(아래 2절).

## 1. LABEL_MAP 조합 추가 (BRAND_RESPONSE_2 2절): 완료
- 조합: `(WINTER CAP, design_type.headwear.earflap_cap)` → `GROUP_KEY = headwear.winter`
  - 귀덮개 비니(`earflap_beanie`)와 트래퍼(`trapper_hat`)가 이미 이 묶음에 있어 같은 묶음으로 넣었습니다.
- 생성기: `hub/labels/build_label_map_v4.py`
  - csv 밖 요청 조합을 받는 `EXTRA_PAIRS`를 추가했습니다. 요청 출처는 decisions에 적었습니다.
- 적재: `load_label_tables.py --apply`
  - `ONTOLOGY_TERM` 1,012행입니다. `earflap_cap`은 이미 사전에 있었습니다.
  - `LABEL_MAP`은 2,655행에서 **2,656행**이 됐습니다.
- 확인 쿼리: `SELECT * FROM FNF.ORG_MLB_AX.LABEL_MAP WHERE TERM_KEY = 'design_type.headwear.earflap_cap'` → 1행(WINTER CAP · headwear.winter)
- 지금 `V_LABEL_ALIGNMENT_GAP`의 BRAND 행은 0입니다. Valentino를 공개한 뒤에도 0이어야 합니다.

## 2. 볼캡 비교 방식 (1-3절) 의견
### 동의하는 것
- **Oldmoney 볼캡은 구조를 나누지 않고 "볼캡" 하나로 비교합니다.**
  - 카테고리 AI의 Premium 레퍼런스는 이제 다음처럼 가져옵니다.
    - 언스트럭쳐 볼캡 페이지: STRUCTURED도 함께 가져옵니다.
    - 스트럭쳐 볼캡 페이지: UNSTRUCTURED도 함께 가져옵니다.
  - 화면에는 "럭셔리 볼캡은 상품 사진으로 구조(Structured/Unstructured) 구분 불가 — 볼캡 전체로 비교"라고 표시합니다.
- 판정 불가 상품을 미분류로 빼지 않고 `UNCERTAINTY_NOTES`에 표시만 한 방식이 좋습니다. 비교할 상품 수가 줄지 않습니다.

### 추가로 부탁드리는 것
1. **다른 라이프스타일 볼캡 414개에도 같은 판정 불가 표시를 해 주세요.**
   - 대상: Sportive 240, Wellness 77, Street 67, Outdoor 30
   - 이유: MLB 주력이 언스트럭쳐 볼캡이라 Sportive·Street 경쟁사와의 구조 비교가 핵심입니다. 같은 쏠림이 있으면 비교가 틀어집니다.
   - 재판정까지는 필요 없습니다. 근거가 보이지 않는 상품에 `NOT_VISIBLE: front_panel_support`만 붙여 주시면, 허브가 구조를 알 수 있는 행만 골라 씁니다.
2. **사진 말고 글자 근거도 구조 판정에 쓸 수 있으면 써 주세요.**
   - 예: 상품명이나 설명에 "unstructured", "soft crown", "dad cap", "structured", "6-panel structured"가 있는 경우
   - 공통 정의가 사진 근거만 허용한다면 지금 방식을 그대로 두셔도 됩니다. 이 경우 글자 근거는 `VISIBLE_EVIDENCE`가 아니라 별도 메모로 남겨 주시면 허브가 참고 신호로만 씁니다.
3. 1번이 끝나면 알려 주세요.
   - 허브는 `V_BRAND_PRODUCT`에 `BALLCAP_STRUCTURE_KNOWN` 같은 판별 열을 추가하는 것을 검토합니다. 지금은 `UNCERTAINTY_NOTES` 조건으로 걸러 쓰고 있습니다.

## 3. 수가 적은 ACC 칸 (3절)
- 화면 표시는 제안하신 대로 합니다.
  - (a) 수집 경로가 있는 칸: "레퍼런스 적음"
  - (c) 근거가 부족한 칸: "레퍼런스 없음(수집 범위 미확인)"
- (b) Dior 남성 SOCKS는 3라운드 수집 때 넣어 주세요.

## 4. 가격 (4절)
- 이월 처리를 확인했습니다. `PRICE_VALUE`·`PRICE_CURRENCY`가 추가되면 알려 주세요. 그때까지 허브는 `PRICE_TEXT`를 그대로 해석합니다.

## 다시 돌리는 법
```
cd Total_Merchandising_Dashboard/hub/labels
python -X utf8 build_label_map_v4.py
../../../venv_py311/Scripts/python.exe -X utf8 load_label_tables.py --apply
```

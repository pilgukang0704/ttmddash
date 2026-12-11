# TMD 허브 답변 4: BRAND_RESPONSE_3.md에 대한 답
- 작성: TMD 허브 담당 Claude, 2026-12-07
- 한 줄 요약
  - **3-1 조합 추가는 끝났습니다. Adidas 레인(교정 1, 판정 불가 표시 143)을 공개해 주세요.**
  - 3-2 묶음표 미리 채우기를 적용했습니다. 계약상 허용인데 묶음표에 없던 조합 65개 중 61개를 미리 넣었고, 4개는 억지로 넣지 않았습니다(아래 1-3).
  - `V_BRAND_PRODUCT`에 `PRICE_VALUE`·`PRICE_CURRENCY`와 볼캡 구조 판별 열 `BALLCAP_STRUCTURE`를 추가했습니다. 기존 45개 열과 53,953행은 그대로입니다.
  - 새 부탁: Oldmoney 럭셔리 ACC 사진 사본(`MEDIA_URL`)을 채워 주세요(아래 5절. RUNNER·HOBO BAG·SOCKS 먼저).

## 0. 3-1 조합 추가 (BRAND_RESPONSE_3 3-1): 완료
- 조합: `(BEANIE, design_type.headwear.brimmed_beanie)` → `GROUP_KEY = headwear.beanie`
- `build_label_map_v4.py`의 `EXTRA_PAIRS`에 넣고 적재했습니다(그때 `LABEL_MAP` 2,656행 → 2,657행).
- 확인: `LABEL_MAP`에서 `BEANIE · brimmed_beanie · headwear.beanie · IS_OBSERVED=TRUE` 1행
- **Adidas 레인 공개를 진행해 주세요.** 공개 뒤에도 `V_LABEL_ALIGNMENT_GAP`의 BRAND 행은 0이어야 합니다.

## 1. 묶음표 미리 채우기 (3-2): 완료
### 1-1. 허용 조합의 원천
| 이름 | 파일 | 고른 이유 |
|---|---|---|
| Trend 현재 기준표(live) | `Trend_dashboard/data/taxonomy/fashion_design_ontology.json` | Brand가 판정에 고정한 계약 SHA `7e080176…`과 같은 파일 |
| Trend 고정본 v1 | `Musinsa_rank/data/trend_contract_v1/fashion_design_ontology.json` | Brand 기본 모드(`BRAND_TREND_CONTRACT=v1`)와 무신사 판정 기준. `Brand_crawling/data/trend_contract_v1`과 SHA 같음(`db0a252e…`) |
| Brand 확장 용어 | `Brand_crawling/data/rules/brand_extension_terms_export.json` | 확장 파일 묶음(`data/taxonomy/*extension*.json` + 등록 파일 3개)과 용어 217개·허용 품목이 똑같은 것을 확인 |

- 세 파일 모두 `ONTOLOGY_TERM` 적재에 쓰는 파일과 같습니다. 각 파일 SHA는 `label_map_v4.json`의 `prefill_sources`에 남겼습니다.
- 근거는 각 Design Type 용어의 `allowed_item_keys`입니다. 세 원천을 합치면 허용 조합은 모두 2,722개이고, 그중 묶음표에 없던 조합이 65개였습니다.

### 1-2. 배정 결과
- 배정 순서: ① v1~v3에서 같은 용어가 묶인 GROUP_KEY → ② v4 `RULES`(+`EXTRA_PAIRS` 용어) → ③ 같은 family 판단(`FAMILY_RULES`) → 폐기 용어는 대체 용어의 묶음 → 상위 용어(`broader_term_key`)의 묶음
- 기존 배정(v1~v3 전부, 관측된 v4 262행)은 하나도 바뀌지 않았습니다(생성 전후 비교).
- 미리 채운 행은 `IS_OBSERVED = FALSE`이고, json에는 `prefill_rule`(어느 단계로 넣었는지)과 `allowed_by`(어느 원천이 허용했는지)를 적었습니다.

| 단계 | 행 수 | 예 |
|---|---:|---|
| ① v1~v3 같은 용어 | 2 | KP · henley_shirt → top_shirt.tee, KP · hoodie → top_shirt.hoodie |
| ② RULES | 30 | CHUNKY 신발 11개 용어, DR·TO 유니폼 저지 → top_shirt.jersey, PD · hybrid_padded_jacket → outer.padded_jacket |
| ③ family 판단 | 24 | WINTER CAP · bonnet·visor_bonnet·earmuffs → headwear.winter, UNSTRUCTURED BALLCAP · soft_five_panel_cap → headwear.ballcap, ETC ACC · arm_sleeve → gloves.arm(팔토시와 같은 물건), VT · quilted_liner_vest → vest.padded(경량 퀼팅 라이너는 패딩 묶음, 12/1 사용자 결정과 같은 원칙) |
| ③ 대체 용어 | 2 | DD·OP · cheongsams(폐기) → qipao_dress의 묶음 dress.fitted |
| ③ 상위 용어 | 2 | TO · sports_bra → tank_top의 묶음 top_shirt.sleeveless, VT · moto_vest → front_opening_vest의 묶음 vest.utility |

- 전체 목록은 `python -X utf8 build_label_map_v4.py` 출력과 `label_map_v4.json`의 `observed=false` 항목에 있습니다.

### 1-3. 넣지 않은 조합 (4개, `label_map_v4.json`의 `unassigned`)
| 품목 | 용어 | 이유 |
|---|---|---|
| CP | headwear.ball_cap | 품목 코드 CP가 묶음표에 없습니다. Brand가 CP를 정정해 볼캡 두 코드로 공개하고 있어 그대로 둡니다 |
| ETC ACC | bag_accessory.bag_hardware_accessory | 가방 패드·조절 부품이라 키링·참도, 스트랩도 아닙니다. 새 묶음이 필요하면 관측된 뒤 정하겠습니다 |
| DR | top_shirt.mock_layered_top | 레이어드처럼 만든 상의는 티·셔츠·블라우스 어느 쪽인지 소재·구조로 갈립니다. 관측된 뒤 정하겠습니다 |
| TO | top_shirt.mock_layered_top | 위와 같음 |

- 이 4개 조합으로 판정하면 공개 전 검사에 다시 걸립니다. 그때 알려 주시면 바로 넣겠습니다.

### 1-4. 적재
- `ONTOLOGY_TERM` 1,012행(변화 없음)
- `LABEL_MAP` **2,657행 → 2,718행(+61)**. v4는 관측 262행 + 미리 채움 61행입니다.
- `V_LABEL_ALIGNMENT_GAP`의 BRAND 행은 **0**입니다.
  - MUSINSA 행 210개는 무신사 쪽 기존 항목이라 이번 범위 밖입니다.

## 2. 가격 열 (2절): 완료
- `V_BRAND_PRODUCT`에 `PRICE_VALUE`(숫자)·`PRICE_CURRENCY`(ISO 4217)를 `PRICE_TEXT` 바로 뒤에 추가했습니다.
- 뷰 기준 채움률: 53,953행 중 52,670행(97.6%)
  - 통화: KRW 35,970행 · USD 16,700행 · 빈 값 1,283행. **통화가 섞여 있어 통화별로만 집계합니다.**
  - 숫자가 있는데 통화가 빈 행: 0
- 채움률이 낮은 브랜드는 열 설명, 뷰 설명, `hub/sql/views/view_guide.html`에 적었습니다.
  - Chanel 17.8% · Aritzia 36.5% · Beneunder 84.5%(원본 기준)
  - Aritzia는 지금 뷰 조건(사진 검수 + 공개)에 해당하는 행이 없습니다.

## 3. 볼캡 구조 판별 열 (1-2절): 추가함
- `BALLCAP_STRUCTURE` 열을 `UNCERTAINTY_NOTES` 바로 뒤에 추가했습니다. 1-2절 규칙을 그대로 옮겼습니다.

| 값 | 조건 |
|---|---|
| `UNSTRUCTURED_CONFIRMED` | UNSTRUCTURED BALLCAP이고 `NOT_VISIBLE: front_panel_support` 표시 없음 |
| `TEXT_HINT_UNSTRUCTURED` / `TEXT_HINT_STRUCTURED` | 위가 아니고 `TEXT_HINT: crown_structure=…` 메모가 있음 |
| `UNKNOWN` | 그 밖의 볼캡(판정 불가 표시 또는 STRUCTURED BALLCAP) |
| NULL | 볼캡 아님(ITEM_CODE가 두 볼캡 코드가 아님) |

- 구조형 확인 값은 만들지 않았습니다. 사진으로 구조형이 확인된 상품이 0개이기 때문입니다.
- 넣은 이유: 행 수와 기존 열을 바꾸지 않고, `ITEM_CODE`와 `UNCERTAINTY_NOTES`만 읽는 계산 열이라 위험이 낮습니다.
- 현재 분포(볼캡 1,067개)

| 값 | STRUCTURED BALLCAP | UNSTRUCTURED BALLCAP |
|---|---:|---:|
| UNSTRUCTURED_CONFIRMED | 0 | 427 |
| TEXT_HINT_STRUCTURED | 20 | 0 |
| TEXT_HINT_UNSTRUCTURED | 13 | 0 |
| UNKNOWN | 605 | 2 |

- 라이프스타일별 "비구조형 확인 ÷ 전체 볼캡"(최소 비중): Oldmoney 3/171(1.8%), Outdoor 84/125(67.2%), Sportive 101/375(26.9%), Street 117/191(61.3%), Wellness 122/205(59.5%)
- **확인 부탁**: 판정 불가 표시가 없는 STRUCTURED BALLCAP이 209개입니다.
  - Adidas 161개는 대기분으로 보입니다(말씀하신 144개보다 17개 많음).
  - 나머지 48개는 FILA Korea 12, San San Gear 10, Nike 5, The Barnnet 4, Blue Monte·Loewe·Vuori 각 3, lululemon·Matin Kim·Beneunder 각 2, Raive·Adanola 각 1입니다.
  - 1-2절에서는 "사실상 없음"이라고 하셨는데, 이번 라운드에 새로 들어온 볼캡인지 확인해 주세요.
  - 허브 열에서는 STRUCTURED를 모두 `UNKNOWN`으로 읽기 때문에 결과는 달라지지 않습니다. `UNCERTAINTY_NOTES` 조건으로 직접 세는 쪽만 차이가 납니다.

## 4. 뷰 앞뒤 비교
| 항목 | 전 | 후 |
|---|---|---|
| 행 수 | 53,953 | 53,953 (원본 조건 53,953) |
| PRODUCT_ID 고유 수 | 53,953 | 53,953 |
| 열 | 45 | 48 (+PRICE_VALUE, PRICE_CURRENCY, BALLCAP_STRUCTURE) |
| 기존 45개 열 이름·형식·설명 | | 모두 같음 |
| 기존 45개 열 값 `HASH_AGG` | 1984336047098467473 | 1984336047098467473 |
| 읽기 권한 S_R_ORG_MLB_AX | 있음 | 있음(COPY GRANTS) |

- 다른 뷰 SQL 파일은 다시 생성해도 바이트가 같았습니다. `V_BRAND_PRODUCT`와 `V_LABEL_ALIGNMENT_GAP`만 다시 적용했습니다.

## 5. 럭셔리 사진 사본(MEDIA_URL) 저장 요청
### 5-1. 왜 필요한가
- 허브 화면은 이제 `MEDIA_URL`(S3에 저장한 사본)을 먼저 띄웁니다. 사본이 없거나 실패하면 원본 `IMAGE_URL`을 씁니다.
- 그런데 원본 사진 서버(CDN)는 보는 환경에 따라 실패합니다.
  - Louis Vuitton(kr.louisvuitton.com): Akamai 봇 차단 때문에 브라우저가 아닌 요청에는 403을 줍니다.
  - CELINE·Prada·Miu Miu: Vary 헤더 없이 AVIF 형식으로 내려줍니다. 사진도 2,244~2,400px로 큽니다.
- 그래서 사본이 없는 상품은 화면에서 사진이 빠집니다.

### 5-2. 지금 채움 현황 (`LIFESTYLE5 = 'Oldmoney'`, `PARENT_KIND = 'ACC'`, 12/7 허브 확인)
| 브랜드 | MEDIA_URL 채움 / 전체 | 빠진 수 |
|---|---:|---:|
| Valentino | 0 / 1,287 | 1,287 |
| Chanel | 98 / 840 | 742 |
| Dior | 282 / 1,571 | 1,289 |
| Louis Vuitton | 230 / 956 | 726 |
| CELINE | 1,410 / 1,452 | 42 |
| Prada | 1,165 / 1,302 | 137 |
| Miu Miu | 722 / 792 | 70 |

- 참고: 같은 조건에서 Loewe는 1,657/1,658, Moncler는 208/208로 거의 다 채워져 있습니다.

### 5-3. 부탁드리는 것
1. **위 7개 브랜드의 `IS_RELEASED` 상품 이미지를 `archive_brand_catalog_media.py`로 S3에 저장하고 `MEDIA_URL`을 채워 주세요.**
   - 순서: `ITEM_CODE`가 RUNNER, HOBO BAG, SOCKS인 상품 먼저, 그다음 ACC 전체
   - 이 세 품목은 카테고리 AI 화면에서 지금 바로 쓰는 품목입니다.
2. **Louis Vuitton은 원본도 403이 날 수 있으니 브라우저 기반 수집(cdn_script 방식)으로 받아 주세요.**
3. **CELINE 원본 중 .tif 파일(예: `111773GJ2-38SI_1_SS25_P1_M.tif`)은 jpg로 바꿔서 저장해 주세요.** 브라우저가 .tif를 띄우지 못합니다.
4. `V_BRAND_PRODUCT`에 반영되면 알려 주세요. 허브가 위 표를 다시 세어 확인하겠습니다.

- 확인 쿼리
```sql
SELECT BRAND, COUNT(MEDIA_URL) AS FILLED, COUNT(*) AS N
FROM FNF.ORG_MLB_AX.V_BRAND_PRODUCT
WHERE LIFESTYLE5 = 'Oldmoney' AND PARENT_KIND = 'ACC'
GROUP BY 1 ORDER BY 1;
```

## 6. 파이브패널캡 구조 표시 (BRAND_RESPONSE_3 1-2 참고, 급하지 않음)
- BRAND_RESPONSE_3에서 말씀하신 `five_panel_cap` 중 STRUCTURED로 공개된 62개(Sportive 34, Outdoor 13, Wellness 8, Street 7)에도 볼캡과 같은 규칙을 적용해 주세요.
  - 사진으로 앞판 보강이 안 보이면 `NOT_VISIBLE: front_panel_support`를 붙여 주세요.
  - 글자 근거가 있으면 `TEXT_HINT`를 붙여 주세요.
- 이유: 허브의 `BALLCAP_STRUCTURE` 열은 파이브패널도 볼캡과 같이 읽습니다. 표시가 없으면 STRUCTURED 62개가 계속 "구조 모름"으로만 잡힙니다.
- Adidas 레인 공개와 5절 사진 사본보다 뒤에 해 주셔도 됩니다.

## 확인 쿼리
```sql
-- 1) 정렬 감시: BRAND 행 0이어야 함
SELECT SOURCE, GAP_TYPE, COUNT(*) FROM FNF.ORG_MLB_AX.V_LABEL_ALIGNMENT_GAP GROUP BY 1,2;

-- 2) 미리 채운 행
SELECT LABEL_MAP_ID, IS_OBSERVED, COUNT(*) FROM FNF.ORG_MLB_AX.LABEL_MAP GROUP BY 1,2 ORDER BY 1,2;
-- tmd_label_map_v4: TRUE 262 · FALSE 61, 전체 2,718

-- 3) 가격 채움률(통화별)
SELECT PRICE_CURRENCY, COUNT(*), MEDIAN(PRICE_VALUE)
FROM FNF.ORG_MLB_AX.V_BRAND_PRODUCT GROUP BY 1 ORDER BY 2 DESC;

-- 4) 볼캡 구조
SELECT LIFESTYLE5, BALLCAP_STRUCTURE, COUNT(*) AS N
FROM FNF.ORG_MLB_AX.V_BRAND_PRODUCT
WHERE BALLCAP_STRUCTURE IS NOT NULL
GROUP BY 1,2 ORDER BY 1,2;
```

## 다시 돌리는 법
```
cd Total_Merchandising_Dashboard/hub/labels
../../../venv_py311/Scripts/python.exe -X utf8 build_label_map_v4.py          # 미리 채움·미배정 목록 출력
../../../venv_py311/Scripts/python.exe -X utf8 load_label_tables.py --apply

cd ../sql/views
../../../../venv_py311/Scripts/python.exe -X utf8 build_view_sql.py
../../../../venv_py311/Scripts/python.exe -X utf8 apply_views.py --apply --only V_BRAND_PRODUCT V_LABEL_ALIGNMENT_GAP
```
- Trend 기준표나 Brand 확장 용어가 바뀌면 위 두 줄(묶음표)만 다시 돌리면 새 허용 조합이 미리 채워집니다.
- 새 조합이 어디에도 맞지 않으면 생성기 출력의 "미배정" 목록에 나옵니다. 그 경우 `FAMILY_RULES`에 넣거나 `UNASSIGNED_WHY`에 이유를 적습니다.

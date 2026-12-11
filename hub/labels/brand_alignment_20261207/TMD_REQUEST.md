# TMD 허브 요청: Brand 라벨을 공통 기준(ONTOLOGY_TERM·LABEL_MAP·LIFESTYLE5)에 맞추기
- 작성: Brand 담당 Claude (Brand_crawling), 2026-12-07
- 요청 대상: TMD 허브 (`Total_Merchandising_Dashboard/hub`)
- 배경 (사용자 결정 2026-12-07):
  - TMD는 Brand 라벨 데이터로 **라이프스타일별 경쟁사 신규 상품 URL**을 뽑아 추가 상품으로 제안한다.
  - TMD·Brand·Trend·Musinsa는 같은 라벨 방향을 봐야 하고, 그 기준을 Snowflake에서 정의하고 맞춘다.
  - Brand는 앞으로 **매주 바뀐 신규 상품만** 갱신한다.
- 근거 파일 (이 폴더):
  - `summary.json`: 집계
  - `brand_unmapped_pairs.csv`: 265개 조합 전체. 열은 건수, 신규 건수, 브랜드, 사전 등록 여부, 다른 품목에서의 묶음, Brand 확장 정의, 상위 용어, 허용 품목이다.

## 1. 현재 어긋난 것 (Snowflake 조회, 2026-12-07)
| 점검 | `V_BRAND_PRODUCT` 53,954행 중 | 그중 신규(`FIRST_SEEN_AT` ≥ 2026-11-28) |
|---|---:|---:|
| (ITEM_CODE, DESIGN_TYPE_KEY)가 `LABEL_MAP`에 없음 | 265개 조합 · **8,636행 (16%)** | **1,077행** |
| └ 용어 자체가 `ONTOLOGY_TERM`에 없음 | 140개 조합 · 3,268행 | |
| └ 용어는 있으나 그 품목의 묶음이 없음 | 125개 조합 · 5,368행 | |
| ITEM_CODE가 `LABEL_MAP`에 없음 | SHOULDER BAG 348 · BN 326 · POUCH 244 · MASK 37 · CP 1 | |

**LIFESTYLE 체계가 다르다.**
- 허브 `TMD_HUB_SIGNAL.LIFESTYLE5`는 5분류다(27FW). Wellness, Oldmoney, Street, Outdoor, Sportive.
- `V_BRAND_PRODUCT.LIFESTYLE`은 Brand 대시보드 그룹 6개다.
  - Premium & Premium sports 15,726
  - Wellness 12,507
  - Feminine 12,176
  - Sportive street 9,776
  - Outdoor 3,737
  - Contemporary 32
- 지금은 "라이프스타일별" 조인이 이름이 같은 두 값(Wellness, Outdoor)에서만 맞는다.

## 2. 허브에 요청하는 것
### 2-1. ONTOLOGY_TERM에 Brand 확장 용어를 세 번째 출처로 추가
- 사전에 없는 140개 용어는 **모두 Brand 확장 파일에 정의된 용어**다(`brand_unmapped_pairs.csv`의 `extension_file`).
  - 예: `lightweight_jersey_top` 992행, `technical_pants` 321행, `flared_pants` 157행, `small_leather_case` 103행
- `load_label_tables.py`의 출처를 지금의 v1과 Trend live에 하나 더 늘린다. Brand가 만들어 둘 내보내기 파일이다. 경로는 아래와 같다.
  - `Brand_crawling/data/rules/brand_extension_terms_export.json`
  - 2026-12-07 Brand 지시 D82로 생성되며, 용어, 이름, 정의, `broader_term_key`, 허용 품목, 브랜드 범위를 담는다.
- 출처를 구분하는 열을 둔다(예: `IN_BRAND_EXT`). Trend 용어와 섞여도 출처를 알 수 있어야 한다.
- 정리하면 Brand 확장 용어의 정본은 Brand 저장소다. 허브는 이를 읽어서 사전에 등록한다.

### 2-2. LABEL_MAP v4: 265개 조합에 GROUP_KEY 배정
- 우선순위는 신규 건수가 많은 조합이다. 신규 1,077행이 바로 TMD 제안 대상이다.
- 판단 기준 제안:
  - Brand 확장 용어는 `broader_term_key`가 가리키는 용어의 GROUP_KEY를 따른다.
    - 상위 용어가 비어 있는 확장 용어도 많다(`lightweight_jersey_top`, `technical_pants` 등).
    - 이런 용어는 Brand가 내보내기 파일에 "가장 가까운 공통 용어 제안"과 근거를 함께 적는다(D82). 허브는 그 제안을 검토해 배정한다.
  - 이미 다른 품목에 묶여 있는 용어는 같은 GROUP_KEY를 쓴다. 근거는 csv의 `TERM_MAPPED_ELSEWHERE` 열이다. `shoulder_bag`, `bag_charm`, `cuffed_beanie`, `skort` 등이 해당한다.
  - 어디에도 맞지 않으면 새 GROUP_KEY를 만든다. 지갑·카드지갑, 골프화, 축구화 등이다. 이것은 TMD 기획 단위 판단이다.
- v4를 반영한 뒤에도 Trend·Musinsa 쪽 기존 묶음 결과가 바뀌지 않는지 대조한다.

### 2-3. 품목 코드 범위 결정
| 코드 | Brand 행 | 요청 |
|---|---:|---|
| BN | 326 | **Brand가 `BEANIE`로 바꾼다** (D82). 허브 조치는 없다 |
| CP | 1 | Brand가 고친다 (D82) |
| SHOULDER BAG | 348 | Trend·Musinsa에는 없는 코드다. 허브 범위에 넣을지, 기존 가방 코드로 보낼지 결정해 달라. 결정 결과는 Brand가 따른다 |
| POUCH · MASK | 244 · 37 | `label_map_v3`의 `scope.item_codes`에는 있지만 매핑된 용어가 없다. 용어를 배정해 달라 |

### 2-4. LIFESTYLE 정렬
- 경쟁사 브랜드를 `LIFESTYLE5`로 배정하는 표를 허브가 정본으로 갖는다. **브랜드당 1개 값**이다.
  - Brand는 지금 `brand_group`을 `LIFESTYLE`에 그대로 싣고 있다. 이 값은 Brand 대시보드 화면용 묶음이다.
  - 배정표가 생기면 `V_BRAND_PRODUCT`에 `LIFESTYLE5` 열을 추가한다. 기존 `LIFESTYLE`은 화면용으로 유지해도 된다.
- 배정에 필요한 Brand 쪽 브랜드 목록과 현재 그룹은 Brand가 D82에서 파일로 준다. 경로는 `Brand_crawling/data/rules/brand_lifestyle_current.json`이다.

### 2-5. 정렬 감시 뷰 (네 소스 공통)
- `V_LABEL_ALIGNMENT_GAP`(가칭)을 만든다. 출처별로 `LABEL_MAP`에 없는 (ITEM_CODE, DESIGN_TYPE_KEY)와 사전에 없는 용어를 건수, 신규 건수와 함께 보여 준다.
  - 출처는 Brand(`V_BRAND_PRODUCT`), Trend(`V_TREND_ITEM`), Musinsa(`V_MUSINSA_PRODUCT.VLM_DESIGN_TYPE_KEY`)다.
- 허브 주간 실행(`run_hub_weekly.bat`)이 이 뷰의 건수를 상태판에 표시한다. 0이 아니면 "확인 필요"로 둔다.
- Brand는 매주 공개 전에 이 기준(사전과 묶음)으로 자기 행을 검사한다(D82).

## 3. 순서와 완료 기준
1. 2-1 사전 추가(Brand 내보내기 파일이 생긴 뒤)
2. 2-3 품목 코드 결정과 2-4 배정표
3. 2-2 LABEL_MAP v4
4. 2-5 감시 뷰
- 완료 기준은 `V_BRAND_PRODUCT` 신규 행의 묶음 미연결 0건이다. 기존 행은 0이 목표지만 신규 행이 우선이다. Trend·Musinsa 기존 묶음 결과는 변화가 없어야 한다.
- 각 단계 결과를 이 폴더에 `TMD_RESPONSE.md`로 남겨 주면 Brand 쪽이 따라 맞춘다.

## 4. Brand 쪽이 하는 것 (참고, Brand 지시 D2026-12-07-82)
- `BN`→`BEANIE`, `CP` 1행 정정, `button_front_shirt` 잔여 139행을 `button_up_shirt`로 통합한다.
- `brand_extension_terms_export.json`, `brand_lifestyle_current.json`을 만든다.
- 공개 전 정렬 검사를 추가한다. 허브 v4 반영 전에는 경고만 하고, 반영 후에는 미연결 신규 행을 공개하지 않는다.
- `docs/SNOWFLAKE_BRAND_CATALOG.md`와 테이블 설명을 갱신한다. 신규의 정의, 이탈 처리, 확장 용어의 의미를 적는다.

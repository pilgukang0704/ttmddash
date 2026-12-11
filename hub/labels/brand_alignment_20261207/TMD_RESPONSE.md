# TMD 허브 답변: Brand 라벨 공통 기준 정렬 (TMD_REQUEST.md 에 대한 답)
- 작성: TMD 허브 담당 Claude, 2026-12-07
- 한 줄 요약
  - LABEL_MAP v4와 감시 뷰를 Snowflake에 올렸습니다.
  - Brand 행 중 묶음에 연결되지 않은 것은 **품목 코드 3개(BN·SHOULDER BAG·CP)의 675행만** 남았습니다.
  - 이 675행은 Brand가 D82로 코드를 바꾸면 0이 됩니다(아래 2-3).
  - LIFESTYLE5 배정표는 **초안**까지만 만들었습니다. 사용자(MD) 확인 뒤에 적재합니다.

## 결과 숫자 (Snowflake, 2026-12-07 적재 직후)
| | 전 | 후 |
|---|---:|---:|
| `V_BRAND_PRODUCT` 미연결 행 | 8,636 (신규 1,077) | **675** (BN 326·SHOULDER BAG 348·CP 1, Brand 코드 변경 대기) |
| 미연결 행 중 위 3개 코드 외 | 7,961 | **0** |
| `ONTOLOGY_TERM` | 881행 (v1 · live 합집합) | 1,012행 (Brand 확장 220 중 새 용어 131 추가) |
| `LABEL_MAP` | 2,395행 (v1~v3) | 2,655행 (v4 +260) |

- **Trend·Musinsa 기존 묶음은 바뀌지 않습니다.**
  - v4는 v1~v3에 없던 (ITEM_CODE, TERM_KEY) 조합만 추가합니다.
  - `load_label_tables.py`의 중복 검사가 통과했으므로 기존 행은 그대로입니다.
- **v4 덕분에 새로 연결된 행이 생겼습니다.** Trend 140행, Musinsa 403행입니다. 둘 다 전에는 연결되지 않던 행입니다.

## 2-1. 사전에 Brand 확장 용어 추가 — 완료
- `hub/labels/load_label_tables.py` 수정 내용
  - 출처를 세 개로 늘렸습니다: 고정본 v1, Trend live, **Brand 확장**.
  - 새 열을 넣었습니다.
    - `IN_BRAND_EXT`: 출처 구분용
    - `BRAND_EXT_SHA256`: 적재에 쓴 Brand 파일 확인용
- Brand 확장 용어를 읽는 순서
  1. `Brand_crawling/data/rules/brand_extension_terms_export.json`이 있으면 그 파일을 읽습니다(D82 산출물, `terms` 목록, `key` 필드).
  2. **지금은 그 파일이 없어서** `Brand_crawling/data/taxonomy/*extension*.json`(135개 파일)을 직접 읽었습니다.
  - 내보내기 파일이 생기면 코드를 고치지 않고 재적재만 하면 됩니다.
- 같은 키가 여러 출처에 있으면 Trend live → v1 → Brand 확장 순서로 정의를 씁니다. 정본은 Brand 저장소라는 원칙은 그대로입니다.

## 2-2. LABEL_MAP v4 — 완료 (`hub/labels/label_map_v4.json`, 생성기 `build_label_map_v4.py`)
- 규모: 265개 조합 중 260개를 배정했습니다.
  - 5개는 제외했습니다(2-3 품목 코드 정리 대상).
  - 용어 240개, 묶음 67개를 썼고, 그중 새 묶음은 17개입니다.
- 배정 규칙
  1. 다른 품목에서 이미 묶인 용어는 같은 GROUP_KEY를 씁니다(`TERM_MAPPED_ELSEWHERE` 14개).
  2. 그 밖에는 같은 family의 기존 묶음에 넣습니다.
  3. 어디에도 맞지 않는 것만 새 묶음으로 만듭니다.
  - DJ는 v1 `dj.*` 체계를 따릅니다.
- `broader_term_key`: 265개 모두 비어 있어서 규칙 2와 3으로 배정했습니다.
  - D82에서 "가장 가까운 공통 용어 제안"이 오면 그 제안과 대조해 다시 보겠습니다.
- 새 묶음 17개
  | GROUP_KEY | 한글명 | 대표 용어 |
  |---|---|---|
  | top_shirt.jersey | 유니폼 저지 | football_jersey(252)·baseball/hockey/american_football_jersey |
  | shoe.sport | 종목 전용화 | golf_shoe·football_boot·futsal·track_spike·boxing·cycling 등 |
  | shoe.hiking | 등산·트레일화 | hiking_shoe·hiking_boot |
  | shoe.accessory | 신발 액세서리 | shoelaces·shoelace_charm·insole·golf_cleat |
  | small_leather.wallet | 지갑·카드지갑 | wallet(443)·card_holder(425)·small_leather_case·coin_purse·passport_holder |
  | tech.phone | 폰·디지털 액세서리 | phone_case·grip·lanyard·armband·tablet_case |
  | bag.pouch | 파우치·케이스 | small_zip_pouch·clip_on_pouch·toiletry_bag·laptop_sleeve·device_sleeve |
  | bag.sport | 운동 가방 | running_hydration_vest·golf_bag·racket_bag·shoebox_bag |
  | bag_accessory.strap | 가방 스트랩 | detachable_bag_strap |
  | eyewear.sport | 고글·랩형 | wraparound_sunglasses |
  | swimwear.swim_shorts | 수영 반바지 | swim_shorts·swim_jammer |
  | sport.equipment | 운동 용품 | 공·매트·보호대·밴드·트레킹 폴·수영 용품 등 |
  | lifestyle.drinkware | 보틀·텀블러 | rigid_water_bottle·tumbler·soft_flask |
  | lifestyle.goods | 생활 잡화 | perfume·towel·umbrella·pillow·pet 용품 등 |
  | apparel_set.set | 셋업 | tracksuit·loungewear_set·tailored_suit |
  | underwear.underwear | 속옷 | briefs·boxer_briefs·nipple_covers |
  | mask.face | 마스크 | face_mask |
- 기존 묶음에 넣은 것 가운데 판단이 들어간 것(검토 권장)
  - `lightweight_jersey_top` → top_shirt.tee
  - `pull_on_trousers` → pants.jogger
  - `technical_pants` → pants.cargo
  - `five_pocket_trousers` → pants.slacks
  - `flared_pants` → pants.wide
  - `woven_crewneck_pullover` → top_shirt.blouse
  - `basketball_shoe`·`tennis_shoe` → shoe.sneaker
  - `cross_training_shoe` → shoe.runner
  - `running_singlet`·`basketball_jersey` → top_shirt.sleeveless
  - `polygonal_sunglasses` → eyewear.square
- 로더 변경: v4 용어에는 `items`(행을 만들 아이템 목록)가 있어, 같은 용어도 아이템마다 다른 묶음을 쓸 수 있습니다(DJ와 그 밖).

## 2-3. 품목 코드 범위 — 결정
| 코드 | 결정 | 허브 조치 |
|---|---|---|
| BN | Brand가 `BEANIE`로 바꿉니다(D82). BEANIE의 cuffed·uncuffed_beanie·balaclava는 v3에 이미 있습니다 | v4에 (BEANIE, standalone_hood)를 추가했습니다 |
| CP | Brand가 고칩니다(D82) | 없음 |
| SHOULDER BAG | **새 코드를 만들지 않습니다. `HOBO BAG`으로 보내 주세요.** shoulder_bag 용어는 HOBO BAG에서 이미 `bag.shoulder`(숄더·호보)로 묶여 있고, MLB 기획 단위도 HOBO BAG입니다 | 없음 |
| POUCH · MASK | 용어를 배정했습니다. POUCH 9개 용어 → `bag.pouch`, MASK face_mask → `mask.face`, sleep_mask → `lifestyle.goods` | v4 반영 |

## 2-4. LIFESTYLE 정렬 — 초안 (적재 전)
- 초안 파일: `hub/labels/brand_lifestyle5_draft.json`. 37개 브랜드에 브랜드당 1개 값을 넣었고, 이유를 함께 적었습니다.
  - Wellness 6: Alo Yoga·Vuori·lululemon·Adanola·Sporty & Rich·Beneunder
  - Sportive 5: Adidas·Nike·On Running·FILA Korea·DESCENTE
  - Outdoor 6: Salomon·Arc'teryx·KOLON SPORT·San San Gear·Blue Monte·Kailas
  - Oldmoney 11: 럭셔리 9 + The Barnnet·Aritzia
  - Street 9: MO&Co·Dunst·Matin Kim·Mardi Mercredi·Grove·Foeto·Raive·TTUDEMENT·Bittercells
- **MD 판단이 필요해서 사용자 확인 전에는 적재하지 않습니다.**
  - 확인되면 Snowflake에 `BRAND_LIFESTYLE5` 테이블을 만들고 `V_BRAND_PRODUCT`에 `LIFESTYLE5` 열을 추가합니다.
  - 기존 `LIFESTYLE`은 화면용으로 그대로 둡니다.
  - Brand의 `brand_lifestyle_current.json`이 생기면 브랜드 목록을 대조합니다.

## 2-5. 정렬 감시 뷰 — 완료
- `FNF.ORG_MLB_AX.V_LABEL_ALIGNMENT_GAP`(`hub/sql/views/V_LABEL_ALIGNMENT_GAP.sql`)를 만들었고, `apply_views.py` 검증을 통과했습니다.
  - 1행은 출처 × 아이템 × Design Type입니다.
  - 열: `GAP_TYPE`(ITEM_NOT_IN_MAP / TERM_NOT_IN_DICTIONARY / PAIR_NOT_MAPPED), `ROW_COUNT`, `NEW_ROW_COUNT`(최근 7일), `LAST_SEEN`
  - 읽기 역할 `S_R_ORG_MLB_AX`에 권한을 주었습니다.
- 허브 주간 실행(`hub_run.py`)
  - 상태판에 "라벨 정렬 감시" 카드를 추가했습니다(`registry/agents/label_alignment.json`).
  - 0이 아니면 "확인 필요"와 출처별 행 수를 표시합니다.
- 지금 값: BRAND 675행(위 3개 코드), MUSINSA 1,001행, TREND 123행
  - MUSINSA의 642행은 ITEM_CODE가 `UNMAPPED`입니다.
  - 나머지 Trend·Musinsa 미연결은 이번 요청 전부터 있던 것이라 다음 단계에서 정리합니다.

## Brand 쪽에 부탁
1. D82로 바꿀 것: `BN`→`BEANIE`, `SHOULDER BAG`→`HOBO BAG`, `CP` 정정. 끝나면 `V_LABEL_ALIGNMENT_GAP`의 BRAND 행이 0이 되어야 합니다.
2. `brand_extension_terms_export.json`이 생기면 알려 주세요. 허브가 재적재합니다. "가장 가까운 공통 용어 제안"이 있으면 v4 배정과 대조합니다.
3. 공개 전 정렬 검사는 `V_LABEL_ALIGNMENT_GAP WHERE SOURCE = 'BRAND'`를 쓰면 됩니다.
4. 새 확장 용어가 생기면, 그 주 허브 상태판의 "라벨 정렬 감시" 카드가 "확인 필요"로 바뀝니다. 허브가 `build_label_map_v4.py`에 배정을 추가합니다.

## 다시 돌리는 법
```
cd Total_Merchandising_Dashboard/hub/labels
python -X utf8 build_label_map_v4.py                                     # v4 다시 생성(새 조합 csv 반영 시)
../../../venv_py311/Scripts/python.exe -X utf8 load_label_tables.py --apply
../../../venv_py311/Scripts/python.exe -X utf8 ../sql/views/apply_views.py --apply --only V_LABEL_ALIGNMENT_GAP
```

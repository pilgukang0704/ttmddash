# 라벨 정합성 독립 감사 (2026-12-27)

## 결론

1. 여섯 출처의 라벨 키는 기준표 v8과 이름이 맞는다. Trend·RedNote·Brand·무신사에서 기준표에 없는 Design Type 키와 속성 키는 모두 0행이다. 티몰 MLB 값 중 기획표에 없는 값도 `FUNCTION`을 뺀 전 열에서 0행이다.
2. 키는 맞지만 쓰는 방법이 다르다. 가장 큰 어긋남은 플리스 자켓이다. Brand의 공개 `FD` 상품 229행이 `fleece_jacket` 대신 `zip_front_jacket` 등 옛 용어를 쓴다. 네 출처의 공개 행 349행은 소재가 `fleece`·`sherpa`인 앞여밈 자켓·후드 집업인데 아이템이 `FD`가 아니다.
3. 아이템 배정 규칙 위반은 Brand에 몰려 있다. 공개 행 기준으로 플랫폼 스니커즈 293행이 `CHUNKY`가 아니고, 쇼츠 86행이 규칙과 다른 아이템에 있다. `track_pants`·`parka`·`pajama_pants` 등은 규칙이 없어 Brand만 다른 아이템을 쓴다.
4. MLB 라벨 대응 표에서 사용자 결정과 다른 값은 무신사 `JK` `relaxed`→`Over` 78행과 티몰 `KC` `V-NECK`→`V Neck` 8행이다. 핏은 값 이름이 같아도 출처별 비중 차이가 커서(`TS`의 `regular` 비율이 Brand 45%, Trend 3%) 출처끼리 핏 비중을 바로 비교하면 안 된다.
5. `V_LABEL_ALIGNMENT_GAP`이 보여 주는 것은 폐기 속성 125행뿐이다. 이 뷰는 배정 규칙, 소재와 아이템의 모순, 출처별 아이템 차이, 비공개 행, 티몰, MLB 라벨 대응 표를 검사하지 않는다. 추가할 검사 SQL을 맨 아래에 적었다.

## 조회 기준

- 조회일은 2026-12-27이다. SELECT만 썼고 표는 바꾸지 않았다. 사진은 열어 보지 않았으므로 라벨이 사진과 맞는지는 이 감사가 판정하지 않는다.
- 원본 표는 `IG_TREND_ITEM`, `XHS_TREND_ITEM`, `BRAND_CATALOG_PRODUCT`, `MUSINSA_PRODUCT`, `MUSINSA_PRODUCT_MLB_LABEL`, `TMALL_PRODUCT_MLB_LABEL`, `TMALL_PRODUCT_LABEL`, `TMALL_LABEL_SHARE`, `ONTOLOGY_TERM`, `LABEL_RULE`, `LABEL_MAP`, `ITEM_CODE_XWALK`이다.
- 무신사 아이템은 `COALESCE(VLM_ITEM_CODE, ITEM_CODE)`로 읽었다. "공개"는 `IS_RELEASED`(무신사는 `VLM_IS_RELEASED`)가 참인 행이고, RedNote는 전체 행이다.
- 분류는 네 가지다: 기계로 고칠 수 있음, 사진 재판정 필요, 사용자 결정 필요, 기준표 쪽 수정 필요.

### Design Type 기본 검사 (원본 전체 행)

| 출처 | 행 수 | 기준표에 없는 키 | 폐기 키 | `LABEL_MAP`에 없는 조합 | 허용 아이템 밖 | 표시명 차이 |
|---|---:|---:|---:|---:|---:|---:|
| Trend | 193,252 | 0 | 0 | 0 | 0 | 0 |
| RedNote | 88,697 | 0 | 0 | 0 | 0 | 0 |
| Brand | 65,986 | 0 | 0 | 5(비공개) | 5(같은 행) | 1,236 |
| 무신사 | 15,495 | 0 | 3(비공개) | 0 | 0 | 0 |

키 형식(`축.계열.이름`)을 어긴 행도 네 출처 모두 0이다. 조회는 `DESIGN_TYPE_KEY`를 `ONTOLOGY_TERM`, `LABEL_MAP`과 LEFT JOIN해 셌다. 티몰에는 Design Type 열이 없어 이 검사를 하지 않았다.

## Brand

| 검사 항목 | 어긋난 행 | 예시 | 분류 | 조회문 요지 |
|---|---:|---|---|---|
| `FD`이고 소재가 `fleece`·`sherpa`인데 옛 용어를 씀 | 공개 229, 비공개 8 | `0299aef92549ae50`, `036b4c27ab44cb81`, `00e97e4a5f6b062f` | 기계로 고칠 수 있음(후보). 겉면이 기모 스웨트인지 표본 확인 뒤 적용 | `ITEM_CODE='FD'`, Design Type이 `zip_front_jacket` 169·`hood_zip_up` 42·`snap_front_jacket` 14·`blouson_jacket` 4 |
| 소재가 `fleece`·`sherpa`인 앞여밈 자켓인데 `FD`가 아님 | 공개 12 | `zip_front_jacket` 8, `snap_front_jacket` 2, `blouson_jacket` 2 | 사진 재판정 필요 | 위와 같은 조건, `ITEM_CODE<>'FD'` |
| `fleece_jacket`인데 소재가 비어 있음 | 2 | Brand의 `fleece_jacket` 전체가 이 2행이다 | 사진 재판정 필요 | `MATERIAL IS NULL` |
| `sole_type.platform`이 붙은 스니커즈인데 `CHUNKY`가 아님 | 공개 293 | — | 기계로 고칠 수 있음 | `routing.chunky_sneaker_platform`의 13용어 |
| `CHUNKY`이고 Design Type이 있는데 `sole_type.platform`이 없음 | 공개 12 | — | 사진 재판정 필요 | 같은 규칙의 반대 방향 |
| 쇼츠가 규칙과 다른 아이템에 있음 | 공개 86, 비공개 1 | `hot_pants`·`booty_shorts`가 `SP`, `dolphin_shorts`가 `SM` 29, `biker_shorts`가 `LG` 아님 2 | 기계로 고칠 수 있음 | `routing.shorts_routes` |
| `puffer_jacket`이 `PD`에 있음 | 공개 109 | 다른 출처는 `DJ` | 사진 재판정 필요(충전 부피) | `routing.puffer_vs_liner` |
| `hood_zip_up`이 `TR`·`FD`가 아님 | 공개 17 | `PD` 11, `DK` 4, `DJ` 2 | 사진 재판정 필요 | 아이템별 집계 |
| `teddy_bear_coat`인데 소재가 `fur` | 공개 62 | `0376c68fab73c693` | 사진 재판정 필요 | 소재별 집계. 아래 "출처 사이" 참고 |
| 폐기된 속성 | 공개 120, 비공개 10 | `silhouette.curved_fit`, `silhouette.tight_fit`, `silhouette.oversized` | 사진 재판정 필요(118행은 69번 지시서 대상) | `ATTRIBUTES`를 풀어 `IS_RETIRED`와 대조 |
| 69번 지시서 밖의 공개 폐기 속성 | 2(위 120에 포함) | `91359ace9062667f`(`loose_fit`), `bf6c3b996c65c253`(`tight_fit`) | 사진 재판정 필요 | 공개이지만 사진 검수 전이라 뷰에서 빠진다 |
| 속성이 허용 아이템 밖 | 공개 7 | `visible_material.grained_leather × KEYRING`, `393043ed81c64e69` | 기준표 쪽 수정 필요(`KEYRING` 추가 검토) | `ALLOWED_ITEM_KEYS` 대조 |
| `TK × top_shirt.sports_bra` | 비공개 5 | `a4dfe910498acc5e`, `1f682e118b3ee5b8`, `1f599e6e8fd4a8d3` | 기계로 고칠 수 있음(`TO`) | `LABEL_MAP` 미등록 |
| 표시명이 기준표와 다름(키는 같음) | 공개 1,159, 비공개 77 | `A-line Skirt`/`A Line Skirt` 625, `Pull-On Trousers`/`Pull-on Trousers` 487, `Five-Pocket Trousers`/`Five Pocket Trousers` 112 | 기계로 고칠 수 있음 | `DESIGN_TYPE_LABEL <> ONTOLOGY_TERM.LABEL` |
| Brand 확장 용어만 쓴 행 | 3,184(공개 3,095) | — | 기준표 쪽 수정 필요(공통 용어로 올릴지 검토) | `IN_BRAND_EXT`이면서 `IN_LIVE`가 아님. 오류가 아니라 다른 출처와 비교할 수 없는 용어다 |

## 무신사

| 검사 항목 | 어긋난 행 | 예시 | 분류 | 조회문 요지 |
|---|---:|---|---|---|
| 폐기된 Design Type | 비공개 3 | `4503925`(`flight_jacket`), `5166590`·`6715219`(`sheath_skirt`) | 기계로 고칠 수 있음(`bomber_jacket`, `column_skirt`) | `IS_RETIRED` |
| 소재가 `fleece`·`sherpa`인 앞여밈 자켓·후드 집업인데 `FD`가 아님 | 공개 86 | `zip_front_jacket` 71, `hood_zip_up` 11, `blouson_jacket` 4 | 사진 재판정 필요 | Brand와 같은 조건 |
| 규칙 위반: 쇼츠, 플랫폼 스니커즈, 상의 소매 | 0 | — | — | Brand와 같은 규칙 |
| `teddy_bear_coat`인데 소재가 `fur` | 공개 20 | — | 사진 재판정 필요 | 소재별 집계 |
| 속성: 없는 키, 폐기 키, 허용 밖 | 0 | — | — | 전체 행 |

## Trend

| 검사 항목 | 어긋난 행 | 예시 | 분류 | 조회문 요지 |
|---|---:|---|---|---|
| 소재가 `fleece`·`sherpa`인 앞여밈 자켓·후드 집업인데 `FD`가 아님 | 공개 176, 비공개 1 | `hood_zip_up` 80, `zip_front_jacket` 78, `blouson_jacket` 18 | 사진 재판정 필요 | Brand와 같은 조건 |
| 폐기된 속성 | 공개 7 | `silhouette.baggy` | 사진 재판정 필요 | 뷰에도 나온다 |
| `teddy_bear_coat`인데 소재가 `fur` | 공개 321 | — | 사진 재판정 필요 | 소재별 집계 |
| 규칙 위반: 쇼츠, 플랫폼 스니커즈, 상의 소매 | 0 | — | — | Design Type이 있는 행 |

## RedNote

| 검사 항목 | 어긋난 행 | 예시 | 분류 | 조회문 요지 |
|---|---:|---|---|---|
| 소재가 `fleece`·`sherpa`인 앞여밈 자켓·후드 집업인데 `FD`가 아님 | 75 | `hood_zip_up` 61, `zip_front_jacket` 12, `blouson_jacket` 2 | 사진 재판정 필요 | Brand와 같은 조건 |
| `teddy_bear_coat`인데 소재가 `fur` | 58 | — | 사진 재판정 필요 | 소재별 집계 |
| 속성: 없는 키, 폐기 키, 허용 밖 | 0 | — | — | 전체 행 |
| 규칙 위반: 쇼츠, 플랫폼 스니커즈, 상의 소매 | 0 | — | — | Design Type이 있는 행 |

플리스 행 수에는 주의할 점이 있다. `visible_material.fleece`의 정의가 "Soft brushed fleece surface"여서 겉이 폴라플리스인 옷과 기모 스웨트가 섞일 수 있다. 그래서 `FD`가 아닌 349행을 모두 오류로 단정하지 않는다.

## 출처 사이: 같은 Design Type, 다른 대표 아이템

공개 행이 10행 이상인 출처의 최다 아이템을 비교했다. 14개 용어의 최다 아이템이 갈렸다. 모두 허용 아이템 안에 있어서 뷰에는 나오지 않는다.

| Design Type | Brand | 다른 출처 | 분류 |
|---|---|---|---|
| `track_pants` | `WP` 51%(443행 중) | 모두 `PT` 100% | 사용자 결정 필요 |
| `pajama_pants` | `WP` 95%(20행 중) | Trend·RedNote `PT` 100% | 사용자 결정 필요 |
| `puddle_pants` | `PT` 71%(14행 중) | Trend·RedNote `WP` 100% | 사용자 결정 필요 |
| `parka` | `DJ` 58%(69행 중) | 모두 `JP` 100% | 사용자 결정 필요 |
| `quilted_liner_jacket` | `DJ` 64%(33행 중) | 모두 `PD` 100% | 사진 재판정 필요 |
| `mid_calf_boot`, `sock_boot` | `DRESS SHOES` 71%, 100% | Trend·RedNote `WINTER SHOES` 100% | 사용자 결정 필요 |
| `performance_runner` | `CHUNKY` 75%(984행 중) | `RUNNER` 93~100% | 사진 재판정 필요(플랫폼 판정 습관) |
| `mule` | `SUMMER SHOES` 87% | 무신사만 `WINTER SHOES` 68%, 나머지 `SUMMER SHOES` | 사용자 결정 필요 |
| `hot_pants`, `booty_shorts`, `dolphin_shorts` | 규칙과 다름 | 규칙과 같음 | 기계로 고칠 수 있음(위 86행과 같은 건) |
| `wrap_top`, `tie_front_top` | `TS` | Trend만 `TO` 73% | 고칠 것 없음. 소매 규칙대로 나뉜다 |

봄버(`bomber_jacket`)도 Brand는 `DJ` 17행·`PD` 13행·`FD` 2행이 있고 다른 출처는 `JP`·`DK`를 쓴다. 충전 여부를 봐야 하므로 사진 재판정이 필요하다.

### 사용자 결정 확인

| 결정 | 결과 |
|---|---|
| `skort`는 `SK` | 네 출처 모두 어긋난 행 0. `LABEL_MAP`에는 `LG`·`SM`·`SP` 옛 배정이 남아 있다 |
| 플리스·보아 자켓은 `FD` | 위 표대로 어긋남이 남아 있다. `FD`에 들어간 풀오버는 0행이다 |
| 퍼는 `fur_jacket`·`fur_coat` | `teddy_bear_coat`에 소재 `fur`가 Trend 321, Brand 62, RedNote 58, 무신사 20행 있다. Brand의 `fur_jacket`은 0행이다 |
| `mock_layered_top`은 `top_shirt.blouse` | 배정이 맞다 |
| `half_zip_top`은 `half_zip_sweatshirt` | 옛 키 0행. 다만 `half_zip_sweatshirt` 중 Brand 5행은 `TS`이고 다른 출처는 `MT`다 |

### 핏 판정 비중

아래 값은 핏 값이 있는 행 중 `fit.regular` 비율이다.

| 아이템 | Brand | 무신사 | RedNote | Trend |
|---|---:|---:|---:|---:|
| `TS` | 45% | 31% | 25% | 3% |
| `WS` | 32% | 36% | 33% | 2% |
| `KP` | 36% | 46% | 25% | 6% |
| `WP` | 30% | 14% | 9% | 2% |
| `JP` | 27% | 6% | 20% | 2% |

`MT`의 `fit.oversized` 비율은 RedNote 30%, Trend 28%, 무신사 9%, Brand 7%다. 출처마다 상품 구성이 달라 실제 차이일 수도 있고 판정 기준 차이일 수도 있다. 같은 사진을 출처 표시 없이 다시 판정해야 구분된다. 분류는 사진 재판정 필요다. 칼라도 비슷하다. `mandarin_collar`는 Brand 805행, 무신사 1행이고 `stand_away_collar`는 Brand 394행, 무신사 0행이다.

## MLB 라벨 대응 표 (무신사 40,559행, 티몰 23,192행)

값의 기준은 `FNF.DASHFF.PREP_PRDT_PLAN`(`BRD_CD='M'`)이다.

| 검사 항목 | 무신사 | 티몰 | 분류 | 비고 |
|---|---:|---:|---|---|
| 상품·열 중복 | 0 | 0 | — | |
| 원본에 없는 상품 키 | 0 | 0 | — | |
| 기획표 어디에도 없는 값(`FUNCTION` 제외) | 0 | 0 | — | 대소문자·공백까지 같은지 대조 |
| 값은 있으나 그 아이템의 기획표에는 없음, 의류 | 124 | 확인 안 함 | 사용자 결정 필요 | 무신사 `FIT_INFO1` 43(`PT:Balloon`, `DP:Skinny`), `GRAPHIC` 81(`WS:Stripe`) |
| `relaxed`→`Over`(`JK`) | 78 | — | 사용자 결정 필요 | 결정은 `Semi Over`인데 `JK` 기획표에 `Over`만 있다 |
| `relaxed`→`Comfortable`(`OP` 91, `TO` 30, `VT` 25) | 146 | — | 고칠 것 없음 | 55번 문서에서 총괄이 정한 예외 |
| `V-NECK`→`V Neck`(`KC`) | 0 | 8 | 기계로 고칠 수 있음(`Y Neck`) | 예 `1069112889226`. 무신사 `KC`는 `Y Neck` |
| `DK`의 스탠드 칼라 | `Stand Collar` 23 | `photo` 보류 | 사용자 결정 필요 | 두 표의 처리가 다르다 |

- 나머지 결정은 지켜졌다. 무신사 `regular`→`Comfortable`, `oversized`→`Over`, `shirt_collar`→`Collar` 1,182행, `rib_collar`→`Rib Neck` 49행이 맞고, 티몰 `QUICK DRYING`은 모두 `Quick Drying`이다. `JP`의 `rib_collar` 221행은 `Baseball Rib`이다.
- 티몰은 신발·가방·모자 아이템 코드가 `Shoes:RUNNER` 형식이라 기획표 아이템과 바로 맞댈 수 없다. 아이템별 대조에서 나온 티몰 행 수(`LIFESTYLE1_NM` 1,156, `FABRIC_BLEND` 709, `NECK_TYPE` 577 등)에는 이 형식 차이가 섞여 있어 어긋난 행으로 세지 않았다.
- 티몰 `FUNCTION`은 여러 기능을 쉼표로 묶은 값이고 기획표는 순서와 표기가 달라(`UV-Protection(50+)`) 문자열 대조가 성립하지 않는다. 단독 값 중 `Waterproof` 15행과 `Anti-Static` 3행은 기획표에 같은 단독 값이 없다. 사용자 결정 필요다.
- `WASHED`의 `NO WASH`→`X` 1,745행은 `X`가 기획표에 있는 값이지만 뜻은 확인 필요다.

### 표기만 다른 값

기획표 원문 표기를 그대로 넣은 결과다. 값은 유지하고 화면에서 셀 때 `UPPER(TRIM())` 열로 묶을지 정해야 한다. 분류는 사용자 결정 필요다.

| 열 | 두 표기 | 두 표기를 합친 행 수(무신사+티몰) |
|---|---|---:|
| `FIT_INFO1` | `Semi Over` / `SEMI OVER` | 1,524 |
| `FIT_INFO1` | `Comfortable` / `COMFORTABLE` | 1,361 |
| `NECK_TYPE` | `V Neck` / `V NECK `(끝 공백) | 136 |
| `NECK_TYPE` | `Square Neck` / `SQUARE NECK` | 73 |
| `NECK_TYPE` | `Henley Neck` / `HENLEY NECK` | 12 |
| `NECK_TYPE` | `Boat Neck` / `BOAT NECK` | 6 |
| `FUNCTION` | `Water Repellent` / `Water repellent` | 38(단독 값만) |
| `FUNCTION` | `UV-Protection` / `Uv-protection` | 15(단독 값만) |

## 티몰 원본 라벨

- `TMALL_LABEL_SHARE`의 라벨 값 중 `TMALL_PRODUCT_LABEL`에 없는 단일 값은 0개이고, 대소문자·기호만 다른 값도 0개다. `FIT_CD`, `LEN_CD`, `FABRIC_GRP_CD`, `FUNC_CD`, `SCENE_CD`, `LFSTL_CD`, `ADULT_KIDS_CD`를 비교했다.
- `TMALL_LABEL_SHARE`의 아이템 코드 27종이 `ITEM_CODE_XWALK`에 없다. `SET`, `FU`, `BL`과 `Shoes:RUNNER`처럼 그룹을 앞에 붙인 24종이다. 다른 출처와 잇는 코드가 없으므로 기준표 쪽 수정이 필요하다.

## 기준표

| 검사 항목 | 건수 | 예시 | 분류 |
|---|---:|---|---|
| 용어 키 중복, `LABEL_MAP` 조합 중복 | 0 | — | — |
| `LABEL_MAP`에 있으나 `ONTOLOGY_TERM`에 없는 용어 | 0 | — | — |
| `LABEL_MAP`에 남은 폐기 용어 조합 | 27 | `DJ × flight_jacket`, `SK × sheath_skirt`, `DD × chemise_dress` | 기준표 쪽 수정 필요 |
| `LABEL_MAP`에만 있고 허용 아이템에는 없는 조합 | 52 | `LG × skort`, `SM × culottes`, `DK × snap_front_jacket` | 기준표 쪽 수정 필요 |
| 허용 아이템에만 있고 `LABEL_MAP`에 없는 조합 | 1 | `CP × ball_cap` | 기준표 쪽 수정 필요 |
| 대체 용어가 없는 폐기 용어 | 2 | `greatcoat`, `topcoat` | 기준표 쪽 수정 필요. 쓰는 행은 0 |
| 확정된 정의에 임시 문구가 남음 | 1 | `fleece_jacket`의 "Provisional … pending user confirmation" | 기준표 쪽 수정 필요 |

기준 버전도 행에서 바로 알기 어렵다. 무신사 사진 판정의 기준표 SHA는 5종이고 v8은 143행이다. Brand의 SHA는 약 120종이다. 판정 당시 기록이므로 오류는 아니다. Trend·RedNote의 `ONTOLOGY_ID`는 버전을 구분하지 않는다. v8로 다시 검사했는지를 적는 열이 필요하다.

## 빈 값

| 출처 | Design Type이 빈 행 | 비율 | 보류 표시 |
|---|---:|---:|---|
| Trend 공개 | 22,361 / 180,452 | 12.4% | 2,392행은 `UNCERTAINTY_NOTES`가 비어 이유를 알 수 없다 |
| RedNote | 11,806 / 88,697 | 13.3% | 166행은 이유가 없다 |
| Brand 공개 | 3,820 / 63,759 | 6.0% | 모두 `LABEL_METHOD='name_mapping'`이고 사진 검수 전이라 구분된다 |
| 무신사 공개 | 0 / 13,351 | 0% | — |
| 무신사 비공개 | 1,801 / 1,909 | 94.3% | 메모가 있다. 별도로 판정 전 235행은 메모와 공개 값이 모두 비어 있다 |

- Trend의 2,392행과 RedNote의 166행은 사진 재판정이 필요하다. 그 밖의 Trend 메모는 `NOT_VISIBLE`, `VOCAB_GAP` 같은 머리말 없이 문장으로만 적힌 것이 많아 이유별로 셀 수 없다.
- Brand의 `98af13a4849f90d7`은 공개 행인데 아이템 코드가 비어 있다. 사진 재판정이 필요하다.
- 무신사의 아이템 `UNMAPPED`는 113행이다.
- MLB 라벨 대응 표의 빈 값은 `LABEL_STATE`(`photo`, `no_attr`, `unmapped` 등)로 이유가 남아 있다. 무신사는 `LIFESTYLE1_NM` 7,998행 전부, `GRAPHIC` 7,793행, `FIT_INFO1` 3,807행이 `photo` 상태다.
- `FIT`, `SILHOUETTE`, `GARMENT_LENGTH`, `COLLAR_TYPE`, `MATERIAL` 대표 열과 `ATTRIBUTES`를 맞댔을 때 값이 다른 행은 0이다. `FIT`만 `ATTRIBUTES`에 축이 아예 없는 경우까지 확인했다.

## 뷰 `V_LABEL_ALIGNMENT_GAP`

검사하는 것은 아이템 코드 등록, Design Type의 존재·폐기·`LABEL_MAP` 조합·허용 아이템, 속성의 존재·폐기, Brand 라이프스타일 그룹이다. 읽는 행은 공개 뷰의 행이고 Brand는 사진 검수를 마친 57,330행이다.

못 잡는 것은 다음과 같다.

1. 비공개 행과 Brand의 사진 검수 전 행
2. `LABEL_RULE` 배정 규칙 위반
3. 소재와 아이템의 모순(플리스)
4. 허용 범위 안에서 출처마다 다른 대표 아이템
5. 속성의 허용 아이템
6. 표시명 차이
7. 이유가 없는 빈 Design Type
8. `LABEL_MAP`과 허용 아이템의 차이, `LABEL_MAP`에 남은 폐기 용어
9. 티몰 전체와 두 MLB 라벨 대응 표
10. 핏 비중 차이

### 추가할 검사 SQL 초안

A의 분기 조건, B, C를 2026-12-27에 SELECT로 실행해 위 숫자를 얻었다. A는 두 질의로 나눠 실행했고, 아래처럼 한 문장으로 합친 최종형은 실행하지 않았다. 뷰는 만들지 않았다.

```sql
-- A. 규칙·소재·속성·표시명·빈 값 (비공개 포함, IS_PUBLIC으로 구분)
WITH src AS (
  SELECT 'BRAND' SOURCE, ITEM_CODE, DESIGN_TYPE_KEY, DESIGN_TYPE_LABEL, MATERIAL, ATTRIBUTES, UNCERTAINTY_NOTES NOTES, COALESCE(IS_RELEASED,FALSE) IS_PUBLIC
  FROM FNF.ORG_MLB_AX.BRAND_CATALOG_PRODUCT
  UNION ALL SELECT 'TREND', ITEM_CODE, DESIGN_TYPE_KEY, DESIGN_TYPE_LABEL, MATERIAL, ATTRIBUTES, UNCERTAINTY_NOTES, COALESCE(IS_RELEASED,FALSE)
  FROM FNF.ORG_MLB_AX.IG_TREND_ITEM
  UNION ALL SELECT 'REDNOTE', ITEM_CODE, DESIGN_TYPE_KEY, DESIGN_TYPE_LABEL, MATERIAL, ATTRIBUTES, UNCERTAINTY_NOTES, TRUE
  FROM FNF.ORG_MLB_AX.XHS_TREND_ITEM
  UNION ALL SELECT 'MUSINSA', COALESCE(VLM_ITEM_CODE,ITEM_CODE), VLM_DESIGN_TYPE_KEY, VLM_DESIGN_TYPE_LABEL, VLM_MATERIAL, VLM_ATTRIBUTES, VLM_UNCERTAINTY_NOTES, COALESCE(VLM_IS_RELEASED,FALSE)
  FROM FNF.ORG_MLB_AX.MUSINSA_PRODUCT
), d AS (
  SELECT src.*, SPLIT_PART(DESIGN_TYPE_KEY,'.',3) D,
         COALESCE(CONTAINS(TO_JSON(ATTRIBUTES:sole_type),'"sole_type.platform"'),FALSE) HAS_PLATFORM
  FROM src
), g AS (
  SELECT d.SOURCE, d.IS_PUBLIC, d.ITEM_CODE, d.DESIGN_TYPE_KEY TERM_KEY, 'LABEL_NAME_DIFF' GAP_TYPE
  FROM d JOIN FNF.ORG_MLB_AX.ONTOLOGY_TERM t ON t.TERM_KEY=d.DESIGN_TYPE_KEY WHERE d.DESIGN_TYPE_LABEL<>t.LABEL
  UNION ALL SELECT SOURCE, IS_PUBLIC, ITEM_CODE, DESIGN_TYPE_KEY, 'ROUTE_SHORTS' FROM d
  WHERE (D IN ('hot_pants','booty_shorts') AND ITEM_CODE<>'SM') OR (D='dolphin_shorts' AND ITEM_CODE<>'SP') OR (D='biker_shorts' AND ITEM_CODE<>'LG')
  UNION ALL SELECT SOURCE, IS_PUBLIC, ITEM_CODE, DESIGN_TYPE_KEY, 'ROUTE_CHUNKY' FROM d
  WHERE (ITEM_CODE='CHUNKY' AND DESIGN_TYPE_KEY IS NOT NULL AND NOT HAS_PLATFORM)
     OR (ITEM_CODE<>'CHUNKY' AND HAS_PLATFORM AND D IN ('low_top_sneaker','high_top_sneaker','court_sneaker','skate_sneaker','retro_runner','performance_runner','trail_runner','sock_sneaker','sneakerina','basketball_shoe','tennis_shoe','volleyball_shoe','cross_training_shoe'))
  UNION ALL SELECT SOURCE, IS_PUBLIC, ITEM_CODE, DESIGN_TYPE_KEY, IFF(ITEM_CODE='FD','FD_OLD_TERM','FLEECE_NOT_FD') FROM d
  WHERE MATERIAL IN ('fleece','sherpa') AND D IN ('zip_front_jacket','snap_front_jacket','blouson_jacket','hood_zip_up')
  UNION ALL SELECT SOURCE, IS_PUBLIC, ITEM_CODE, NULL, 'EMPTY_NO_NOTE' FROM d
  WHERE DESIGN_TYPE_KEY IS NULL AND COALESCE(ARRAY_SIZE(NOTES),0)=0
  UNION ALL SELECT a.SOURCE, a.IS_PUBLIC, a.ITEM_CODE, a.K, IFF(t.IS_RETIRED,'ATTR_RETIRED','ATTR_ITEM_NOT_ALLOWED')
  FROM (SELECT d.SOURCE, d.IS_PUBLIC, d.ITEM_CODE, v.VALUE:term_key::VARCHAR K
        FROM d, LATERAL FLATTEN(INPUT=>d.ATTRIBUTES) x, LATERAL FLATTEN(INPUT=>x.VALUE) v) a
  JOIN FNF.ORG_MLB_AX.ONTOLOGY_TERM t ON t.TERM_KEY=a.K
  WHERE t.IS_RETIRED OR (ARRAY_SIZE(t.ALLOWED_ITEM_KEYS)>0 AND NOT ARRAY_CONTAINS(a.ITEM_CODE::VARIANT,t.ALLOWED_ITEM_KEYS))
)
SELECT SOURCE, IS_PUBLIC, GAP_TYPE, ITEM_CODE, TERM_KEY, COUNT(*) ROW_COUNT FROM g GROUP BY 1,2,3,4,5;

-- B. 출처별 최다 아이템이 갈리는 Design Type (공개 행, 출처별 10행 이상)
WITH u AS (
  SELECT 'BRAND' SOURCE, ITEM_CODE, DESIGN_TYPE_KEY K FROM FNF.ORG_MLB_AX.V_BRAND_PRODUCT
  UNION ALL SELECT 'TREND', ITEM_CODE, DESIGN_TYPE_KEY FROM FNF.ORG_MLB_AX.V_TREND_ITEM
  UNION ALL SELECT 'REDNOTE', ITEM_CODE, DESIGN_TYPE_KEY FROM FNF.ORG_MLB_AX.V_XHS_TREND_ITEM
  UNION ALL SELECT 'MUSINSA', COALESCE(VLM_ITEM_CODE,ITEM_CODE), VLM_DESIGN_TYPE_KEY FROM FNF.ORG_MLB_AX.MUSINSA_PRODUCT WHERE VLM_IS_RELEASED
), c AS (
  SELECT K, SOURCE, ITEM_CODE, COUNT(*) N, SUM(COUNT(*)) OVER (PARTITION BY K,SOURCE) T FROM u WHERE K IS NOT NULL GROUP BY 1,2,3
), top AS (
  SELECT * FROM c WHERE T>=10 QUALIFY ROW_NUMBER() OVER (PARTITION BY K,SOURCE ORDER BY N DESC, ITEM_CODE)=1
)
SELECT K, LISTAGG(SOURCE||'='||ITEM_CODE||' '||N||'/'||T,' · ') SPLIT FROM top GROUP BY 1 HAVING COUNT(DISTINCT ITEM_CODE)>1;

-- C. MLB 라벨 대응 표: 표기만 다른 값, 사용자 결정과 다른 값
WITH l AS (
  SELECT 'MUSINSA' SOURCE, MLB_COLUMN, ITEM_CODE, SOURCE_VALUE, MLB_VALUE FROM FNF.ORG_MLB_AX.MUSINSA_PRODUCT_MLB_LABEL WHERE MLB_VALUE IS NOT NULL
  UNION ALL SELECT 'TMALL', MLB_COLUMN, ITEM_CODE, SOURCE_VALUE, MLB_VALUE FROM FNF.ORG_MLB_AX.TMALL_PRODUCT_MLB_LABEL WHERE MLB_VALUE IS NOT NULL
)
SELECT 'VALUE_VARIANT' GAP_TYPE, MLB_COLUMN SCOPE, UPPER(TRIM(TRANSLATE(MLB_VALUE,'-_','  '))) K, LISTAGG(DISTINCT '['||MLB_VALUE||']') V, COUNT(*) ROW_COUNT
FROM l GROUP BY 2,3 HAVING COUNT(DISTINCT MLB_VALUE)>1
UNION ALL
SELECT 'DECISION_DIFF', SOURCE||' '||ITEM_CODE, SOURCE_VALUE, MLB_VALUE, COUNT(*) FROM l
WHERE (SOURCE='MUSINSA' AND MLB_COLUMN='FIT_INFO1' AND (
        (SOURCE_VALUE='regular' AND UPPER(MLB_VALUE)<>'COMFORTABLE')
     OR (SOURCE_VALUE='relaxed' AND UPPER(MLB_VALUE)<>'SEMI OVER' AND ITEM_CODE NOT IN ('OP','TO','VT'))  -- 55번 문서의 예외
     OR (SOURCE_VALUE='oversized' AND UPPER(MLB_VALUE)<>'OVER')))
   OR (MLB_COLUMN='NECK_TYPE' AND ITEM_CODE='KC' AND UPPER(TRIM(MLB_VALUE))='V NECK')
GROUP BY 2,3,4;
```

`EMPTY_NO_NOTE`는 Trend 공개 2,392행·비공개 60행, RedNote 166행, 무신사 판정 전 235행이고 Brand는 0행이다.

## 확인하지 않은 것

- 라벨과 사진의 일치 여부. 사진 재판정 대상의 실제 오류율은 모른다.
- 티몰 신발·가방·모자 MLB 값의 아이템별 기획표 대조
- `LABEL_RULE` 271개 중 플랫폼 스니커즈, 쇼츠, 상의 소매, 패딩·라이너, `JK` 전용, 플리스 밖의 규칙
- `LABEL_RULE`이 가리키는 용어가 기준표에 있거나 폐기됐는지

# 라벨 기준 통일안 (2026-12-24, 사용자 승인)

- 작성: TMD Claude. 상태: **승인**. 사용자가 12/24에 권고대로 진행하기로 했다. 결정은 6절에 있다. 지시서: `label_standard_20261224/01_to_trend.md`, `02_to_brand.md`
- 숫자: Snowflake 공개 행 기준, 2026-12-24 조회. Trend·RedNote의 12/24 라운드 결과는 들어 있지 않다. 상품 사진은 열어 보지 않았다.
- MLB 근거: `FNF.DASHFF.PREP_PRDT_PLAN`(기획표)과 `FNF.PRCS.DB_PRDT`(용품 TYPE1)에서 상품명으로 찾은 스타일 수. 이름에 그 단어가 없는 상품은 빠진다.
- 목적: Trend 기준표와 규칙을 **한 번만** 고치고, 네 에이전트가 같은 판을 받게 한다.

## 1. 지금 Trend 라운드(12/24)와의 관계

12/24 라운드는 새 게시물을 모아 공개하는 정기 작업이다. 기준표와 규칙은 바꾸지 않는다고 지시서에 적혀 있다.

| 필요한 작업 | 12/24 라운드에 있나 | 지금 상태 |
|---|---|---|
| `overcoat` 일부를 `chesterfield_coat`로 | 없음. `polo_coat` → `chesterfield_coat` 1행만 있음 | 규칙 초안이 12/15부터 사용자 답 대기 |
| 플리스 재킷 구분 | 없음. 새로 판정하는 행은 유형을 비우고 표시만 남김 | 용어 `fleece_jacket`이 기준표에 없음 |
| 잘못된 라벨 고치기 | 이번 라운드에서 찾은 소수 행만 | 넓은 용어 8개의 기존 행은 그대로 |
| 에이전트 사이 기준 통일 | 없음 | 이 문서 |

초안 원본: `Trend_dashboard/handoff/2026-12-10_broad-term-check/rule_draft_20261215.md`

## 2. 용어를 새로 만들거나 좁히는 것

### 2-1. `overcoat` → 구체적인 코트 용어

사용자가 확인한 Trend `overcoat` 30행 중 판단할 수 있던 23행에서 5행만 맞았다. 틀린 18행은 체스터필드 10, 발마칸 5, 랩 2, 트렌치 1이다.

| 보이는 구조 | 용어 |
|---|---|
| 라펠 + 반듯한 테일러드 몸판 | `chesterfield_coat` |
| 래글런 소매 + 짧은 접힌 칼라 | `balmacaan_coat` |
| 겹치는 앞판 + 벨트 | `wrap_coat` |
| 스톰 플랩·견장·소매 스트랩·더블 여밈 중 하나 | `trench_coat` |
| 칼라와 소매가 보이는데 위 어느 것도 아님 | `overcoat` |

- 다시 볼 행: Trend 467, 무신사 213, RedNote 177, Brand 164. 합계 1,021행.
- 저장된 속성에는 라펠이나 래글런이 없어 자동으로 바꿀 수 없다. **사진을 다시 봐야 한다.**
- 기준표의 `overcoat` 정의("Long tailored outer coat")가 `chesterfield_coat`와 겹치므로 정의도 "마지막 선택"으로 고친다.
- 더블 여밈은 `trench_coat` 단서이면서 규칙 v7에서는 라펠이 있는 반듯한 코트면 `chesterfield_coat`다. 트렌치는 더블 여밈 하나만으로 정하지 않고 다른 단서를 함께 보도록 고친다.

### 2-2. `fleece_jacket` 신설, 아이템은 FD

- 정의 초안: 겉면이 폴라플리스나 보아(뽀글이)이고 앞이 끝까지 열리는 엉덩이 길이 재킷. 안감만 플리스면 해당하지 않는다. 모헤어처럼 긴 털은 `fur_jacket`, 스웨이드 겉면에 털 안감은 `shearling_coat`, 엉덩이 아래로 내려오는 보아 코트는 `teddy_bear_coat`다.
- 아이템 근거: MLB 기획표에서 이름에 플리스류 단어가 든 아우터는 FD 18스타일, WJ 2, JP 1, DJ 1이다. 지금 Trend·RedNote·무신사는 같은 옷을 JP로 넣는다.
- 먼저 볼 행(소재 `visible_material.fleece`): `zip_front_jacket` 300행(Brand 139, Trend 91, 무신사 70), `teddy_bear_coat`로 들어간 무신사 83·Trend 39행, Trend `blouson_jacket` 23행, 유형이 빈 행.
- 보아(`visible_material.sherpa`)도 넣는다. 플리스와 보아를 합친 후보는 803행이다: Brand 237, Trend 203, RedNote 191, 무신사 172. JP·FD 행에서 셌고 Brand의 머리로 입는 상의와 후드 집업은 뺐다.
- 겉면인지 안감인지 확인해야 하므로 사진을 본다.
- 후드가 달린 플리스 집업은 `hood_zip_up`을 유지하고, 겉면이 플리스면 FD로 둔다(Brand 42행이 이미 이 방식이다).

### 2-3. 나머지 넓은 용어

12/15 초안의 규칙을 그대로 쓴다. 정확도는 Trend 표본을 사용자가 확인한 값이다.

| 용어 | 정확도 | 공개 행(네 곳 합계) | 순서 |
|---|---:|---:|---|
| `overcoat` | 22% | 1,021 | 1차 |
| `zip_front_jacket` | 33% | 2,697 | 1차는 플리스·보아 소재, 나머지는 표본 확인 후 |
| `car_coat` | 47% | 495 | 1차. 무신사 72건은 이미 지시됨 |
| `column_skirt` | 57% | 1,440 | 2차 |
| `short_shorts` | 62% | 2,211 | 2차 |
| `shift_dress` | 64% | 366 | 2차 |
| `button_front_cardigan` | 72% | 3,353 | 2차 |
| `sheath_skirt` | 86% | 2,104 | 규칙만 반영, 기존 행은 두기 |

정확도는 Trend에서만 잰 값이다. 무신사·RedNote·Brand가 같은 비율로 틀린다는 근거는 없으므로, 전체를 다시 보기 전에 표본부터 확인한다.

## 3. Brand의 허용 밖 조합 27종 (1,085행)

| # | 조합 | 행 | 권고 | 고칠 곳 | 근거 |
|---:|---|---:|---|---|---|
| 1 | `skort` × SK | 195 | **SK (결정됨)** | 기준표, Trend 149·RedNote 56·무신사 13행 | MLB 스코트·치마바지 10스타일 모두 SK |
| 2 | `pull_on_trousers` × PT | 239 | PT도 허용 | 기준표 | 하의는 원단으로 나눔(니트 PT, 우븐 WP) |
| 3 | `flared_pants` × PT | 153 | PT도 허용 | Brand 확장 용어 | MLB 플레어 팬츠 WP 27, PT 24, DP 9 |
| 4 | `football_shorts` × SM | 1 | SM도 허용 | Brand 확장 용어 | 위와 같은 원단 기준 |
| 5 | `bag_charm` × ETC ACC | 270 | KEYRING | Brand | 나머지 세 곳 1,248행이 KEYRING. MLB 이름에 키링·참이 든 용품은 KEYRING 18, POUCH 13(파우치 겸용), ETC ACC 9 |
| 6 | 플리스 상의 9종 × FD (`hoodie` 45, `half_zip_sweater` 36, `mockneck_sweatshirt` 14, `crewneck_sweatshirt` 10, 기타 6) | 111 | 머리로 입는 옷은 HD·MT 등 원래 아이템, 앞이 끝까지 열리면 FD | Brand | MLB 플리스 반집업 맨투맨 MT, 플리스 후드티 HD |
| 7 | `culottes` × SM | 27 | 무릎 아래면 WP, 무릎 위면 `culotte_shorts` × SM | Brand (기장 확인) | 기준표 정의가 무릎~종아리 길이. MLB 사례 없음 |
| 8 | `molded_recovery_slip_on` × SNEAKERS | 26 | SUMMER SHOES | Brand | 기준표 |
| 9 | `neck_flap_cap` × SUN CAP | 15 | ETC CAP | Brand | 규칙: SUN CAP은 바이저만 |
| 10 | `basketball_jersey` × TK | 13 | TO | Brand | 13행 모두 민소매. MLB 민소매 상의는 TO 33스타일 |
| 11 | `snap_front_jacket`·`hybrid_padded_jacket` × DJ | 12 | 다운 충전이 확인되면 DJ 허용 | Brand 확장 용어 | 충전재로 DJ·PD를 나눔 |
| 12 | `snap_front_jacket` × DK | 1 | DK 허용 여부를 상품 확인 후 결정 | Brand | 확인 필요 |
| 13 | `baseball_jersey`·`american_football_jersey` × TS | 6 | TS 허용 | 기준표 | 6행 모두 소매 있음. 아래 4-3과 같은 기준 |
| 14 | `small_drawstring_pouch` × ETC ACC | 6 | POUCH | Brand | 기준표 |
| 15 | `tennis_shoe` × LINER | 6 | SNEAKERS | Brand (사진 확인) | 기준표 |
| 16 | `lightweight_jersey_top` × TO | 2 | TO 허용 | Brand 확장 용어 | 2행 모두 민소매 |
| 17 | `sandal_boot` × DRESS SHOES | 2 | SUMMER SHOES | Brand | 기준표 |

## 4. 기준표는 허용하지만 에이전트끼리 갈리는 것

### 4-1. 하의: 고치지 않고 읽는 방법을 정한다

`track_pants`, `lounge_shorts`, `palazzo_pants`, `pajama_pants`, `dolphin_shorts`, `hot_pants`, `booty_shorts`가 해당한다. Brand는 상품 설명의 원단으로 니트(PT·SP)와 우븐(WP·SM)을 나눈다. Trend·RedNote는 착용 사진만 있어 원단을 확실히 알기 어렵고, 용어마다 정한 기본 아이템을 쓴다.

- MLB도 원단으로 나눈다. 트랙 팬츠는 PT 11, WP 9스타일이고 돌핀은 SP 9, SM 3스타일이다.
- 권고: 둘 다 그대로 둔다. 에이전트끼리 비교할 때는 PT와 WP, SP와 SM을 합쳐서 본다.

### 4-2. Brand를 나머지에 맞춘다

| 용어 | 지금 Brand | 행 | 권고 | 근거 |
|---|---|---:|---|---|
| `ankle_boot`·`knee_high_boot`·`combat_boot`·`chelsea_boot` | DRESS SHOES | 89 | WINTER SHOES | 나머지 세 곳 전부 WINTER SHOES. MLB 부츠 12스타일 WINTER SHOES |
| `optical_glasses` | ETC ACC | 74 | SUNGLASS | 나머지 세 곳 965행 전부 SUNGLASS |
| `teddy_bear_coat`·`shearling_coat` | CT | 62 | FD | 나머지 세 곳 전부 FD. MLB 이름으로는 확인되지 않음 |
| `detachable_charm` | ETC ACC | 49 | KEYRING | `bag_charm`과 같은 기준 |
| `balaclava` | BEANIE | 17 | WINTER CAP | MLB 바라클라바 WINTER CAP |
| `field_parka` | CT | 10 | JP | 규칙: 파카 구조는 JP. 긴 기장은 속성에 적음 |

`parka`·`quilted_liner_jacket` × DJ(61행)는 다운 충전이 확인된 상품이면 그대로 둔다. `five_panel_cap` × UNSTRUCTURED BALLCAP(65행)은 심지가 없는 구조가 보이면 맞는 값이라 그대로 둔다.

### 4-3. 상의 TO·TS: 소매로 나눈다

민소매는 TO, 소매가 있으면 TS로 통일한다. Brand가 이미 쓰는 방식이고 MLB 민소매 상의도 TO다.

- `wrap_top`·`tie_front_top`·`bodysuit`에서 소매가 있는데 TO인 행: Trend 155, RedNote 66, 무신사 9. 합계 230행을 TS로.
- `peplum_top`에서 민소매인데 TS인 행: Trend 69, RedNote 12. 합계 81행을 TO로.
- 소매 길이가 이미 적혀 있어 사진을 다시 볼 필요가 없다. 소매 값이 비어 있는 행은 그대로 둔다.

### 4-4. 확인이 필요한 것: CHUNKY 러닝화

Brand `performance_runner` 980행 중 734행(75%)이 CHUNKY다. 나머지 세 곳은 5%다. 734행 중 415행이 On Running인데, 규칙 `rule.shoe.runner_winter_pump`는 On을 RUNNER의 예로 든다. 플랫폼 밑창 판정이 넓게 적용됐을 수 있으므로 **Brand Codex가 30행 표본을 사진으로 확인한 뒤** 정한다. 지금은 고치지 않는다.

## 5. 폐기된 속성값 (Brand 11,506개, Trend 12개)

- Brand 9,572개는 기준표에 대체 용어가 있어 그대로 바꾼다. 가장 큰 `heel_type.platform` 2,162개는 `sole_type.platform`이 된다. CHUNKY 경로가 새 이름을 읽는지 먼저 확인한다.
- Brand 1,934개는 대체 용어가 없다: `silhouette.tight_fit` 1,600, `fit.cropped_boxy` 216, `silhouette.curved_fit` 106, `silhouette.baggy` 12. 자동으로 바꾸지 않고 핏이 이미 적혀 있으면 폐기 값만 지운다. 적혀 있지 않은 행은 사진으로 다시 본다.

## 6. 사용자 결정 (2026-12-24)

1. 3·4절은 권고대로 한다.
2. `fleece_jacket`을 FD로 신설한다. 폴라플리스와 보아(뽀글이)가 해당하고 모헤어는 아니다. 퍼 재킷, 시어링 코트와 서로 다른 옷이다.
3. 봄버는 MA-1을 기준으로 본다. 봄버 실루엣에 리브·밴딩 밑단이면 `bomber_jacket`이고, 칼라가 다르면 봄버의 변형이다.
4. 뒷모습과 흐린 사진은 용어를 정하는 앞쪽 단서가 있으면 채운다. 없으면 비우고, 후드·누빔처럼 뒤에서도 읽히는 것은 채운다.

5. 사진 판정(VLM)은 각 에이전트의 Codex가 한다.
6. 플리스라도 머리로 입는 풀오버(반집업, 반스냅, 후드티, 맨투맨)는 구조에 따라 MT나 HD다. FD는 앞이 끝까지 열리는 플리스·보아 재킷이다. 사용자가 12/24에 "겉면이 플리스면 풀오버도 FD"로 정했다가 같은 날 이 규칙으로 바꿨다. Brand 애매한 행 결정과 경과는 `label_standard_20261224/08_user_decisions_brand_ambiguous.md`에 있다.

## 7. 확인 뒤 순서

1. Trend·RedNote의 12/24 라운드가 끝나고 공개될 때까지 기다린다.
2. Trend가 기준표와 규칙 v8을 한 번에 고친다. 커밋 전에 새 SHA를 TMD에 알린다.
3. TMD가 묶음표를 맞추고 Snowflake에 적재한다. RedNote `mock_layered_top` × TO 9행도 이때 묶음표에 넣는다.
4. 사진을 안 봐도 되는 것부터 고친다: `skort`, TO·TS. Brand 아이템 이동과 폐기 속성값은 새 기준표와 무관해 먼저 시작하고, 공개만 TMD 대조 뒤에 한다.
5. 사진을 봐야 하는 것을 고친다: `overcoat` 표본 → 전체, 플리스 후보, `car_coat`.
6. TMD가 `V_LABEL_ALIGNMENT_GAP`과 카테고리 AI 숫자를 다시 대조한다.

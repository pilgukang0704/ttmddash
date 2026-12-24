# TMD → Trend: 기준표와 라벨링 규칙 v8을 한 번에 고쳐 달라

- 작성: TMD 허브 Claude, 2026-12-24. 사용자가 전달한다.
- 받는 곳: Trend 담당 Claude. Codex 지시서는 Trend Claude가 이 문서로 만든다.
- **시작 시점: 12/24 라운드의 보정(04·06·10), 공개, Snowflake 동기화가 모두 끝난 뒤.** 진행 중인 라운드에는 적용하지 않는다.
- 근거와 숫자: `Total_Merchandising_Dashboard/hub/labels/LABEL_STANDARD_PROPOSAL_1224.md`. 숫자는 이번 라운드 전 공개 행 기준이라 시작할 때 다시 센다.
- 사용자가 12/24에 아래 결정을 모두 승인했다. `rule_draft_20261215.md`의 질문 3개도 여기서 답이 나왔다.

## 1. 사용자 결정

1. `skort`의 아이템은 SK다.
2. `fleece_jacket`을 새로 만든다. 아이템은 FD다. **폴라플리스와 보아(뽀글이)**가 해당하고 모헤어처럼 긴 털이 있는 옷은 아니다. `fur_jacket`, `shearling_coat`와는 서로 다른 옷이다.
3. 봄버는 MA-1을 기준으로 본다. 실루엣이 봄버이고 밑단이 리브·밴딩이면 `bomber_jacket`이다. 칼라가 다르면 봄버의 변형으로 본다.
4. 뒷모습과 흐린 사진은 용어를 정하는 앞쪽 단서가 보이면 채운다. 그 단서가 안 보이면 비운다. 후드·누빔처럼 뒤에서도 읽히는 단서는 뒷모습에서도 채운다.
5. 넓은 용어 규칙은 `rule_draft_20261215.md` 2절대로 한다. 봄버와 플리스는 위 2·3번이 우선한다.

## 2. 기준표에서 바꿀 것

정의는 초안이다. 뜻을 유지하면 문장은 다듬어도 된다.

| 용어 | 바꿀 것 |
|---|---|
| `design_type.jacket.fleece_jacket` (새 용어) | 보고 아이템 FD. 정의: "Hip-length or shorter jacket whose exterior is polar fleece or short curly boa/sherpa pile, with a front that opens fully by zip, snaps or buttons. Fleece used only as lining does not qualify. Long, shaggy or mohair-like pile is fur_jacket; a suede-like face with woolly pile inside is shearling_coat; the same boa pile on a coat extending below the hips is teddy_bear_coat. A hooded full-zip sweatshirt shape stays hood_zip_up." |
| `design_type.jacket.bomber_jacket` 정의 | "Short jacket with the MA-1 silhouette: a rounded blouson body gathered by a ribbed or elasticated hem, normally with matching cuffs, and a full front closure. The collar may be ribbed, fur, shirt or stand; a different collar is a bomber variant. Striped rib with a snap front and letter patches is varsity_jacket; a cleaner front with an upright stand collar and elastic waist is harrington_jacket." |
| `design_type.coat.overcoat` 정의 | 마지막 선택임을 넣는다: "Long outer coat whose collar and sleeves are visible but match no more specific coat construction. A straight tailored body with conventional lapels is chesterfield_coat." |
| `design_type.shorts.skort` | 허용 아이템과 보고 아이템을 SK로 바꾼다. |
| `design_type.pants.pull_on_trousers` | 허용 아이템에 PT를 더한다. 보고 아이템 WP는 그대로다. |
| `design_type.top_shirt.baseball_jersey`, `american_football_jersey` | 허용 아이템에 TS를 더한다. |
| `blouson_jacket`, `teddy_bear_coat`, `fur_jacket`, `fur_coat` 정의 | 새 봄버·플리스 정의와 겹치지 않게 맞춘다. 지금 퍼 정의의 "Short, even teddy fleece is teddy_bear_coat"는 엉덩이 길이면 `fleece_jacket`, 그보다 길면 `teddy_bear_coat`로 나눈다. 매끈한 짧은 인조 모피는 지금 기준을 유지한다. 리브·밴딩 밑단이 만든 MA-1 실루엣은 봄버, 끈·단추 허리단 등으로 모은 것은 블루종이다. |

## 3. 규칙 v8에서 바꿀 것

- `routing.shorts_routes`: 스코트를 SM에서 SK로 바꾼다.
- `outer.jacket_by_construction`: "bomber는 립 칼라·소매·밑단이 있을 때만"을 위 3번 결정으로 바꾼다. AGENTS.md의 같은 문장(344행 부근)도 바꾼다.
- `vocab_gap.fleece_jacket`: 용어가 생기므로 없애고, 플리스·퍼·시어링·테디를 나누는 혼동 쌍 규칙으로 바꾼다.
- `scope.fill_when_cue_visible`: 위 4번 결정을 뒷모습·흐린 사진 기준으로 더한다.
- 새 규칙: `wrap_top`, `tie_front_top`, `bodysuit`, `peplum_top`과 저지류는 소매로 아이템을 정한다. 민소매는 TO, 소매가 있으면 TS다. 소매를 읽을 수 없으면 지금 기본값을 유지한다.
- 새 규칙: 12/15 초안의 `overcoat`, `zip_front_jacket`, `short_shorts`, 가디건 기장, 스커트, `shift_dress`, 확신도.
- `pair.coat.trench_needs_detail`: 라펠이 있는 반듯한 코트의 더블 여밈은 `chesterfield_coat`가 될 수 있다(`pair.coat.polo_vs_chesterfield`). 더블 여밈 하나만으로 `trench_coat`가 되지 않게 두 규칙을 맞춘다.

## 4. 기존 행 고치기

| 순서 | 대상 | Trend 행 | 사진 |
|---:|---|---:|---|
| 1 | `skort` SM → SK | 149 | 필요 없음 |
| 2 | 소매 있는 `wrap_top`·`tie_front_top`·`bodysuit` TO → TS | 155 | 필요 없음 |
| 3 | 민소매 `peplum_top` TS → TO | 69 | 필요 없음 |
| 4 | `silhouette.baggy`(폐기 용어) | 12 | 핏이 적혀 있으면 값만 삭제, 없으면 확인 |
| 5 | `overcoat` | 467 | 다시 보기. 11월 이후 162행부터 |
| 6 | 플리스 후보: 소재가 `fleece`나 `sherpa`인 `zip_front_jacket` 109, `teddy_bear_coat` 58, `blouson_jacket` 25, 유형이 빈 JP·FD 10, `fur_jacket` 1 | 203 | 다시 보기 |
| 7 | `car_coat` | 215 | 12/11에 확인한 행은 빼고 다시 보기 |

- `zip_front_jacket` 나머지, `column_skirt`, `short_shorts`, `shift_dress`, `button_front_cardigan`의 기존 행은 다음 차례다. 이번에는 규칙만 넣는다.
- 5~7번은 가림 확인 표본을 먼저 돌려 새 규칙이 맞는지 본 뒤 전체로 넓힌다.

## 5. TMD에 알려 줄 것

1. **커밋 전:** 새 기준표 SHA와 바뀐 용어 목록. `field_coat` 때와 같은 방식이다. TMD가 묶음표에 `fleece_jacket`(FD)을 넣을 준비를 하고 회신한 뒤에 설치한다.
2. **설치 뒤:** 기준표·규칙 v8의 최종 SHA. TMD가 `LABEL_RULE`과 `ONTOLOGY_TERM`을 다시 적재한다.
3. **기존 행 동기화 뒤:** SYNC_ID와 바뀐 행 수.

## 6. 확인해 드린 것

- 12/21 알림의 sync 확인: `IG_TREND_POST` 5,298행, `IG_TREND_ITEM` 190,919행, SYNC_ID `20261221_071344`. 알림과 같다.
- 규칙 v7: `LABEL_RULE` 262행으로 적재했다.
- `V_LABEL_ALIGNMENT_GAP`에 RedNote, 허용 아이템, 폐기 용어, 속성 검사를 더했다. Trend에서 나온 것은 위 4절 4번의 12행뿐이다.

# MLB 라벨 대응 — 사용자 결정 (2026-12-24 밤)

사용자가 `review/mlb_label_mapping.html`에서 고른 값이다. 번호는 화면 번호다. 대상 목록은 Musinsa_rank `handoff/2026-12-24_mlb-label-load/ambiguous_mappings.json`이다.

| 번호 | 출처·칼럼·원본 값 | 결정 | 사용자 의견 |
|---|---|---|---|
| 1 | 무신사 NECK_TYPE `stand_collar` | 아이템마다 다르게 | "두 번째는 MA-1이잖아. 스탠드넥이 아니라 립넥으로 해야 해" |
| 2 | 무신사 NECK_TYPE `shirt_collar` | (후보 둘 다 아님) | "shirt_collar로 해야 함" |
| 3 | 무신사 LENGTH_NM `midi` | Long | |
| 4 | 무신사 NECK_TYPE `funnel_collar` | High Neck | |
| 5 | 무신사 LENGTH_NM `knee_length` | Long | |
| 6 | 무신사 FIT_INFO1 `barrel` | Curved Wide | |
| 7 | 티몰 NECK_TYPE `STAND NECK` | Stand Neck | "하이 넥은 턱까지 오는 길이만 하게 하자" |
| 8 | 무신사 NECK_TYPE `polo_collar` | Polo | |
| 9 | 무신사 FIT_INFO1 `wide_leg` | Loose | |
| 10 | 무신사 LENGTH_NM `micro_length` | Micro | |
| 11 | 무신사 LENGTH_NM `above_the_knee_length` | (사진마다 다름) | "첫 번째 사진은 롱, 나머지는 미드" |
| 12 | 무신사 LENGTH_NM `ankle` | 9 Length | |
| 13 | 무신사 NECK_TYPE `v_neck` | Y Neck | "브이넥은 풀오버만" |
| 14 | 티몰 LENGTH_NM `LONGLINE` | Long | |
| 15 | 티몰 NECK_TYPE `POLO COLLAR` | Polo | |
| 17 | 티몰 FUNCTION `QUICK DRYING` | Quick Drying | |
| 19 | 무신사 LENGTH_NM `maxi_length` | Long | |
| 20 | 무신사 NECK_TYPE `hood` | (사진마다 다름) | "첫 번째는 후드가 맞고 두 번째는 그냥 카라에 후드 레이어드야" |
| 22·23·24·33·34 | 티몰 FUNCTION, `QUICK DRYING`이 든 조합 | Quick Drying | |
| 16·18·21·25~32·35~40 | 티몰 FUNCTION, 그 밖의 여러 값 조합 | 지금 들어간 값 그대로 | |

## TMD가 읽은 뜻 (사용자 문장이 아닌 TMD의 해석)

- 1·4·7번: `High Neck`은 턱까지 올라오는 높이일 때만 쓴다. 서 있는 칼라는 `Stand Neck`이다. MA-1 같은 리브 칼라는 스탠드넥이 아니라 립넥이다. 기획표에 립넥을 뜻하는 원문 값이 그 아이템에 있으면 그 값으로 옮기고, 없으면 옮기지 않고 비워 둔다. 원본 값 `stand_collar`만으로는 리브 칼라인지 알 수 없으므로 사진 판정의 칼라 속성(리브)과 Design Type(봄버)을 함께 본다.
- 2번: 후보 `Collar`와 `Open Collar` 중에 고르지 않았다. 기획표 원문에 셔츠 칼라를 뜻하는 값(예: Shirt Collar)이 그 아이템에 있는지 확인해 있으면 그 값으로 옮긴다. 없으면 비워 두고 사용자에게 다시 묻는다.
- 11번: 같은 원본 값인데 사진에 따라 Long과 Mid로 갈린다. 원본 값만으로 정할 수 없으니 `photo` 상태(사진 판정 필요)로 둔다.
- 13번: `v_neck`은 머리로 입는 풀오버일 때만 V Neck이고, 앞이 열리는 옷(가디건, 재킷 등)은 `Y Neck`이다.
- 20번: 실제로 후드가 달린 옷만 Hood다. 칼라가 있고 안쪽 옷의 후드가 겹쳐 보이는 경우는 그 옷의 칼라 값으로 옮긴다. 원본 값만으로 가를 수 없는 행은 `photo`로 둔다.
- 17번과 QUICK DRYING 조합: 표기는 사용자가 고른 `Quick Drying`으로 통일한다. 기획표 원문 표기가 아이템마다 다른 문제(Quick drying, Quick Drying)는 사용자가 이 표기를 골랐으므로 이 표기를 쓴다.

## 추가 결정 (2026-12-25)

사용자: "셔츠 칼라는 Collar, 리브 칼라는 Rib Neck으로 하고"

- 무신사 NECK_TYPE `shirt_collar` 206행(WS·OP·PQ·MT) → MLB 라벨 `Collar`. 기획표에 셔츠 칼라만 가리키는 값이 없어 기획표 원문 `Collar`를 쓴다.
- 리브 칼라 37행(DV·FD·TR·VT·WJ) → MLB 라벨 `Rib Neck`. 이 다섯 품목의 기획표에는 리브 칼라 원문이 없어 DJ·DK·KC에서 쓰는 `Rib Neck`을 쓴다. JP는 지금처럼 `Baseball Rib`이다.

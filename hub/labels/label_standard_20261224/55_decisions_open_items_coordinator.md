# 남은 라벨 항목 결정 (2026-12-25)

사용자가 확인 화면(`review/label_open_items.html`)의 항목을 "총괄이 판단한 권고대로 진행"하라고 맡겼다. 아래는 사용자가 직접 고른 값이 아니라 총괄(TMD)의 권고다. 값이 하나로 정해지는 것만 넣고, 나머지는 지금 값 그대로 둔다.

| 묶음 | 결정 | 행 수 |
|---|---|---|
| 무신사 핏 OP·TO·VT `fit.relaxed` | `Comfortable`. 이 세 품목 기획표의 핏은 Comfortable과 Over 두 단계이고, Over는 `fit.oversized`가 쓰는 값이라 그보다 한 단계 아래에 둔다. | 146상품 |
| Trend 거래 보류 | 플리스 재킷 4행을 `FD / fleece_jacket`으로. 688번(코트 길이 불명)은 그대로. | 4행 |
| Trend 폐기 속성 `baggy` | Codex가 사진으로 확인한 5행만 제안 값으로. 자세·각도로 다리 통이 안 보이는 7행은 그대로. | 5행 |
| Brand `silhouette.loose_fit` | `fit.relaxed` | 2행 |
| Brand `silhouette.oversized` | `fit.oversized` | 5행 |
| Brand `silhouette.regular_fit` | `fit.regular` | 4행 |
| Brand `fit.cropped_boxy` | `garment_length.cropped` + `silhouette.boxy` (폐기 값의 이름이 두 뜻을 그대로 말함) | 18행 |
| Brand `silhouette.tight_fit` | 아이템 LG(레깅스) 21행만 `fit.bodycon`. 나머지 18행은 slim과 bodycon을 사진으로 가를 수 없어 그대로. | 21행 |
| Brand `silhouette.curved_fit` | 그대로. 새 기준에 같은 뜻의 값이 없다. | 89행 유지 |
| Brand 판정 보류 — 백팩 13건 | `BACKPACK / design_type.bag.backpack`. 상품명이 백팩이고 후보가 하나다. | 13건 |
| Brand 판정 보류 — 패션 품목이 아닌 상품(물병·책·양초·화장품·요가 용품·줄넘기·선물 포장) | 라벨 대상에서 뺀다. | 16건 |
| Brand 판정 보류 — 모자 27건 | 그대로. 앞판 구조가 사진에 없다. | 유지 |
| Brand 판정 보류 — 스키 바지 2건, 운동 반집업 4건 | 그대로. 기준표에 맞는 용어가 없고, 용어를 새로 만드는 것은 따로 정한다. | 유지 |
| Brand Snow Puffer 2행 | 그대로. 충전재 조성이 공식 상세에 없다. | 유지 |

## 반영 결과 (2026-12-25 저녁)

- 무신사: OP·TO·VT 146행 적재. `FIT_INFO1` 값이 있는 행은 4,162 / 7,998.
- Trend: 9행 반영, 후보 커밋 `2d2297a9` 공개·적재. `fleece_jacket` 56 → 60행, 폐기 속성 `baggy` 12 → 7행.
- Brand: `cropped_boxy` 18행과 `tight_fit` 레깅스 21행을 교체. `loose_fit` 2행·`oversized` 5행·`regular_fit` 4행은 같은 행에 이미 다른 `fit` 값이 있어 바꾸지 않았다. 백팩 13건 추가, 패션 품목이 아닌 16건 제외. 전체 65,931행. 폐기 속성은 157 → 118행.

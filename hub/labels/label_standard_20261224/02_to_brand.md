# TMD → Brand: 아이템 분류와 폐기 속성값 정리

- 작성: TMD 허브 Claude, 2026-12-24. 사용자가 전달한다.
- 받는 곳: Brand 담당 Claude·Codex
- 사용자가 12/24에 분류 기준을 승인했다. 근거: `Total_Merchandising_Dashboard/hub/labels/LABEL_STANDARD_PROPOSAL_1224.md`
- 숫자는 `V_BRAND_PRODUCT` 공개 행 기준이다. 미공개 행에도 같은 기준을 적용하고 수를 따로 적는다.
- **1절은 지금 시작한다. 단, 스테이징과 바뀐 행 목록까지만 만들고 공개하지 않는다.** TMD가 목록을 카테고리 AI와 대조한 뒤 회신하면 공개한다.

## 1. 지금 할 것 (새 기준표를 기다리지 않아도 됨)

### 1-1. 아이템 이동

| Design Type | 지금 | 바꿀 값 | 행 | 사진 |
|---|---|---|---:|---|
| `bag_charm` | ETC ACC | KEYRING | 270 | 필요 없음 |
| `detachable_charm` | ETC ACC | KEYRING | 49 | 필요 없음 |
| `ankle_boot`·`knee_high_boot`·`combat_boot`·`chelsea_boot` | DRESS SHOES | WINTER SHOES | 89 | 필요 없음 |
| `optical_glasses` | ETC ACC | SUNGLASS | 74 | 필요 없음 |
| `teddy_bear_coat`·`shearling_coat` | CT | FD | 62 | 필요 없음 |
| `molded_recovery_slip_on` | SNEAKERS | SUMMER SHOES | 26 | 필요 없음 |
| `balaclava` | BEANIE | WINTER CAP | 17 | 필요 없음 |
| `neck_flap_cap` | SUN CAP | ETC CAP | 15 | 필요 없음 |
| `basketball_jersey` (13행 모두 민소매) | TK | TO | 13 | 필요 없음 |
| `field_parka` | CT | JP | 10 | 필요 없음 |
| `small_drawstring_pouch` | ETC ACC | POUCH | 6 | 필요 없음 |
| `sandal_boot` | DRESS SHOES | SUMMER SHOES | 2 | 필요 없음 |
| `tennis_shoe` | LINER | SNEAKERS | 6 | 확인 |
| `culottes` | SM | 무릎 아래면 WP. 무릎 위면 용어를 `culotte_shorts`로 바꾸고 SM 유지 | 27 | 기장 확인 |
| 머리로 입는 플리스 상의(`hoodie`, `half_zip_sweater`, `mockneck_sweatshirt`, `crewneck_sweatshirt` 등) | FD | HD·MT 등 실제 구조에 맞는 아이템. 플리스 반집업에 `half_zip_sweater`가 맞는지도 본다 | 111 | 확인 |
| `snap_front_jacket` | DK | 상품을 보고 결정, 이유를 적음 | 1 | 확인 |

- `brand_catalog_reporting_routes.json`의 `term_routes`와 분류 문서를 같이 고친다. 지금 `molded_recovery_slip_on → SNEAKERS`, `sandal_boot → DRESS SHOES`, `culottes → SM`, 바라클라바 → `BN`이 적혀 있다.
- `parka`·`quilted_liner_jacket` × DJ는 다운 충전이 확인된 상품이면 그대로 둔다. `five_panel_cap` × UNSTRUCTURED BALLCAP도 그대로 둔다.
- 하의를 원단으로 나누는 규칙(니트 PT·SP, 우븐 WP·SM)은 그대로 둔다.

### 1-2. Brand 확장 용어의 허용 아이템

| 용어 | 더할 아이템 |
|---|---|
| `flared_pants` | PT |
| `football_shorts` | SM |
| `lightweight_jersey_top` | TO |
| `snap_front_jacket`, `hybrid_padded_jacket` | DJ (다운 충전이 확인된 상품만) |

내보내기 파일 `brand_extension_terms_export.json`의 새 SHA를 TMD에 알려 준다. TMD가 확인하고 다시 적재한다.

### 1-3. 폐기된 속성값 11,506개

- 9,572개는 기준표의 `replacement_term_key`로 바꾼다. 같은 축에 새 값이 이미 있으면 중복으로 넣지 않는다. `heel_type.platform` → `sole_type.platform`은 CHUNKY 결과가 바뀌지 않는지 앞뒤를 비교한다.
- 1,934개는 대체 용어가 없다(`silhouette.tight_fit` 1,600, `fit.cropped_boxy` 216, `silhouette.curved_fit` 106, `silhouette.baggy` 12). `fit`에 다른 유효한 값이 있으면 폐기 값만 지운다. 없으면 바꾸지 말고 목록으로 남긴다.

### 1-4. 보고

바뀐 행 목록(PRODUCT_ID, 브랜드, 전·후 아이템, 전·후 Design Type), 바꾸지 않은 행과 이유, 폐기 속성값의 남은 수를 TMD에 준다.

## 2. Trend 새 기준표가 설치된 뒤에 할 것

TMD가 SHA와 함께 다시 알린다. 지금은 하지 않는다.

- 규칙 v8로 옮긴다. `AGENTS.md`에는 아직 v4로 적혀 있다.
- `skort`는 지금처럼 SK다. 바꿀 것이 없다.
- `fleece_jacket`(FD): 소재가 `visible_material.fleece`나 `visible_material.sherpa`인 재킷에서 겉면이 폴라플리스나 보아이고 엉덩이 길이인 것을 옮긴다. 후보는 `zip_front_jacket` 176행을 포함해 237행이다. 퍼, 시어링, 모헤어 같은 긴 털은 제외한다.
- `overcoat` 164행을 새 코트 규칙으로 다시 본다.

## 3. 건드리지 않을 것

CHUNKY로 분류된 `performance_runner` 734행(On Running 415행 포함). 사진 확인은 Brand Codex가 2단계에서 한다. 그때 표본 30행과 방법을 TMD가 따로 알린다.

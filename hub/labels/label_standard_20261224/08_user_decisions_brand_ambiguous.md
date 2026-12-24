# 사용자 결정 — Brand 애매한 행 33개 (2026-12-24)

사용자가 `review/brand_ambiguous.html`에서 사진을 보고 직접 정했다. 아래 값은 사용자가 입력한 그대로다.

## 1. 큐롯·치마바지·와이드 팬츠 (19행)

| PRODUCT_ID | 결정 |
|---|---|
| c8b9244f23e91646 | WP / wide_leg_pants |
| 7a365ffcbbb914d1 | WP / wide_leg_pants |
| 71996070d78973a6 | WP / wide_leg_pants |
| 143b7f34ec22a489 | WP / wide_leg_pants |
| 740a70cffe4924b1 | WP / wide_leg_pants |
| d06e1738ecadae84 | WP / wide_leg_pants |
| 1a9d2cac5df51958 | SM / bermuda_shorts |
| bd5f1a97dd0647d0 | SM / bermuda_shorts |
| e8b4925c93f1f401 | SM / bermuda_shorts |
| c13b1034f84b3bd5 | SM / bermuda_shorts |
| 483dcf85b31f91fe | SM / bermuda_shorts |
| e30c99b5ca4d2bd0 | SM / bermuda_shorts |
| 52d21ee3177ea3fc | SM / bermuda_shorts |
| 584612a17df512a7 | SM / bermuda_shorts |
| 0a088b7408dffdb8 | SM / bermuda_shorts |
| f316dea8eadc4797 | SK / pleated_skirt |
| 654928d682322988 | DP / wide_leg_jeans |
| f334be577944e004 | SM / culotte_shorts |
| ee927d0ccba11e40 | SM / culotte_shorts |

사용자는 19행 중 `culottes`를 한 번도 고르지 않았다. 발목 가까이 내려오는 넓은 바지는 `wide_leg_pants`, 무릎 길이의 넓은 반바지는 `bermuda_shorts`로 봤다.

## 2. 머리로 입는 플리스 상의 (9행)

| PRODUCT_ID | 결정 |
|---|---|
| a53afc3e90fa207b | FD |
| 9bf24d7172194524 | FD |
| fe380e7f84be9b41 | FD |
| f04b349e1e4a93bf | FD |
| 19331323e985fe6c | FD |
| 6dc582d43e20158f | FD |
| ffbf3f5b858f9815 | FD |
| 2e5cdc3407cf1702 | FD |
| 2212405218e7a28e | TO / sleeveless_top |

사용자는 겉면이 플리스인 반집업·풀오버 8행을 모두 FD로 정했다. 사용자는 아이템만 적었고 Design Type은 적지 않았다. 이 결정은 통일안 4-2의 "머리로 입는 플리스 상의는 FD가 아니라 HD·MT"와 반대다. 스테이징에서 이미 FD → HD·MT로 옮긴 107행(예: Adanola Polar Fleece의 다른 색상)과도 어긋난다. **사용자에게 규칙을 확인한 뒤 107행을 다시 나눈다. 그때까지 Brand 공개를 멈춘다.**

## 3. 부츠·하이톱 스니커 (5행)

| PRODUCT_ID | 결정 |
|---|---|
| 4f3c9f1ac7929b0e | WINTER SHOES / ankle_boot |
| af3b58078babf9f4 | WINTER SHOES / ankle_boot |
| b14f4af5f7aa7922 | WINTER SHOES / ankle_boot |
| c4280febafc6cbcc | WINTER SHOES / ankle_boot |
| be787646f09ce135 | SNEAKERS / high_top_sneaker |

## 4. 플리스 규칙 (사용자 승인, 2026-12-24)

**겉면이 폴라플리스나 보아이면 반집업이든 풀오버든 FD로 보낸다. 겉이 매끈한 기모 스웨트는 HD·MT에 둔다.**

- 통일안 4-2의 "머리로 입는 플리스 상의는 HD·MT"를 이 규칙으로 바꾼다.
- Brand: FD에서 HD·MT로 옮긴 107행을 겉면으로 다시 나눈다(`09_codex_brand_step1c_prompt.md`).
- Trend v8: 플리스 반집업을 MT로 보내던 요령(12/07 회신 07)을 바꾸고, 겉면이 플리스·보아인 상의가 FD로 가도록 허용 아이템과 경로를 정한다. `hood_zip_up`도 겉면이 플리스·보아이면 FD다.
- 무신사: 주간 판정 지시서의 "플리스여도 `half_zip_sweatshirt`, 경로 MT" 요령을 v8 때 바꾼다.

## 5. 플리스 규칙을 다시 바꿨다 (사용자, 2026-12-24 저녁)

사용자: "생각이 바뀌었어. 후리스의 풀오버는 MT나 HD로 둬야 할 것 같아."

**확정 규칙: 플리스라도 머리로 입는 풀오버(반집업, 반스냅, 후드티, 맨투맨)는 구조에 따라 MT나 HD다. FD는 앞이 끝까지 열리는 플리스·보아 재킷(`fleece_jacket`)이다.**

- 4절의 규칙(겉면이 플리스·보아면 풀오버도 FD)은 폐기한다. 통일안 4-2의 처음 문장으로 돌아간다.
- 2절에서 FD로 정한 8행도 이 규칙으로 MT·HD가 된다.
- Trend v8 지시서 7절의 4번은 기본값(정의대로 제외) 그대로다. 무신사 주간 지시서의 "플리스여도 `half_zip_sweatshirt`, 경로 MT" 요령도 그대로 둔다.
- Brand: `11_codex_brand_step1d_prompt.md`.

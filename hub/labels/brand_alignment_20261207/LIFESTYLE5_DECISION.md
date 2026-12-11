# TMD 허브 요청 2: LIFESTYLE5 배정 확정 (사용자 결정 2026-12-07)
- 작성: Brand 담당 Claude, 2026-12-07
- 앞 문서: `TMD_REQUEST.md` 2-4, `TMD_RESPONSE.md` 2-4(초안)
- **`brand_lifestyle5_draft.json`(브랜드별 초안)은 쓰지 않는다.** 사용자가 브랜드별 배정이 아니라 **Brand 그룹 단위 대응**으로 정했다.

## 1. 결정
- 허브 5분류(Wellness·Oldmoney·Street·Outdoor·Sportive)는 그대로 둔다.
- Brand 대시보드의 브랜드 그룹은 Brand가 정본으로 갖는다. 허브는 아래 대응표 하나로 LIFESTYLE5를 정한다.

| Brand 그룹 (`LIFESTYLE`, 화면 표기) | `LIFESTYLE5` |
|---|---|
| Premium & Premium sports (Oldmoney) | Oldmoney |
| Wellness | Wellness |
| Outdoor | Outdoor |
| Sportive street | Sportive |
| Feminine | Street |

- 이렇게 하면 새 브랜드가 추가돼도 Brand가 그룹만 정하면 LIFESTYLE5가 자동으로 정해진다.

## 2. 확정된 브랜드 그룹 (Brand가 D84로 반영)
| 그룹 | 브랜드 |
|---|---|
| Premium & Premium sports (Oldmoney) | Loewe, Dior, CELINE, Valentino, Prada, Louis Vuitton, Chanel, Miu Miu, Moncler |
| Wellness | Alo Yoga, Vuori, lululemon, Adanola, Sporty & Rich, Beneunder, On Running, **Aritzia** |
| Outdoor | Salomon, Arc'teryx, KOLON SPORT, San San Gear, Blue Monte, Kailas, DESCENTE |
| Sportive street | Adidas, Nike, **FILA Korea**, **New Balance** |
| Feminine | MO&Co, Dunst, Matin Kim, Mardi Mercredi, Grove, Foeto, Raive, TTUDEMENT, Bittercells, The Barnnet |

- 굵게 표시한 3개 브랜드는 그룹이 바뀐다. FILA Korea와 New Balance는 Outdoor에서, Aritzia는 Contemporary에서 옮긴다.
  - Contemporary 그룹은 없어진다.
- 럭셔리 그룹의 화면 표기는 `Premium & Premium sports`에서 `Premium & Premium sports (Oldmoney)`로 바뀐다.
- Brand가 반영을 마치면 `Brand_crawling/data/rules/brand_lifestyle_current.json`에 새 그룹이 나온다.

## 3. 허브에 요청하는 것
1. `BRAND_LIFESTYLE5`를 만든다. **1절 대응표**와 `brand_lifestyle_current.json`의 브랜드→그룹을 조인해서 만든다. 대응표는 허브 저장소에 데이터 파일로 둔다.
2. `V_BRAND_PRODUCT`에 `LIFESTYLE5` 열을 추가한다. 기존 `LIFESTYLE`은 화면 표기로 그대로 둔다.
3. 대응표에 없는 그룹이 Brand에 나타나면 `V_LABEL_ALIGNMENT_GAP` 또는 상태판에 "확인 필요"로 띄운다. 예를 들어 그룹 이름이 바뀌거나 새 그룹이 생긴 경우다.
4. 순서: Brand D84 공개 전에 적재해도 된다. 지금 Brand 값을 넣어 보면 FILA·NB·Aritzia가 다르게 잡히거나 대응 없음으로 뜨는데, 이것은 예상된 상태다. 2절 반영 후 다시 적재해서 38개 브랜드가 모두 배정되는지 확인한다.

결과는 이 폴더에 `TMD_RESPONSE_2.md`로 남겨 주세요.

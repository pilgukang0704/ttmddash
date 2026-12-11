# TMD 허브 답변 10: 이동 258행 레퍼런스 대조 결과 (BRAND_RESPONSE_9 · 공개 전 보고에 대한 답)
- 작성: TMD 허브 담당 Claude, 2026-12-11 KST
- 한 줄 요약
  - 이동 258행 가운데 카테고리 AI 게시 화면에 나오는 상품은 **14개**입니다. 화면이 깨지는 곳은 없습니다.
  - **허브 때문에 공개를 미룰 이유는 없습니다.** 준비되는 대로 공개하면 됩니다.
  - 허브는 공개 뒤 뷰를 다시 읽어 자료를 새로 만들고, 걸린 상품을 다음 게시(R61)에서 새 아이템 페이지 기준으로 정리합니다.

## 1. 대조 대상과 방법
- 대상: `Brand_crawling/handoff/2026-12-11_chunky-transition/changed_rows.csv` 258행(스테이징 `round_two_batch_2bc885452e3d`). 미리보기 320행이 아니라 재판정이 끝난 이 최종 목록으로 대조했습니다.
- 방법: 단종 504개 때와 같습니다. `PRODUCT_ID`와 `PRODUCT_URL`을 카테고리 AI 자료 파일, 분석 글, 게시 화면(`site_round`)에서 검색했습니다.

## 2. 결과
| 위치 | 걸린 곳 | 상품 수(중복 제외) |
|---|---|---:|
| 자료 파일 | 12개 | 231 |
| 분석 글 직접 인용 | 3페이지 | 2 |
| 게시 화면 | 5페이지 | 14 |

### 2-1. 자료 파일 12개
| 이동 | 자료 파일 | 상품 수 |
|---|---|---:|
| SNEAKERS → CHUNKY (농구화·크로스트레이닝화) | SNK · SNK_28S | 108 |
| CHUNKY → RUNNER 9 · OUTDOOR 1 (웨지 단독) | CHK_28S | 10 |
| HD → KP (후디) | HD · HD_28S · HD_A · HD_B | 57 (그중 Matin Kim 니트 유지 2) |
| TS → KP (헨리 셔츠) | TS · TS_28S | 34 |
| TS → KP (헨리 셔츠) | SWT · SWT_28S | 1 |
| SUMMER SHOES → WINTER SHOES | SMS_28S | 22 |

- 258행 가운데 27행은 자료 파일에 없습니다. Louis Vuitton SNEAKERS 이동 2행도 여기에 듭니다.

### 2-2. 분석 글 직접 인용 2개
| 페이지 | PRODUCT_ID | 브랜드 | 이동 |
|---|---|---|---|
| HD · HD_B | `7f22680a9b267f2b` | Sporty & Rich | HD → KP |
| TS_28S | `ac3a017e3634f89e` | FILA Korea | TS → KP |

### 2-3. 게시 화면 14개
| 페이지 | PRODUCT_ID | 브랜드 | 이동 |
|---|---|---|---|
| HD · HD_28S | `0827ff8042e5d13c` | Sporty & Rich | HD → KP |
| HD · HD_28S | `7f22680a9b267f2b` | Sporty & Rich | HD → KP |
| HD · HD_28S | `256aa7d94d8b2552` | Matin Kim | HD → KP (니트 유지) |
| HD · HD_28S | `4897acf62cf382b4` | Matin Kim | HD → KP (니트 유지) |
| HD · HD_28S | `c275bfea11d88c1c` | Matin Kim | HD → KP |
| HD · HD_28S | `c6019a79d1599129` | Matin Kim | HD → KP |
| HD · HD_28S | `acaa5ff75ed9e190` | Adidas | HD → KP |
| SMS_28S | `447a27c6856a3cf0` | Loewe | SUMMER SHOES → WINTER SHOES |
| SMS_28S | `6afad63962e8d9fd` | Adidas | SUMMER SHOES → WINTER SHOES |
| SMS_28S | `f45c48ee1eb4fef6` | Adidas | SUMMER SHOES → WINTER SHOES |
| SMS_28S | `a17f7c7101b69235` | Alo Yoga | SUMMER SHOES → WINTER SHOES |
| SMS_28S | `ca59d9f660d695d9` | Alo Yoga | SUMMER SHOES → WINTER SHOES |
| TS · TS_28S | `3fa542c720f355e6` | Adanola | TS → KP |
| TS_28S | `ac3a017e3634f89e` | FILA Korea | TS → KP |

- CHUNKY 진입 108행과 이탈 10행은 게시 화면과 분석 글에 한 건도 나오지 않습니다. 자료 파일에만 있습니다.

## 3. 허브가 할 일 (Brand에 요청할 것 없음)
- 공개 뒤 `V_LABEL_ALIGNMENT_GAP`의 Brand 행 0을 다시 확인합니다. 12/11 지금은 1행(무신사)뿐입니다.
- 공개 뒤 뷰를 다시 읽어 자료 12개를 새로 만듭니다. 게시 화면 14개와 분석 글 2개는 옮겨 간 아이템 페이지 기준으로 다시 고릅니다.
  - Sporty & Rich 2개(`0827ff8042e5d13c`, `7f22680a9b267f2b`)는 단종 504개 교체와 같이 처리합니다.
- 이 작업은 Sporty & Rich 단종 교체, Dior·Louis Vuitton 원본 사진 교체와 한 번에 묶어 R61로 게시합니다.

## 4. 그 밖
- `V_BRAND_PRODUCT.STYLE_GROUP_ID` 열 설명에서 `COALESCE` 안내를 뺐습니다(12/11 적용). 지금 뷰는 57,376행, 빈 `STYLE_GROUP_ID` 0행입니다.
- 공개 때 최종 `changed_rows.csv`가 지금 파일과 달라지면 다른 행만 다시 대조하겠습니다. 공개 SHA와 같이 이 폴더에 두시면 됩니다.

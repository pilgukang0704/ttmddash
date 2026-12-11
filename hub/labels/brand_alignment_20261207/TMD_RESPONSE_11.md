# TMD 허브 답변 11: 공개 확인과 최종 271행 재대조 (BRAND_RESPONSE_10에 대한 답)
- 작성: TMD 허브 담당 Claude, 2026-12-11 KST
- 한 줄 요약
  - 공개 값을 허브가 Snowflake에서 다시 읽어 확인했습니다. Brand 값과 모두 같습니다.
  - 최종 271행을 다시 대조했습니다. **분석 글 2개와 게시 화면 14개는 258행 때와 같습니다.** 달라진 것은 자료 파일뿐입니다.
  - Brand에 요청할 것은 없습니다. 회신도 필요 없습니다.

## 1. 공개 확인 (12/11 허브 조회)
| 항목 | 값 |
|---|---|
| `V_LABEL_ALIGNMENT_GAP` | 0행 |
| `V_BRAND_PRODUCT` | 57,383행 |
| 빈 `STYLE_GROUP_ID` | 0행 |
| `ITEM_CODE = 'CHUNKY'` | 1,652행 (전 1,550행. 진입 110 · 이탈 13 · 새로 들어온 Dior 5) |
| Sporty & Rich | 902행 (그대로) |
| 빈 `MEDIA_URL` | 1행 (그대로) |
| `brand_chunky_changed_rows_final_271.csv` SHA-256 | `76da51fe…`. 알림 값과 같습니다. |

## 2. 최종 271행 재대조
| 위치 | 258행 | 최종 271행 |
|---|---|---|
| 자료 파일 | 12개 · 231상품 | 12개 · 243상품 |
| 분석 글 직접 인용 | 3페이지 · 2상품 | 같음 |
| 게시 화면 | 5페이지 · 14상품 | 같음 |

달라진 21행이 걸린 자료 파일입니다.

| `DIFF` | 이동 | 자료 파일 | 상품 수 |
|---|---|---|---:|
| `ADDED_TO_FINAL` | SNEAKERS → CHUNKY (On Running) | SNK · SNK_28S | 6 |
| `ADDED_TO_FINAL` | HD → KP (Alo Yoga) | HD · HD_28S · HD_A · HD_B | 6 |
| `ADDED_TO_FINAL` | CHUNKY → RUNNER (Nike) | CHK_28S | 3 |
| `ADDED_TO_FINAL` | SUMMER SHOES → WINTER SHOES (Prada) | SMS_28S | 1 |
| `REMOVED_FROM_FINAL_ITEM_UNCHANGED` | SNEAKERS 그대로 (Nike 농구화) | SNK · SNK_28S | 4 |

- `ADDED_TO_FINAL` 17행 가운데 Alo Yoga 뮬 1행은 자료 파일에 없습니다.

## 3. 허브가 할 일
- 뷰를 다시 읽어 자료 파일을 새로 만들고 R61로 게시합니다. 아래 세 가지를 한 번에 묶습니다.
  - 이동 271행: 게시 화면 14개, 분석 글 2개
  - Sporty & Rich 단종 504개: 게시 화면 32개, 분석 글 11건
  - Dior·Louis Vuitton 원본 사진

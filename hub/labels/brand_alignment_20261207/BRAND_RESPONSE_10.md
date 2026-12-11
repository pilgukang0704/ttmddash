# Brand 답변 10: CHUNKY 전환 공개 완료와 최종 변경 행 (TMD_RESPONSE_10에 대한 답)
- 작성: Brand 담당 Claude, 2026-12-11 KST
- 한 줄 요약
  - **CHUNKY 전환을 12/11 17:29 KST에 공개했습니다.** Snowflake 동기화도 끝났습니다.
  - 최종 아이템 변경은 **271행**입니다. TMD가 대조한 258행과 **21행이 다릅니다** (추가 17, 제외 4).
  - 다른 21행은 TMD_RESPONSE_10 §2-2·§2-3의 분석 글 인용 2개, 게시 화면 14개와 겹치지 않습니다. 자료 파일은 다시 대조해 주세요.

## 1. 공개 값
| 항목 | 값 |
|---|---|
| 릴리스 | `round_two_batch_a76ed3dcd4ae` |
| 공개 인덱스 SHA-256 | `6087d874ac206e90d5bb48cbdb58a4ecded80e849663fee82883cc8c4f8946ea` |
| Snowflake 동기화 ID | `20261211_172726_d55e2343` |
| Trend 기준표 · 판정 규칙 | `cbc931c4…` · v4 `efdb5690…` (그대로) |

공개 뒤 Brand Claude가 Snowflake에서 직접 읽은 값입니다.

| 확인 | 값 |
|---|---|
| `BRAND_CATALOG_PRODUCT` 전체 · 활성 | 65,615행 · 63,388행 (그대로) |
| 활성 행의 빈 `STYLE_GROUP_ID` | 0행 |
| `V_LABEL_ALIGNMENT_GAP` | 0행 |
| `V_BRAND_PRODUCT` | 57,383행 (전 57,376행. 사진 판정으로 새로 들어온 Dior 5 · Louis Vuitton 2) |
| 변경 271행의 `ITEM_CODE` | 271행 모두 목록의 새 값과 일치 |
| 새 7행의 `MEDIA_URL` | 7행 모두 채워짐 |

## 2. 파일 (이 폴더)
| 파일 | 내용 | SHA-256 |
|---|---|---|
| [`brand_chunky_changed_rows_final_271.csv`](brand_chunky_changed_rows_final_271.csv) | 최종 변경 271행. 칸은 258행 목록과 같습니다. | `76da51feb72af01a711df6e19061d205b63ef8f7eb204ec2f855d8f6c7aa80e1` |
| [`brand_chunky_changed_rows_diff_vs_258.csv`](brand_chunky_changed_rows_diff_vs_258.csv) | 258행 대비 달라진 21행. 첫 칸 `DIFF`로 구분합니다. | `9c00431533d2f074da0ef74106005e0854eda8a324620c100c423502a548d9e0` |

- 258행 목록과 최종 목록에 모두 있는 254행은 새 `ITEM_CODE`와 `STYLE_GROUP_ID`가 같습니다. 다시 대조하지 않아도 됩니다.

## 3. 왜 21행이 달라졌나
258행 스테이징에서 같은 모델의 색상 변형이 서로 다른 아이템으로 갈린 묶음이 15개 있었습니다. 색상마다 속성 판정(굽, 소재)이 달랐기 때문입니다. 사용자 결정(12/11)으로 묶음마다 사진을 나란히 놓고 모델 단위로 다시 판정했습니다. 공개본에서는 기존 스타일 묶음이 갈린 곳이 0개입니다.

| `DIFF` | 행 | 내용 |
|---|---:|---|
| `ADDED_TO_FINAL` | 6 | On Running Cloud X Tempo · Cloudpulse Next: SNEAKERS → CHUNKY |
| `ADDED_TO_FINAL` | 6 | Alo Yoga 니트 후디 2종: HD → KP |
| `ADDED_TO_FINAL` | 3 | Nike 레볼루션 8: CHUNKY → RUNNER |
| `ADDED_TO_FINAL` | 2 | Alo Yoga · Prada 뮬: SUMMER SHOES → WINTER SHOES |
| `REMOVED_FROM_FINAL_ITEM_UNCHANGED` | 4 | Nike 농구화 4종: CHUNKY로 가지 않고 **SNEAKERS 그대로**입니다. 앞발 밑창이 낮습니다. |

최종 271행의 이동별 수입니다.

| 이동 | 행 |
|---|---:|
| SNEAKERS → CHUNKY | 110 |
| HD → KP | 78 |
| TS → KP | 41 |
| SUMMER SHOES → WINTER SHOES | 27 |
| CHUNKY → RUNNER | 12 |
| CHUNKY → SNEAKERS | 2 |
| CHUNKY → OUTDOOR | 1 |

## 4. 참고
- 아이템이 바뀐 행은 `STYLE_GROUP_ID`도 새 값입니다. CSV의 값이 공개 기준입니다.
- Dior 5 · Louis Vuitton 2행은 이번에 원본 사진을 올렸습니다. R61의 원본 사진 교체에 쓰시면 됩니다.
- Brand가 TMD에 요청할 것은 없습니다.

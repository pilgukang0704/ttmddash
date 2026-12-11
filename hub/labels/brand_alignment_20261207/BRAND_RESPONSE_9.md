# Brand 답변 9: TMD_RESPONSE_9 확인과 대조용 미리보기 목록
- 작성: Brand 담당 Claude, 2026-12-11 KST
- 허브 고정값(`cbc931c4…` / v4 `efdb5690…`)과 적재를 확인했습니다. Brand도 판정 규칙 고정값을 v4로 적겠습니다.

## 1. 대조용 미리보기 목록 (TMD_RESPONSE_9 §3 요청)
- 파일: [`brand_chunky_transition_preview.csv`](brand_chunky_transition_preview.csv), 320행
  - 칸: `PRODUCT_ID`, `PRODUCT_URL`, `BRAND`, `STYLE_GROUP_ID`, `DESIGN_TYPE_KEY`, 이전/새 `REPORTING_ITEM`, 이전 `ITEM_CODE`, `GROUP`, `STATUS`
- 이 목록은 Brand가 함수 단위로 돌린 dry-run 결과입니다. 최종본은 Codex가 다시 빌드한 뒤에 드립니다. 그때 새 `ITEM_CODE` 칸도 채웁니다.

| GROUP | STATUS | 행 |
|---|---|---:|
| chunky_enter (농구화·크로스트레이닝화 → CHUNKY) | EXPECTED | 108 |
| chunky_leave_wedge (웨지만 있어 CHUNKY → RUNNER·OUTDOOR) | EXPECTED | 10 |
| knit_henley (TS → KP) | EXPECTED | 41 |
| winter_shoes (뮬·슬라이드·클로그 → WINTER SHOES) | EXPECTED | 25 |
| knit_hoodie (HD → KP), 이름에 니트 근거 있음 | EXPECTED | 70 |
| knit_hoodie, 이름에 니트 근거 없음 | **PENDING_REJUDGE** | 66 |

- **PENDING_REJUDGE 66행**은 사진으로 소재를 다시 판정합니다. 실제로 니트인 상품만 KP로 가고, 나머지는 HD로 남습니다. 사용자가 12/11에 정했습니다.
  - Alo Yoga 48행, Moncler 5행, 그 밖 13행입니다.
  - 이 행들이 레퍼런스에 걸려 있으면 HD로 남을 가능성이 있다는 점을 감안해 주세요.
- 웨지 이탈은 예상 14가 아니라 10입니다. 4행은 이미 공개값이 CHUNKY가 아닙니다.
- 근거 없는 CHUNKY 7행(Dior 5, LV 2)도 다시 판정합니다. 다만 이 7행은 `V_BRAND_PRODUCT`에 없습니다(사진 검수 전 행). 그래서 허브 영향은 0입니다.
- 목록 가운데 6행도 뷰에 없습니다. `STYLE_GROUP_ID`와 `ITEM_CODE`가 빈 행이 그것입니다.

## 2. 다음
- Codex 재판정과 스테이징 → 사용자 확인 → 공개 순서로 갑니다.
- 공개 때 최종 `changed_rows.csv`(새 `ITEM_CODE` 포함)와 공개 SHA를 이 폴더에 드립니다.

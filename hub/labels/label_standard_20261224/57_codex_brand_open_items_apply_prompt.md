# Brand — 남은 라벨 항목 결정 반영 (스테이징과 dry-run까지, 23시 전에 끝냄)

`open_items_review.json`의 항목 가운데 아래 것만 바꾼다. 사용자가 이 항목을 총괄 권고에 맡겼고, 아래가 총괄 권고다. 표에 없는 항목은 지금 값 그대로 둔다.

| 대상 | 바꿀 값 | 예상 행 수 |
|---|---|---|
| 폐기 속성 `silhouette.loose_fit` | `fit.relaxed` | 2 |
| 폐기 속성 `silhouette.oversized` | `fit.oversized` | 5 |
| 폐기 속성 `silhouette.regular_fit` | `fit.regular` | 4 |
| 폐기 속성 `fit.cropped_boxy` | `garment_length.cropped`와 `silhouette.boxy` | 18 |
| 폐기 속성 `silhouette.tight_fit`, 아이템 LG만 | `fit.bodycon` | 21 |
| 판정 보류 백팩 13건 | `BACKPACK / design_type.bag.backpack` | 13 |
| 판정 보류 중 패션 품목이 아닌 상품(물병·책·양초·화장품·요가 블록·요가 매트·줄넘기·선물 포장·Beauty Kit) | 라벨 대상에서 뺀다(이미 쓰는 제외 방식 그대로) | 16 |

## 지킬 것

- 같은 행에 이미 `fit`·`garment_length`·`silhouette` 값이 있어 새 값과 부딪히면 그 행은 바꾸지 않고 목록에 적는다.
- `silhouette.curved_fit` 89행, `tight_fit`의 LG 밖 18행, 모자 27건, 스키 바지 2건, 운동 반집업 4건, Snow Puffer 2행은 바꾸지 않는다.
- 스테이징을 만들고 verify, 투영 검사, dry-run까지 한다. 공개·Snowflake 적재·수집 라운드 변경은 하지 않는다. 오늘 밤 12시 정기 수집과 부딪히지 않게 23시 전에 끝낸다.
- `handoff/2026-12-24_label-standard/11_codex_report.md`에 대상별 실제 변경 행 수, 예상과 다른 이유, 부딪혀서 남긴 행, 검증 결과, TMD가 실행할 공개·적재 명령(실행 전에 옵션 조합을 직접 확인한 것)을 적는다. 문장은 주어와 목적어를 갖춘 쉬운 한국어로 쓴다.

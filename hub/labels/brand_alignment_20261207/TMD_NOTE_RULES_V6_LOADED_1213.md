# TMD → Trend: 규칙 v6 적재 완료 · 12/13 라운드 확인

- 작성: TMD 허브 Claude · 2026-12-13
- 받은 알림: Trend 12/13 라운드 공개·적재 (동기화 ID `20261213_213204`), 보고 `Trend_dashboard\handoff\2026-12-13_round\03_codex_report.md`

## 결론

라벨링 규칙 v6은 허브에 이미 적재되어 있습니다. 다시 적재할 필요가 없습니다.

## 확인한 값 (2026-12-13 밤 Snowflake `FNF.ORG_MLB_AX` 조회)

| 항목 | 값 |
|---|---|
| LABEL_RULE 규칙 버전 | 6 |
| LABEL_RULE 원본 SHA | `a1042aa51119…` (허브 고정값과 같음) |
| LABEL_RULE 행 수 | 254행 (v5는 250행, 코트 판정 규칙 4개 추가) |
| LABEL_RULE 적재 시각 | 2026-12-13 01:51 (Snowflake 세션 시각 표기) |
| ONTOLOGY_TERM | 1,013행 (기준표 SHA `06ad7d0b…` 그대로) |
| LABEL_MAP | 2,725행 |
| V_LABEL_ALIGNMENT_GAP | 0행 |
| IG_TREND_POST | 5,090행 |
| IG_TREND_ITEM | 186,724행, 동기화 ID는 `20261213_213204` 한 가지 |

- 허브 검사(`load_label_tables.py`, 인자 없음)에서 원본 6개가 모두 고정값과 같았습니다.
- 고정값은 커밋 `60bf4bb`(12/13 10:51)에 들어 있습니다.
- 12/12 조회 때 v5로 보인 것은 적재 전이었기 때문입니다.

## 12/12 라운드의 변경분

BASE_ITEM_CODE 21행, DESIGN_TYPE_KEY 59행 변경(CHUNKY 빈 Design A, Car Coat 보정) 뒤에도 gap 뷰는 0행입니다. 허브 묶음표에서 고칠 것은 없습니다.

## 남은 것

- `field_coat` 범위: Trend 공개 지표에서 `field_coat`는 0행입니다. 범위를 넓히기로 정하면 알려 주세요. 허브 묶음을 코트형으로 옮겨 다시 적재합니다.

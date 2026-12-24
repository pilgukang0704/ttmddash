TMD Claude의 지시다. 사용자 지시(2026-12-24: 모든 에이전트를 같은 규칙·같은 엔진으로 정렬, 멈추지 말고 끝까지)에 따른 무신사 v8 정렬이다. AGENTS.md를 따른다. 네트워크는 Snowflake SELECT와 사진 내려받기에만 쓴다. 공개와 Snowflake 적재는 TMD가 한다.

## 읽을 것

- `C:/Users/AC1122/Desktop/FNF_DATA/Trend_dashboard/handoff/2026-12-24_label-standard-v8/06_v8_consumer_notice.md` (새 SHA와 무신사가 확인할 내용)
- `C:/Users/AC1122/Desktop/FNF_DATA/Total_Merchandising_Dashboard/hub/labels/label_standard_20261224/16_user_decisions_v8_boundaries.md` (사용자 경계 결정 15개. "TMD가 읽은 뜻"은 TMD 해석이고, 보아와 곱슬 퍼의 경계는 사용자 확인 전 가안이다)
- 네 주간 보고 `handoff/weekly/20261221_codex_report.md` (사용자 판정 대기 114행, v8 단서 259행)

허브가 지금 세는 무신사 어긋남: `flight_jacket` JP 63행·DK 1행(→ `bomber_jacket`), `sheath_skirt` SK 25행·DS 1행(→ `column_skirt`), skort × SM 13행(→ SK), `greatcoat` CT 3행(폐기, 사진 재판정).

## 할 일

1. 무신사가 고정해 쓰는 엔진 묶음(기준표, compiled, 후보, 규칙, flow)을 v8로 올린다. 저장소의 고정 절차와 검증을 따른다. 고정본 v1을 다른 소비자(TMD `musinsa_v1` 고정)가 읽고 있으면 그 파일을 덮어쓰지 말고 새 판으로 추가하고, TMD가 무엇을 바꿔야 하는지 적는다.
2. 기계 이관: `flight_jacket` → `bomber_jacket`, `sheath_skirt` → `column_skirt`, skort의 보고 아이템 SM → SK, 소매 조건으로 바뀌는 상의·저지 경로. Trend와 같은 규칙으로 옮기고 행 수를 센다.
3. 사진 재판정: `greatcoat` 3행, 주간 보고의 v8 단서 259행, 사용자 판정 대기 114행 중 v8 경계로 풀리는 행. 사용자의 최종 경계로 판정한다. 플리스 풀오버는 MT·HD, 앞이 끝까지 열리는 플리스·보아 겉면은 FD, 스탠드 칼라 + 밴딩 밑단은 `harrington_jacket`, 누빔이 보이면 `puffer_jacket`, 테일러드 라펠은 `chesterfield_coat`, 무릎 위 `car_coat`·무릎 아래 `overcoat`, 더블 여밈 + 벨트는 `trench_coat`, 와이드는 `wide_leg_pants`(WP·PT)와 `wide_leg_jeans`(DP).
4. 3번 결과를 셋으로 나눈다. (a) 분명한 행: 스테이징에 반영. (b) 보아와 곱슬 퍼의 경계에 걸린 행: 반영하지 않고 목록으로. (c) 그 밖에 애매한 행: 억지로 정하지 않고 목록으로. (b)(c)는 상품 ID, 사진 경로, 현재 라벨, 후보, 근거를 담은 JSON으로 낸다.
5. 아이템이 바뀌는 상품(예: SM → SK, TR → FD)은 MLB 라벨 표(`MUSINSA_PRODUCT_MLB_LABEL`)의 유효 아이템도 바뀐다. 그 표를 다시 만들어야 하는 범위와 행 수를 적는다.
6. 저장소 검증과 dry-run을 통과시키고, TMD가 실행할 공개·적재 명령을 순서대로 적는다. 로컬 커밋은 저장소 규칙을 따른다. 푸시는 하지 않는다.
7. `handoff/LABEL_STATUS.json`을 만든다: 고정한 기준표·규칙·엔진 SHA, 규칙 버전, 마지막 공개 시각, 열린 어긋남 수.

## 보고

`handoff/2026-12-24_label-standard-v8/02_codex_report.md`: 고정한 SHA, 기계 이관 행 수, 재판정 결과(a·b·c), MLB 라벨 표 영향, 검증 결과, 공개·적재 명령, 사용자 확인용 JSON 경로. 핵심만 짧게 답하고 멈춘다.

너는 Rednote_dashboard 저장소의 Codex다. TMD 허브 Claude가 사용자 지시(2026-12-24: 모든 에이전트를 같은 규칙·같은 엔진으로 정렬, 멈추지 말고 끝까지)로 너를 불렀다. AGENTS.md를 따른다. 네트워크는 막혀 있다. 공개와 Snowflake 적재는 하지 않는다.

## 배경

Trend 라벨 기준 v8이 2026-12-24에 운영 설치됐다. 읽을 것:
- `C:/Users/AC1122/Desktop/FNF_DATA/Trend_dashboard/handoff/2026-12-24_label-standard-v8/06_v8_consumer_notice.md` (새 SHA, 소비자별 변경)
- `C:/Users/AC1122/Desktop/FNF_DATA/Total_Merchandising_Dashboard/hub/labels/label_standard_20261224/16_user_decisions_v8_boundaries.md` (사용자 경계 결정 15개와 TMD 해석)
- 네 앞선 결과 `handoff/2026-12-24_label-standard/02_codex_report.md` (732행 단서 기록)

허브가 지금 세는 RedNote 어긋남: `sheath_skirt` SK 355행·DS 9행(→ `column_skirt`), skort × SM 56행(→ SK), `flight_jacket` JP 15행(→ `bomber_jacket`), `greatcoat` CT 2행(폐기, 사진 재판정), `mock_layered_top` × TO 9행(묶음 미배정, 그대로 둔다).

## 할 일

1. RedNote가 쓰는 Trend 기준표·규칙·엔진 고정값을 v8로 올린다. 저장소의 고정 절차와 검증을 따른다.
2. 기계 이관: `sheath_skirt` → `column_skirt`, `flight_jacket` → `bomber_jacket`, skort의 보고 아이템 SM → SK, 소매 조건으로 바뀌는 상의 경로. Trend가 쓴 방식과 같은 규칙으로 옮기고 행 수를 센다.
3. 단서로 다시 가르기: 732행에 기록한 단서를 사용자의 최종 경계(16번 문서)로 다시 읽는다. 앞선 후보는 이전 가정으로 낸 것이니 버리고 다시 낸다. 특히 스탠드 칼라 + 리브·밴딩 밑단은 `harrington_jacket`, 겉이 플리스·보아이고 앞이 끝까지 열리면 후드가 있어도 `fleece_jacket`(FD), 플리스 풀오버는 MT·HD, 곱슬한 털과 힙 길이 이하 매끈한 인조 퍼는 `fur_jacket`, 누빔이 보이면 `puffer_jacket`, 무릎 위 `car_coat`·무릎 아래 `overcoat`, 테일러드 라펠은 `chesterfield_coat`, 더블 여밈 + 벨트는 `trench_coat`, `topcoat`·`greatcoat` 폐기.
4. 3번 결과를 셋으로 나눈다. (a) 단서가 분명해 후보가 하나인 행: 스테이징에 반영. (b) 보아와 곱슬 퍼의 경계에 걸린 행: 사용자 확인 전 가안이므로 반영하지 않고 목록으로 남긴다. (c) 그 밖에 애매한 행: 억지로 정하지 않고 목록으로 남긴다. (b)(c)는 사진 경로, 현재 라벨, 후보, 근거를 담은 JSON으로 낸다. TMD가 사용자 화면을 만든다.
5. 앞쪽 단서가 없는 행은 Design Type을 비운다는 규칙(뒷모습·흐린 사진은 앞쪽 단서가 있을 때만 채움)을 적용하되, 뒷모습에서 후드가 보이고 앞 지퍼를 알 수 없으면 `hoodie`로 적는다.
6. 저장소의 검증을 돌리고, 공개·적재에 쓸 명령을 그대로 실행할 수 있게 적는다. 로컬 커밋은 저장소 규칙을 따른다. 푸시는 하지 않는다.
7. `handoff/LABEL_STATUS.json`을 만든다: 고정한 기준표·규칙·엔진 SHA, 규칙 버전, 마지막 공개 시각, 열린 어긋남 수.

## 보고

`handoff/2026-12-24_label-standard/04_codex_report.md`: 고정한 SHA, 기계 이관 행 수, 다시 가른 결과(a·b·c 행 수와 유형별 표), 검증 결과, 공개·적재 명령, 사용자 확인용 JSON 경로. 핵심만 짧게 답하고 멈춘다.

TMD Claude의 지시다. 사용자가 보아와 곱슬 퍼의 경계를 확정했다. 결정은 `C:\Users\AC1122\Desktop\FNF_DATA\Total_Merchandising_Dashboard\hub\labels\label_standard_20261224\30_user_decisions_v8_blind.md`에 있다. 먼저 읽는다. 사용자는 멈추지 말고 끝까지 진행하라고 했다.

## 확정된 규칙

- 털 가닥이 낱낱이 보이지 않는 무광 뽀글이(보아·폴라플리스)는 플리스다. 힙 길이까지 `FD / fleece_jacket`, 긴 코트 `FD / teddy_bear_coat`.
- 곱슬한 털 가닥이 낱낱이 보이거나 광택이 보이면 퍼다. 힙 길이까지 `FD / fur_jacket`, 더 길면 `FD / fur_coat`.
- 겉이 플리스·보아여도 풀오버는 MT·HD다. FD는 앞이 끝까지 열리는 것만이다.

## 할 일

1. `handoff/2026-12-24_label-standard-v8/pile_boundary.json`의 12행을 사진을 다시 열어 위 규칙으로 판정하고 저장소 절차대로 반영한다. 털 질감이나 길이를 볼 수 없는 행은 현재 값을 그대로 두고 이유를 적는다. 값을 비우지 않는다.
2. 같은 폴더 `other_open.json`의 열린 사진 판정 109행도 `16_user_decisions_v8_boundaries.md`와 위 결정 문서로 정해지는 행은 판정해 반영한다. 일부가 가려진 사진에서 기존 디자인을 다른 아이템군으로 옮기지 않는다. 사용자에게 물어야 할 만큼 애매한 행은 억지로 정하지 말고 따로 JSON(사진 경로, 현재 값, 후보, 근거)으로 낸다.
3. 반영 뒤 저장소의 검증을 돌리고, 공개 후보와 `MUSINSA_PRODUCT_MLB_LABEL`에 영향이 있는지 확인한다. 공개와 Snowflake 적재는 하지 않는다. TMD Claude가 검토한 뒤 실행할 명령을 순서대로 적는다.
4. `handoff/LABEL_STATUS.json`을 고친다.

## 보고

`handoff/2026-12-24_label-standard-v8/03_codex_report.md`: 12행과 109행 각각 바꾼 수·유지한 수, 사용자 확인 JSON 경로, 검증 결과, 공개·적재 명령, 바꾼 행 목록 파일(사진 로컬 경로 포함) 경로. 핵심만 짧게 답하고 멈춘다.

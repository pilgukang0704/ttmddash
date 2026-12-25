TMD Claude의 지시다. 04 보고서(보아·퍼 2차)의 3행은 다섯 명령을 모두 실행했다(무신사 MLB 라벨 40,559행 / 7,998상품).

사용자가 `2026-12-24_mlb-label-load/04_codex_report.md` 4절의 두 질문에 답했다(`C:\Users\AC1122\Desktop\FNF_DATA\Total_Merchandising_Dashboard\hub\labels\label_standard_20261224\20_user_decisions_mlb_mapping.md`의 "추가 결정").

- 무신사 NECK_TYPE `shirt_collar` 206행(WS·OP·PQ·MT) → MLB 라벨 `Collar`
- 리브 칼라 37행(DV·FD·TR·VT·WJ) → MLB 라벨 `Rib Neck`. JP는 지금처럼 `Baseball Rib`.

## 할 일

1. 두 대응을 MLB 라벨 대응 규칙에 넣고 무신사 MLB 라벨을 다시 계산한다. 상태는 `photo`에서 `mapped`로 바뀐다. WS의 끝 공백이 있는 `Collar `는 `Collar`로 적는다. `Open Collar`로 이미 정해진 행은 건드리지 않는다.
2. T몰에 같은 조건의 행(셔츠 칼라, 이 다섯 품목의 리브 칼라)이 `photo`로 남아 있으면 같은 대응을 적용하고 수를 적는다. 없으면 없다고 적는다.
3. 그 뒤 내용이 바뀌는 행 수를 직전 적재와 대조한다. 대상이 아닌 행이 바뀌면 멈추고 보고한다.
4. 테스트, dry-run, Snowflake 읽기 검증을 돌린다. 적재는 하지 않는다. TMD Claude가 실행할 명령을 순서대로 적는다.

## 보고

`handoff/2026-12-24_mlb-label-load/05_codex_report.md`: 바뀌는 행 수(품목별), 남은 `photo` 행 수, 검증 결과, 실행 명령. 핵심만 짧게 답하고 멈춘다.

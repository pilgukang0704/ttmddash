TMD Claude의 지시다. 03 보고서의 변경 10행은 검토를 마치고 다섯 명령을 모두 실행했다(상품 표 10행 갱신, 무신사 MLB 라벨 40,544행).

사용자가 보아·퍼 사용자 확인 5행을 정했다. `C:\Users\AC1122\Desktop\FNF_DATA\Total_Merchandising_Dashboard\hub\labels\label_standard_20261224\36_user_decisions_pile_round2.md`의 무신사 표를 읽는다.

## 할 일

1. 5행의 사용자 확정값을 정답으로 삼아, 현재 값과 다른 행을 스테이징한다. 현재 값과 같은 행은 "사용자 확인 완료"로 닫는다.
2. 나머지 기타 104행은 사용자에게 묻지 않는다. 앞 여밈을 볼 수 없는 상품 사진이므로 "판정 불가, 현재 값 유지"로 닫고 `handoff/LABEL_STATUS.json`에 그 수를 적는다.
3. 검증과 dry-run을 돌린다. 공개와 Snowflake 적재는 하지 않는다. TMD Claude가 실행할 명령을 순서대로 적는다.

## 보고

`handoff/2026-12-24_label-standard-v8/04_codex_report.md`: 바꾼 행과 닫은 행 수, MLB 라벨 행 수 변화, 검증 결과, 실행 명령. 핵심만 짧게 답하고 멈춘다.

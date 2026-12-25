# Trend 4단계 — 사용자 확인 46장 결정 반영 (공개 후보까지)

사용자가 4단계 확인 화면 46장에 답했다. 결정 파일은 `C:\Users\AC1122\Desktop\FNF_DATA\Total_Merchandising_Dashboard\hub\labels\label_standard_20261224\47_user_decisions_trend_stage4.json`이다. 키는 `게시물 ID:조각 ID`이고, 값은 사용자가 고른 Design Type이다. `FD / fleece_jacket`처럼 아이템이 함께 적힌 값은 아이템까지 그 값으로 둔다. Design Type만 적힌 값은 v8 기준표에서 그 Design Type이 허용되는 아이템으로 둔다(예: `fleece_jacket`은 FD, `teddy_bear_coat`는 FD, `fur_jacket`·`fur_coat`·코트류는 기준표 경로대로).

## 할 일

1. 46행의 현재 운영 값을 사용자 결정과 대조한다. 같으면 그대로 두고, 다르면 사용자 결정으로 바꾼다. "모르겠다, 지금 값 유지" 2행은 바꾸지 않는다.
2. 바꾸는 행은 아이템과 Design Type만 바꾼다. 다른 속성은 사용자 결정과 모순될 때만 고치고(예: 소재 단서), 값을 비우지 않는다. 46행 밖의 행은 건드리지 않는다.
3. 이 결정은 사용자 확인값이다. 이후 재판정에서 다시 바뀌지 않게 기존 사용자 결정 고정 방식(이전 `30_user_decisions_v8_blind`, `36_user_decisions_pile_round2`를 반영한 방식)과 같은 곳에 기록한다.
4. 검사(기준표·규칙 v8 검증, 테스트)를 돌리고 공개 후보를 만든다. S3 공개와 Snowflake 적재는 하지 않는다. TMD가 검토한 뒤 실행한다.

## 보고서

`handoff/2026-12-24_label-standard-v8/10_codex_report.md`에 적는다: 46행 표(키, 이전 값, 사용자 결정, 바뀜 여부), 바뀐 행 수, 검사 결과, 후보 커밋·SHA, TMD가 실행할 공개·적재 명령. 문장은 주어와 목적어를 갖춘 쉬운 한국어로 쓰고, 라벨값은 원문 표기 그대로 적는다.

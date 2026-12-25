# Brand — 남은 라벨 항목의 사용자 확인 자료 만들기 (라벨·공개본은 바꾸지 않음)

오늘 밤 12시에 `Brand_Nightly_Collection`이 돈다. 이 작업은 23시 전에 끝내고, 수집 라운드 파일과 운영 라벨은 건드리지 않는다.

남은 항목은 셋이다.

- 폐기 속성이 남은 157행: 착용 사진이 없어 다시 판정하지 못한 행
- 판정 보류 64건
- Snow Puffer 2행

## 할 일

1. 세 묶음의 현재 건수를 운영 자료에서 다시 세고, 위 숫자와 다르면 이유를 적는다.
2. 157행을 "폐기 속성값 × 아이템" 조합으로 묶는다. 조합마다 행 수, v8 기준표에서 그 뜻을 대신하는 값의 후보, 대표 상품 3개를 적는다. 후보가 하나뿐이고 사진으로 확인되는 조합은 `"proposal"`에 그 값을 적고, 사진으로 알 수 없는 조합은 `"proposal":"사용자 확인"`으로 둔다. 단서가 안 보인다는 이유로 값을 비우자고 제안하지 않는다.
3. 판정 보류 64건과 Snow Puffer 2행은 건마다 보류 이유, 후보 라벨, 사진을 적는다.
4. 대표 사진을 `handoff/2026-12-24_label-standard/open_items_img/`에 긴 변 480px `.jpg`로 저장한다. 이미 받아 둔 원본만 쓴다. 새로 내려받지 않는다.
5. `handoff/2026-12-24_label-standard/open_items_review.json`을 쓴다. 형식: `{"retired_attr":[{"attr","value","item","rows","candidates":[…],"proposal","samples":[{"id","brand","name","img"}]}],"pending":[{"id","brand","name","reason","candidates":[…],"img"}],"snow_puffer":[…]}`.
6. `handoff/2026-12-24_label-standard/10_codex_report.md`에 건수와 묶음 수, 사진이 없어 자료를 못 만든 건수를 적는다.

## 지킬 것

- 운영 라벨, 스테이징, 공개본, Snowflake는 바꾸지 않는다. 네트워크 요청을 하지 않는다.
- 보고서 문장은 주어와 목적어를 갖춘 쉬운 한국어로 쓴다.

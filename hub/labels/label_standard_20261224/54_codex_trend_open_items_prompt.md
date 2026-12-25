# Trend — 남은 라벨 항목 점검 (운영 라벨·공개본은 바꾸지 않음)

허브 불일치 뷰에 Trend 행이 12행 남아 있다(폐기 속성 1조합, `baggy`). 4단계 보고서에는 거래 보류 5행도 있다.

## 할 일

1. 폐기 속성 12행: 행마다 지금 값, 사진에서 보이는 단서, v8 기준표에서 대신할 값의 후보를 적는다. 사진으로 확인되는 행은 제안 값을 적고, 확인되지 않는 행은 "사용자 확인"으로 둔다. 단서가 안 보인다는 이유로 값을 비우자고 제안하지 않는다.
2. 거래 보류 5행: 행마다 보류된 이유와 풀기 위해 필요한 것을 적는다. 규칙 v8로 바로 정해지는 행은 제안 값을 적는다.
3. 17행의 사진을 `handoff/2026-12-24_label-standard-v8/open_items_img/`에 긴 변 480px `.jpg`로 저장한다. 로컬에 있는 사진과 사내 보관 주소(S3·CloudFront)만 쓴다.
4. `handoff/2026-12-24_label-standard-v8/open_items_review.json`(형식: `[{"kind":"retired_attr"|"held","id","item","design_type","current","candidates":[…],"proposal","reason","img"}]`)과 `11_codex_report.md`를 쓴다.

## 지킬 것

- 운영 라벨, 후보 커밋, 공개본, Snowflake는 바꾸지 않는다.
- 보고서 문장은 주어와 목적어를 갖춘 쉬운 한국어로 쓴다.

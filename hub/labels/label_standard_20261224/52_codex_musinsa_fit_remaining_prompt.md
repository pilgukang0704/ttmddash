# 무신사 MLB 핏 — 남은 3조합의 사용자 확인 자료 만들기 (라벨·표는 바꾸지 않음)

OP·TO·VT의 `fit.relaxed` 146상품은 기획표 후보가 `Comfortable`, `Over` 둘뿐이라 `FIT_INFO1`이 비어 있다. 사용자가 사진을 보고 품목마다 값을 고를 수 있게 자료만 만든다.

## 할 일

1. 품목(OP, TO, VT)마다 `fit.relaxed` 상품 8개를 고른다. 순위가 높은 상품부터 고르고, 같은 브랜드는 2개까지만 넣는다.
2. 각 상품의 대표 사진을 `handoff/2026-12-24_mlb-label-load/fit_remaining_img/<품목>_<GOODS_NO>.jpg`로 저장한다. 긴 변을 480px로 줄인다. 사진을 받지 못한 상품은 다음 순위 상품으로 바꾼다.
3. `handoff/2026-12-24_mlb-label-load/fit_remaining_review.json`을 쓴다. 형식: `[{"item":"OP","label":"fit.relaxed","count":91,"candidates":["Comfortable","Over"],"samples":[{"goods_no":…,"brand":…,"name":…,"img":"fit_remaining_img/OP_….jpg"}]}]`.
4. 같은 품목에서 `fit.regular`와 `fit.oversized`가 어느 MLB 값으로 들어갔는지와 그 상품 수를 각 항목의 `"context"`에 적는다.

## 지킬 것

- 라벨, 승인 설정, Snowflake 표는 바꾸지 않는다. 적재 파일도 만들지 않는다.
- 사진은 무신사 상품 사진 주소에서만 받는다. 403·429가 나오면 멈추고 보고한다.
- 끝나면 만든 파일 경로와 품목별 표본 수를 세 줄로 보고한다.

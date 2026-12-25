# Brand 큐롯 17행 — 사용자 결정 (2026-12-24, 2차)

사용자가 `review/brand_ambiguous_2.html`에서 사진을 보고 고른 값이다. 후보 목록은 Brand `handoff/2026-12-24_label-standard/culottes_recheck_candidates.json`이다.

| product_id | 결정 |
|---|---|
| ae86f3ffca8dd6a7 | SM / bermuda_shorts |
| 1a916435a2d0e7b2 | SM / bermuda_shorts |
| 67088a6a3b87eda7 | SM / bermuda_shorts |
| 88c10b562c2e8d77 | SM / bermuda_shorts |
| 3eae37e3d6ab5e5c | SM / bermuda_shorts |
| c8b9244f23e91646 | WP / 와이드 팬츠 |
| 7a365ffcbbb914d1 | WP / 와이드 팬츠 |
| 740a70cffe4924b1 | WP / 와이드 팬츠 (wide_leg_pants) |
| ec3b63b023ab4f97 | WP / 와이드 팬츠 (wide_leg_pants) |
| d06e1738ecadae84 | WP / 와이드 팬츠 (wide_leg_pants) |
| 654928d682322988 | DP / 와이드 진 (wide_leg_jeans) |
| 49562c310cc1e51d | WP / culottes 그대로 |
| f513c6c6ffb0e809 | WP / culottes 그대로 |
| 89918a9e608d618f | WP / culottes 그대로 |
| 039523209bb0c971 | WP / culottes 그대로 |
| 71996070d78973a6 | SM / culottes 그대로 |
| 143b7f34ec22a489 | SM / culottes 그대로 |

## 집계

| 결정 | 행 |
|---|---:|
| SM / bermuda_shorts | 5 |
| WP / 와이드 팬츠 | 5 |
| DP / 와이드 진 | 1 |
| culottes 그대로 (WP 4, SM 2) | 6 |

## 적용

- `bermuda_shorts` 5행과 "그대로" 6행은 Trend 기준표에 있는 값이라 바로 적용할 수 있다.
- "와이드 팬츠" 5행과 "와이드 진" 1행은 1차 결정의 7행과 같은 문제다. Trend 기준표에 `wide_leg_pants`·`wide_leg_jeans`라는 Design Type이 없다. 1차 7행과 합쳐 13행이 이 용어를 기다린다. 용어를 새로 만들지는 Trend v8 결정 목록에서 정한다. 그때까지 13행은 지금 값을 유지한다.
- `SM / culottes`는 지금 기준표에서 `culottes`의 허용 아이템(PT·WP·DP·LG)에 SM이 없다. "그대로"로 정한 2행은 값을 바꾸지 않되, 공개 검사에 걸리는지 Brand Codex가 확인한다.
- Brand 적용은 플리스 재지시(`11_codex_brand_step1d_prompt.md`)가 끝난 뒤 같은 Codex에게 이어서 시킨다.

## 3차 — CELINE 2행 (2026-12-25)

사용자가 `review/brand_celine_culottes.html`에서 고른 결과다.

| product_id | 확정값 |
|---|---|
| 71996070d78973a6 | WP / wide_leg_pants |
| 143b7f34ec22a489 | WP / wide_leg_pants |

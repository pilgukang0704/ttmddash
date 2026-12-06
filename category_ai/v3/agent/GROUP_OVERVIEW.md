# ACC 그룹 개요 페이지 — 분석 지시서 (2026-12-06, 계획 `plan/ACC_GROUP_PLAN.md` 2·5·6절)

그룹(HEADWEAR · BAG · SHOES · ETC_ACC)마다 한 장. 질문은 하나다:
**그룹 안 하위 카테고리 비중이 26 판매 · 27 RAW 구성 · 시장(무신사 · 인스타 · 티몰)에서 어떻게 다른가 → 다음 시즌 어느 하위 카테고리를 늘리고 줄이나.**
세부 구성(라이프스타일 × 핏, 물량 계산)은 하위 페이지가 한다. 개요는 하위 카테고리 사이의 비중만 본다.

- 자료: `packs/GRP_<GROUP>.json`(`scripts/build_group_pack.py`) · 하위 정의 `plan/acc_groups.json` · 완료된 하위 페이지 `analysis/<STEM>.json`(인용만).
- 결과: `analysis/GRP_<GROUP>.json` → 검사 `scripts/validate_group.py GRP_<GROUP>` ✗0 → 화면 `scripts/build_group_site.py GRP_<GROUP>` → `site/GRP_<GROUP>.html`.
- 규칙은 `agent/RULES_DIGEST.md` 2절(숫자) · 3절(문장) · 3-AA(ACC 관점) · 3-AB(작은 칸은 신호)를 그대로 따른다. 이 파일은 그 위에 개요 형식만 정한다.

## 1. 쓰는 순서 — 분석 먼저, 결론은 마지막
1. 팩을 다 훑는다: `share`(비중 표) → `subs[].seasons`(지역별 판매 · 작년 · 이니셜/리오더 · 시장) → `always_on`(상시 모델) → `tmall_group`(F/W 티몰).
2. `share.reading` → `shift` → `market` → `always_on` → `extra_sections` → `cards` → `decisions` → `limits` 순서로 쓴다.
3. **`top` 은 맨 마지막에** 위 분석의 결론만 모아 쓴다(화면에서는 맨 위에 보인다).
4. 다 쓴 뒤 처음 보는 담당자로서 다시 읽는다 — "무엇 대비? 어느 시즌? 어느 지표?"를 되묻게 되는 문장을 고친다.

## 2. 형식 (`analysis/GRP_<GROUP>.json`)
```
{"kind":"group_overview", "group":"HEADWEAR", "stem":"GRP_HEADWEAR", "as_of":"2026-11-29",
 "top": {                            // 맨 위 결론 (키 이름이 headline 이면 build_site.py index 가 깨진다 — 문자열로 읽음) — 지금 → 다음 시즌, S/S·F/W 각각 한 줄
   "SS": {"now":"26S 에 무엇이 어땠나(한 문장)", "next":"28S 에 어느 하위 카테고리를 늘리고 줄이나(한 문장)", "evidence":[...]},
   "FW": {"now":"26F(진행 중, 11/29 누적) …", "next":"27F …", "evidence":[...]}},
 "share":  {"reading":[{"text","evidence"}] 3~5, "conclusion":"한 문장"},   // 표는 화면이 팩 share·subs 로 그린다
 "shift":  {"SS":{"rows":[{"sub","verdict","text","evidence"}], "conclusion"}, "FW":{…}},
           // verdict ∈ "구성 > 판매" | "구성 < 판매" | "비슷" | "판매 없음" — 판매 비중 대비 RAW 모델 비중
 "market": {"SS":{"text":[{"text","evidence"}], "conclusion"}, "FW":{…}},   // S/S 에 티몰 금지
 "always_on": {"subs":["CBC"], "text":[{"text","evidence"}], "conclusion"},
 "extra_sections": [{"id","title","text":[{"text","evidence"}], "conclusion"}],   // 팩 meta.overview_sections 중 상시 모델 밖(예: 햇 F/W)
 "cards": [{"sub","line","action","links":[{"stem","label","status"}], "page_quote"?, "evidence"}],
           // 하위 카테고리마다 1장(상시 모델 제외). action ∈ 확대|유지|축소|점검
           // status ∈ "완료"(site/<stem>.html 있음) | "시범 작성 중" | "준비 중" | "이 페이지"(개요 절)
           // page_quote = 완료된 하위 페이지 결론을 글자 그대로(근거 src "page")
 "insights": [{"type","text","evidence"}] 2~3,   // 표만 봐선 모르는 것: 숨은 승자·숨은 위험·지역 차이·시점·자료 간 충돌·시장 공백
 "decisions": [{"id","question","options":[],"recommend","why","evidence"}] 2~5,   // recommend 는 options 중 하나와 글자 같게
 "limits": [{"text"}] 2 이상,
 "derived": [{"name","expr","value"}]}   // 차이·비율은 모두 여기 계산식으로
```

## 3. 섹션별 내용
- **top**: `now` = 판매 시즌 사실(하위 카테고리 판매 비중 · 판매율 · 작년 대비), `next` = 다음 시즌 하위 카테고리별 방향("A 는 RAW n개를 늘리지 않고, B 는 …"). S/S 다음 시즌 = 28S(기준 27S RAW), F/W 다음 시즌 = 27F(기준 27F RAW).
- **share**: 표(화면 자동) = 26S·26F 입고 · 판매 · 판매율 · 판매 시즌 모델 수 · 27S·27F RAW 모델 수 · 리오더 비중. `reading` 은 표만 봐선 모르는 것(판매 비중 > 입고 비중 = 입고보다 잘 팔림, 모델당 입고, 상시 모델이 그룹보다 큰 것 등).
- **shift**: 하위 카테고리마다 "판매 비중 X% · RAW 모델 비중 Y%" → 구성이 판매보다 큰/작은 칸. 모델 비중은 큰 칸일수록 판매 비중보다 작게 나오는 게 보통이라(모델당 물량이 큼) **26 모델 비중 → RAW 모델 비중 이동**도 같이 본다. '만든 만큼 팔린' 착시는 판매 비중 vs 입고 비중으로 거른다.
- **market**: 하위 카테고리별 무신사 랭킹 상품 수 · 인스타 게시물 수(시즌 창) · 최근 증감(무신사 4주 · 인스타 8주 대 그 전). 최근 증감은 11월 기준이라 **S/S 칸에는 쓰지 않는다**(계절 밖). 티몰은 F/W 만(26FW 중국 지사 주간 리포트). 시장 성장률은 참고 — 물량에 곱하지 않는다. 무신사 랭킹은 2026-08-06 부터라 S/S 무신사 숫자는 8월분뿐임을 밝힌다.
- **always_on**: 상시 1모델(클래식 볼캡 CP66 · CP77)은 구성 분석 없이 물량 · 판매율 · 이니셜/리오더 · 작년 대비만. 그룹 비중 표에는 넣지 않는다(넣으면 다른 칸이 모두 작아 보인다).
- **cards**: 한 줄 결론(지금 숫자 → 다음 시즌 방향) + 하위 페이지 링크. 하위 페이지가 없으면 status '준비 중'(링크 없음), 시범 중이면 '시범 작성 중'. 완료 페이지는 `page_quote` 로 그 페이지 결론(verdict.do)을 글자 그대로 옮긴다.
- **decisions**: 개요에서만 정할 수 있는 것(하위 카테고리 사이 비중 · 한 그룹 안 칸을 넣고 빼기 · 상시 모델 운영). 하위 페이지가 정할 세부(핏 · 컬러 · 물량)는 넣지 않는다.
- **limits**: 진행 중 시즌 · 무신사 랭킹 기간 · 인스타 키워드 집계 · 티몰 F/W 만 · 상시 모델 제외 등.

## 4. 숫자 · 문장 규칙 (RULES_DIGEST 요약 — 검증기가 본다)
- 숫자는 팩 값 그대로. 차이 · 비율 · 합은 `derived` 계산식. 문장 속 숫자는 모두 팩 · derived · 인용한 하위 페이지 근거에 있어야 한다.
- 근거: `{"src":"pack","ref":"<팩 경로>","value":"<그 값>"}`. 경로는 점으로 잇고, 목록은 번호 또는 `sub` 이름(`subs.UBC.seasons.26S.sales_by_region.TTL.st`, `share.26F.rows.BNE.sale_pct`). 하위 페이지 인용은 `{"src":"page","ref":"UBC_28S:verdict.do","value":"<글자 그대로 일부>"}`.
- 진행 중 시즌(26F)은 판매율 · 판매를 말할 때 "11/29 누적" · "진행 중" · "25F 같은 주" 중 하나를 같은 문장에 쓴다.
- 'n배' 는 "무엇의 X%가 무엇 Y%의 n배". 지표 없는 % 금지. 통계 · 약어(η², 지수, YoY, TTL, 설명력) 금지. 'PREP' 대신 'RAW', '장수' 대신 'pcs'.
- 행동은 "무엇을 RAW n개에서 m개로" — m 이 계산식에 없으면 "n개를 늘리지 않는다 / 하위 페이지 계산을 따른다"로 쓰고 새 숫자를 만들지 않는다.
- 모호한 동사(보강 · 강화 · 최적화 · 재편 · 효율화)는 숫자 없이 쓰지 않는다. 할인 제안 금지. 의인화 금지.
- 작은 칸(판매 시즌 모델 3개 미만 · 판매 비중 3% 미만)은 '신호'로만 쓴다.
- 한국과 중국이 다르면(리오더 비중 · 판매율) 따로 쓴다.

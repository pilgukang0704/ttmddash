# Codex 작업 — 카테고리 AI 페이지 full 방식으로 쓰기

작업 폴더 = 이 폴더(category_ai/v3). 한국어로 쓴다. Python 은 `python -X utf8`.

## 할 일 (대상: 프롬프트에서 준 STEM 한 개)
`analysis/<STEM>.json` 을 **full 방식**으로 완성한다. 지금 파일은 '절약형(core)'이라 plan_top·parts·next_plan·bridge·decisions·verdict·glossary·derived 만 있다.
- 이 부분은 이미 사람 검토(독자 검토·최종 재검토)를 통과했다 → **물량·결정·모델 수는 바꾸지 말고 살린다**(고칠 때는 이유가 분명할 때만).
- `"mode":"core"` 를 지우고, 빠진 섹션을 모두 쓴다: headline, summary, kpis, situation, sales, labels, insights, directions, strategy, plan_check, market, sns, voc, news, gaps, data_gaps, common_axes.
- 형식·깊이 예시: `analysis/TS.json`(F/W)·`analysis/TS_28S.json`(S/S). 키 이름·구조를 그대로 따른다. 스키마 `agent/OUTPUT_SCHEMA.md`.

## 읽을 것 (순서)
0. `AGENTS.md` — 사용자와 세운 분석 방향성(자동 적용, 꼭 따를 것).
1. `agent/CATEGORY_ANALYST.md` — 원본 규칙서. **처음부터 끝까지 전부 읽는다**(특히 3-I 인용, 3-K 인스타, 3-M 라벨값+품번, 3-O~3-Z). 뒤 절이 앞 절을 고친다.
1-1. `agent/RULES_DIGEST.md` — 요약 규칙 + 최신 절(3-AA ACC·3-AB 모델 1개 칸·**3-AC VOC 행동형·3-AD 인용 사진**). 원본과 다르면 이 파일이 이긴다.
2. `packs/<STEM>_brief.md` — 요약서(숫자 경로 포함). 세부는 `packs/<STEM>.json` 을 검색(통째로 읽지 말 것).
3. `research/<STEM>_web.md`, 그룹 조사 `research/G_*_web.md` — 웹 기사·경쟁사(인용 가능).
4. `review/<STEM>.json` — 사람 독자 검토에서 나온 지적과 해결(같은 실수 반복 금지).
5. 예시 `analysis/TS.json` — 필요한 섹션만 골라 본다.

## 숫자 규칙 요점
- 숫자는 자료(pack·요약서·웹 조사)·계산식(`python -X utf8 scripts/scale.py --alloc <STEM>`)에 있는 값만. 차이·비율은 `derived` 에 계산식.
- 물량은 계산식 값만. 임의 장수 금지.

## 완료 조건 (모두 통과해야 끝)
0. 인용 사진은 `find_market.py` 후보에서 고르고, `review/<STEM>_photo_check.json`(사진 확인표)이 있으면 ok=false 인 인용을 모두 바꾼다.
1. `python -X utf8 scripts/validate_analysis.py <STEM>` 오류 0 (분량 문턱 포함: 9만 자 이상·섹션 모두).
2. `python -X utf8 scripts/check_page.py <STEM>` 문제 0.
3. `python -X utf8 scripts/build_site.py <STEM>` 성공.
오류가 나면 메시지대로 고치고 다시 돌린다.

## 하지 말 것
- `analysis/<STEM>.json` 외 파일 수정 금지(scripts·packs·plan·agent·다른 페이지). 임시 스크립트는 `%TEMP%` 아래.
- 게시(publish.py)·git 금지.
- DS LAB 공유본을 근거로 쓰지 않는다. 할인(마크다운) 제안 금지.

## 마지막 메시지
섹션별 글자 수, 검증기·점검기 결과, 판단이 애매했던 점을 한국어로 짧게.

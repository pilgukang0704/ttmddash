# 비교 실험 — 카테고리 페이지를 처음부터 쓰기 (HD 후드 티셔츠, 26F 판매 → 27F 기획)

작업 폴더 = category_ai/v3. 대상 STEM 은 프롬프트에서 준다(HD_A 또는 HD_B — 자료는 HD 와 같다). 한국어. Python 은 `python -X utf8`.
**`analysis/<STEM>.json` 하나만** 쓴다(지금은 item·stem·as_of 만 있는 빈 파일). 다른 파일 수정 금지(임시 파일은 %TEMP% 아래). 게시·git 금지. 다른 STEM(HD, HD_A/HD_B 중 남의 것) 건드리지 말 것.

## 목표
MLB 상품기획 담당자가 27F 후드 티셔츠를 얼마나(물량)·어디를(라이프스타일×핏 칸·한국/중국)·무엇으로(신규·주력·뺄 것) 할지 결정하게 하는 분석. **자료를 읽고 스스로 판단해 결론을 낸다**(앞선 결론 없음). 깊이가 핵심이다: 왜 팔렸고 왜 안 팔렸나(원인), 반대 근거와 그 처리, 지역 차이, 시점 착시, 그 판단이 27F 구성·물량·결정에 어떻게 이어지는가.

## 읽을 것
0. `AGENTS.md`(사용자와 세운 분석 방향성 — Claude가 분석한 것처럼).
1. `agent/CATEGORY_ANALYST.md` 전체(원본 규칙서 — 뒤 절이 앞 절을 고친다), `agent/RULES_DIGEST.md`(최신 절 3-AA~3-AD가 이긴다), `agent/OUTPUT_SCHEMA.md`.
2. `packs/<STEM>_brief.md`(요약서), 세부는 `packs/<STEM>.json` 검색, `packs/<STEM>.md`(숫자 요약표).
3. `research/<STEM>_web.md`, `research/G_HOODIE_FW_web.md`(웹 기사·경쟁사).
4. `review/HD.json` — 앞선 독자 검토 지적(같은 실수 금지).
5. 형식 예시: `analysis/TS.json`(F/W full 페이지).

## 규칙 요점
- 물량: `plan_top.cells` 를 정하고 `python -X utf8 scripts/scale.py --alloc <STEM>` 결과만 쓴다(임의 장수 금지).
- 문장: 라벨값이 주어, MLB 모델은 '이름(품번)' 예시(3-M). VOC 는 27F 개선/강화 + 대상 라벨·품번(3-AC).
- 인용 사진(3-AD): `scripts/find_market.py <STEM> ...` 로 후보를 뽑고, **후보 사진을 직접 열어 보고** 고른다(img 를 %TEMP%에 내려받아 이미지 보기). 1인 착장·상품이 또렷·문장의 모양이 보이는 것만. 없으면 억지로 붙이지 않는다.

## 완료 조건
1. `python -X utf8 scripts/validate_analysis.py <STEM>` 오류 0 (분량 9만 자 이상·섹션 전부·VOC·품번·인용 모양 포함).
2. `python -X utf8 scripts/build_site.py <STEM>` 성공 → `python -X utf8 scripts/check_page.py <STEM>` 문제 0.

## 마지막 메시지
27F 결론 3줄(물량·칸·신규/주력), 가장 중요한 판단 3개와 그 근거, 스스로 본 약점, 섹션별 글자 수.

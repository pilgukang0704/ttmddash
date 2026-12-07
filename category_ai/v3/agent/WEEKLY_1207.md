# 12/7 첫 주간 갱신 + 라벨값 표기 정리 (페이지당 한 번에)

작업 폴더 `category_ai/v3`, python 은 `python -X utf8`. 이번 주 = `review/weekly/2026-12-06/`, 지난주 사본 = `history/2026-11-29/`.
맡은 페이지를 **하나씩 끝까지**(1 → 2 → 검사) 처리한 뒤 다음 페이지로 간다.

## 1. 주간 변경 처리 — `agent/WEEKLY_FIX.md` 그대로
- 읽는 것: `review/weekly/2026-12-06/<STEM>_change_bundle.md` 하나(B·C·검사가 잡은 것·A?). 분석 파일·팩은 경로·키로 필요한 곳만.
- 판매 주가 11/29 → 12/6 으로 바뀌었다(F/W). '11/29 누적' 같은 기준 날짜 글자도 '12/6 누적'으로. S/S 는 26S 마감 그대로(시장·발주만 바뀜).
- 물량이 바뀐 페이지는 헤드라인·요약·결정·시나리오의 pcs·%가 `scale.py --alloc <STEM>` 과 모두 같은지 마지막에 맞춘다.

## 2. 라벨값 표기 정리 (사용자 12/7 재지적)
규칙: 라벨값은 RAW 표기 그대로 쓰고, 뜻이 필요하면 한국어 일반 명사만 붙인다. 한국어로 옮기는 것은 중국어뿐.
- '평직' → 'Plain 조직' · '곡선/커브드' → 'Curved'(필요하면 'Curved 핏') · '기모' → 'Brushed' · '골지' → 'Rib' · '쭈리/프렌치테리' → 'French Terry'
- 음역도 라벨값으로: '스트리트' → 'Street', '올드머니' → 'Oldmoney', '세미오버' → 'Semi Over', '웰니스' → 'Wellness', '어센틱 핏' → 'A Fit' …
- 계절 라벨(Fall·Hot Summer 등)은 **라벨을 가리킬 때만** 바꾼다('가을·겨울 시즌' 같은 일반 문장은 그대로).
- 용어 풀이(`value`/`ko`/`means` 객체)의 `ko` 에 번역어를 넣지 않는다 → `ko` 는 'Plain 조직'처럼 라벨값+일반 명사, 뜻은 `means` 에.
- **바꾸지 않는 것**: 상품 이름(품번과 같이 나오는 한국어 상품명, 예: '여성 경량 후드 커브패딩'), 경쟁사·무신사 상품명, 중국어 원문의 한국어 번역, 라벨값을 가리키지 않는 일반 패션 단어(니트·집업·후드·카고 바지 등 문맥상 라벨이 아닌 것).
- 후보 목록: `review/label_ko/<STEM>.md`(사전 기반이라 오탐이 많다 — 위 기준으로 판단). 끝나면 `python -X utf8 scripts/label_ko_hits.py <STEM>` 로 다시 뽑아 남은 것이 모두 '바꾸지 않는 것'인지 확인.
- 수정은 `review/weekly/2026-12-06/<STEM>_label_edits.json` → `scripts/apply_edits.py`. 숫자는 건드리지 않는다.

## 검사 (페이지마다)
`validate_analysis.py <STEM>` 오류 0 · `build_site.py <STEM>` · `check_page.py <STEM>` 문제 0 · `page_text.py <STEM>` ·
`impact_map.py --page-diff history/2026-11-29/page/<STEM>_page.txt review/<STEM>_page.txt --out review/weekly/2026-12-06/<STEM>_page_diff.md`

## 지켜야 할 것
숫자는 팩·계산식에서만, 'pcs', 쉬운 한국어, 통계 용어·할인 제안 금지, 분석→결론. scripts/·hub/·맡지 않은 STEM·analysis/WP.json 수정 금지. git·게시 금지. 백그라운드 감시 셸 금지.
`review/<STEM>.json` 에 `weekly_1207` 키로 기록: {fixed_checks, rewritten_conclusions:[{where, before, after, why}], c_added, label_changes, label_kept_reason, open:[]}.

## 보고 (한국어, 짧게, 페이지별)
검증 오류·화면 문제 전→후, 방향이 바뀐 결론(무엇이 무엇으로, 왜), C 에서 넣은 것, 라벨 표기 바꾼 수 / 남긴 수(이유), 못 고친 것.

## 주의 — 자동 A 교체가 망가뜨린 값 (12/7 첫 페이지에서 발견)
자동 교체가 숫자만 보고 바꿔서 숫자가 아닌 글자를 망가뜨린 곳이 있다. 변경 묶음과 별개로 **이번 주 바뀐 글자 전체를 한 번 훑는다**:
`python -X utf8 scripts/impact_map.py --page-diff history/2026-11-29/page/<STEM>_page.txt review/<STEM>_page.txt` 를 먼저 보거나, `review/weekly/2026-12-06/<STEM>_weekly_auto_edits.json` 의 old→new 를 본다.
- 시즌 코드('26F'→'28F'), 날짜('11/29'→'14/29'), 가격('49,000원'→'49,245원'), 다른 칸의 같은 숫자(비중이 판매율로 바뀜) 등 → 지난주 사본(`history/2026-11-29/analysis/<STEM>.json`)과 팩 값으로 되돌리거나 바로잡는다.

## 컬러 표기 (사용자 12/7 결정)
컬러도 라벨값 그대로: '브라운'→'brown', '네이비'→'navy', '블랙'→'black', '그린'→'green' … (팩·RAW 에 적힌 표기 그대로, 대소문자 포함). 상품명 속 컬러·인용문은 그대로.

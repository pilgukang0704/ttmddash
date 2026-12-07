# 주간 갱신 — 변경 묶음 처리 지시 (12/7)

`scripts/weekly_update.py` 가 새 주 자료로 pack 을 다시 만들고, 숫자만 바뀐 문장(A)은 이미 자동으로 고쳤다. 이 작업은 **남은 것만** 고친다. 페이지를 처음부터 다시 쓰지 않는다.

## 읽는 것 (이것만 — 분석 파일·팩을 통째로 읽지 않는다)
1. `review/weekly/<이번 주>/<STEM>_change_bundle.md` — 이번 주 할 일 전부.
   - `## D` 가 있으면 고치지 말고 바로 보고(전면 재분석은 사용자가 정한다).
   - `## B 부분 수정` — 자료가 바뀌어 결론이 흔들릴 수 있는 문장.
   - `## C 새 근거 후보` — 새 시장 상품·게시물 등. 넣을지 판단(억지로 넣지 않는다).
   - `## 검사가 잡은 것` — **반드시 0으로.** 숫자 출처 없음, 계산식에 없는 pcs, 선택지 물량 ≠ 계산식.
   - `## A? 한 번 보기` — 합·차·기간 표현이라 자동으로 못 바꾼 문장. 맞으면 그대로.
2. 필요한 값만 팩에서 키로 찾는다(`packs/<STEM>.json` 의 그 경로, `python -X utf8 scripts/scale.py --alloc <STEM>` 의 물량).
3. 규칙은 `agent/RULES_DIGEST.md` 에서 필요한 절만.

## 고치는 법
- 수정안을 `review/weekly/<이번 주>/<STEM>_fix_edits.json` `{"edits":[{"path":".a[0].b","old":"…","new":"…"}]}` 로 쓰고 `python -X utf8 scripts/apply_edits.py <STEM> <그 파일>`.
- 숫자는 팩·계산식 값만. 물량(pcs)은 `scale.py --alloc` 값만 — 선택지·시나리오 물량은 그 선택지 칸으로 다시 계산한 값(`agent/NEW_1206B.md` '결정 선택지 물량').
- 숫자가 바뀌어 **방향이 바뀐 문장**(평균 위↔아래, 늘림↔줄임, 순위, 강함↔약함)은 자료를 다시 보고 분석→결론 순서로 새로 쓴다. 숫자만 바꿔 끼우지 않는다.
- 헤드라인·요약·결정 문장은 본문 숫자와 같은지 마지막에 한 번 맞춘다(한 곳만 바뀌고 다른 곳은 옛 숫자로 남는 일이 가장 흔하다).
- F/W 진행 중 시즌: '11/29 누적' 같은 기준 날짜 글자도 이번 주 판매 주로 바꾼다.
- 'pcs', 쉬운 한국어, 통계 용어 금지, 할인 제안 금지(기존 규칙 그대로).

## 끝나면
1. `python -X utf8 scripts/validate_analysis.py <STEM>` 오류 0 · `build_site.py` · `check_page.py` 문제 0 · `page_text.py`.
2. 바뀐 화면 줄 다시 뽑기: `python -X utf8 scripts/impact_map.py --page-diff history/<지난주>/page/<STEM>_page.txt review/<STEM>_page.txt --out review/weekly/<이번 주>/<STEM>_page_diff.md`
3. 보고(한국어, 짧게): 고친 문장 수, 방향이 바뀐 결론(무엇이 무엇으로, 왜), C 에서 넣은 것, 못 고친 것.

## 하지 않는 것
scripts/·다른 STEM·hub/ 수정, git commit, 게시(publish.py), 백그라운드 감시 셸.
독립 검토는 지휘자가 바뀐 화면 줄(`<STEM>_page_diff.md`)만 따로 맡긴다.

## 결정 조건이 바뀌면 권고를 바꾼다 (사용자 12/7)
- "매주 분석에 토대로 변경된 사항은 적용해야지." 결정이 "칸 판매율이 지역 평균보다 높으면 늘린다"처럼 조건부이고 이번 주 팩 값이 그 조건을 넘었거나 아래로 내려왔으면, 사용자에게 묻는 열린 결정으로 남기지 말고 **페이지 규칙대로 권고를 바꾼다**: plan_top.cells·lifestyles 의 모델 수 → `scale.py --alloc` 으로 물량 → 결정의 recommend·options·why(바뀐 이유 한 문장) → 그 숫자를 인용한 모든 문장.
- 예: 12/7 TS D3 — 한국 Street × Slim 이 한국 평균의 0.99배로 내려와 늘린 한국 모델 2개(3FTSS9374·3FTSS0374)를 빼 23→21개.

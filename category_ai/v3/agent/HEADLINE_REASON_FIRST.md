# 12/14 헤드라인 개편 — "이유 → 결론" (R71)

작업 폴더 `category_ai/v3`. python `C:/Users/AC1122/Desktop/FNF_DATA/venv_py311/Scripts/python.exe -X utf8` (PYTHONIOENCODING=utf-8).

## 사용자 지시(그대로)
"사람은 결론을 보기 위해 근거를 판단하지. 넌 근거보다는 일단 결론부터 말하는데 헤드라인부터 바꿔야 해. 어떠한 이유 때문에 이렇게 해야 한다, 라고 바꾸고 … 지금보다 더 나은 판단을 할 수 있게 변경해."

## 틀
**[판단을 가른 근거 — 페이지에 이미 있는 숫자 1~2개] 때문에(·라서·여서·므로), [행동 결론]합니다.** 한 문장, 존댓말.
- 근거는 장식이 아니라 "이 숫자가 달랐다면 결론이 달라졌을" 결정적 근거를 고른다. 같은 페이지 본문(desc·근거·derived)에 이미 있는 숫자만. 새 숫자·새 사실 금지.
- '결론 — 이유' 순서(…합니다 — 왜냐하면) 금지. 문장 맨 앞이 결론 동사로 시작하지 않게.
- 근거와 결론이 서로 맞는지 다시 본다. 근거가 결론을 받치지 못하면(예: 판매가 강한데 줄인다) 페이지 본문과 결정 객체를 읽고 근거를 바로 고르거나, 정말 모순이면 고치지 말고 보고에 적는다.
- 라벨값은 RAW 영어 그대로, 'pcs', 'n개에서 m개로', 통계 용어·약어 금지, 할인 제안 금지.

## 바꿀 칸(페이지마다)
레이아웃 파일 = `analysis/layout/<STEM>.json` (TR 만 `analysis/TR.json` 안의 `layout`).
1. `layout.category.head` — 페이지 맨 위 제목. 110자 안, pcs·물량·입고 단어 금지(구성 전략).
2. `layout.plan[0..4].head`, `layout.dna[1].head` — 앞의 꼬리표("라인별 방향 — ", "세 가지 시나리오 — " 등)는 두고 그 뒤를 이유 → 결론으로. 100자 안.
3. `layout.ui.v47.life.<Lifestyle>.head` — 지금 "모델 수를 …로 줄입니다 — 이유" 꼴 → "이유라서 모델 수를 …로 줄입니다".
4. `plan_top.headline`, `headline`(analysis 파일) — 이유 → 결론. plan_top.headline 은 기존 검사대로 '27F RAW n개 → m개'(또는 28S 는 '27S RAW') 비교 기준 유지·품번 금지.
5. `verdict.do` — 짧게 이유 → 결론(검증기 길이 규칙 지킴).
6. 리뷰 칸 `layout.sales[].head`, `layout.dna[0].head` 는 사실 진술이라 억지로 바꾸지 않되, "원인 → 결과" 순서가 자연스러우면 그렇게.
예)
- 전: "27F 바람막이는 RAW 33개에서 14개를 빼고 중국용 겨울 Brushed 안감 커브 바람막이 1개를 더해 20개로 구성합니다"
  후: "26F 판매의 73.2%를 낸 Outdoor × Over × 2L 커브 바람막이를 27F RAW가 Semi Over로 바꿨기 때문에, Over로 되돌리고 RAW 33개를 20개로 줄입니다"
- 전: "모델 수를 27F RAW 12개에서 8개로 줄입니다 — 26F 판매 5개보다는 많고, …"
  후: "26F Wellness가 한국 판매율 11.8%로 가장 약했기 때문에, 모델 수를 27F RAW 12개에서 8개로 줄이고 한국은 Over 1개만 냅니다"

## 검사(페이지마다, 전부 통과해야 끝)
- `scripts/validate_analysis.py <STEM>` 오류 0(HAT_28S 의 plan_top.hero 1건만 기존 예외). 검증기에 '이유가 없는 결론' · ''결론 — 이유' 순서' 검사가 들어 있다(12/14 추가).
- `scripts/build_site.py <STEM> --ui47 --out site_round`, `scripts/check_page.py <STEM> --site site_round --txt C:/Users/AC1122/AppData/Local/Temp/claude/s/947386890104/scratchpad/r71/cp` 문제 0.
- 고치기 전 사본: `C:/Users/AC1122/AppData/Local/Temp/claude/s/947386890104/scratchpad/r71/<STEM>_{analysis,layout}.json`. 바꾼 내역(경로·전·후) `review/weekly/2026-12-13/<STEM>_headline_edits.json`.
- 수정은 파이썬으로 해당 키만. 파일을 통째로 여러 번 읽지 말고 키 단위로. 하지 않는 것: publish · git · scripts/ · plan/ · packs/ · 맡지 않은 STEM 수정, 백그라운드 감시 셸.

## 보고(한국어, 짧게)
페이지별 고친 칸 수 / 대표 전·후 1개 / 근거와 결론이 맞지 않아 남긴 곳 / 검사 결과.

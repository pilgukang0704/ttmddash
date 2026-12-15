# 12/14 R71 — 근거와 결론이 어긋난 곳 다시 판단

작업 폴더 `category_ai/v3`. python `C:/Users/AC1122/Desktop/FNF_DATA/venv_py311/Scripts/python.exe -X utf8` (PYTHONIOENCODING=utf-8).
사용자 지시: "지금보다 더 나은 판단을 할 수 있게 변경해." 헤드라인을 "[근거] 때문에 [결론]" 순서로 바꾸자, 근거가 결론을 받치지 못하는 곳이 드러났다. 그곳을 자료로 다시 판단한다.

## 판단 기준(회사 기준 — 그대로)
1. **판매 극대화**: 지역 평균보다 잘 팔린 칸(판매율·판매량)은 줄이지 않고 늘린다(모델·물량). 덜 팔린 칸은 사양을 고쳐 다시 키우거나 줄인다. 수요 기준 보수 배분 금지.
2. **숫자는 계산식에서만**: 물량은 `scripts/scale.py --alloc <STEM>` 결과 또는 이미 있는 계산식. 임의 배분 금지. 구성(plan_top.cells)을 바꾸면 scale.py --alloc 을 다시 돌려 그 값을 쓴다.
3. 근거 모델이 1개뿐이거나 판매 이력이 없으면 '시험'으로 작게, 단 잘 팔린 신호가 있으면 빼지 말고 시험으로 넣는 쪽.
4. 어느 지역이든 발주된 스타일은 구성된 것으로 본다. 라벨값 RAW 영어 그대로, 'pcs', 존댓말, 통계 용어 금지, 할인 제안 금지.

## 할 일(항목마다)
1. 팩(`packs/<STEM>.json`)과 분석 본문에서 그 칸의 26F(28S 페이지는 26S·25S) 한국·중국 판매·입고·판매율·지역 평균, 27F/27S RAW 모델, 발주를 확인한다. 키 단위로 읽고 통째 반복 읽기 금지.
2. 판정:
   - **바꿈**: 기준으로 보면 결론이 틀렸다 → 권고(모델 수·지역·사양·물량)를 바꾸고, 같은 뜻을 쓴 곳 전부(headline·verdict·situation·plan_top·strategy·parts·next_plan·summary·decisions·layout.category/keys/plan/ui.v47)를 같이 고친다. 옛 숫자·옛 모델 수가 0개 남을 때까지 grep.
   - **유지·근거 보강**: 결론이 맞다 → 그 결론을 정한 진짜 근거(자료 숫자)를 찾아 해당 헤드라인·desc 에 "[근거] 때문에 [결론]"으로 넣는다. 근거를 못 찾으면 '바꿈'으로 다시 본다.
3. 검사: `scripts/validate_analysis.py <STEM>` 오류 0(HAT_28S plan_top.hero 1건 기존 예외), `scripts/build_site.py <STEM> --ui47 --out site_round`, `scripts/check_page.py <STEM> --site site_round --txt <내 폴더>/cp` 문제 0.
4. 고치기 전 사본·작업 스크립트는 **내 전용 폴더** `C:/Users/AC1122/AppData/Local/Temp/claude/s/947386890104/scratchpad/rj_<내 이름>/` 에만(다른 에이전트와 공유 금지). 바꾼 내역 `review/weekly/2026-12-13/<STEM>_rejudge_edits.json`.
5. 하지 않는 것: publish · git · scripts/ · plan/ · packs/ · 맡지 않은 STEM 수정, 백그라운드 감시 셸.

## 보고(한국어, 짧게)
항목마다: 판정(바꿈/유지·근거 보강) · 결정한 근거 숫자 · 전 → 후(모델 수·물량) / 검사 결과.

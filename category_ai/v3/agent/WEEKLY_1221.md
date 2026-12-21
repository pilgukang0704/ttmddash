# 12/21 주간 갱신 — 판매 12/20 주차 · RED/티몰/IG/무신사 12/21 자료 (페이지당 한 번에)

작업 폴더 `category_ai/v3`. python 은 `C:/Users/AC1122/Desktop/FNF_DATA/venv_py311/Scripts/python.exe -X utf8` (환경변수 `PYTHONIOENCODING=utf-8`).
이번 주 = `review/weekly/2026-12-20/`(아래 `W`), 지난주 사본 = `history/2026-12-13/`.
맡은 페이지를 **하나씩 끝까지** 처리한 뒤 다음 페이지로 간다. 페이지를 처음부터 다시 쓰지 않는다 — 바뀐 자료가 닿는 문장만 고친다.
방법·규칙·검사·금지 사항은 지난주 지시서 `agent/WEEKLY_1214.md` 와 `agent/WEEKLY_FIX.md` 를 그대로 따르되, 날짜·폴더만 아래처럼 바꿔 읽는다.

## 무엇이 바뀌었나
- 모두 F/W 페이지(27F 기획). 판매 주 12/13 → 12/20. 글 속 '12/13 누적'·'12/13 기준'·'15주' 같은 기준 날짜·주수도 이번 주 값(12/20, 한 주 더)으로.
- 숫자만 바뀐 문장(A)은 자동으로 이미 교체했다. 남은 것은 `W/<STEM>_change_bundle.md` 의 B·C·A?·검사가 잡은 것, 그리고 `scripts/validate_analysis.py <STEM>` 의 지금 오류 목록(이것이 기준).
- 용품 페이지는 이니셜 발주 캐시(`cache/acc_orders_*_26F.json`)도 12/20 으로 다시 받아 계산식 물량을 다시 만들었다. 물량은 `scripts/scale.py --alloc <STEM>` 출력만 쓴다(HOB 는 이번 묶음에 없음). 칸 번호를 옮기지 않는다.
- 시장 자료: `plan/market_signals.json` 이 12/21 14:13 에 새로 받은 값이다(RED·IG 9/1~12/20, 티몰 주간 12/7~12/13, 무신사 12/17). 시장 문장·패널 제목 규칙은 WEEKLY_1214.md 3절 그대로(패널 제목은 `W/<STEM>_market_insight.json`).
- 공통 틀 `analysis/layout/<STEM>.json` 은 자동 단계가 건드리지 않는다 → 옛 숫자를 이번 분석 값에 맞춘다. 적용: `python -X utf8 review/weekly/2026-12-20/apply_layout_edits.py <STEM> W/<STEM>_layout_edits.json`. `ui.v47.focus.as_of` 는 `2026-12-20`.
- 자동 교체가 망가뜨린 글자(시즌 코드·날짜·가격·다른 칸의 같은 숫자)는 `W/<STEM>_weekly_auto_edits.json` 을 훑어 `history/2026-12-13/analysis/<STEM>.json` 과 팩 값으로 바로잡는다.

## 문장 규칙 (사용자 12/18~ 기본값)
humanizer-kr(`C:/Users/AC1122/.claude/skills/humanizer-kr/SKILL.md` 5개 묶음) · 주어와 목적어를 빠뜨리지 않기 · 숫자에는 무엇의 무엇인지 · 라벨값 RAW 영어 · 헤드라인 '[근거] 때문에 [결론]' · 화면에 필드명 금지. 고치는 문장에만 적용한다(안 바뀐 문장은 그대로).

## 검사·금지·보고
- 페이지마다 `scripts/validate_analysis.py <STEM>` **오류 0**. 검증기를 고치지 않는다.
- 하지 않는 것: `build_site.py`·`check_page.py`·`publish.py`, `scripts/`·`hub/`·`plan/` 수정, 맡지 않은 STEM, 28S 페이지, git, 백그라운드 감시 셸.
- 보고(한국어, 짧게, 페이지별): 검증 오류 전 → 후 / 방향이 바뀐 결론(어디가 무엇에서 무엇으로, 왜 — 숫자) / RED·티몰 반영 한 줄 / 남긴 것. 같은 내용을 `W/<STEM>_report.md` 에.

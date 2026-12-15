# 12/14 주간 갱신 2차 — 용품 이니셜 발주 자료(acc_orders) 12/13 반영

작업 폴더 `category_ai/v3`. python 은 `C:/Users/AC1122/Desktop/FNF_DATA/venv_py311/Scripts/python.exe -X utf8` (환경변수 `PYTHONIOENCODING=utf-8`).
이번 주 = `review/weekly/2026-12-13/`(아래 `W`). 1차 지시서 `agent/WEEKLY_1214.md` 의 규칙·검사·금지 사항을 그대로 따른다(빌드·게시·git·scripts/·plan/·다른 STEM 수정 금지).

## 무엇이 바뀌었나 (1차와 다른 점)
- 1차 때 용품 페이지의 이니셜 발주 캐시(`cache/acc_orders_<ALIAS>_<시즌>.json`)가 12/6 상태였다. 지휘자가 12/14 에 다시 받아 팩의 `internal.scale.category.acc`(칸별 이니셜·리오더·12/13 누적 판매·첫 8주 판매·cover·st_avg)와 계산식 물량을 다시 만들었다.
  - F/W: 판매 창이 14주 → 15주(12/13 주차까지). 이니셜·리오더 수량은 대부분 그대로, **판매와 '판매 ÷ 이니셜', cover(물량 배수), st_avg 가 바뀌었다.**
  - UBC_28S: 27S 중국 이니셜 진행분이 910,240pcs → 916,670pcs(동남아 등 102,378 → 105,188).
- 1차 에이전트가 '12/6 누적'·'12/6 기준'으로 남겨 둔 발주 기준 문장(예: "12/6까지 이니셜의 30.7%", "12/6까지 14주", 이어머프 262pcs)은 이제 12/13 값으로 바꾼다. `W/<STEM>_report.md` 에서 1차 에이전트가 '발주 자료가 12/6 그대로'라고 적은 곳을 먼저 읽는다.
- 칸 번호(`acc.cells.<n>`)는 지휘자가 지난 순서로 맞춰 두었다 — 번호를 옮기지 않는다.

## 할 일 (페이지마다)
1. `scripts/validate_analysis.py <STEM>` → 지금 오류 목록이 기준. 대부분 `internal.scale.category.acc.*` 값 불일치와 그 숫자를 쓴 문장, '자료·계산식에 없는 장수'(옛 계산식 물량)다.
2. 계산식 물량: `scripts/scale.py --alloc <STEM>` 출력이 새 값이다. 지난 값은 `C:/Users/AC1122/AppData/Local/Temp/claude/s/947386890104/scratchpad/alloc_cmp/<STEM>_before.txt`, 새 값은 같은 폴더 `<STEM>_after.txt` — 둘을 비교해 바뀐 칸·지역만 고친다. 결정 선택지·시나리오 물량·합계·대비 %도 새 값으로 다시 계산한다(HOB 는 v2: `scripts/acc_v2_attach.py --dec HOB`).
3. 분석 파일은 `W/<STEM>_acc_edits.json` → `scripts/apply_edits.py`, 공통 틀은 `W/<STEM>_acc_layout_edits.json` → `review/weekly/2026-12-13/apply_layout_edits.py`. 근거의 `value`·계산식 값처럼 글이 아닌 값은 파이썬으로 그 키만 고치고 `W/<STEM>_acc_direct.json` 에 경로·전·후를 적는다.
4. **방향이 바뀌는지 본다**: 판매 ÷ 이니셜이 평균 위↔아래로 바뀐 칸, cover 가 1.0 을 넘나든 지역, 결정 조건선을 넘은 것. 바뀌면 분석 → 결론 순서로 그 문장을 다시 쓴다. 결정이 조건부이고 기한 전이면 권고는 그대로 두고 사실만 적는다(1차와 같은 원칙).
5. 공통 틀(`analysis/layout/<STEM>.json`)의 같은 숫자·`ui.v47.focus.basis`·`decision`도 맞춘다.
6. 검사: 오류 0(HAT_28S 는 기존 예외 1). 1차에서 고친 시장 문장·RED·티몰 문장은 건드리지 않는다.

## 보고 (한국어, 짧게, 페이지별)
검증 오류 전 → 후 / 물량이 어디서 얼마로(전체·한국·중국) / 방향이 바뀐 문장 / 남긴 것. `W/<STEM>_report.md` 끝에 "## 2차(발주 자료 12/13)" 절로 덧붙인다.

# 12/14 R69 후속 — 판단 대기 항목 반영(R70)

작업 폴더 `category_ai/v3`. python `C:/Users/AC1122/Desktop/FNF_DATA/venv_py311/Scripts/python.exe -X utf8` (PYTHONIOENCODING=utf-8). W = `review/weekly/2026-12-13/`.
사용자 지시: "다 수정해서 배포해". 규칙: 주간 자료가 결정 조건을 바꾸면 사용자에게 묻지 않고 그 규칙대로 권고 · 물량 · 문장을 바꾼다(결정 판단일 전이라도 이미 조건을 넘었으면 반영).

## 맡은 항목별 할 일
- **LNR 결정 D4**: 한국 12/13 누적 -16.4%로 기준 -10.0%보다 나쁨 → 권고를 두 번째 안("-10.0%보다 나쁨: 한국 6개", options_detail[1]: 이니셜 450,128pcs(+7.5%) · 한국 48,189pcs(+1.1%), 한국 Premium × Height 5개 · Street × Height 0개)으로 바꾼다.
- **UBC 결정 D3**: 한국 누적 차이 -15.3%가 다시 볼 기준 -14.4%보다 벌어짐 → 권고를 "26F 이니셜과 같게(113,550pcs)"로 바꾼다.
- **ETC**: 이어머프 12/27 조건선을 340pcs 고정 대신 계산식 값(지금 358pcs)으로 쓴다(화면 숫자는 계산식에서만). 계산식 출처를 팩 · scale 결과에서 찾아 근거로 단다.
- **UBC_28S 3ACPB327N**: 27S 중국 발주가 6,430pcs 나간 품번이다. 어느 지역이든 발주된 스타일은 구성된 것으로 본다 → 28S 중국에서는 빼지 않고 유지(한국은 기존 판단대로). 모델 수 · 지역 수 · 물량을 다시 맞춘다.
- **RUN_28S + CHK_28S**: RUN_28S OUTDOOR 절이 아직 'Volume × Mesh 러너'를 말하는데 같은 페이지 가격 메모에는 그 러너가 27S RAW에서 빠졌다고 적혀 있다 → 현재 27S RAW · 현재 권고(Curve Runner → Curve Runner 2, 중국 Sportive × Mid 트레일 러너, 한국 beige)에 맞게 OUTDOOR 절을 다시 쓴다. CHK_28S derived에 남은 '17 / 10'을 현재 팩 값으로 고친다.

## 바꿀 때 지킬 것
- 권고가 바뀌면 그 결정만이 아니라 같은 뜻을 쓴 곳 전부를 같이 고친다: headline · verdict · situation · plan_top(category.models_to/regions/물량 · kr_cn · headline) · strategy.region · parts · next_plan · summary · 그리고 `analysis/layout/<STEM>.json`(category.head/desc/path · keys · ui.v47.* · plan). 바꾼 뒤 옛 표현(옛 물량 숫자 · 옛 모델 수)을 파일 전체에서 grep 해 0개가 될 때까지.
- 물량은 계산식에서: 가능하면 `python -X utf8 scripts/scale.py --alloc <STEM>` 결과나 결정 options_detail 에 이미 계산된 값을 쓴다. 임의 배분 금지. 계산식으로 못 내는 숫자는 쓰지 않는다.
- 결정 객체: recommend 를 새 안으로, why 는 "조건을 넘어 바꿨다"를 숫자로(분석 → 결론 순서). 판단일 확인 action 은 '이미 반영'으로 고친다.
- 고치기 전 사본: `C:/Users/AC1122/AppData/Local/Temp/claude/s/947386890104/scratchpad/dec_fix/<STEM>_{analysis,layout}.json`. 바꾼 내역 `W/<STEM>_dec_edits.json`.
- 검사: `scripts/validate_analysis.py <STEM>` 오류 0(기존 예외 외), `scripts/build_site.py <STEM> --ui47 --out site_round`, `scripts/check_page.py <STEM> --site site_round --txt C:/Users/AC1122/AppData/Local/Temp/claude/s/947386890104/scratchpad/dec_cp` 문제 0.
- 글: 숫자는 자료에서만, 'pcs', 라벨값 RAW 영어 그대로, 존댓말, 통계 용어 · 약어 금지, 'n개에서 m개로', 할인 제안 금지.
- 하지 않는 것: publish · git · scripts/ · plan/ · packs/ · 다른 STEM 수정, 백그라운드 감시 셸. 파일을 통째로 여러 번 읽지 말고 키 단위로.

## 보고(한국어, 짧게)
바뀐 권고(전 → 후, 숫자) / 고친 곳 수 / 남은 옛 표현 0 확인 / 검사 결과.

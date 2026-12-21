# 새 판 원고 작성 지시서 (28S 하의·아우터 공통, 12/21)

너는 카테고리 AI 새 판 페이지 하나의 원고 스크립트(scripts/ne_write_<IT>.py)를 쓰고 화면까지 돌린다. 검토·게시는 하지 않는다(메인 세션이 한다).

## 작업 폴더·실행
- 루트: C:\Users\AC1122\Desktop\FNF_DATA\Total_Merchandising_Dashboard\category_ai\v3
- 파이썬: C:/Users/AC1122/Desktop/FNF_DATA/venv_py311/Scripts/python.exe -X utf8
- 자료 묶음은 이미 만들어져 있다(다시 만들지 말 것): new/r79/override/packs/<STEM>.json, review/new/<STEM>_calc.json·.md, research/ne/gap_<STEM>.json, research/ne/tmall_<IT>_26S_products.json, 컬러 계산(ne_color 결과).
- 환경변수: NE_PACKS=<루트>/new/r79/override/packs

## 할 일
1. 먼저 읽기(통째로 여러 번 읽지 말고 필요한 부분만):
   - agent/NE_FULL_ROLLOUT_PLAN.md(전체 계획), agent/WRITING_STANDARD.md(용어표), memory 규칙 요약은 아래.
   - 템플릿: scripts/ne_write_PT.py(하의 팬츠, 가장 가까운 틀), scripts/ne_write_SWT.py(가장 최근 틀). 출력 JSON 구조·블록 키는 이 둘과 똑같이 맞춘다.
   - review/new/<STEM>_calc.md, research/ne/gap_<STEM>.json, 팩 meta·internal.styles.
2. scripts/ne_write_<IT>.py를 새로 쓴다. 틀을 복사해 숫자만 바꾸지 말고, 파일 머리 docstring에 이 품목 사정(모델 수, 판정 결과, 비어 있는 자료, 라벨 칸의 이상한 값)을 적고 그에 맞게 문장을 쓴다.
   - 숫자는 계산 파일·팩·gap에서만 읽는다. 손으로 적은 숫자 금지. 블록마다 근거(ev, ref)를 붙인다.
3. 실행: NE_PACKS=... python scripts/ne_write_<IT>.py → analysis/new/<STEM>.json, 그다음 bash scripts/ne_run_stem.sh <STEM>. 오류가 나면 원인을 고친다. 공용 스크립트(ne_r79_override, ne_build_ui, ne_r8x, ne_merge_r79, ne_market_gap 등)를 고쳐야 하면 그 품목 조건(if ITEM == ...)으로만 고치고, 다른 품목 결과가 바뀌지 않게 한다. 고친 공용 파일은 먼저 history/<파일>.bak_1221_<IT>로 백업한다.
4. 핵심 인사이트 문장 틀은 scripts/ne_assets/insight_spec.json을 직접 고치지 말고 review/new/spec_<STEM>.json에 같은 형식(기존 PT_28S·SWT_28S 항목 참고)으로 써 둔다. 메인 세션이 합친다.
5. ne_run_tail.sh(인사이트·발표본)는 돌리지 않는다.
6. 끝나면 보고: 만든 파일, 품목 사정, 고친 공용 파일과 이유, 남은 문제, 화면에서 확인한 것. 보고는 한국어로 짧게.

## 문장 규칙(꼭 지킬 것)
- humanizer-kr: 주어·목적어를 빠뜨리지 않는다. 숫자에는 "무엇의 무엇"을 붙인다("Slim 판매율은 78.2%"). 번역투·명사 나열·이중 피동·군말·과장 금지. 같은 대상은 같은 이름. 한 글 안에서 합니다체로 통일.
- 라벨값은 RAW 영어 그대로(Semi Wide, Twill). 밑줄 이름(graphic_print)·필드명·코드(FUNCTION_G 같은 칸 이름)는 화면에 쓰지 않는다. 칸 이름은 한국어(원사 굵기, 기능, 광택)로 쓴다.
- 헤드라인은 "[근거] 때문에 [결론]합니다". 결론 먼저 쓰지 않는다.
- "n배"는 무엇의 무엇 대비인지 쓴다. "n개에서 m개로"처럼 분명히 쓴다. 의인화 금지.
- 물량은 계산식에서 나온 숫자만. 시험 칸은 직전 같은 모델 판매 ÷ 주수 × 리드타임 주수까지만.
- 28S 페이지에서 27S 실제 발주는 확정 결과로 다룬다. 27S 판매는 아직 없다.
- 시장 분류에 섞인 다른 아이템은 자료 단계에서 빼고 '분류 오류'를 발견으로 쓰지 않는다.
- 인용한 시장 상품 = 옆 사진. 근거 문장에 쓴 상품만 cites에 넣는다.
- 인사이트 문장 틀: 첫 줄 "28S {품목}은 {LS A} 라이프스타일의 …하고, {LS B}와 {LS C} 라이프스타일에는 …를 추가해 테스트해 봅니다." 아래 줄은 라이프스타일마다 "근거 한 문장. 그래서 {LS} 라이프스타일에는 …합니다." 동작어는 늘립니다·줄입니다·유지합니다·바꿉니다·추가해 테스트해 봅니다·넣지 않습니다만. "MLB는" 금지, 물량·모델 수 금지, 모델을 주어로 쓰지 않음.

## 하지 말 것
- 게시(publish.py, aws s3), git commit·push, Snowflake 쓰기, 백그라운드 감시 셸.
- site_round/ 파일 수정, TS_28S에 ne_run_stem 실행, 다른 품목 analysis/new 파일 수정.
- market_signals.json 통째로 다시 만들기.

## 12/21 WP·SM 검토에서 나온 추가 규칙 (SP부터 적용)
- 인사이트 틀 파일은 `{"<STEM>": {"main":…, "items":[…]}}` 모양으로 저장한다.
- 인사이트의 시장 라벨값은 화면 표기로 쓴다(cargo pants → Cargo Pants, street → Street). 밑줄 이름은 쓰지 않는다.
- 인사이트 첫 줄과 각 줄은 시장 추가 묶음(gap adds)의 라이프스타일을 빠짐없이 덮는다. 예: Tailored Trousers가 Wellness·Street 두 곳이면 두 라이프스타일을 다 쓴다.
- 옛 R78 문장에 남은 "라벨값(한국 a%·중국 b%)" 숫자가 새 계산과 다른지 `python -X utf8 scripts/ne_qa/numcmp.py <v3 경로> <STEM>`으로 확인하고, 다르면 `new/r79/humanize/stem/<STEM>.json`에 {old,new,why}로 교정표를 만든 뒤 ne_run_stem을 다시 돌린다.
- 칸 이름 코드(FABRIC_BLEND 등)·snake_case·"N개에서 N개로"는 화면에 남기지 않는다(r84가 일부 정리하지만 원고에서 먼저 피한다).
- 끝나면 `python -X utf8 scripts/ne_qa/review.py <STEM>`은 돌리지 않는다(tail 뒤 메인 세션이 돌림).

## 12/21 발표본 점검 추가
- 시작 전 `python -X utf8 scripts/ne_qa/item_dicts.py <ITEM>`이 ok여야 한다. ✗면 해당 사전(ne_deck_v7 ITEMW·IKO, ne_r79_override·ne_pres_entry IKO)에 품목을 넣는다(백업 후).
- 발표본은 메인 세션이 tail 뒤 review.py와 3·4쪽 캡처로 검토한다. 원고 단계에서 시장 사진(경쟁사 상품 이름)이 품목 단어로 잡히는지 확인해 두면 좋다.

## FW (12/21 DJ 시범에서 정함, FW 줄기는 `<IT>` 그대로, `_28S` 접미사 없음)

- 시즌 이름은 `scripts/ne_season.py`의 `_SN`에서 가져옵니다. FW는 판매 26F, 비교 25F 같은 주와 25F 마감, 출발 27F RAW, 제안 `27FW`입니다. 27F 발주는 `27F 선발주`라고 쓰고 확정 결과로 쓰지 않습니다. 원고에 `28S`·`26S`·`27S 발주`를 글자로 쓰지 않습니다.
- 26F는 판매 중입니다. 26F 판매율은 기준일(팩 `meta.seasons.sales_week`, 예 12/20)과 함께 쓰고 25F 같은 주와 비교합니다. 25F 마감 판매율은 시즌 전체 기준으로 따로 붙입니다. 마감 판매율 대 진행 중 판매율을 바로 비교하지 않습니다.
- 이야기 순서는 세 단계입니다. 먼저 26F가 25F 같은 주보다 잘 팔리는지 씁니다. 다음으로 27F 선발주와 RAW가 그 결과를 반영했는지 씁니다. 마지막으로 27FW에서 무엇을 늘리고 줄일지 씁니다.
- 27F 모델 수는 `27F RAW 모델 n개`로 씁니다. 선발주가 있는 모델은 일부뿐이라 `27F 선발주 모델 n개`라고 쓰지 않습니다(`ne_r84_fix`가 FW 화면에서 한 번 더 바꿉니다).
- 물량 규칙은 28S와 같습니다. 낮은 조합에서 높은 조합으로 옮기고, 모델마다 +50%까지만 늘리고, 시험 물량에는 상한을 씁니다. 출발 물량은 27F 선발주(`ne_fw_pack.py`가 팩 `vol_base`를 선발주 합계로 바꿈)입니다. 옮길 제외 후보가 없으면 `27FW 물량은 27F 선발주와 같습니다`라고 쓰고, 선발주가 없는 모델은 `2027년 3월 26F 마감 판매율을 보고 본발주 때 정합니다`라고 씁니다.
- 시장 추가 시험 물량은 선발주에 더하지 않은 상한입니다. `그중 시험 물량은`이 아니라 `이와 별도로 시험 물량 상한은`으로 씁니다.
- 시장·인스타·RED 창은 판매 시즌 창(`meta.seasons.windows`, 26F 판매 시작~기준일)입니다.
- 옛 FW 원고(`analysis/<IT>.json`)에 있던 모델 수 결정(예 `Oldmoney 13개에서 7개로`), 26F 입고 × 배수 물량, 중량 라인 카드, `27FW 방향 n가지`는 새 판 구성과 어긋나므로 `ne_r79_override`가 FW에서 뺍니다. 옛 원고의 주간 D 신호(`review/weekly/<주>/<IT>_weekly.json`의 `RAW a → b개`)는 원고 `p5` 마지막 항목에 숫자로 넣습니다.
- 숫자는 calc·pack·gap 파일에서만 가져옵니다. FW는 매주 다시 돌기 때문에 원고에 숫자를 손으로 적지 않습니다(`scripts/ne_write_DJ.py` 참고).
- 돌리는 순서: `bash scripts/ne_run_front.sh <IT>`(FW는 build_pack 다음 `ne_fw_pack` 포함) → `python scripts/ne_write_<IT>.py` → `NE_STEM=<IT> bash scripts/ne_run_stem.sh <IT>` → `review/new/spec_<IT>.json`을 `scripts/ne_assets/insight_spec.json`에 넣기 → `bash scripts/ne_run_tail.sh <IT>` → `scripts/ne_qa/review.py <IT>`.
- AI 판단 카드(옛 FW 원고 `insights`)는 남깁니다. 관찰·해석·반론은 26F 판매 분석이라 그대로 두고, "그래서" 줄만 원고의 `insight_so`(카드 id별 `text`·`ev`)로 바꿉니다. 새 문장은 새 판 계획(RAW 유지, 본발주 우선 후보, 시장 추가 모델, PART 05 결정)에 맞추고, 옛 구성안 숫자(예 `새로 넣는 2개`, `Wellness 25→19개`)는 쓰지 않습니다. 숫자는 `ev`로 근거를 달고, 원고 생성기 안에서 `ne_build.check`로 확인합니다.
- 옛 원고 문장에 남은 명확성 금지 표현(`강했`·`약했`·`같은 방향`·`살리는`·`옮겨 가` 등)은 원고 `fw_fix`(`[옛 글, 새 글]` 표)에 적습니다. `ne_r79_override`(원고)와 `ne_r84_fix`(화면 글)가 FW에서 이 표를 적용합니다. 뜻과 숫자는 바꾸지 않고, 무엇과 비교해 높고 낮은지를 씁니다. RAW 라벨값(예 `Lv3 약한 텍스처`)은 그대로 두며, clarity_check가 예외로 봅니다.
- 시즌 `27FW` 뒤 조사는 `는`·`를`·`와`로 씁니다(`27FW은` 금지).

## 용품(ACC) (12/22 UBC 시범에서 정함, 28S 줄기 `<IT>_28S`·FW 줄기 `<IT>`)

- 용품 여부와 리드타임은 `scripts/ne_season.py`의 `_SN.acc`·`_SN.lead_weeks`에서 가져옵니다. 판매 창은 S/S 3~8월, F/W 9~2월(`_SN.acc_win`)입니다.
- 원고는 `scripts/ne_write_acc.py` 공용 틀을 쓰고, 품목 파일에는 내용만 씁니다(`scripts/ne_write_UBC.py`·`scripts/ne_write_UBC_FW.py` 참고). 원고 규칙은 `agent/NE_ACC_PILOT_BRIEF.md` 끝 '원고 에이전트에 줄 규칙'을 따릅니다.
- 돌리는 순서
  1. `bash scripts/ne_run_front.sh <STEM>` — 용품이면 `NE_ACC=1`로 팩을 만들고 `ne_acc_pack.py`를 돌립니다.
  2. 앞 단계 뒤 `ne_calc.py`를 다시 돌렸다면 반드시 `ne_color.py <STEM>`도 다시 돌립니다(빠지면 calc의 color가 사라짐).
  3. `NE_STEM=<STEM> python scripts/ne_write_<IT>.py` (FW는 `ne_write_<IT>_FW.py`)
  4. `bash scripts/ne_run_stem.sh <STEM>` — FW 용품은 plan 파일이 없어 `ne_fw_plan`이 건너뜁니다. `ne_r79_override`가 `ne_acc_fix`를, `ne_r84_fix`가 `ne_acc_r84`를 부릅니다.
  5. `review/new/spec_<STEM>.json`을 쓰고 `scripts/ne_assets/insight_spec.json`에 그 줄기 키만 넣습니다(넣기 전 백업).
  6. `bash scripts/ne_run_tail.sh <STEM>` — 실행 전 `site_round/<STEM>.html`·`site_round/index.html`을 백업합니다.
  7. 검사: `scripts/ne_qa/review.py <STEM>` '문제 없음', `clarity_check.scan_text`(review/new/<STEM>_fulltext.txt) 오류 0, `scripts/ne_qa/deckshot.py`로 발표본 1·3·4쪽 사진 확인, `scripts/ne_qa/status.py` ○.

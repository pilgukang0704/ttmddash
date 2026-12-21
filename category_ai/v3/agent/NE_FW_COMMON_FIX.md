# FW 새 판 공통 정리 지시 (12/22)

작업 폴더: C:\Users\AC1122\Desktop\FNF_DATA\Total_Merchandising_Dashboard\category_ai\v3
대상: FW 새 판 18페이지(DJ DV PD FD JP WJ DK HD MT SWT TS WS DR TR PT WP SK DP)

FW 원고 에이전트 5개가 품목별 분기로 고치다가, 아래 문제는 공통이라 손대지 않고 보고만 했습니다. 이 문제들을 공통 규칙으로 한 번에 고칩니다.

먼저 읽을 것:
- agent/NE_WRITER_BRIEF.md의 FW 절
- agent/NE_FW_WRITER_PROMPT.md
- scripts/ne_season.py
- 품목별 원고 생성기: scripts/ne_write_<IT>.py 또는 _FW.py, ne_write_fw_kit.py, ne_fw_lower.py

## 고칠 것

1. 매트릭스(PART 04 "라벨 조합별 구성")와 안내문 "27F RAW n개 → 제안 m개"가 옛 plan/<IT>.json을 씁니다.
   - DV·PD·FD·TR은 원고 생성기가 plan을 다시 썼습니다. 이 방법을 FW 공통 단계로 옮기고, 18개 모두 새 판 계획(RAW 유지·제외, 시장 추가)으로 만듭니다. 칸별 증감과 null 칸 이름도 고칩니다.
   - plan/<IT>.json은 고치기 전에 백업합니다.
2. 선발주 0 품목의 틀 문장을 정리합니다.
   - "물량 27F 선발주 0 → 27FW 제안 본발주 때 결정"
   - "한국 0 → 0 / 중국 0 → 0"
   - "(0.0%·한국 0.0%·중국 0.0%)", "0pcs를 옮깁니다", 컬러 표의 "27F 선발주 비중 0.0%" 열과 "27FW 컬러 물량" 표
   - 품목마다 흩어진 선발주 0 목록(_NOPRE, _nopre, _NOPRE_FW 등)은 팩의 선발주 합계로 판단하는 일반 조건 하나로 합칩니다.
3. 근거 없이 쓰이는 틀 문장을 고칩니다.
   - "두 해 모두 높았던 사양이 있기 때문에"는 그런 사양이 없으면 쓰지 않습니다.
   - "Sportive를 뺀 n묶음"은 실제로 센 수로만 씁니다.
   - 0묶음·-1묶음, "모델 0개는 늘릴 후보로", "컬러가 없는 모델 0개는", "0개에서 0개", "N개에서 N개"는 같은 수일 때의 문장으로 바꿉니다.
   - "MLB는"으로 시작하는 의인화 문장, "1.10배 이상 / 0.90배 이하" 표 머리, col_rank 0.0% 문장도 고칩니다.
4. 시장 라벨 표기를 맞춥니다.
   - 시장 라벨이 소문자로 나오는 곳(보고서 표·발표본 캡션)은 화면 표기 단계에서 Title Case로 바꿉니다(classic t-shirt, teddy bear coat, trucker jacket 등).
   - 기장 표기는 보고서와 발표본에서 같게 씁니다(기본 기장인지 숏(엉덩이)인지).
5. 옛 원고 문장을 거르는 규칙을 고칩니다.
   - 공통 정리 규칙(PLAN_RE 등)이 "27F 제안", "27F 물량(권고)"처럼 27F로 쓴 옛 구성안 문장도 잡게 합니다.
   - 보이지 않는 KPI에 남은 옛 숫자도 지웁니다.
6. AI 판단 번호가 빠지는 것을 고칩니다(DR은 3번, SWT는 I1·I5·I6만 보임). 화면에 보이는 카드 순서대로 1부터 다시 번호를 매깁니다. SWT에서 카드가 빠지는 원인도 확인합니다.
7. 부록 '기사로 본 시장' 표의 "반영된 결정" 칸이 비어 있으면 그 열을 숨기거나, 새 판 결정과 연결합니다.
8. 화면 데이터(window.__D) 글에 fw_fix가 닿게 합니다. 지금은 일부 품목만 r84 분기로 처리합니다.
9. 앞 단계 순서를 고칩니다.
   - ne_run_front.sh에서 ne_tmall_fetch를 ne_calc 앞으로 옮깁니다.
   - FW label_pick에 항목이 없으면 ne_label_pick을 자동으로 먼저 돌립니다.
   - FUNCTION이 FUNCTION_G로 바뀌며 빠지는 문제, DJ 기능 규칙이 "X"를 기능 있음으로 세는 문제도 고칩니다.
10. 화면 경로 표시(breadcrumb)의 품목 코드를 품목 이름으로 바꿉니다(예: APPAREL / BOTTOM / WP).
11. 여름(S/S) DNA 규칙(Cool Touch, Wellness Slim·Rib 등)이 FW 품목에 그대로 적용됩니다. 시즌에 맞지 않는 규칙은 FW에서 판정하지 않게 하고, 무엇을 뺐는지 보고합니다.

## 지킬 것

- 28S 페이지는 다시 만들지 않습니다.
  - ne_run_stem과 ne_run_tail은 _28S면 멈추도록 해 두었습니다. NE_ALLOW_28S를 쓰지 않습니다.
  - 공통 코드를 바꿔도 28S 결과에 영향이 없도록 FW 조건(_SN.fw) 안에서만 바꿉니다.
- 스크립트는 고치기 전에 history/<파일>.bak_1222_fwc로 백업합니다.
- 고친 뒤 FW 18개를 모두 다시 돌립니다: NE_STEM=<IT> bash scripts/ne_run_stem.sh <IT> → bash scripts/ne_run_tail.sh <IT> → scripts/ne_qa/review.py <IT>.
- 품목마다 다음을 확인합니다.
  - review.py "문제 없음"
  - review/new/<IT>_fulltext.txt의 clarity 오류 0
  - 위 1~11에 해당하는 글자가 전체 글에 남지 않았는지 grep
- 발표본은 18개 모두 1·3·4쪽을 deckshot으로 찍어 확인합니다. 몽타주로 묶어 보면 빠릅니다.
- 게시(publish, s3)하지 않고 git을 쓰지 않습니다. hub 파일은 건드리지 않습니다.
- 한국어 문장은 humanizer-kr 규칙으로 씁니다.
  - 주어와 목적어를 씁니다.
  - "[근거] 때문에 [결론]"으로 씁니다.
  - 라벨값은 RAW 영어로 씁니다.
  - 숫자는 계산 파일에서만 가져옵니다.

## 보고 (한국어)

- 항목별로 고친 방법과 파일
- 18개 검사표: review, clarity, 남은 글자 grep, 발표본 확인
- 남은 문제

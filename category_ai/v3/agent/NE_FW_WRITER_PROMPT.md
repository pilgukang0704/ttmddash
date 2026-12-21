# FW 새 판 원고 작성 지시 (12/21, 품목 묶음별 에이전트용)

작업 폴더: C:\Users\AC1122\Desktop\FNF_DATA\Total_Merchandising_Dashboard\category_ai\v3
Python: C:/Users/AC1122/Desktop/FNF_DATA/venv_py311/Scripts/python.exe -X utf8

먼저 읽을 것: agent/NE_WRITER_BRIEF.md 전부. 특히 끝의 "FW" 절이 이번 일의 규칙입니다. 완성 예시는 FW DJ 하나입니다.
- 원고 생성기: scripts/ne_write_DJ.py (insight_so, fw_fix 칸 포함)
- 인사이트 문장: review/new/spec_DJ.json
- 화면: site_round/DJ.html
- 발표본: site_round/presentations/DJ_summary.html
- 상태: 공개 R100

품목마다 아래 순서로 끝까지 진행합니다. FW 스템은 접미사 없이 `<IT>`입니다.
1. `python -X utf8 scripts/ne_qa/item_dicts.py <IT>`를 돌립니다. 빠진 사전이 있으면 그 사전부터 채웁니다.
2. `bash scripts/ne_run_front.sh <IT> FW`를 돌립니다.
3. research/ne/gap_<IT>.json이 그 품목의 말(핏·기장·디자인 축)로 나오는지 확인합니다. 필요하면 ne_market_gap.py에 `ITEM == "<IT>"` 분기를 넣고, 그 분기가 FW에서만 돌게 합니다.
4. scripts/ne_write_<IT>.py를 쓰고, analysis/new/<IT>.json을 만듭니다.
   - 숫자 검사(ne_build.check)는 0이어야 합니다.
   - AI 판단 카드의 "그래서" 줄은 insight_so로 쓰고, 옛 문장의 금지 표현은 fw_fix에 넣습니다.
5. `NE_STEM=<IT> bash scripts/ne_run_stem.sh <IT>`를 돌립니다.
6. review/new/spec_<IT>.json을 {"<IT>": {"main":..., "items":[...]}} 꼴로 씁니다.
   - ne_insight.resolve로 시험합니다.
   - 시장 추가가 있는 라이프스타일은 모두 다룹니다.
   - 시장 라벨은 Title Case로 씁니다.
7. insight_spec.json에 넣습니다. 이 파일은 여러 에이전트가 같이 씁니다.
   - 넣기 직전에 파일을 다시 읽고, 자기 키 하나만 넣거나 바꾼 뒤 바로 저장합니다.
   - 처음 고칠 때 history/insight_spec.json.bak_1221_FW_<IT>로 백업합니다.
8. `bash scripts/ne_run_tail.sh <IT>`를 돌립니다. NE_PACKS는 스크립트 안에서 정합니다.
9. 검사합니다.
   - `python -X utf8 scripts/ne_qa/review.py <IT>`는 "문제 없음"이어야 합니다.
   - review/new/<IT>_fulltext.txt 전체를 clarity_check.scan_text로 검사해 0건이 될 때까지 고칩니다.
   - 발표본 1·3·4쪽을 `scripts/ne_qa/deckshot.py`로 찍고 직접 봅니다. 시장 사진이 그 품목 사진인지, 칸이 비거나 눌리지 않았는지 확인합니다.
10. 펼친 전체 글을 끝까지 읽고 고칩니다. 고칠 것은 다음과 같습니다.
    - 어색한 한국어
    - 화면에 나온 코드·snake_case·None
    - 기준 없는 "n배"
    - "N개 중 N개"
    - 옛 구성안과 새 계획이 맞지 않는 문장
    - 26S·28S 글자
    - 의인화("MLB는 …을 원합니다" 같은 문장)
    - 빈 칸

공유 스크립트 규칙. 다른 에이전트 4개가 동시에 같은 파일을 고칩니다.
- 처음 고칠 때 history/<파일>.bak_1221_FW_<IT>로 백업합니다.
- 고치기 직전에 파일을 다시 읽고, Edit로 자기 품목 분기만 작게 넣습니다. 파일 전체를 다시 쓰지 않습니다.
- 바뀌는 동작은 `ITEM == "<IT>"`이면서 FW인 경우에만 일어나야 합니다. 28S 페이지와 다른 품목의 출력이 바뀌면 안 됩니다.
- FW 공통 규칙을 바꿔야 할 것 같으면 직접 바꾸지 말고 보고에 적습니다.

문장 규칙. humanizer-kr을 모든 한국어 문장에 적용합니다.
- 주어와 목적어를 씁니다.
- 번역투와 명사 나열을 풉니다.
- 헤드라인은 "[근거] 때문에 [결론]" 꼴로 쓰고, 합니다체를 씁니다.
- 라벨값은 RAW 영어 그대로 씁니다.
- 숫자는 계산 파일에서만 가져옵니다.

하지 말 것
- 게시(publish.py, s3)하지 않고 git을 쓰지 않습니다.
- site_round/index.html은 손으로 고치지 않습니다.
- TS_28S에 ne_run_stem을 돌리지 않습니다. FW TS는 됩니다.
- hub 파일을 건드리지 않습니다.

보고는 한국어로, 품목마다 씁니다.
- 판단 요약(수치 포함)
- 고친 공유 파일
- 검사 결과(review·clarity·발표본 확인)
- 남은 문제

# 용품 새 판 원고 에이전트 공통 지시 (12/22)

시범 UBC_28S·UBC가 R103으로 게시됐다. 같은 방식으로 맡은 품목을 새 판으로 바꾼다.

## 먼저 읽을 것(필요한 절만)
- agent/NE_ACC_PILOT_BRIEF.md — 특히 맨 끝 '원고 에이전트에 줄 규칙'
- agent/NE_WRITER_BRIEF.md — '용품(ACC)' 절과 돌리는 순서 1~7
- agent/NE_FW_COMMON_FIX.md — 의류 FW에서 고친 공통 문제 11개(ACC에서 다시 나오지 않게)
- 시범 원고 scripts/ne_write_UBC.py·ne_write_UBC_FW.py·ne_write_acc.py

## 규칙
- 리드타임 주수: 모자 12 · 가방 14 · 신발 16. 양말·기타 ACC는 미정이다 → 값을 지어내지 말고, 같은 부서 기본값을 쓸 경우 화면에 "리드타임 미정, n주로 가정"을 밝히고 보고에 결정 필요로 올린다.
- 화면 품목 이름은 기존 사이트(site_round/index.html·scripts/ne_assets/side.html)에 쓰인 한글 이름 그대로. 상품명은 RAW 그대로. 경로 줄(ACC / … / 이름)도 한글 이름.
- 공용 스크립트는 되도록 고치지 않는다. 꼭 고칠 때는 고치기 전에 agent/NE_ACC_SHARED_EDITS.md에 "시각 · 파일 · 이유"를 한 줄 적고, 다른 에이전트가 같은 파일을 적어 두었으면 그 줄을 먼저 읽고 겹치지 않게 한다. 분기는 용품 조건(_SN.acc) + 품목 조건으로만. 의류·UBC 결과가 바뀌면 안 된다.
- 다른 에이전트가 동시에 다른 용품을 돌린다. 내 품목 파일만 만들고, insight_spec.json은 넣기 직전에 다시 읽어 내 키만 더한다(백업 history/insight_spec.json.bak_1222_<품목>).
- 의류 39페이지와 UBC 2페이지는 다시 만들지 않는다. NE_ALLOW_28S는 쓰지 않는다. build_site는 NE_EXACT=1로만.
- 덮어쓰기 전 history/<파일>.bak_1222_acc2 백업. 게시(publish.py, aws s3)·git·wrangler 금지. Snowflake는 SELECT만.
- hub/README.md, hub/plan/, hub/portal/, hub/registry/*, FNF_DATA_PROJECT_CONTEXT.md, .env, *.p8, venv_py311, browser_profile, .git는 건드리지 않는다.
- 숫자는 계산 결과·계산식에서만. 라벨값 RAW 영어. 화면에 필드 이름·코드·snake_case 금지.
- 모든 화면 한국어 문장은 humanizer-kr(~/.claude/skills/humanizer-kr/SKILL.md): 주어·목적어, 숫자엔 무엇의 무엇, 번역투·의인화 금지, 헤드라인은 "근거 때문에 결론". audit_korean_text.py는 실행하지 않는다.
- 시장 분류에 섞인 다른 품목은 자료 단계에서 뺀다(분류 오류를 발견으로 쓰지 않는다). 인용 사진은 문장 속 상품과 같은 상품.
- 백그라운드 폴링 감시 금지. 로컬 서버는 캡처 때만.

## 검수(품목마다)
- scripts/ne_qa/review.py <STEM> "문제 없음"
- review/new/<STEM>_fulltext.txt를 clarity_check.scan_text(src, path, t, errs, warns)로 → 오류 0
- 접힘 펼친 화면 글 전체를 사람처럼 읽기: 틀 문장(0개·0pcs·"N개 중 N개"·근거 없는 이유), 의류 전용 축 문장, 다른 품목 이름이 남았는지
- scripts/ne_qa/deckshot.py <outdir> <deck> 1 3 4 캡처를 직접 보고 사진이 그 품목인지 확인
- scripts/check_images.py 방식으로 인용 사진 깨짐 0
- 끝나면 회귀: site_round/TS_28S.html·DJ.html·UBC.html md5가 시작 전과 같은지(다시 만들지 말고 비교만)

## 보고(한국어, humanizer-kr)
품목별: 유지/제외/추가 모델 수, 물량(계산식·합계·전 시즌 입고 대비), 검수 표, 고친 공용 스크립트, 결정 필요(리드타임 미정 등), 남은 문제.

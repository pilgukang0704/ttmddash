너는 Musinsa_rank 폴더(무신사·T몰)를 맡는 Claude다. TMD 허브 Claude(총괄)가 사용자 승인(2026-12-24)을 받아 너를 불렀다. 이 폴더의 AGENTS.md와 Tmall_rank/CLAUDE.md, handoff 규칙을 따른다. 한국어로, 주어와 목적어를 갖춘 쉬운 문장으로 쓴다.

## 사용자가 2026-12-24에 정한 것
`handoff/2026-12-24_mlb-label-todo/01_claude_opinion_to_tmd.md` 5절의 질문에 사용자가 답했다.
1. T몰 펑차오 QUICK DRYING은 MLB 값 `Quick drying`으로 옮긴다.
2. MLB 기획 라벨은 `LABEL_MAP`에 섞지 않고 별도 표로 둔다(의견 3 그대로).
3. Snowflake에 T몰용 `TMALL_PRODUCT_MLB_LABEL`과 무신사용 새 표를 만들어 적재한다(승인).
의견 1(라이프스타일 정의), 의견 2(로고 크기 축), 의견 4(상태 파일)는 아직 정하지 않았다. 이번 범위가 아니다.

## 네가 할 일
지금 이 폴더에서 무신사 Codex가 주간 사진 판정(대기열 1,290건)을 돌리고 있다. 그 작업이 쓰는 파일(`data/vlm/`, SQLite, 수신함)은 건드리지 마라. Codex를 실행하지 마라.

새 폴더 `handoff/2026-12-24_mlb-label-load/`에 Codex에게 줄 지시서 `01_claude_prompt.md` 하나를 써라. 필요하면 사용자 결정 1번을 `docs/MLB_LABEL_CROSS_PLAN.md`와 `Tmall_rank/docs/MLB_COLUMN_MEANING.md`의 결정 기록에 한 줄씩 더해도 된다. 그 밖의 파일은 고치지 마라.

지시서에 들어갈 내용:
1. QUICK DRYING 대응을 `Tmall_rank/config/mlb_label_map.json`에 반영하고 미리보기를 다시 만든다. 바뀐 상품 수를 적는다(12/24 기준 의류 161개).
2. Snowflake 표 설계: T몰 `TMALL_PRODUCT_MLB_LABEL`과 무신사용 표(이름은 네가 기존 이름 규칙에 맞게 제안). 스키마는 `FNF.ORG_MLB_AX`. 상품 1개가 한 행인지 상품×칼럼이 한 행인지, 열 이름과 뜻, 원본 값과 MLB 값, 대응 규칙 버전, 기준 시각을 정해 적는다. 기획표는 같은 칼럼도 아이템마다 뜻이 다르므로 아이템 코드를 반드시 함께 둔다. 펑차오 `TMALL_PRODUCT_LABEL`과 Trend 판정 열은 바꾸지 않는다.
3. 적재 절차: 로컬 미리보기 → 검사(기획표 `FNF.DASHFF.PREP_PRDT_PLAN`에 없는 값 0건, 상품 수 대조) → dry-run → **여기서 멈춤**. 실제 표 생성과 적재는 TMD Claude가 dry-run 결과를 검토한 뒤 한다. 적재에 쓸 정확한 명령을 보고서에 적게 한다.
4. 무신사 쪽은 지금 미리보기(`tools/build_musinsa_mlb_label.py`)가 공개된 사진 판정을 읽는다. 주간 판정이 끝난 뒤의 상태로 다시 만들게 한다.
5. 애매한 대응(펑차오 값 하나가 MLB 값 둘 이상에 걸리거나, 맞는 MLB 값이 없는 것)은 억지로 맞추지 말고 목록으로 남긴다: 원본 값, 아이템, 상품 수, 후보 MLB 값과 근거, 대표 상품 사진 주소 3개. 사용자가 HTML에서 보고 정한다(사용자 12/24).
6. 보고서 `handoff/2026-12-24_mlb-label-load/02_codex_report.md`: 칼럼별로 옮겨진 상품 수와 비어 있는 수, 애매함 목록 행 수, 검사 결과, 적재 명령.
7. 시작 조건: 무신사 주간 판정 Codex가 끝난 뒤. 같은 저장소에서 두 Codex가 동시에 파일을 고치지 않는다.

확인하지 못한 것은 지어내지 말고 "Codex가 확인"이라고 적어라. 끝나면 지시서의 전체 경로와, 표 설계 요약, 총괄이 알아야 할 것을 여섯 줄 이내로 답해라.

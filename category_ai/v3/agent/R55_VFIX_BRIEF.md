# R55 PART 01 글 검사 오류 고치기 (작성 에이전트 지시서)

R55에서 새로 쓴 PART 01 글(`layout.ui.v47.c1`·`labels`의 why·so·check)이 `scripts/validate_analysis.py` 문장 규칙에 걸린다. 검사기를 고치지 말고 **원본 글**을 고친다. 먼저 AGENTS.md 문장 규칙과 agent/R55_BRIEF.md 를 읽는다.

## 오류 목록
`C:/Users/AC1122/AppData/Local/Temp/claude/s/816362658605/scratchpad/r55/val_all.txt` — 줄 머리 = 페이지. `v47` 이 든 줄만 맡는다(그 밖의 오류는 손대지 않는다).

## 고치는 곳
- 원본 = `plan/r55/<ST>.json` 의 `c1`(4개 · `{why, so}` / `{why, check:{what,why}}` / `{rows:[{k, why, so|check}]}`)·`labels`(`{카드 이름: {why, so?|check?}}`).
- `labels` 에 so 가 없고 화면 so 가 카드 how/fix 에서 복사된 경우 오류가 so 에 있으면 plan/r55 에 so 를 명시해 쓴다.
- WJ_28S 외 페이지는 원본을 고친 뒤 `python -X utf8 plan/r55_seed.py <ST>` 로 layout 에 반영하고 `python -X utf8 scripts/validate_analysis.py <ST>` 로 확인한다.
- **DJ · TR · SWT · MT_28S · SWT_28S · WJ_28S 는 다른 작업자가 같은 layout 파일을 쓰는 중이다** → plan/r55 만 고치고 `r55_seed.py <ST> --check` 까지만 돌린다(seed 쓰기 금지). 검사는 Claude 가 나중에 한다.

## 규칙별 고치는 법
- **숫자 과다(8개 초과)**: 주장을 받치는 숫자만 남긴다. 품번은 숫자로 세지 않지만 판매율·장수·가격·비중이 많으면 덜어 낸다. 뺀 숫자는 화면 다른 곳(전체 자료)에 있으니 지운다. 새 숫자 금지.
- **숫자에 지역이 없음**: 판매율·장수·배수 앞에 '한국'·'중국'·'전체'를 붙인다(무엇에 대한 수치인지 원본 자료로 확인 — 팩 `internal.summary`·analysis 의 같은 숫자 문맥). 모르면 그 숫자를 뺀다.
- **자료·계산식에 없는 장수**: 그 숫자를 지우거나 원본(analysis/layout/pack)에 있는 값으로.
- **한글 라벨(큰 로고·스트릿 등)**: RAW 라벨값(Big&Mega Logo·Street)으로. `scripts/ko_label_raw.py` 표 참고.
- **상품을 사람처럼 / 모델 이름 주어**: 라벨값을 주어로, 상품은 '이름(품번)' 예시로.
- **계산 과정 표현('몫은' 등)**: 결과를 바로 말한다.
- **감각어**: 뒤에 (라벨) 표기를 붙이거나 감각어를 뺀다.
- 그 밖의 규칙은 오류 문구가 말하는 대로.

## 지킬 것
- 판단·권고·근거 연결(왜?→그래서)은 바꾸지 않는다. 문장은 '니다.'로 끝. 할인·DS LAB 금지. '그래서'로 시작 금지. 라벨 조합은 ' × '.
- `r55_seed.py --check` 가 통과해야 한다(숫자가 자료에 있는지 검사).
- 빌드·게시·git·검사기·팩 수정 금지. 다른 페이지 파일 금지.

## 끝나면
페이지마다 한 줄: ST · v47 오류 전→후 · 고친 칸 수 · 못 고친 오류와 이유.

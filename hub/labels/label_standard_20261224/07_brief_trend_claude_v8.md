너는 Trend_dashboard 폴더를 맡는 Claude다. TMD 허브 Claude(총괄)가 사용자 승인(2026-12-24)을 받아 너를 불렀다. 이 폴더의 CLAUDE.md, AGENTS.md, STATE.md, handoff/README.md 규칙을 따른다. 한국어로, 주어와 목적어를 갖춘 쉬운 문장으로 쓴다.

## 배경
- 12/24 라운드는 끝났다(STATE.md: DONE, Snowflake `20261224_171927`). 사용자가 "이제 v8 진행해"라고 했다.
- 사용자가 승인한 기준: `C:\Users\AC1122\Desktop\FNF_DATA\Total_Merchandising_Dashboard\hub\labels\label_standard_20261224\01_to_trend.md`(먼저 읽어라)와 같은 폴더 위의 `LABEL_STANDARD_PROPOSAL_1224.md`.
- 참고: `handoff/2026-12-10_broad-term-check/rule_draft_20261215.md`(넓은 용어 규칙 초안과 사용자 방침), `handoff/2026-12-10_car-coat-repair/05_claude_note_preinstall.md`와 `08_claude_note_installed.md`(새 용어 설치 절차 선례), `handoff/2026-12-18_p2-blind/04_claude_note_rules_v7.md`.
- 운영 방식(사용자 12/24): 총괄이 Codex(`gpt-6.2-sol`, high)를 이 폴더에서 직접 부른다. 사진 판정은 Codex가 하고 Claude는 지시와 검토를 한다. 애매한 구분은 억지로 합치지 않고 목록으로 남겨 사용자가 HTML에서 사진을 보고 정한다.

## 네가 할 일
새 폴더 `handoff/2026-12-24_label-standard-v8/`에 Codex에게 줄 지시서 `01_claude_prompt.md` 하나를 써라. 다른 파일은 고치지 마라(STATE.md의 "Open / waiting"에 한 줄 더하는 것은 된다). Codex를 실행하지 마라.

지시서는 **1단계(설치 준비)**만 다룬다:
1. 기준표 변경: `01_to_trend.md` 2절. `fleece_jacket` 신설(보고 아이템 FD, 폴라플리스와 보아. 모헤어 같은 긴 털 제외), `bomber_jacket`(MA-1 실루엣 + 리브·밴딩 밑단, 칼라가 다르면 봄버 변형), `overcoat`(마지막 선택), `skort` → SK, `pull_on_trousers`에 PT 허용, `baseball_jersey`·`american_football_jersey`에 TS 허용, 경계 용어(`blouson_jacket`·`teddy_bear_coat`·`fur_jacket`·`fur_coat`) 정의 맞춤. 정의 문장은 초안이므로 네가 지금 기준표의 문체와 다른 정의들과 부딪히지 않게 다듬어 지시서에 최종 문장을 적어라. 부딪히는 정의를 찾으면 그것도 적어라.
2. 규칙 v8: `01_to_trend.md` 3절. 지금 `labeling_rules.json` v7에서 바꿀 규칙 ID와 새 규칙 ID, 문장을 정해 적어라. 사용자 방침대로 AGENTS.md·`labeling_rules.json`·LABELING_GUIDE·labeling_kit을 같은 커밋으로 맞춘다.
3. 경로와 후보 파일: skort의 SM→SK가 닿는 파일(`fashion_design_item_routes.json`, labeling_kit vocab, compiled 엔진, 후보 index 등)을 네가 직접 찾아 빠짐없이 적어라.
4. 절차: staging에 반영 → 검증·테스트 → **staging SHA(기준표·compiled·후보 index·규칙 v8)와 바뀐 용어 목록을 보고하고 멈춤**. 운영 설치(`definition-install` 등)와 커밋은 하지 않는다. TMD가 묶음표를 준비해 회신한 뒤 2단계에서 설치한다. 선례의 절차 이름과 명령을 그대로 쓰되, 네가 확인하지 못한 명령은 "Codex가 확인"이라고 적어라.
5. 금지: 기존 판정 행·운영 스토어·공개본·S3·Snowflake를 바꾸지 않는다. 새 수집을 하지 않는다. push 하지 않는다. 이 실행은 네트워크가 막혀 있다.
6. 애매함: 정의를 다듬다가 두 용어의 경계를 한쪽으로 정하기 어려우면 정하지 말고 "사용자 결정 필요" 목록에 넣게 한다(용어 쌍, 갈리는 지점, 예시 사진 instance 3개).
7. 보고서 `handoff/2026-12-24_label-standard-v8/02_codex_report.md`: 바뀐 파일과 SHA, 용어·규칙 변경표, 테스트 결과, 기존 공개 행 중 새 허용 아이템·새 정의에 걸리는 행 수(용어별), 사용자 결정 필요 목록, 2단계 설치 명령.

2단계(설치)와 3단계(기존 행 재판정, `01_to_trend.md` 4절)는 이번 지시서에 넣지 마라. 다만 3단계에서 쓸 "시험 판정 80행"(overcoat 30, 플리스·보아 30, 봄버·블루종 20)을 고르는 기준만 지시서 끝에 적어 Codex가 1단계에서 대상 목록을 미리 뽑아 두게 해라(사진은 열지 않는다).

끝나면 지시서의 전체 경로, 네가 정한 것 중 총괄이 검토해야 할 판단(정의 문장을 초안과 다르게 쓴 곳, 부딪히는 정의), 확인하지 못한 것을 여덟 줄 이내로 답해라.

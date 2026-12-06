# 12/6 독립 최종 재검토 지시 (S/S 페이지, 게시 전)

작업 폴더: `C:\Users\AC1122\Desktop\FNF_DATA\Total_Merchandising_Dashboard\category_ai\v3` (python 은 `..\..\..\venv_py311\Scripts\python.exe -X utf8`, PowerShell 또는 Bash).
당신은 이 페이지를 **처음 보는 MLB 상품기획 담당자 겸 검토자**다. 작성자 검토는 이미 통과했지만, PT_28S·JP_28S 에서 독립 검토가 사실 오류(원단 구성·가격 범위·결론과 근거 불일치·위아래 숫자 충돌·VOC 평점)를 실제로 찾았다. 같은 수준으로 본다.

## 읽기 (토큰 효율 — 품질 기준은 유지)
1. `AGENTS.md`(이미 받은 경우 생략), `agent/READER_REVIEW.md` 는 한 번만.
2. `python -X utf8 scripts/build_site.py <STEM>` → `python -X utf8 scripts/page_text.py <STEM>` → `review/<STEM>_page.txt` **전체를 한 번** 읽는다(이것이 검토 대상).
3. 사실 확인은 `packs/<STEM>.json` 에서 필요한 키만 python 으로, `scale.py --alloc <STEM>` 출력과 대조. 팩 .md 는 `## ` 목차 grep 후 필요한 파트만.
4. analysis json 은 통째로 읽지 말고, 고칠 키만 python 으로 찾아 바꾼다.

## 볼 것
- 사실: 문장 속 수치·라벨 구성·가격 범위·모델 수·판매율이 팩/계산식과 맞나. 'pcs/장' 숫자는 python 으로 전수 대조(팩·alloc·derived 합차).
- 논리: 맨 위 결론 ↔ 이유 ↔ 칸별 물량 ↔ 결정 선택지 ↔ 점검 조건이 서로 맞나. 위아래 같은 대상 숫자 충돌. 방향어와 숫자(±5% 안 '유지/소폭').
- 되묻게 되는 문장: 무엇 대비·어떤 지표·어떤 라벨·어느 시즌·어느 지역. 'n배'는 무엇의 무엇 대비. 내부 용어(팩·필드명·계산 번호).
- 시즌 착시: S/S 페이지에 F/W 계절 표현, 26S(마감)·27S(진행 중) 구분.
- 인사이트가 표만 봐선 모르는 것인가, 결정에 쓸 수 있나.

## 고치기
- analysis/<STEM>.json 해당 키만(백업: 시작 전에 `%TEMP%\<STEM>.analysis.indep.bak.json` 으로 복사). 숫자는 팩·계산식에서만, 새 장수 만들기 금지.
- 고친 뒤 `scripts/validate_analysis.py <STEM>`(✗·△ 줄만 본다) ✗ 0 → build_site <STEM> → `scripts/check_page.py <STEM>` 문제 0.
- 렌더러(build_site 고정 문구) 문제는 고치지 말고 목록만.
- review/<STEM>.json 의 기존 기록은 지우지 말고 `final_check_independent_1206` 키 추가: scores(readable·info·logic·insight 1~5), 이유, 고친 곳 목록, pcs 대조 결과, 렌더러 문구 목록, open(남은 문제, 0 목표).

## 하지 말 것
scripts/·packs/·다른 STEM 파일 수정, publish·git, 백그라운드 감시 셸, 분석 결론을 새로 바꾸기(사실 오류·모순을 바로잡는 범위 밖의 재분석).

## 보고 (한국어, 짧게)
고친 곳 수와 종류별 요약, 점수, open 수, pcs 대조 결과, 렌더러 문구 목록.

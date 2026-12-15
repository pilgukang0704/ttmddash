# 12/14 주간 갱신 — 용품 그룹 개요 페이지(GRP_*) 판매 12/13 반영

작업 폴더 `category_ai/v3`. python `C:/Users/AC1122/Desktop/FNF_DATA/venv_py311/Scripts/python.exe -X utf8` (PYTHONIOENCODING=utf-8).
W = `review/weekly/2026-12-13/`.

## 무엇이 바뀌었나
- 그룹 자료 묶음 `packs/GRP_<G>.json` 을 판매 12/13 주차·이니셜 발주 12/13 으로 다시 만들었다. 지난 묶음(12/6 판매) = `C:/Users/AC1122/AppData/Local/Temp/claude/s/947386890104/scratchpad/grp_before/GRP_<G>.json`.
- 글 `analysis/GRP_<G>.json` 은 아직 12/6 숫자다. `scripts/validate_analysis.py` 는 그룹 페이지를 지원하지 않는다(KeyError) — 쓰지 않는다.
- 같은 그룹의 하위 품목 페이지(예: 가방 = CRB·HOB·TOB·BKB·BPK, 모자 = UBC·SBC·BNE·HAT·CBC …)는 이미 12/13 으로 갱신됐다. 그 페이지의 권고(모델 수·물량)와 그룹 글이 어긋나면 하위 페이지(`analysis/<STEM>.json` plan_top)를 기준으로 맞춘다(읽기만, 고치지 않음).

## 할 일
1. 근거 대조: 글 안의 모든 `evidence[].ref` 를 지난 묶음과 새 묶음에서 찾아 값이 바뀐 것을 목록으로 뽑는다(파이썬 한 번). ref 경로 형식은 파일 안 예를 보고 해석한다(`subs.<SUB>.…`, `share.<시즌>.rows.<SUB>.…` 등). 새 묶음에서 못 찾는 ref 는 경로 해석을 다시 확인하고, 정말 없어졌으면 그 근거를 빼거나 같은 뜻의 새 경로로 옮긴다.
2. 값이 바뀐 근거마다: `value` 를 새 값으로, 그 숫자를 쓴 본문(같은 객체의 글)도 새 값으로. 합·차·배수·%p 는 다시 계산. 기준 날짜 '12/6'은 '12/13'으로, '14주'는 '15주'로(판매 창 기준일 때).
3. 방향이 바뀐 문장(늘었다↔줄었다, 평균 위↔아래, 순위·1위)은 자료를 다시 보고 분석 → 결론 순서로 다시 쓴다.
4. 근거 없는 본문 숫자도 훑는다: 글 안 숫자 가운데 지난 묶음에는 있고 새 묶음에서 바뀐 값을 찾아 같이 고친다.
5. 수정 방법: 파이썬으로 JSON 의 해당 키만 바꾸고, 고치기 전에 사본을 `C:/Users/AC1122/AppData/Local/Temp/claude/s/947386890104/scratchpad/grp_fix/GRP_<G>_before.json` 으로 저장. 바꾼 내역(경로·전·후)을 `W/GRP_<G>_edits.json` 에 적는다. 최상위 `as_of` 는 `2026-12-13`.
6. 검사: `python -X utf8 scripts/build_group_site.py GRP_<G> --help` 로 출력 위치를 확인만 하고 **빌드는 하지 않는다**(지휘자가 한다). 대신 JSON 이 깨지지 않았는지(json.load), 근거 값 = 새 묶음 값인지 파이썬으로 다시 대조해 불일치 0.

## 규칙
숫자는 자료에서만, 'pcs', 라벨값 RAW 영어 그대로, 본문 존댓말('~니다'), 통계 용어·약어 금지, 'n개에서 m개로', 할인 제안 금지. 하지 않는 것: build_site·build_group_site·check_page·publish·git, scripts/·plan/·packs/·다른 STEM 수정, 백그라운드 감시 셸. 파일을 통째로 여러 번 읽지 말고 경로·키 단위로.

## 보고(한국어, 짧게)
바뀐 근거 수·고친 문장 수 / 방향이 바뀐 문장(무엇에서 무엇으로, 숫자) / 하위 페이지 권고와 어긋나 맞춘 곳 / 남긴 것. 같은 내용을 `W/GRP_<G>_report.md` 에.

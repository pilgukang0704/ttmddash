# R55 라벨 조합 ` × ` 표기 교정 (작성 에이전트 지시서)

기준: `agent/CATEGORY_DASHBOARD_MASTER_DIRECTIVE.md` 1절(먼저 1절 전체를 읽는다). AGENTS.md 문장 규칙도 그대로.

## 규칙 요약
- **같은 모델(또는 실제 교차 집계)에 함께 붙은 라벨값**은 양쪽 공백 ` × `로 잇는다: `Outdoor × Over`, `Outdoor × Over × 2L 조합의 커브 바람막이`, `Over × 2L × Lining × Standard`.
- 한 축 값 안의 공백은 그대로(`Semi Over`, `Stand Neck`, `Small & Medium Logo`, `Big&Mega Logo`). 조합을 가리키는 '칸'은 '라벨 조합'으로.
- **각자 따로 집계한 값**(Gore-tex 6.1%, 3L 15.1%, Light 18.3%)은 ×로 묶지 않고 각 이름+값을 따로 쓴다. ×는 실제 교차 집계·한 모델 사양에만.
- **대안·같은 축 여러 값**(`Semi Over 또는 Over`, `grey·navy`, `Light·Super Light`)은 `또는`·쉼표·`·`로 둔다.
- 한 라이프스타일 아래 서로 다른 핏을 나열한 문장(`Outdoor Comfortable·Over와 Sportive Semi Over`)은 조합이 확인되면 `Outdoor × Comfortable, Outdoor × Over, Sportive × Semi Over`로 나눈다.
- `2L 커브 Over 3→4개`처럼 축약된 문장은 원본에서 사양을 확인해 `Outdoor × Over × 2L 조합의 커브 바람막이 3개에서 4개로`처럼 되묻지 않게 쓴다. 상품은 '커브 바람막이'처럼 상품 이름으로. 'Over 칸' → 'Outdoor × Over 라벨 조합'.
- 상품 사양 줄(`WOMEN'S · Outdoor · 핏 Slim · 넥 Stand Neck · 2L · 기장 Crop`)처럼 **한 모델의 사양을 축 이름과 함께 나열한 표기**는 축 이름이 붙어 의미가 분명하면 그대로 두어도 된다(남긴 이유: '축 이름이 붙은 한 모델 사양 목록'). 축 이름 없이 값만 붙은 `Outdoor Slim 2L` 같은 표기는 `Outdoor × Slim × 2L`.
- 상품명·원문 인용·경쟁사 상품명·한국어 상품명 속 단어는 고치지 않는다.
- 숫자·판단·권고 내용은 바꾸지 않는다(표기만). 새 숫자 금지.

## 입력
- 후보 목록: `review/r55_xlabel/<ST>.json` — `kind`(strong = 값 사이가 공백·`·`·`+`·`/`, weak = 사이에 한글 한 낱말), `text`, `axes`(각 값의 라벨 축), `ctx`(화면 문맥), `src`(같은 글이 있는 원본 파일).
- 축이 같은 값끼리는 후보에서 이미 뺐다. 후보 = 서로 다른 축 값이 ×없이 붙은 곳.

## 고치는 곳 (원본만 — 화면 HTML 직접 수정 금지)
- `analysis/<ST>.json`, `analysis/layout/<ST>.json` 의 글(단 `layout.ui.v47.c1`·`labels`·`market` 은 쓰기 결과물이니 고치지 않는다).
- PART 01 왜?·그래서 글은 `plan/r55/<ST>.json`, PART 02 그래서·왜? 는 `plan/r53/<ST>.json`(있을 때). WJ 는 `plan/r47wj/WJ.json` 도.
- `src` 가 '렌더러/팩 문구'인 후보는 고치지 말고 남김 목록에 '렌더러' 로 적는다(Claude 가 공통 렌더러에서 처리).
- JSON 을 손으로 고칠 때는 파이썬으로 읽고 써서(`json.load` → 문자열 replace → `json.dump(ensure_ascii=False, indent=1)`) 깨지지 않게 한다. 같은 문자열이 여러 곳에 있으면 모두 같은 판정으로.

## 검사
1. `python -X utf8 scripts/validate_analysis.py <ST>` — 고치기 전 오류 수보다 늘면 안 된다(먼저 고치기 전 결과를 적어 둔다).
2. plan/r55 를 고쳤으면 `python -X utf8 plan/r55_seed.py <ST> --check` ✓.
3. plan/r53 를 고쳤으면 `python -X utf8 plan/r53_seed.py <ST>` 는 돌리지 말고 보고에 적는다(Claude 가 다시 씀).

## 남김 목록 (필수)
`review/r55_xlabel/<ST>_keep.json` = `[{"text": 후보 글, "kind": "조합 아님-같은 사양 목록(축 이름 있음)" | "독립 집계" | "대안·나열" | "상품명·원문" | "렌더러" | "기타:…", "why": "한 줄"}]`
고친 것은 `review/r55_xlabel/<ST>_fixed.json` = `[{"before": …, "after": …, "file": …}]` (같은 수정이 여러 곳이면 한 줄에 개수).

## 하지 말 것
빌드·게시·git·검사기 수정·팩 수정. 판단·숫자 바꾸기. 모든 `·`를 일괄 바꾸기.

## 끝나면
페이지마다 한 줄: ST · 고친 수 · 남긴 수(종류별) · validate 전/후 · 손대지 못한 후보와 이유.

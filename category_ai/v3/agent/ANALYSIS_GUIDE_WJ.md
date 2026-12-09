# 카테고리 분석 작성 가이드 — WJ 기준 (2026-12-09 새로 작성)

이 문서가 카테고리 페이지를 쓰고 고치는 **기준 문서**다. 화면 흐름의 참조는 F/W WJ, 다시 쓴 첫 사례는 DJ다.
기존 지시서(CATEGORY_DASHBOARD_MASTER_DIRECTIVE · R55_* · R56)는 이력과 세부 근거로 남기고, 충돌하면 이 문서를 따른다.

---

## 0. 왜 WJ 기준이 다른 카테고리에 퍼지지 않았나 (원인 분석)

12/9 전 페이지(70개 분석 파일)를 `scripts/wj_standard_check.py`로 센 결과:

| WJ 틀이 기대는 원본 | 있는 페이지 | 없으면 화면은 |
|---|---|---|
| PART 04 Product 주력·신규 자료 `layout.ui.v47.prod` | 2 (DJ·WJ) | 옛 카드(사진 220px·글 아래)로 그림 |
| PART 01 ③ 지역 카드 `situation.points[source='지역']` | 39 | ③에 카드 없이 '지역별 자세히' 접힘만 |
| PART 04 ② 라벨 조합별 구성 판 `plan/<ST>.json` | 4 (DJ·SWT·TR·WJ) | 판이 통째로 빠짐 |
| 라벨 조합 이름 × 표기 | 오류 46개 페이지(자동 교정 가능 251곳·사람 판정 27곳) | 'Comfortable·Slim 라벨 조합'처럼 표기 |
| 자사 판매 '자세한 근거 보기' 한 줄 접힘 | 13 | 원문과 겹치는 한 줄이 따로 접힘 |

근본 원인 다섯 가지:

1. **WJ 틀이 코드가 아니라 페이지별 손글씨 원본에 기댄다.** R47~R56에서 WJ·DJ만 원본(v47.prod·지역 카드·r56)을 손으로 썼고, 나머지 페이지는 렌더러 공통 코드만 받았다.
2. **원본이 없으면 렌더러가 조용히 옛 구조로 돌아간다.** 오류가 나지 않아 빠진 줄 몰랐다(DJ ③ 지역 카드가 그 예).
3. **검사기가 '내용'만 보고 '구조 완비'를 보지 않았다.** 근거 값·문장 틀은 검사했지만 지역 카드·Product·구성 판이 있는지는 세지 않았다.
4. **규칙 검사에 구멍이 있었다.** × 후보 검사(R55)는 '서로 다른 축 값이 붙은 곳'만 찾아, 같은 축 값 나열에 '라벨 조합'이라고 이름 붙인 경우(`Comfortable·Slim 라벨 조합`)를 통과시켰다.
5. **계산 코드가 시범 카테고리에 묶여 있었다.** 점수 구성안(`v2/scripts/plan.py`)이 TR·SWT·DJ 이름으로 갈려 있어 다른 아이템은 돌지 않았다.

### 영구 수정 (12/9 적용)

| 원인 | 장치 |
|---|---|
| 1·2·3 | `scripts/wj_standard_check.py` — 페이지별 빠진 원본을 센다. `--strict`면 하나라도 빠질 때 실패(게시 전 관문). |
| 4 | `scripts/validate_analysis.py` — '라벨 조합 이름에 × 없음' 오류 추가(같은 축 나열 + '조합'도 잡음). `scripts/combo_fix.py` — 축 사전·칸 숫자로 자동 교정, 판정 못 하면 '남김'으로 보고. |
| 5 | `v2/scripts/plan.py` — 아이템 하나는 공통 경로(`len(packs)==1`), 설정표에 아이템만 추가하면 돈다(WJ 추가). 중국 상품은 丰潮 API 우선. |
| 화면 | 카드 원문은 펼친 채 고정 · '자세한 근거 보기'는 원문에 없는 숫자만 합치고 접힘 제거 · 근거 줄 왼쪽 칸은 CSS 그리드(자바스크립트 폭 측정 없음) · Product 카드는 사진 150px + 글 오른쪽. |

---

## 1. 페이지 완비 조건 — 이것이 다 있어야 'WJ 기준'이다

`python -X utf8 scripts/wj_standard_check.py --strict <ST>`가 통과해야 게시한다.

| # | 화면 자리 | 원본(쓰는 곳) | 만드는 법 |
|---|---|---|---|
| 1 | PART 01 ①~④ 왜?·그래서 | `layout.ui.v47.c1` (plan/r55) | 작성 — 리뷰마다 why·so(또는 check). 지역 ③은 `rows`로 한국·중국 짝 |
| 2 | PART 01 ③ 지역 카드 | `situation.points[]` source `지역` | 작성 — §2.2 형식. **맨 뒤에 붙인다**(다른 카드 번호 유지) |
| 3 | PART 01 ⑤ 라벨 조합 리뷰 | `layout.ui.v47.labels` | 작성 — 조합 이름은 ` × ` |
| 4 | PART 02 출처별 왜?·그래서 | `layout.ui.v47.market` | 작성 — 출처마다 why·so |
| 5 | PART 04 Product 주력·신규 | `plan/r56/<ST>.json` → `v47.prod` | 작성 — `plan/r56/DJ.json` 형식, `plan/r56_seed.py`로 합침 |
| 6 | PART 04 ② 라벨 조합별 구성 판 | `plan/<ST>.json` (F/W 의류만, SOX 제외) | 계산 — 실행기 post 단계(작성 뒤). 페이지 권고(plan_top·bridge)와 같아야 함 |
| 7 | 티몰 경쟁사 상품 | pack `china_weekly.comp_top5`(丰潮 API) | 계산 — `china_api_attach.py` → `china_api_refs.py` |

S/S(_28S)와 용품, SOX는 6번(구성 판)이 계산 범위 밖이다(F 시즌 자료만 계산). 화면에는 판이 없고, 완비 검사에서도 뺀다.

---

## 2. 작성 규칙

### 2.1 라벨 조합 이름 — ` × `만 쓴다

- **실제 교차 조합**(한 모델에 함께 붙은 라벨, 교차 집계 칸)은 `Outdoor × Comfortable`처럼 양쪽 공백 ` × `로 잇는다.
- **'라벨 조합'이라는 말 앞에는 반드시 ×가 든 이름**이 온다. 같은 축 값만 나열할 때는 '조합'이라 부르지 않는다: `핏 Comfortable·Slim`, `Over 라벨`.
- 여러 조합을 나열하면 조합끼리는 `·`: `Outdoor × Comfortable·Wellness × Slim 라벨 조합`.
- 한 축 값만 쓴 '라벨 조합'을 고칠 때는 pack `internal.scale.category.cells`에서 실제 칸을 찾는다. 문장 숫자가 맞는 칸이 하나면 그 칸, 그 핏 26F 판매의 70% 이상이 한 칸이면 그 칸이다(`combo_fix.py`가 이 규칙). 그 밖에는 사람이 판정한다.
- 라벨값은 RAW 영어 그대로(아웃도어 → Outdoor). 번역은 중국어만.

### 2.2 PART 01 ③ 지역 카드 형식 (WJ·DJ와 같게)

```
source: "지역"
title : 한국·중국이 어떻게 갈렸나 한 문장
numbers: 한국 판매율 | 중국 판매율 | 한국 예상 마감 | 중국 예상 마감  (compare = 25F 같은 주 / 25F 지역 마감)
text  : ① 26F 누적 지역별 판매율과 25F 비교 ② 예상 마감 ③ 갈린 대표 품번(지역 판매율) ④ 27F 지역별 행동 — 숫자 8개 이하
why   : 입고·판매 변화(지역별) → 적정 입고(한국·중국) — 숫자 8개 이하
products: 대표 품번 3~4개(팩 스타일)
evidence: internal.summary.<KOR|CHN>.(cy|ly_same_week|ly_close).* · internal.scale.category.regions.<R>.(est_close_st|vol_g0) · internal.styles.cy_all/<품번>/(kor_st|chn_st)
```

지역 카드 아래에 지역별 4칸(둘 다 잘 팔림·한국만·중국만·둘 다 약함)과 '한국과 중국은 이렇게 다르게 팔렸습니다' 표가 **펼친 채** 붙는다(렌더러가 붙임).

### 2.3 카드 원문·근거

- 자사 판매·지역 카드의 원문은 **펼친 채 고정**(렌더러). 원문에 쓸 말은 `situation.points[].text·why`에 쓴다.
- `detail`(자세한 근거)은 새로 쓰지 않는다. 원문에 없는 사실은 `text`나 `why`에 합친다. 이미 있는 `detail`은 렌더러가 원문과 겹치지 않는 숫자만 합친다.
- 근거 줄은 `지표명 | 핵심 수치 (비교 기준)`. 긴 비교는 오른쪽 칸에서 줄바꿈한다.

### 2.4 중국 티몰 경쟁사

- 상품·사진·판매량은 丰潮 API가 기본: **최근 4주**와 **최신 1주**를 나눠 쓰고, 같은 모델로 검증된 링크(`research/china_model_map.json` verified)는 합산한 뒤 순위를 다시 셈.
- '주간·한 주'는 1주 값에만 쓴다. 수요일 HTML은 대조·중국팀 해석·자사 실적 보강에만 쓰고, HTML 브랜드 합계를 인용하면 `지사 W48 리포트 상위 5개 합 4주`처럼 출처를 밝힌다.

### 2.5 이미 정한 규칙(요약 — 원문은 RULES_DIGEST)

- 분석 → 결론 순서. 숫자는 pack·분석 글에 있는 값만, 계산식 숫자만.
- 문장은 존댓말 · 라벨값 주어 · '무엇의 무엇 대비 n배' · 'n개에서 m개로' · 모호한 동사 금지.
- 판매 극대화(잘 팔린 칸 늘리기), 할인 제안 금지.

---

## 3. 카테고리별 워크플로 (12/9 밤 개정 — 순서는 실행기가 쥔다)

계획·이유: `agent/WJ_ROLLOUT_PLAN.md`. 페이지별 할 일: `review/wj_rollout/<ST>.md`. 진행 상태: `review/wj_rollout/_status.md`(자동).

```
python -X utf8 scripts/wj_pipeline.py pre  ST…   0 기준선(validate 오류 수) → 1 중국 API(F/W 의류) → 3 × 자동 교정
        ↓
작성 에이전트(4단계): 지역 카드 · plan/r56/<ST>.json(Product …) · plan/r55/<ST>.json(왜?·그래서, 빠진 페이지만) · × 남김 판정 · 티몰 숫자 문장
        ↓  (작성본 확인 뒤 `wj_pipeline.py written ST…`)
python -X utf8 scripts/wj_pipeline.py post ST…   5 합치기(r55 → 공식 빌드 → 화면 글 → r56) → 2 구성 판(F/W 의류) → 6 검사 → 7 공식 빌드·3폭 검수 → 최종
        ↓
사용자 확인(로컬 URL: site_round 폴더) → 승인 → snapshot_round · publish --site site_round --rid Rnn
```

| 단계 | 누가 | 하는 일 | 통과 조건 |
|---|---|---|---|
| 0 기준선 | 실행기 | `validate_analysis.py` 오류 수 기록(처음 한 번) | 기록됨 |
| 1 중국 API | 실행기 | `china_api_attach.py` → `china_api_refs.py` (F/W 의류) | 종료 코드 0 |
| 3 × 교정 | 실행기 | `combo_fix.py` | '남김'은 4단계에서 판정 |
| 4 작성 | 작성 에이전트 | §1·§2 기준대로 자기 페이지 원본만 쓴다. **모델 수·빼는 품번(plan_top·bridge)은 바꾸지 않는다** | §1 완비 |
| 5 합치기 | 실행기 | `r55_seed` → `build_site`(site_round) → `page_text --site site_round` → `r56_seed` | 검사 통과 |
| 2 구성 판 | 실행기 | `v2/scripts/plan.py`(권고 수·칸·빼는 품번 = 페이지 권고) → `v3/plan/` 복사. F/W 의류만, SOX 제외(RAW 없음) | 경고 0 |
| 6 검사 | 실행기 | `validate_analysis.py`(기준선 이하) · `wj_standard_check.py --strict --no-round` | 둘 다 통과 |
| 7 빌드·3폭 | 실행기 | `build_site.py`(기본 = `--ui47 --out site_round`) → `qa_round.py --shot` | 3폭 ✓ |
| 최종 | 실행기 | `wj_standard_check.py --strict`(구성 판 = 페이지 · 공식 화면 WJ 틀 · 원본보다 최신) | ✓ |
| 게시 | 사용자 승인 | `snapshot_round.py` · `publish.py --site site_round --rid Rnn` | 원격 해시 일치 |

### 고정된 안전장치 (12/9)
- `build_site.py` 기본 = 공식 화면(`--ui47 --out site_round`). 옛 구조 `site/`는 `--legacy`일 때만(주간 비교용).
- 구성 판 권고 수는 설정표가 아니라 페이지 권고(plan_top)에서 읽는다. 핏 칸: 상의 = 세 묶음, 하의·스커트처럼 묶음 밖 핏이 있으면 RAW 핏 그대로.
- `wj_standard_check.py`: 구성 판 = 페이지(합계·라이프스타일·빼는 품번·신규) · 구성 판·공식 화면이 원본보다 오래되지 않음 · 공식 화면이 WJ 틀.
- `qa_round.py`: 1100·1440·1900에서 WJ 틀·JS 오류·가로 넘침·쉼표 없는 숫자·구성 판·깨진 사진.
- 화면 글(`page_text.py`)은 반드시 `--site site_round`(기본은 옛 site/).

작성 에이전트 지시: 이 문서 §1·§2 + 그 페이지의 `review/wj_rollout/<ST>.md` + 예시 `plan/r56/DJ.json`·`analysis/DJ.json` situation 마지막 항목. 통째로 읽지 말고 키 단위로 읽는다.

카테고리 묶음 순서: ① F/W 의류(지역 카드·Product·구성 판·×) → ② S/S 의류(지역 카드·Product·×) → ③ 용품(Product·×, 지역 카드는 ACC 지역 집계가 있는 페이지만).

# WJ 기준 작성 지시서 — 4단계(작성) 에이전트용 (2026-12-09)

당신은 카테고리 AI 시트의 페이지 몇 개를 'WJ 기준'으로 채우는 작성 담당입니다. 코드 단계(중국 API·× 자동 교정·합치기·구성 판·빌드·검수·게시)는 총괄이 `scripts/wj_pipeline.py`로 돌립니다. 당신은 **자기 페이지의 원본 글만** 씁니다.

## 먼저 읽을 것 (통째로 읽지 말고 필요한 부분·키만)
1. `agent/ANALYSIS_GUIDE_WJ.md` §1(완비 조건)·§2(작성 규칙: × 표기, 지역 카드 형식, 카드 원문·근거, 티몰, 규칙 요약)
2. `review/wj_rollout/<ST>.md` — 그 페이지에서 빠진 항목
3. 예시: `plan/r56/DJ.json`(Product·Summary 등 r56 형식), `plan/r55/DJ.json`(PART 01·02 왜?·그래서 형식), `analysis/DJ.json`의 `situation.points` 마지막 항목(지역 카드 형식), `analysis/WJ.json`도 같은 기준
4. 규칙 원문이 필요하면 `agent/RULES_DIGEST.md`

## 쓰는 곳 (자기 페이지만)
- 지역 카드: `analysis/<ST>.json` → `situation.points` **맨 뒤에** source `지역` 항목 추가(다른 카드 번호 유지)
- Product 등 WJ 항목: `plan/r56/<ST>.json` (DJ 형식: summary·life·lab_lead·c1_dir·dirs·dna_row·prod)
- PART 01·02 왜?·그래서가 빠진 페이지: `plan/r55/<ST>.json` (c1 4개·labels·market)
- × 남김 판정: `wj_pipeline.py pre`가 '남김'으로 남긴 라벨 조합 이름을 문맥으로 판정해 `analysis/<ST>.json`(또는 layout) 문장에서 고친다. 실제 교차 조합이면 `A × B 라벨 조합`, 한 축 값이면 `A 라벨`.
- 티몰 숫자 문장: `review/wj_rollout/cn_changes_<ST>.txt`가 있는 페이지(JP·SWT·TR)는 근거 값이 丰潮 API 값으로 바뀌었다. 그 값을 인용한 **문장 속 숫자**를 새 값으로 고친다(같은 상품 ID의 API 값만, 4주·1주 표기).

## 하면 안 되는 것
- **모델 수·빼는 품번·신규(plan_top.lifestyles·cells·bridge)를 바꾸지 않는다.** 구성 판이 이 값을 그대로 따른다. 바꿔야 한다고 판단되면 고치지 말고 이유를 보고한다.
- 다른 페이지 파일, `scripts/`·`plan/*.py` 코드, `site_round/` 외 화면 폴더, `v2/` 를 고치지 않는다. 커밋·푸시·게시하지 않는다.
- 숫자를 지어내지 않는다: 그 페이지 analysis·layout·pack(또는 지금 빌드된 화면 글)에 있는 값만. 임의 배분 장수 금지.
- 라벨 값은 RAW 영어 그대로(Over, Semi Over, Comfortable …) + '라벨'·'핏' 같은 일반 명사. 세 글자 코드 화면 표기 금지(용품은 TYPE1 이름).
- 본문은 존댓말 '~니다.'로 끝낸다. '그래서'로 문장을 시작하지 않는다. 할인·DS LAB 언급 금지.

## 문장 기준(사용자 지적 모음)
- 분석 → 결론 순서. 결론 먼저 쓰지 않는다.
- 'n개에서 m개로', '무엇의 무엇 대비 n배'처럼 비교 기준을 밝힌다. 모호한 동사(넓히고·키움) 대신 행동어 + 비교 기준.
- 축약하지 말고 온전한 문장. 통계 용어·약어(η²·지수·TTL) 금지. 헤드라인은 지금 → 다음 시즌 짧은 답.
- 한국·중국 차이를 나눠 적는다. 라벨 값이 주어, 의인화 금지.

## 스스로 확인(자기 페이지만, 순서대로)
```
python -X utf8 scripts/validate_analysis.py <ST>            # 오류가 review/wj_rollout/_status.json 의 '0 기준선' errors 보다 늘면 안 됨
python -X utf8 scripts/wj_standard_check.py --no-round <ST>  # 빠진 항목 중 '구성 판'·'공식 화면'은 총괄 단계라 남아도 됨
python -X utf8 plan/r55_seed.py <ST> --check                 # plan/r55/<ST>.json 을 쓴 경우
python -X utf8 scripts/build_site.py <ST>                     # 기본 = 공식 화면 site_round (옵션 붙이지 말 것)
python -X utf8 scripts/page_text.py <ST> --site site_round --out review/wj_rollout/txt
python -X utf8 plan/r56_seed.py <ST> --txt review/wj_rollout/txt --check   # plan/r56/<ST>.json 검사
```
`r56_seed`/`r55_seed`는 `--check` 없이 돌리지 않는다(합치기는 총괄이 한다).

## 끝나면 보고 (한국어, 페이지별)
- 바꾼 파일 목록
- 지역 카드·Product·왜?·그래서: 무엇을 근거로 썼는지 한두 줄
- × 남김 판정: 원문 → 고친 문장
- 티몰 숫자 문장: 옛 숫자 → 새 숫자
- 스스로 확인 결과(validate 오류 수, wj_standard_check 남은 항목, r56 --check 결과)
- 바꾸지 않았지만 바꿔야 한다고 본 것(모델 수 등)과 이유

## 12/9 묶음 ① 에서 나온 추가 규칙
- plan/r56 의 문장(main_why·mainv·카드 문장)도 validate 기준을 따른다: 한 문장 칸에 숫자 8개 이하, 모델은 이름이 아니라 품번(이름은 예시로만), 숫자에는 한국·중국·전체를 붙인다. r56 --check 는 이 기준을 보지 않으니 직접 센다.
- 지역 카드 why 에 '적정 입고'를 쓰면 "적정 입고는 지난 시즌 판매 속도만 본 물량이고, 권고 물량은 잘 팔린 라벨 조합을 늘리는 판매 극대화 계산식으로 정해 서로 다릅니다."를 붙인다.
- 티몰 근거는 위치 번호가 아니라 상품 ID로 문장 숫자와 맞는지 확인한다.

## S/S 페이지(_28S) 규칙 (12/9)
- 시즌 흐름: 판매 26S(마감 시즌, 2026-08-30 마감 주) → 구성 27S RAW → 기획 28S. 화면 표기 'RAW'는 언제나 27S RAW다('28S RAW' 금지 — 검사기가 센다).
- 26S는 이미 끝난 시즌이라 '같은 주'·'예상 마감'을 쓰지 않는다. 비교는 26S 마감 판매율 vs 25S 마감 판매율(pack internal.summary 의 cy·ly 마감 값).
- 지역 카드 숫자 칸: 한국 26S 마감 판매율(25S 마감 비교) · 중국 26S 마감 판매율(25S 마감 비교) · 한국·중국 판매량 변화. 27F 행동 대신 28S 행동.
- 주력 선정: 26S 판매율이 아이템 평균보다 높은 라벨 조합 가운데 판매 비중 1위 → 그 조합에서 전작이 이어지는 27S RAW 품번 → 전작 판매량 순(MAIN_PRODUCT_RULE.md 의 시즌만 바꿔 적용).
- 구성 판·중국 API 단계는 S/S 대상이 아니다.

## 용품 페이지 규칙 (12/9)
- 카테고리·아이템 이름은 DB_PRDT TYPE1 그대로 쓴다(세 글자 코드를 화면 문장에 쓰지 않는다). 라벨 값은 RAW 영어.
- 시즌 창: S/S 3~8월, F/W 9~2월. F/W 용품(_28S 아님)은 의류 F/W처럼 26F 진행 중(같은 주·예상 마감), S/S 용품(_28S)은 위 S/S 규칙.
- 물량은 팩·분석에 있는 ACC v2 값(기간 판매 예상 + 리드타임 목표 재고 − 이어지는 품번 재고)만 인용하고 새로 계산하지 않는다.

## 스스로 확인 — 마지막에 반드시 (12/9 추가)
`python -X utf8 scripts/wj_pipeline.py trial <ST>` — 원본을 잠시 합쳐 validate·완비 검사를 돌리고 원본을 되돌린다. ✓ 가 나올 때까지 고친다(✗ 줄에 나온 문장을 고침). 이 결과 줄을 보고에 그대로 붙인다. 같은 시각에 다른 에이전트가 자기 페이지 trial 을 돌려도 된다(페이지별 파일만 건드림).

## 시범 4p(WJ_28S·DK_28S·BGX·HAT_28S) 뒤 확정 규칙 (12/9)
- 본보기: S/S 의류 = plan/r56/WJ_28S.json·DK_28S.json, 용품 = plan/r56/BGX.json(F/W)·HAT_28S.json(S/S). 지역 카드도 같은 페이지의 situation.points(source '지역')를 본다.
- 주력 카드(mainv)는 이제 S/S·용품에도 쓴다: 화면이 RAW 시즌(27S/27F)과 전작 시즌(판매 시즌)을 페이지에서 읽는다. 전작 시즌이 판매 시즌과 다르면 mainv[<id>].basis 에 그 시즌(예 "25F")을 적는다.
- 판매 시즌에 판매 모델이 1개 이하라 '평균보다 높은 조합'을 가릴 수 없으면, 같은 순서를 직전 같은 계절 마감(F/W→25F, S/S→25S)에 적용하고 main_rule 에 그 사실을 적는다(BGX 방식).
- 조건에 맞는 27S/27F RAW 전작이 없으면 main=[] 와 "주력 없음 — 전작이 이어지는 RAW 품번이 없습니다"(DK_28S·HAT_28S 방식). hero 를 늘리거나 plan_top 을 바꾸지 않는다.
- 팩에 ACC v2(acc_v2)가 없으면 지역 카드에 적정 입고·물량 숫자를 쓰지 않는다.

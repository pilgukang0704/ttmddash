# 중국 티몰 API 카드 반영 — 작성 에이전트 지시서 (2026-12-10)

12/10 사용자 결정: **"API로 쓸 수 있는 건 쓰고, 못 쓰는 건 과거 HTML로 쓰자."**
`scripts/china_api_season.py`가 F/W 16p 밖의 페이지에 丰潮 API 티몰 경쟁사 카드를 붙였다(코드 단계는 끝남). 당신은 맡은 페이지의 **중국 시장 글**을 새 카드에 맞게 고친다. 합치기·빌드·게시는 총괄이 `wj_pipeline.py post`로 한다.

## 새 자료가 있는 곳 (자기 페이지 pack만, 필요한 키만 읽기)
- `packs/<ST>.json` → `china_weekly.comp_meta`: 출처·기간(`qty_label`, 있으면 `qty_1w_label`)·범위(`scope` = 아이템코드 또는 TYPE1)·순위 규칙·브랜드 고른 규칙(`brand_rule`)
- `packs/<ST>.json` → `china_weekly.comp_top5`: 브랜드별 상위 모델 5개(이름·가격 위안·판매량)
- `packs/<ST>.json` → `market_items`의 `cn:<상품ID>`: 카드 한 장(`qty`, `qty_label`, `price_cny`, `brand`, `name`, `rank_note`). `api: false` + `rank_note: 분석 인용(과거 HTML)`은 **과거 중국팀 HTML 카드**(기간은 그 `qty_label`)
- 기간
  - S/S 페이지(_28S): **26S 판매 기간(3/1~8/31) 합계**. 1주 값 없음.
  - F/W 페이지: 최근 4주(11/2~11/29)와 최신 1주(11/23~11/29).
- 수량은 '수집 점포 · 신상(上架가 시즌 시작 뒤) 기준'이다. 천만 단위 티몰 전체가 아니다.

## 고칠 곳 (자기 페이지만)
1. `analysis/<ST>.json` → `situation.points` 중 source `중국 시장` 항목: `title`·`text`·`numbers`·`keys`·`why`·`cites`(+`evidence`)
2. 같은 페이지 layout(`analysis/<ST>.json`의 `layout`, 없으면 `analysis/layout/<ST>.json`) → `ui.v47.market` 중 그 중국 시장 항목(`i`가 그 point 번호)의 `rep`·`why`·`so`
3. 다른 파트(PART 03·04, Product, Summary)가 '티몰 자료가 없다'고 적었거나 바뀐 티몰 숫자를 인용했으면 그 문장만 고친다.

## 쓰는 법
- '티몰 경쟁사 상품이 없다 · 시장값이 없다' 같은 문장이 **티몰 상품**을 두고 한 말이면 지운다. 이제 API 카드가 있다.
  - 중국팀 HTML 리포트에 그 카테고리 표가 없다는 사실은 사실 그대로 둬도 된다. 예: "지사 W48 리포트에는 데님 재킷 표가 없고, 丰潮 API 수집 점포 기준 …"
- 새 카드에서 **판매 상위 모델 3개 이상**을 사례로 쓴다.
  - 브랜드, 상품 특징(이름에서 읽히는 핏·기장·소재·기능), 판매량에 기간 표시를 붙인다. 예: "26S 판매 기간 2,431개", "최근 4주 1,137개".
  - 근거는 `evidence`에 `{"ref":"market_items.cn:<ID>.qty","value":"<그 값>"}` 형식으로 넣고, `cites`에 `cn:<ID>`를 3개 이상 넣는다(의류 검사기 3-J).
- 그 사례가 우리 다음 시즌 판단(PART 03·04에 이미 정해진 방향)을 **받치는지, 어긋나는지** why·so에 적는다.
  - 판단 자체(모델 수·빼는 품번·신규·물량)는 바꾸지 않는다. 어긋나면 '확인 사항'으로 적고 보고한다.
- 과거 HTML 카드를 인용한 문장(S/S 12p 등)
  - S/S 페이지는 26S 기간 API 카드로 바꾸는 것이 기본이다.
  - 겨울 HTML 카드가 비교로 꼭 필요하면 "중국팀 W48 리포트 최근 4주(10/26~11/22)"처럼 출처와 기간을 밝히고 남긴다.
  - 그 ref는 이미 `market_items.cn:<ID>.<칸>`으로 옮겨 두었다(값 그대로).
- 용품(ACC) 페이지: 카테고리 표기는 TYPE1 그대로(예: HOBO BAG, BALLCAP STRUCTURED). 경쟁 브랜드는 `brand_rule`대로 'API 판매 상위 3 브랜드'라고 밝힌다.
- 브랜드 이름은 카드의 표기 그대로. 중국어 상품명은 번역해서 요지만 쓴다(번역은 중국어만 허용).

## 하면 안 되는 것
- 숫자를 지어내지 않는다. pack에 있는 값만 쓴다. 판매량을 더하거나 나눌 때는 계산식이 보이게 한다. 예: "3개 모델 합 5,210개".
- 모델 수·빼는 품번·신규(plan_top 등)·물량·지역 카드는 바꾸지 않는다.
- 다른 페이지, `scripts/`, `plan/*.py`, `packs/`는 고치지 않는다. 커밋·게시하지 않는다.
- 존댓말 '~니다.'로 끝낸다. '그래서'로 문장을 시작하지 않는다.
- S/S 페이지에 26F·27F·'28S RAW'를 쓰지 않는다(시즌은 26S 판매 → 27S RAW → 28S).
- 라벨 값은 RAW 영어 그대로. '주간·한 주'는 1주 값에만 쓴다.

## 스스로 확인 (자기 페이지만, 순서대로)
```
python -X utf8 scripts/wj_pipeline.py trial <ST>      # validate 오류가 기준선보다 늘면 안 됨 · WJ 기준 점검
python -X utf8 scripts/validate_analysis.py <ST>      # 3-J(중국 시장 cites cn: 3개) 확인
```
끝나면 페이지별로 다음을 보고한다: 고친 항목, 인용한 cn 카드 수, 판단과 어긋난 점(있으면), trial 결과.

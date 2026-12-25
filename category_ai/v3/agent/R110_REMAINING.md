# R110 본문 정리 — 글자 바꾸기로 고치지 못해 남긴 곳

64페이지에서 고친 항목은 1,980건이다. 아래는 다시 계산하거나 결정이 필요해 고치지 않은 곳이다.

## BGX (2곳)
- 지금 물량(한국 53·중국 245·동남아 등 115pcs)은 모델 6개 합계라 실제로 발주할 수 있는 양인지 확인해야 합니다.
- summary/4에서 3월 중국 수주회 조건(모델당 1,215pcs의 절반)을 뺐습니다. 지금 물량에 맞는 조건을 다시 계산해야 합니다.

## BNE (7곳)
- situation.region_view.both: 묶음 값을 넣으면 Animal은 한국 +1.6%p로 높지만 중국은 44.5%로 평균 46.0%보다 낮아 '두 지역 모두 높다'가 성립하지 않는다.
- situation.region_view.korea·plan_top.category.kr_cn[3].kor: Ultra Thick 한국은 62.1% 대 평균 56.2%(+5.9%p, 1.105배)라 '기준 1.10배에 못 미친다'가 '넘는다'로 바뀐다.
- situation.region_view.china: Ultra Thick 중국은 61.7%가 아니라 50.1%(1.09배)라 '1.10배 이상'이 '못 미친다'로 바뀐다.
- directions.answer_refs.why: 평균은 한국 131.9%→157.9%, 중국 62.9%→71.8%인데 비교하는 조합 값(196.6%·78.1%)도 옛 기준일 수 있어 함께 다시 계산해야 한다.
- 결정 칸 '인스타(56.0%)'는 묶음 58.5%와 다르다. 계산 파일의 집계 기준이 따로 있어 그대로 뒀다.
- portfolio의 '정리' 역할 칸: 지금 계획은 이 묶음의 모델도 모두 유지한다. 역할 이름을 바꿀지는 총괄 확인.
- situation.sales 제목(layout sales[1].head)과 지역 문장의 'Animal 2개를 Thick으로 바꿉니다': 지금 계획에 이 사양 변경이 남아 있는지 확인하지 못했다. 같은 제목의 73.7%·25.4%·28.5%도 묶음 값(74.6%·28.9%)과 다르다.

## CHK_28S (4곳)
- strategy.region.china.do[1] 'Ultra Height 3→2개(중국 24,771pcs)': 중국 전체가 1,918pcs라 24,771pcs가 맞지 않는다. R109 근거 정규식이 이 문장을 읽어 고치지 않았다.
- strategy.lines[0].plan.region '한국에 2개', volume '한국 204pcs·중국 2,764pcs': 같은 칸 spec과 plan_top은 한국 0pcs, 중국 1,644pcs다. 시험 물량을 한국에도 내는지 확인 필요.
- strategy.lines[0].plan.price·portfolio[1]의 '새 Volume 1개'는 지금 계획(추가 모델 2개 모두 Ultra Height mesh)에 없다.
- portfolio의 '정리' 역할 칸: 지금 계획은 이 묶음의 모델도 모두 유지한다. 역할 이름을 바꿀지는 총괄 확인.

## CRB_28S (3곳)
- strategy/scenarios의 모델 수와 물량(46,769·78,019pcs 등)은 옛 구성으로 계산한 값입니다. 다시 계산해야 합니다.
- parts/plan/conclusion의 47,024pcs(계산 물량 + 시험 물량)와 plan_top 합계 34,381pcs는 기준이 다릅니다. 두 기준을 함께 밝힐지 정해야 합니다.
- 한국 black 비중을 44.1%에서 49.4%로 올리는 결정이 있는데, 한국 black 판매율은 42.3%로 한국 평균 51.8%보다 낮습니다. 결정 근거를 확인해야 합니다.

## DJ (1곳)
- 확인 필요: data_gaps[2] — 이전 구성안의 점수 계산(Wellness 경량 5개 대 RAW 11개, Heavy 23개)을 설명하는 문장이라, 점수 계산을 남길지 뺄지 총괄이 정해야 함

## DK (2곳)
- 확인 필요: strategy.color_material.text — 27F RAW 워싱(RAW DENIM·MID INDIGO, DARK GREY 없음)과 같은 칸 add의 'DARK GREY 1컬러' 제안이 어긋남
- 다시 계산 필요: derived의 '빼는 2개 모델 컬러 3' — 지금 계획에는 제외 모델이 없음

## DK_28S (1곳)
- decisions[1].why '중국 평균 52.2%': 자료 묶음의 중국 평균은 45.2%입니다. 컬러 단위(스타일 × 컬러) 평균일 수 있어 고치지 않았습니다.

## DP (2곳)
- strategy.portfolio의 품번 목록(styles)과 역할(role) 칸은 글자 고치기로 바꿀 수 없어 옛 구성 그대로입니다: [5]번 묶음의 7개는 27FW에서 유지하는 모델입니다.
- strategy.color_material.add[0] 'Slub 1개 → 2개': 27F RAW의 Slub 모델은 1개이고, 사양 변경이 지금 계획에 있는지 확인하지 못했습니다.

## DP_28S (2곳)
- strategy.scenarios의 78,379pcs(+10.9%), 한국 +47.1%, '2개 — 권고안과 같음': 다시 계산해야 하는 값이라 고치지 않았습니다. 지금 계획은 26개, 한국 4,842pcs·중국 62,172pcs, 제외 0개입니다.
- strategy.portfolio[7] '글리터·스터드' 묶음의 역할이 '정리'입니다. 지금 계획은 두 모델(3FDPS0671·3FDPS3273)을 유지하므로 역할 이름을 바꿀지 정해야 합니다.

## DR (1곳)
- strategy.price·strategy.timing에서 Jacquard·Slub로 바꾼 모델을 전제로 적은 가격과 출시 시점: 조직 변경은 결정 1에서 아직 정하지 않았습니다.

## DR_28S (4곳)
- 시장 추가 모델 틀 문장 — 근거가 인스타·RED 게시물뿐이고 MLB 28S 기본 구성의 크롭 비중은 28.6%라 '시장에 많은데 MLB에 없던'이 근거와 다름
- directions.items[0].move '새로 넣는다'(중국 Jacquard, 28S 추가 모델에 없음) — 이 페이지에 '넣지 않음'에 맞는 이름표가 없어 고치지 않음
- strategy.portfolio[1].role '정리'(3FDRS0271, 28S 유지) — 이 페이지의 역할 이름표는 '핵심'·'정리'뿐이라 맞는 낱말이 없음. 화면은 '정리'를 '제외'로 표시함
- directions.items[1]·[2].move는 '유지'로 바꿈 — 화면 코드의 칩 색은 '지킨다'만 유지 색으로 처리해 '유지'는 확대 색으로 나옴

## DV (1곳)
- 옛 계획: directions.giveup — 모노그램을 빼는 이유를 적은 문장인데 지금은 3ADVA0276을 유지하고 원단만 바꿈. 이 칸(포기하는 것)을 비울지 다른 내용으로 바꿀지 총괄이 정해야 함

## ETC (1곳)
- Oldmoney Bag Charm 시험 물량 한국 2,404pcs가 27F 한국 물량 4,032pcs의 절반을 넘습니다. 시험 상한을 확인해야 합니다.

## ETC_28S (4곳)
- strategy/scenarios의 모델 수와 물량(28,919·61,780pcs 등)은 옛 구성으로 계산한 값입니다. 다시 계산해야 합니다.
- parts/sales/strategy/0은 모델 8개의 물량을 늘린다고 적었는데, 28S 합계 물량은 26S 입고보다 34.4% 적습니다. 문장을 만드는 규칙을 확인해야 합니다.
- 한국 물량 26,494pcs가 발주 모델 1개(3AETNY37N)에 모두 실립니다. 계산 결과를 확인해야 합니다.
- parts/plan/conclusion의 43,235pcs(계산 물량 + 시험 물량)와 plan_top 합계 43,143pcs는 기준이 다릅니다. 두 기준을 함께 밝힐지 정해야 합니다.

## FD (2곳)
- 확인 필요: sns.text·points[5]·directions.logic[3]의 소재 게시물 수 311건 ↔ pack sns.season.mat.labeled_posts 369건(셈 기준이 다른지 확인 못 함)
- 확인 필요: common_axes[1]의 '인스타 10월 이후 숏 49.6%'와 points[5].numbers의 '숏 50.7%' 값을 pack에서 찾지 못함(9월 이후는 48.2%)

## HAT_28S (2곳)
- strategy.scenarios[0].what 이니셜 26,857pcs: 옛 이니셜 기준 값이라 다시 계산해야 한다(지금 계획 합계 28,069pcs).
- directions.headline의 물량(중국 9,358pcs·1,333pcs, Wellness 6,240pcs)은 옛 계산식 값이다. 화면에 없으면 고치지 않아도 된다.

## HOB (7곳)
- strategy/scenarios의 Premium 이월 물량은 옛 구성으로 계산한 값입니다. 다시 계산해야 합니다.
- strategy/region/china/do/3에서 옛 조건 물량(28,238→22,490pcs)을 뺐습니다. 조건을 넘을 때 줄일 물량은 다시 계산해야 합니다.
- 퀼팅 PU 한국 기간 판매율: 원고 43.9%, 지금 자료 묶음 40.0% — 어느 값을 쓸지 정해야 합니다.
- 퀼팅 PU 중국 기간 판매율: 원고 51.7%, 지금 자료 묶음 40.2% — 어느 값을 쓸지 정해야 합니다.
- 25F 마감 한국 기간 판매율: 원고 45.1%, 지금 자료 묶음 40.1% — 어느 값을 쓸지 정해야 합니다.
- 25F 마감 중국 기간 판매율: 원고 45.6%, 지금 자료 묶음 35.9% — 어느 값을 쓸지 정해야 합니다.
- 25F 마감 동남아 등 기간 판매율: 원고 66.1%, 지금 자료 묶음 65.3% — 어느 값을 쓸지 정해야 합니다.

## HOB_28S (4곳)
- strategy/scenarios의 모델 수와 물량(156,622·167,126pcs 등, 결정 D1·D2 언급 포함)은 옛 구성으로 계산한 값입니다. 다시 계산해야 합니다.
- strategy/region/china/do/1의 "결정 D1의 줄이는 안"은 지금 결정 목록에 없습니다. 조건을 다시 정해야 합니다.
- plan_top/risks/1은 한국 black 비중을 30.5%에서 25.8%로 낮춘다고 적었는데 voc/korea/0/do는 white·black을 주력 컬러로 적었습니다.
- parts/plan/conclusion의 63,172pcs(계산 물량 + 시험 물량)와 plan_top 합계 44,565pcs는 기준이 다릅니다. 두 기준을 함께 밝힐지 정해야 합니다.

## JP (2곳)
- 확인 필요: sns.text 게시물 697건 ↔ pack sns.season_posts 730건, 디자인 분류 682건
- 옛 계획: strategy.portfolio[5] — 'Wellness Glossy 레더'는 지금 계획에 없음(27F RAW Wellness 0개, 시장 추가는 plain_woven Zip-front Jacket 1개). 묶음 이름·지역·이유를 함께 바꿔야 해서 남김

## JP_28S (3곳)
- strategy.scenarios의 152,632·19,047→21,657pcs: 다시 계산해야 하는 값이라 고치지 않았습니다. 지금 계획은 한국 21,334pcs·중국 122,356pcs입니다.
- strategy.portfolio[7] 'Collar·Standard·Mid Oldmoney 3개'(정리): 묶음의 모델과 사진이 3AJPA0471·3AJPA1871·3FJPA2073입니다. 지금 계획에서 제외한 모델은 이 가운데 3AJPA0471뿐이라 이름만 바꾸면 사진과 어긋납니다.
- 나일론 와펜 바시티(3AJPA1671)의 Light 사양 변경: plan_top의 사양 변경 9개는 모두 Oldmoney라 이 모델이 없습니다. 사양 제안을 계속 둘지 정해야 해서 그대로 두었습니다.

## LNR_28S (4곳)
- 한국 grey 판매 비중을 58.4%에서 50.2%로 낮추는 방향과, 한국 판매율이 가장 높은 컬러가 grey(57.1%)라는 근거가 엇갈린다.
- plan_top.insights_top[0] '중국 28S 물량 237,547pcs'(r79_headline[4]도 같음): 계획의 중국 물량은 179,080pcs다. 시험 물량 58,467pcs를 더하면 237,547pcs다. 어느 쪽으로 적을지 확인 필요.
- 결정 칸 '3ASXCL27N 27S 한국 발주 중 0pcs를 중국으로 옮길까?'와 risks[2]는 옮길 물량이 0이라 질문이 성립하지 않는다.
- strategy.scenarios[0]의 증감률(+36.8%)과 fallback '빼는 모델 0개': 지금 계획은 27S 발주 14개 중 3개를 뺀다. 다시 계산해야 한다.

## MT (2곳)
- strategy.portfolio의 품번 목록(styles)과 역할(role) 칸은 글자 고치기로 바꿀 수 없어 옛 구성 그대로입니다: [5]번 묶음은 이름과 설명을 제외 모델 6개로 고쳤지만 목록에는 옛 제외 12개가 남아 있습니다.
- voc.china[1].do '27F 여성 Wellness 7개': 27F RAW Wellness 모델은 9개이고 이 가운데 여성 모델이 7개인지 확인하지 못했습니다.

## MT_28S (3곳)
- voc.china[0].do — 중국 Over 모델의 기본색을 한국 컬러 판매율로 정함. 중국 컬러 판매율 확인 필요
- insights[2].conclusion '결정 3에서 27S 발주 유지안을 함께 봅니다' — 지금 결정은 2개뿐이라 결정 3이 없음
- plan_top.category.calculation_note — 옛 배수 계산식 설명 전체가 화면에 남아 있음. 지금 방식의 상세 규칙으로 통째 교체 필요

## OP_28S (2곳)
- strategy.lines[0].plan.price와 plan_top.category.regions.CHN.tag.to의 '니트는 뺍니다' — 지금은 니트를 유지하므로 TAG 범위가 달라짐. 시장 추가 모델의 TAG도 없어 확인 필요
- strategy.scenarios[0](Wellness를 1개만 두는 안) — 권고안이 바뀌어 다시 정해야 함

## POU_28S (3곳)
- strategy/scenarios의 모델 수와 물량(27,701pcs 등)은 옛 구성으로 계산한 값입니다. 다시 계산해야 합니다.
- 결정의 "3APOST17N 중국 발주 1,160pcs를 한국으로 옮김"과 중국 계산 물량 0pcs가 어떻게 이어지는지 확인해야 합니다.
- parts/plan/conclusion의 3,577pcs(계산 물량 + 시험 물량)와 plan_top 합계 2,220pcs는 기준이 다릅니다. 두 기준을 함께 밝힐지 정해야 합니다.

## PQ_28S (2곳)
- strategy.color_material.drop[1] 'Jersey 원단 27S 발주 3개 → 0개' — 빼는 목록 자리인데 지금 계획은 유지함. 항목 삭제 필요
- plan_top.category.regions.KOR.tag.to '한국 14개' — 지금은 20개. 시장 추가 모델의 TAG를 확인 못 함

## PT (3곳)
- strategy.price의 '19만원대 모델은 구성하지 않습니다'와 bands[2]·[4].note: 27F RAW 50개를 모두 유지하는데 정가가 비어 있어 맞는지 확인하지 못했습니다.
- strategy.portfolio의 품번 목록(styles)과 역할(role) 칸은 글자 고치기로 바꿀 수 없어 옛 구성 그대로입니다: [1]~[3]번 묶음의 목록은 옛 34개 구성 기준입니다.
- derived의 '27F Double Knit 모델 수(권고)'·'중국 Oldmoney 1차 발주 절반': 옛 물량으로 계산한 값입니다.

## PT_28S (2곳)
- strategy.lines[2].trace[2].note '저효율 유니섹스 그래픽 정리와 같은 방향' — 지금 계획은 Street를 1개에서 3개로 늘려 DNA 방향과 맞는지 판단 필요
- strategy.scenarios[0](Wellness × Semi Wide·Flare를 더하는 안) — 권고안이 바뀌어 다시 정해야 함

## RS_28S (3곳)
- strategy.scenarios[0].upside '중국 물량이 3,675pcs' — 권고안의 중국 물량이 0pcs라 시나리오를 다시 정해야 함
- strategy.color_material.keep[0] '70D 우븐 Cool Touch·Water Repellent(Street)' — 28S 구성에 Street가 없어 결정 1의 결과에 따라 정해야 함
- directions.items[0].move '새로 넣는다'와 strategy.portfolio[1].role '성장'(Street 메가로고 우븐) — 28S 구성에는 0개이고 다시 둘지는 결정 1에서 정함. 이 페이지 이름표 가운데 '아직 정하지 않음'에 맞는 낱말이 없어 고치지 않음

## RUN_28S (4곳)
- proposals[1].volume '라벨 조합 물량 한국 7,203pcs'는 지금 계획의 한국 합계 3,792pcs보다 크고, 지금 한국 Street 물량은 0pcs다. 다시 계산해야 한다.
- strategy.lines의 plan.volume(Street 한국 1,220pcs·중국 35,822pcs)과 spec(한국 0pcs·중국 29,493pcs)이 다르다. 시험 물량을 더한 값인지 확인 필요.
- strategy.scenarios의 전체 물량 203,464pcs·217,590pcs는 지금 계획 합계 75,567pcs와 다르다. 다시 계산해야 한다.
- 한국 white 비중을 올리는 문장과 결정 칸 '두 해 모두 평균보다 잘 팔린 컬러는 없어 본발주 때 정합니다'가 엇갈린다.

## SBC (5곳)
- derived의 'brown 판매율 ÷ 전체 판매율(배)' 이름과 값은 건드리지 않았다.
- 인스타 F/W 게시물 수가 본문은 95개(9~11월), 묶음은 시즌 100개·디자인 라벨 96개다. 창이 다를 수 있다.
- 중국 Oldmoney × A Fit 8주 소진이 directions.logic[1]은 28.8%, situation은 31.4%(한국 Sportive × B Fit은 24%와 25%)로 다르다. 묶음에서 확인하지 못했다.
- plan_top.lifestyles Sportive 비고의 시험 상한(한국 833pcs, 중국 12주 치)은 옛 시험 물량이고 지금 계획은 한국 7,520pcs, 중국 15,972pcs다.
- 화면 c1 '스웨이드 A Fit은 한국 59,000원으로 넣는 안': 지금 추가 모델은 canvas A Fit이다. canvas 모델 가격이 정해지지 않아 고치지 않았다.

## SBC_28S (4곳)
- strategy.scenarios의 모델 수·이니셜 물량·위험 배수는 옛 계산식 값이다. 지금 계산식으로 다시 계산해야 한다.
- brown 방향이 엇갈린다: voc와 color_material은 brown 1색을 시그니처에 넣자고 하고, 결정 칸은 한국 brown 43.0%·black 46.0%가 두 해 모두 한국 평균(51.9%)보다 낮아 늘리지 않는다고 한다. voc의 '47.8%로 평균 수준'도 결정 칸 43.0%와 집계 기준이 다르다.
- strategy.region.korea.do[0] '26S보다 적은 것은 이월 판매를 뺐기 때문입니다': 지금 계획의 한국 -7.1%에도 같은 이유가 맞는지 확인하지 못했다.
- plan_top.lifestyles Oldmoney 중국 비고 '시험 1개': 지금 계획의 Oldmoney 모델은 0개다.

## SK (3곳)
- strategy.scenarios[0]의 16,469pcs·2,337pcs와 insights[4].interpret '권고 2,337pcs의 두 배': 옛 물량으로 계산한 값이라 다시 계산하거나 빼야 합니다.
- decisions[1].why 'A Line Skirt 모델 1개의 판매율은 28.2%': 핏 A Line 모델은 2개이고 판매율은 39.8%입니다. 디자인 라벨과 핏 라벨 가운데 무엇을 쓴 값인지 확인이 필요합니다.
- strategy.portfolio의 품번 목록(styles)과 역할(role) 칸은 글자 고치기로 바꿀 수 없어 옛 구성 그대로입니다: [8]번 묶음의 3개는 27FW에서 유지하는 모델입니다.

## SK_28S (2곳)
- decisions[1].why의 brown 한국 판매 비중 22.9%: 자료 묶음 internal.color brown sale_pct는 15.3%입니다. 컬러 단위(스타일 × 컬러) 집계일 수 있어 고치지 않았습니다.
- strategy.scenarios의 161,763·164,742pcs와 위험 배수 1.81배, 모델 수 3개·4개: 다시 계산해야 하는 값이라 고치지 않았습니다. 지금 계획은 25개, 한국 34,495pcs·중국 97,227pcs, Street × A Line 5개입니다.

## SM_28S (1곳)
- strategy.scenarios의 추가 모델과 '5개 — 보수안과 같습니다': 다시 계산해야 하는 값이라 고치지 않았습니다. 지금 계획은 35개(제외 7개·추가 7개)입니다.

## SMS_28S (5곳)
- 한국 beige: 결정 칸은 비중을 17.5%에서 18.0%로 올리는 안인데, color_material은 beige 한국 판매율 25.1%(평균 31.8%)가 낮다고 한다.
- directions.items[2]·insights[2].title '시장에서 가장 큰 Flip-flop': 인스타 62.7% 기준이고 무신사는 Clog 38.0%가 더 크다. '인스타에서 가장 큰'으로 바꿀지 총괄 확인.
- 결정 칸의 Flip-flop 인스타 52.6%와 본문 62.7%(묶음 값)가 다르다. 집계 기준이 따로 있어 그대로 뒀다.
- strategy.scenarios의 모델 수·이니셜 물량·위험 배수는 옛 계산식 값이다. 지금 계산식으로 다시 계산해야 한다.
- directions.items[0].title '굽 높이 Height를 한국에 0개에서 1개로 다시 둡니다': 27S 발주 13개 유지와 같은 뜻인지(한국 Height 모델이 이미 27S 발주에 있는지) 확인 필요.

## SNK (3곳)
- strategy.scenarios의 모델 수·이니셜 물량·위험 배수는 옛 계산식 값이다. 지금 계산식으로 다시 계산해야 한다.
- portfolio의 '정리' 역할 칸: 지금 계획은 이 묶음의 모델도 모두 유지한다. 역할 이름을 바꿀지는 총괄 확인.
- color_material·situation은 black·white를 주력 색으로 두고, 결정 칸은 두 해 모두 평균보다 잘 팔린 컬러가 없어 본발주 때 정한다고 한다.

## SNK_28S (4곳)
- directions.headline·giveup '149,000원 Semi Low는 다시 넣지 않습니다'와 결정 칸의 중국 Daily × Semi Low 업그레이드 제안이 엇갈린다.
- 한국 white 비중을 올리는 문장과 '두 해 모두 잘 팔린 컬러는 없어'가 엇갈린다.
- 중국 Street × Mid 러너형 시험 1,800pcs와 scenarios[0] '이니셜은 권고안보다 13.3% 많습니다'는 옛 계산식 값인지 확인 필요.
- directions.items[1].title·answer·reasons2.base.so의 'Street × Low × Varsity 1개를 다시 넣는다', 'Low 2개를 다시 넣는다': 지금 계획은 27S 9개 유지에 시장 추가 1개다. Varsity를 다시 넣는 안이 결정 칸에 있는지 확인하지 못해 고치지 않았다.

## SOX (2곳)
- 한국 첫 8주 소진율: 원고 17.1%, 지금 자료 묶음 14.7% — 어느 값을 쓸지 정해야 합니다.
- situation/points/0/keys/1과 kr_cn/3에 "+-9.8%", "+-4.8%"처럼 부호가 겹쳐 있습니다. 네 종류에 들지 않아 고치지 않았습니다.

## SOX_28S (6곳)
- strategy/scenarios의 모델 수와 물량(Mid 2개·리본 니 포함 안)은 옛 구성으로 계산한 값입니다. 다시 계산해야 합니다.
- 중국 Daily × Mid 기간 판매율: 원고 57.5%, 지금 자료 묶음 50.8% — 어느 값을 쓸지 정해야 합니다.
- 중국 Daily 기간 판매율: 원고 49.3%, 지금 자료 묶음 45.6% — 어느 값을 쓸지 정해야 합니다.
- 한국 Sportive × Crew 기간 판매율: 원고 39.0%, 지금 자료 묶음 38.4% — 어느 값을 쓸지 정해야 합니다.
- 중국 Sportive × Crew 기간 판매율: 원고 34.7%, 지금 자료 묶음 32.4% — 어느 값을 쓸지 정해야 합니다.
- parts/plan/conclusion의 65,273pcs(계산 물량 + 시험 물량)와 plan_top 합계 64,399pcs는 기준이 다릅니다. 두 기준을 함께 밝힐지 정해야 합니다.

## SP_28S (1곳)
- strategy.scenarios[0] '전체 27개, 한국 18개에서 19개', '3개 — 보수안과 같습니다': 다시 계산해야 하는 값이라 고치지 않았습니다. 지금 계획은 전체 30개, 한국 20개, 제외 4개입니다.

## SWT (3곳)
- data_gaps[0]의 구성안 사후 검증 수치와 derived의 권장안 수·비중(31개 기준): 옛 31개 구성으로 계산한 값이라 다시 계산해야 합니다.
- strategy.portfolio의 품번 목록(styles)과 역할(role) 칸은 글자 고치기로 바꿀 수 없어 옛 구성 그대로입니다: [3]·[5]~[8]번 묶음의 목록은 옛 제외 모델 기준입니다.
- insights[0].conclusion을 고쳤습니다. 제외 모델 5개에 가디건 1개(3FKCS0174)가 들어 있어 '가디건 20개 모두 유지'가 계획과 달랐습니다. R109 핵심 인사이트에도 가디건을 모두 유지한다는 뜻의 문장이 있으면 함께 봐야 합니다.

## SWT_28S (3곳)
- strategy.color_material.drop[0]·[1](Crochet 풀오버 2개, UNISEX Heavy 집업 2개) — 빼는 목록 자리인데 지금 계획은 모두 유지함. 항목 삭제 필요
- strategy.lines[2].plan.timing '28S 유지 3개' — 지금은 긴팔 풀오버를 모두 유지하나 전체 모델 수와 출시일 범위를 확인 못 함
- strategy.lines[1].verdict(긴팔 가디건)·lines[2].verdict(긴팔 풀오버) '줄인다' — 지금은 27S 모델을 모두 유지함. 이 페이지에는 '유지'·'지킨다' 이름표가 없어 고치지 않음

## TO_28S (3곳)
- strategy.scenarios[0].risk '전체 물량이 63,789pcs로 권고안보다 743pcs 많습니다' — 권고안 94,034pcs 기준으로 다시 계산 필요
- strategy.portfolio[1] '메쉬 냉감 UNISEX Over' — 지금 시장 추가 5개에 없는 모델이라 묶음을 둘지 판단 필요
- directions/items/2.move — 화면은 '늘린다'로 고치는 항목을 넣음(where screen). 원고 값 '지킨다'는 경로 항목이 화면 객체를 못 찾아 넣지 못함. 원고도 '늘린다'로 바꿔야 함

## TOB (2곳)
- strategy/scenarios의 후속 쇼퍼 물량은 옛 구성으로 계산한 값입니다. 다시 계산해야 합니다.
- strategy/region/korea·china do/2에서 옛 "배수를 1로 낮춥니다"를 뺐습니다. 34.9%·28.1%에 못 미칠 때의 행동을 다시 정해야 합니다.

## TOB_28S (4곳)
- strategy/scenarios의 모델 수와 물량(65,261pcs 등)은 옛 구성으로 계산한 값입니다. 다시 계산해야 합니다.
- voc/korea/0/do와 color_material/add/0은 white 입고 비중을 47.3% 수준으로 올린다고 적었는데, 결정은 컬러를 본발주 때 다시 고른다고 적었습니다.
- 한국 navy 비중을 34.7%로 올리는 결정에 navy 판매율 근거가 없습니다.
- parts/plan/conclusion의 31,671pcs(계산 물량 + 시험 물량)와 plan_top 합계 19,330pcs는 기준이 다릅니다. 두 기준을 함께 밝힐지 정해야 합니다.

## TR (1곳)
- 다시 계산 필요: derived[97] '권장안: 빼는 7개와 닮은 26F 품번 5개 판매 비중', derived[100] '보수안: 더 빼는 3개와 닮은 26F 품번 2개 판매 비중' — 지금 계획(plan_top)에는 빼는 모델이 없어 이름과 값이 맞지 않음

## TR_28S (4곳)
- strategy.lines[2].plan.timing 'Oldmoney × Semi Over 2개 … 중국 물량 18,376pcs' — 라벨 조합 물량이 plan_top에 없어 다시 계산 필요
- verdict.watch 'Wellness × Slim의 28S 중국 물량은 26S 중국 입고량의 3.1배' — 옛 물량으로 만든 배수라 다시 계산 필요
- 공격안 문장(strategy.scenarios[0], strategy.lines[1].plan.timing, strategy.price.bands[1].note의 '권고안 20개·22개안') — 지금 28S는 25개이고 니트 집업이 이미 들어 있어 시나리오를 다시 정해야 함
- plan_top.category.regions.KOR.tag.to '한국 12개 모두', regions.CHN.tag의 'Jacquard 4개' — 지금 한국 18개, 27S Oldmoney 유지 3개. 시장 추가 모델의 TAG가 없어 범위를 확인 못 함

## TS (2곳)
- strategy.portfolio의 품번 목록(styles)과 역할(role) 칸은 글자 고치기로 바꿀 수 없어 옛 구성 그대로입니다: [7]번 묶음은 '정리' 역할과 옛 제외 53개 목록이 남아 있습니다. 27FW에는 제외 모델이 없습니다.
- plan_top.category.sku_why의 SKU 수와 derived의 '권고 긴팔 비중': 옛 62개 구성으로 계산한 값이라 다시 계산해야 합니다.

## TS_28S (2곳)
- decisions[3](black 컬러) — why의 26S 한국 black 판매율 81.1%는 자료 묶음 80.2%와 다르고, 25S 82.8%와 options의 26S 판매 비중 44.9%(자료 묶음 45.2%)도 근거를 찾지 못함. 핵심 인사이트 컬러 줄이 이 문장에서 숫자를 읽음
- strategy.portfolio[4]의 역할 이름표 '정리'(Street × Slim·Regular 등) — 빼는 16개 모델과 묶음 모델이 같은지 대조하지 못함

## UBC (4곳)
- portfolio의 '정리' 역할 칸: 지금 계획은 이 묶음의 모델도 모두 유지한다. 역할 이름을 바꿀지는 총괄 확인.
- strategy.scenarios의 모델 수·이니셜 물량·위험 배수는 옛 계산식 값이다. 지금 계산식으로 다시 계산해야 한다.
- 나일론 비중이 결정 칸은 13.3%, situation.points[6].keys는 13.7%, 묶음 전체 카탈로그(nylon_shell)는 13.0%다. 집계 기준이 달라 그대로 뒀다.
- 화면 c1 컬러·소재 줄의 글로시 Corduroy 1개만 시험합니다: 27F RAW 모델 라벨에서 Corduroy를 찾지 못했고, 지금 계획에 이 시험이 남아 있는지 확인하지 못해 고치지 않았다.

## UBC_28S (1곳)
- portfolio의 '정리' 역할 칸: 지금 계획은 이 묶음의 모델도 모두 유지한다. 역할 이름을 바꿀지는 총괄 확인.

## WJ (2곳)
- 옛 계획: strategy.portfolio[1] 'Wellness × Over 트랙 3개' — 27F RAW에 Over 모델이 0개라 지금 계획과 맞지 않지만, 어느 품번을 말하는지 확인하지 못함. voc.china[4].do의 'Over 트랙 3개'도 같음
- 옛 계획: strategy.portfolio[4]·strategy.region.china.do[2]·voc.china[1].do — 겨울 Brushed 안감 커브 바람막이 1개 추가는 지금 시장 추가 7개에 없음. 묶음째 뺄지 총괄이 정해야 함

## WJ_28S (3곳)
- plan_top 안에서 27S 기준이 두 가지입니다. 본문 문장·plan.volume은 Wellness 13개(한국 18,400·중국 64,473pcs)와 Sportive 11개(19,800·90,456pcs)이고, lifestyles의 models_base·volume_base는 Wellness 14개(23,900·91,242pcs)와 Sportive 10개(14,300·63,687pcs)입니다. 물량 계산식(new/r79/override/alloc의 ord27 합)과 증감률 volume_pct(Wellness 한국 +22.1%)는 앞의 기준과 같습니다.
- derived의 'Wellness 28S 한국 물량 ÷ 27S 발주 증가율' 10.3 등은 옛 계획 물량(한국 26,366pcs)으로 계산한 값입니다. 본문에서는 이 값을 뺐습니다.
- strategy.portfolio[5] '체크 Old Money'(시험), [1] '중국 여성 Slim'(성장), [7] '3L·Chong feng yi…'(정리): 앞의 두 묶음에는 지금 계획에서 제외한 모델만 있고, [7]은 5개 중 4개가 유지 모델입니다. 묶음의 역할과 이름을 바꿀지 정해야 합니다.

## WP (3곳)
- plan_top.decision_scope '전체 권고량입니다', calculation_note·growth_why의 '권고량', derived의 권고량 변화율: 옛 289,180pcs 기준 문구와 값입니다. 화면에서 뺄지 정해야 합니다.
- strategy.portfolio의 품번 목록(styles)과 역할(role) 칸은 글자 고치기로 바꿀 수 없어 옛 구성 그대로입니다: 제외 대상 묶음의 목록에는 옛 제외 모델이 남아 있습니다. 27FW 제외 모델은 3FWPS0174·3FWPS0674 2개입니다.
- directions.giveup·strategy.portfolio[10]·plan_check[4]의 '중국 Oldmoney 보류': 지금 구성(Oldmoney 14개)과 함께 둘지 판단이 필요합니다.

## WP_28S (2곳)
- Sportive 쿨링 2개의 스판 비율·허리 여유 변경(portfolio[3].name, market.competitors[5].so_what, lines[3].plan.timing의 '사양 변경 샘플'): plan_top의 사양 변경 4개에 Sportive 모델이 없습니다. 사양 제안을 계속 둘지 정해야 합니다.
- strategy.portfolio[2] '한국 여성 메가와이드' 묶음: 지금 계획에 해당 모델이 없습니다. why 문장만 고쳤고 묶음을 뺄지는 정해야 합니다.

## WS (2곳)
- strategy.scenarios[0]의 22,733pcs(−9.2%)·3,246pcs(+4.7%): 옛 물량으로 계산한 선택지라 다시 계산하거나 빼야 합니다.
- plan_check[1].text·situation.points[3].text '체크를 Heavy 면 플란넬로 바꿉니다': 사양 제안이 지금 계획에도 남아 있는지 확인이 필요합니다.

## WS_28S (4곳)
- strategy.scenarios의 물량(34,644·35,912·한국 3,819·5,087pcs), 위험 배수(3.38배), 'Jacquard 반팔 1개를 더하고': 다시 계산해야 하는 값이라 고치지 않았습니다. 지금 계획은 12개, 한국 3,572pcs·중국 30,575pcs입니다.
- derived[26] 'white 판매율 ÷ 26S 평균' 0.52: 한국 white 28.2%를 전체 평균으로 나눈 값입니다. 본문의 배수 표기는 뺐고 계산값은 그대로 두었습니다.
- directions.items[0]의 support 문장과 사진(3AWSM0263·3AWSM0261)은 Jacquard 반팔을 설명합니다. 제목과 본문은 지금 계획(Oldmoney 2→3개)으로 고쳤으니, 사진과 support를 바꿀지 정해야 합니다.
- Street 체크의 Heavy 면·Small & Medium Logo 사양 변경: plan_top의 사양 변경 3개(3FWSA0273·3AWSA0573·3FWSA0573)에 들어 있지 않습니다. 사양 제안을 계속 둘지 정해야 해서 문장을 그대로 두었습니다.

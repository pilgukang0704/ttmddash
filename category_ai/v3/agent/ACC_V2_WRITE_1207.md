# ACC v2 시범 페이지 다시 쓰기 — 작성자 지시 (12/7, RUN_28S · HOB · SOX_28S)

사용자 12/7 확정: ACC 물량은 '이니셜 오더 기준'이 아니라 **기간 판매율 · 재고 주수 · 생산 리드타임 목표 재고**로 계산한다. 화면(렌더러)과 검사기는 이미 새 계산을 보여 주고 대조하도록 고쳐 두었다. 이번 일은 analysis/<STEM>.json 을 새 기준으로 다시 쓰는 것이다.

## 읽는 순서 (필요한 절·키만, 통째로 여러 번 읽지 않기)
1. `AGENTS.md`(자동 적용) → `agent/ACC_V2_FLOW.md`(새 계산 설명 · 4절 작성 지시) → 이 파일
2. `agent/NEW_ACC_1207.md` 와 거기서 가리키는 지시서(`NEW_SS_1206.md` 읽는 순서·분석→결론·검사, `NEW_ACC_PILOT.md`, `NEW_ACC_HEADWEAR.md` F/W 진행 중 시즌·묶은 절, `NEW_1206B.md` 검사·주간 갱신·결정 선택지 물량, `NEW_1206C.md` 작은 아이템 원칙). **물량 관련 규칙은 이 파일이 이긴다**(3-AA 이니셜 기준 비교, `scale.py --alloc` 결과 사용 → 이번 페이지에서는 쓰지 않음).
3. 기존 결과: `review/<STEM>.v1.json`(v1 사본, 형식·시장/SNS/VOC 분석 재사용 가능), `review/<STEM>.json`(v1 검토 기록)
4. 팩 `packs/<STEM>.json`: `internal.scale.category.acc_v2`(cells·lifestyles·styles·top·medians·target_woc·progress·ly_season_end·alloc), `market.premium_ref`, `market.issue`. python 으로 필요한 키만 본다.

## 새 계산 (사용자 12/7 확정)
- 목표 재고 주수 = 생산 리드타임(매주 리오더): 모자 12 · 가방 14 · 신발 16 · 기타 ACC 12주 (`plan/acc_groups.json v2_params`)
- 칸 물량 = 기간 판매 예상 + 목표 재고 주수 × 시즌 말 4주 평균 판매 − 다음 시즌에 같은 품번으로 이어지는 스타일의 지금 재고
- 이 물량은 **시즌 전체 공급량(이니셜 + 리오더)**이다. **비교 기준 = 판매 시즌 실제 입고(시즌 전체)** = `acc_v2.alloc.stor_cy`. 이니셜 오더(`alloc.init_cy`)·기존 이니셜 기준(`alloc.old_init_rule`, `rows[].old_vol`)은 **참고**로만 쓴다.
- 자기 시즌 품번은 창 전 입고도 그 시즌 몫이다. 이월 재고(창 시작 재고 `open`)는 앞 해 품번만이다.
- 판매율은 항상 "기간 판매율(이월 판매 뺀 값)"이라고 쓰고, 이월 판매 몫(`carry_sale`)을 한 번은 함께 보인다. 지역(한국 → 중국 → 동남아 등)마다 따로 쓰고 합친 판매율은 쓰지 않는다. 중국 재고 주수는 "추정"이라고 쓴다.
- 호조·보통·부진 경계는 같은 카테고리·지역 스타일 가운데값(`acc_v2.medians`) — 경계값을 글에 한 번 적는다.

## 물량을 어디에 어떻게 적나 (검사기가 대조한다)
- 숫자는 `acc_v2.alloc` 에서만. 손으로 나누거나 더한 장수 금지(차이·합은 derived 에 식).
- `plan_top.category`
  - `volume_base` = `alloc.stor_cy.total`, `volume_to` = `alloc.total.total`, `volume_pct` = `alloc.vs_stor_pct.total`
  - `regions.KOR/CHN`: `volume_base` = `stor_cy.<R>`, `volume_to` = `total.<R>`, `volume_pct` = `vs_stor_pct.<R>`
  - `regions.ETC`(동남아 등): `volume_base` = `stor_cy.SEA`, `volume_to` = `total.SEA`, `volume_pct` = `vs_stor_pct.SEA`
- `plan_top.lifestyles[].regions.KOR/CHN.volume_to` = `alloc.by_life[].regions.<R>.vol`
- 모델 수 m 은 `plan_top.cells`(칸 × 지역)에서 온다. **cells 를 바꾸면 반드시** `python -X utf8 scripts/scale.py --alloc-v2 <STEM> --save` 로 팩 alloc 을 다시 저장하고 새 숫자를 쓴다(검사기가 팩 alloc 과 지금 cells 의 계산이 다르면 오류).
- 결정 선택지의 `options_detail[].cells` 가 있으면 그 안의 물량은 `python -X utf8 scripts/acc_v2_attach.py --dec <STEM>` 이 보여 주는 값이다. effect 에 "한국/중국/동남아 등/전체 물량 n pcs" 를 쓰면 그 값과 같아야 한다(±1%).
- 하지 말 것: `acc_v2_attach.py` 를 `--no-market` 없이 돌리기(시장 자료를 다시 받음), 팩 다른 키 수정, scripts 수정. 검사기가 틀렸다고 보이면 고치지 말고 보고한다.

## 분석 → 결론 (판매 극대화)
- 분석을 먼저 쓰고 결론은 마지막에 쓴다. 숫자는 팩과 계산식에서만, 단위는 pcs.
- 호조 칸은 줄이지 않는다(계산식이 이미 그렇게 함). 모델 수를 정할 때도 호조 칸 모델을 빼지 않는다.
- 부진 스타일은 원인을 **라벨(형태·소재·크기 등)·가격(TAG)·시장 근거(무신사·인스타·경쟁사·Premium 레퍼런스)**로 분석한다. 할인 제안 금지.
- **Premium(Oldmoney) 라이프스타일 칸**은 `market.premium_ref.items` 를 근거로 쓴다: 브랜드·상품명·가격·소재/형태를 글에 넣고 evidence ref 를 `market.premium_ref.items.<i>.price_text` 처럼 달아 화면 근거 표에 보이게 한다. 형태·소재·가격대가 MLB 기획과 어떻게 닮고 다른지 → 다음 시즌 행동.
- **시장 이슈 상품과 SNS를 많이 대입**한다: `market.issue.musinsa_surge.items`(급상승 브랜드·상품·가격·순위 변화), `market.issue.instagram_top.items`(디자인·반응), `tmall_brand_up`(있으면). RedNote 가 '없음'이면 "자료 없음" 한 줄만.
- 조건부 결정은 **'조건 + 확인 시점 → 권고 변경'** 구조로 쓴다(예: "1/25 누적 중국 기간 판매율이 25F 같은 주보다 낮으면 중국 Oldmoney를 4개에서 2개로"). 사용자에게 다시 묻는 열린 결정으로 남기지 않는다.
- 기존 v1 결론과 달라진 점(이니셜 기준 → 실제 입고 기준, 지역별 방향이 바뀐 곳)을 분석 안에서 한 번 밝힌다(예: data_gaps 또는 plan_top.category.recommend_basis).
- 화면 글: 세 글자 코드(HOB·RUN·SOX·ODR …) 대신 TYPE1(HOBO BAG·RUNNER·OUTDOOR·SOCKS). 영어 라벨값 그대로, 중국어만 번역. 통계 약어 금지. 'n배'는 무엇의 무엇 대비. "장수" 대신 pcs.
- KPI(`kpis`)·헤드라인·verdict·situation·insights·strategy·next_plan·decisions·action_plan·risks·kr_cn 에서 '이니셜 대비'를 주 기준으로 쓴 곳을 모두 새 기준으로 바꾼다. 이니셜은 '참고'로만 남긴다.
- 화면에 이미 새 섹션이 있다: PART 1 맨 앞(기간 판매율·재고 주수 표, 호조·부진 카드), PART 3(럭셔리 레퍼런스 갤러리, 무신사 급상승·인스타 반응 상위), PART 6 맨 앞(물량 계산 표), 첫 화면 '왜 이 물량인가' 안 칸별 계산 표. 글은 이 표와 같은 숫자를 쓰고, 같은 사실을 길게 되풀이하지 않는다.

## 차기 시즌 제안 `proposals` — ACC 페이지의 핵심 결과물 (사용자 12/7)
> "ACC는 차기 시즌 제안에는, 지금 잘 팔리는 상품에 +SKU 뉴 컬러를 추가하던가, 우리는 구성이 안 되어 있는 상품을 마켓에서 괜찮은 상품을 추가하거나, 우리의 잘 팔리는 상품을 +upgrade 하는 방향성을 제안해야 하는데, 다음 시즌 RAW에 같은 품번이 있을 때 재고를 빼고 더하고 이런 건 지금 중요한 게 아냐."

- analysis 맨 위 키 `proposals`(목록). acc_v2 가 붙은 ACC 페이지는 **필수**, 세 유형이 **각 1개 이상**. 화면은 STRATEGY 맨 위 '차기 시즌 제안'(세 열 카드)에 그대로 나온다.
- 순서: 판매·시장·VOC 분석을 먼저 끝내고 그 결과로 제안을 쓴다(결론 먼저 금지). 숫자는 팩·계산식(acc_v2.alloc)에서만. **기존 칸·모델 수(plan_top.cells)는 바꾸지 않는다** — 제안은 지금 칸 물량 안에서 컬러·모양·사양을 정하는 것이다. 모델을 더해야 하면 cells 를 바꾸고 `scale.py --alloc-v2 <STEM> --save` 로 다시 계산한 뒤 모든 숫자를 새로 쓴다.
- 공통 필드: `type`(new_color|market_add|upgrade) · `title`(30자 안팎, 라벨값·모델 이름) · `target`(품번 또는 '라이프스타일 × 칸') · `what`(무엇을) · `why`(근거 문장, 숫자 포함, **8개 이하**) · `region`(한국/중국/동남아 등) · `models`(모델 수 변화, 보통 '그대로 — 어느 칸 n개 안') · `sku`(컬러 수 변화 'n개 → m개(컬러 단위 상품 +k)' — 화면 글에 'SKU' 단어 금지) · `cites` · `products` · `evidence` · `priority`(1~3)
- **new_color** — 잘 팔리는 상품에 새 컬러
  - `target` = acc_v2 styles 에서 **호조**인 품번(한 지역 이상). `why` 에 그 품번의 호조 지역 기간 판매율·재고 주수를 팩 값 그대로.
  - `colors` = 제안 컬러(RAW 영어 컬러값: grey·beige·brown …). `color_now` = 지금 컬러 수(`internal.styles.cy_all[].n_colors`) + 컬러별 판매. 팩에 스타일별 컬러 판매가 없으면 **'컬러별 자료 없음'**이라 쓰고 아이템 전체 컬러별 판매율(`internal.color`)로 대신 본다.
  - 시장에서 뜨는 컬러 근거를 cites 로: 무신사(`market.issue.musinsa_surge`)·인스타(`instagram_top`)·럭셔리(`market.premium_ref.items` → `pr:n`).
  - `volume` = "새 컬러를 위해 물량을 따로 더하지 않고 <칸> 칸 물량 한국 n pcs · 중국 · 동남아 등 안에서 컬러별로 나눈다 + 칸 물량 계산식(기간 판매 예상 + 목표 재고 주수 × 시즌 말 4주 평균 판매)". 컬러별 장수는 쓰지 않는다(계산식 없음).
- **market_add** — 우리 구성에 없는 마켓 상품
  - 근거: `market.issue`(무신사 급상승 순위·가격, 인스타 반응), `market.premium_ref`(럭셔리 브랜드·상품명·가격), 티몰(있으면), 웹 기사. **마켓 상품 인용 2개 이상**(mu:/ig:/pr: 중 1개 이상).
  - `gap_check` = 판매 시즌 스타일과 차기 RAW 의 라벨(모양 SLOT2_NM·소재·두께·밑창 등)로 "그 모양·소재·기능이 우리 구성에 없다"를 숫자로(예: "26F 5개 모양은 모두 Shoulder, 27F RAW 9개는 Shoulder 6·Mini 1·Half Moon 1·Cylinder 1 — East-west 없음").
  - `cell` = 넣을 '라이프스타일 × 칸'(plan_top.cells 에서 모델이 있는 칸). `models` = "모델 수 그대로 — 그 칸 n개 중 1개(새로 넣는 자리 또는 바꾸는 RAW 모델 이름(품번))".
- **upgrade** — 잘 팔리는 상품 업그레이드
  - `target` = 호조 품번. `what` = 무엇을 무엇으로(소재·디테일·기능·착화감·사이즈·스트랩 …, 라벨값으로 '지금 → 바꾼 뒤').
  - 근거: VOC(무신사 후기 주제·건수·평점, 중국 VOC) · 경쟁사·럭셔리 사양 · 시장 이슈 인용. `price` 는 근거가 있을 때만(없으면 "가격 근거가 없어 지금 가격 그대로").
- 인용 사진: 새로 인용한 mu:/ig:/pr: 는 사진을 직접 열어 보고 `review/<STEM>_photo_check.json` 에 적는다. 럭셔리 사이트 일부(CELINE·Prada·Miu Miu)는 화면에서 사진이 막혀 '사진 없음'으로 나오니 Dior·Loewe·Moncler·Valentino 처럼 사진이 뜨는 레퍼런스를 고른다.
- 맨 위 문장도 제안 중심: `headline`·`plan_top.headline`·`verdict.do` = "<라벨값 모델>에 새 컬러 n개, <칸>에 <마켓 모양> 1개, <라벨값 모델>을 <사양>으로" + 모델 수·전체 물량. 제목·맨 위 문장에는 MLB 상품명·품번 금지(라벨값: Curve Runner·Winner Chunky 등).
- **계산 세부는 앞에 두지 않는다**: '이어지는 품번 재고 빼기'(`carry_stock`)는 PART 6 물량 계산 표 안에만 둔다. verdict·plan_top.category·결정 선택지·사용자 질문에 올리지 않는다(이월 품번을 같은 품번으로 낼지는 실무 처리, 결정할 것 아님).
### 12/7 추가 규칙 (사용자 지적 4건)
> "러너는 이미 그레이·베이지는 출시했었는데 너가 못 찾는 거 아닐까?" · "커브러너 운영 기간을 참고하고, PLC상 상품 매력도가 떨어져서 업그레이드된 커브러너 2가 출시돼야 하는 거 아닐까?" · "중국은 두꺼운 밑창보다 얇은 복고 트레일 신발이 컸다면 그걸 참고한 신상품." · "럭셔리 레퍼런스도 거기서 얻은 인사이트를 제안하는 게 좋을 것 같다."

- **스타일 × 컬러 자료 먼저** — 제안을 쓰기 전에 `python -X utf8 scripts/style_color_sales.py <STEM> [--like "이름1,이름2"] [--group "계열 이름=이름 패턴"]` 로 `internal.style_color` 를 붙인다(HTML_Dashboard Style Description 카드와 같은 SQL: 한국 입고 = 누적 입고 − 마케팅, 중국 = 현지 입고, 동남아 등 = 납품 + GB 판매. 같은 STYLE_CD 의 이전 시즌 품번까지 묶는다). 팩 전체를 다시 만들지 않는다.
  - `styles.<품번>.colors[i].regions.<지역>` = 누적 입고·판매·판매율, `released_colors.<품번>.<지역>` = 같은 품번 계열에서 그 지역에 이미 나온 컬러(RAW 영어 계열값).
  - **new_color 의 colors 는 대상 품번 계열에서 아직 안 나온 컬러**만. 다른 지역에서만 팔린 컬러를 이 지역으로 넓히는 것(지역 확대)은 된다 — 그때 `region` 에 그 지역만 쓰고(괄호 안 설명은 대상 지역으로 안 본다) what·region·color_now 에 '확대'를 밝힌다. 검사기가 released_colors 와 대조해 오류를 낸다.
  - `color_now` 는 대상 품번의 컬러별 판매율(지역별)과 '같은 품번 계열에서 이미 나온 컬러'를 쓴다. internal.style_color 가 있으면 '컬러별 자료 없음' 금지. evidence 에 `internal.style_color.*` 1개 이상.
  - 제안 컬러의 수요 근거는 같은 아이템의 다른 품번에서 그 컬러가 팔린 판매율로(예: 다른 호보백 Brown 한국 61.9%).
- **상품 운영 기간·추이(PLC) 확인** — 호조 품번이라도 같은 이름 계열이 여러 시즌 돌았으면 꺾였는지 먼저 본다. `--group "계열=패턴"` 결과 `groups.<계열>` 의 `first_sale`·`windows.<판매 창>.<지역>.sale/st/n_sku/per_sku`·진행 중 창의 `ly_same_weeks_sale`(전년 같은 날짜까지).
  - 판단 기준: 정점 판매 창 대비 최근 같은 계절 창 판매가 줄었고, 컬러 단위 상품 수를 늘렸는데 상품당 판매가 줄었으면 하락기 → 새 컬러가 아니라 **후속 모델(예: Curve Runner 2)을 upgrade 로** 제안한다. 아직 늘면 새 컬러·지역 확대.
  - 대상이 groups 계열에 있으면 upgrade·new_color 카드에 `plc`(목록, 한 줄 한 문장 · 줄마다 숫자 8개 이하)를 쓴다 — 화면 '운영 기간·추이' 줄. 차이·비율은 `derived` 에 계산식으로. F/W 판매 창은 '(F/W)'를 붙인다.
- **지역 시장을 참고한 신상품(market_add)** — 중국은 `python -X utf8 scripts/china_acc_trend.py <STEM> --cats RUNNER,CHUNKY,OUTDOOR,SNEAKERS`(아이템에 맞는 티몰 ACC 카테고리)로 `market.china_acc_trend` 를 붙여 시장·MLB·브랜드 순위 흐름을 여러 주로 본다. 이 자료는 26FW 시장이라 **상품 방향 근거로만** 쓰고 물량·verdict 근거로 쓰지 않는다(문장에 '26FW 시장, 방향 참고'). W39·W40 은 중복, W48 OUTDOOR 브랜드 증감은 깨져 있어 W47 을 쓴다.
  - 커지는 모양을 낸 브랜드(예: PANE 德训鞋, Salomon)를 웹 기사로 확인해 `research/<STEM>_web.md` 에 출처를 더하고, `gap_check` 에 우리 판매 시즌·차기 RAW 라벨(밑창 높이 등)로 그 모양이 없다는 것을 숫자로 쓴다. 넣는 자리는 그 지역 모델이 있는 칸(모델 수 그대로).
- **럭셔리 패턴 → 제안** — `python -X utf8 scripts/premium_patterns.py <STEM>` 으로 `market.premium_patterns.counts`(디자인·소재·굽·컬러별 상품 수)를 붙이고, upgrade 카드 `ref_pattern`(화면 '럭셔리에서 얻은 것')에 "럭셔리 n개 중 X m개 → 우리 제안은 …" 으로 패턴을 사양으로 옮긴다. 가격은 따라가지 않는다. 근거 경로 `market.premium_patterns.counts.<라벨>.<값>`.
- 검사기(`validate_analysis.py`)가 보는 것: 세 유형 존재 · 공통 필드 · priority 1~3 · 대상 호조 여부 · 호조 지역 판매율(새 컬러는 재고 주수도)이 팩 값 그대로 why 에 있는지 · n_colors · '컬러별 자료 없음' · cites 실재(market_items 또는 premium_ref id) · market_add 칸이 cells 에 있는지 · 필드 속 숫자 출처 · (12/7) new_color 컬러가 released_colors 에 없는지(지역 확대는 '확대') · style_color 근거 · 계열 대상이면 plc.

## 근거 경로 예 (화면 근거 표에 사람 이름으로 나온다)
- `internal.scale.category.acc_v2.cells.<i>.regions.KOR.st` / `.woc` / `.carry_sale` / `.class`
- `internal.scale.category.acc_v2.lifestyles.<i>.regions.CHN.st`
- `internal.scale.category.acc_v2.styles.<품번>.regions.SEA.woc`
- `internal.scale.category.acc_v2.top.KOR.부진.0.st`
- `internal.scale.category.acc_v2.alloc.rows.<i>.vol` / `.sale_proj` / `.end_target` / `.stor_cy` / `.carry_stock`
- `internal.scale.category.acc_v2.alloc.total.CHN` · `alloc.stor_cy.total` · `alloc.vs_stor_pct.KOR` · `alloc.init_cy.total`(참고)
- `internal.scale.category.acc_v2.medians.KOR.st` · `target_woc.KOR.value` · `progress.CHN.progress`
- `market.premium_ref.items.<i>.price_text` · `market.issue.musinsa_surge.items.<i>.rank_late` · `market.issue.instagram_top.items.<i>.eng`
- (12/7) `internal.style_color.styles.<품번>.colors.<i>.regions.KOR.st` · `internal.style_color.released_colors.<품번>.KOR` · `internal.style_color.groups.<계열>.windows.25S.KOR.per_sku` · `market.china_acc_trend.cats.CHUNKY.W48.yoy` · `market.china_acc_trend.brands.SNEAKERS.W48.<i>.yoy` · `market.premium_patterns.counts.design.Retro Runner`

## 검사 (모두 통과해야 끝)
1. `python -X utf8 scripts/validate_analysis.py <STEM>` 오류 0
2. `python -X utf8 scripts/build_site.py <STEM>` (자기 STEM 만. HOB 는 HOB_28S 도 같이 만들어지는데 괜찮다)
3. `python -X utf8 scripts/check_page.py <STEM>` 문제 0 (page_text 가 오래됐으면 자동으로 다시 뽑는다)
4. 사진을 새로 인용했으면 `scripts/check_images.py <STEM>`·사진 확인표 규칙(NEW_SS_1206.md)대로
5. 작성자 재검토: `review/<STEM>_page.txt` 를 처음 보는 담당자로 다시 읽고 `review/<STEM>.json` 의 `final_check` 를 새로 쓴다(`scores` readable·info·logic·insight 모두 4 이상, `open` 0, `why`·`checked`). 기존 항목은 지우지 말고 final_check 만 바꾼다. v1 기록은 `final_check_v1` 로 옮겨 둔다.

## 하지 말 것
publish·git, 다른 STEM 의 analysis·review, scripts·plan 수정, 팩 재생성, 백그라운드 감시 셸.

## 보고 (한국어, 짧게)
- 차기 시즌 제안 세 유형: 대상 · 무엇을 · 근거 숫자
- 결론 한 줄: 다음 시즌 물량 v2 pcs vs 판매 시즌 실제 입고(지역별 %), 모델 RAW n → m
- 호조·부진 상위(지역별 스타일·숫자)와 부진 원인
- Premium 레퍼런스를 어디에 어떻게 썼나
- v1 결론과 달라진 점
- 검사 결과(validate·check_page·재검토 점수)
- 한계 · scripts 쪽 문제(목록만)

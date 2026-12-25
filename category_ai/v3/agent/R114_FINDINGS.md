# R114 — 라이프스타일 줄을 다시 쓰면서 찾은 어긋남 (2026-12-25)

작성 에이전트 8조가 자료(`scripts/ne_ls_ctx.py` 출력)로 문장을 쓰다가 찾은 것이다. 새 문장은 모두 계획 값을 따랐다. 아래는 계획·핵심 인사이트·자료가 서로 맞지 않아 총괄이 판단해야 하는 곳이다.

분류: [가] 핵심 인사이트와 계획 모델 수가 다름 · [나] 더하는 사양이 자사 판매에서 약했음 · [다] 28S 계산 물량과 27S 발주가 크게 다름 · [라] 틀 문구가 사실과 다름(새 문장에서 바로잡음) · [마] 자료 값끼리 다름 · [바] 판매 근거와 계획이 반대

## [가] 핵심 인사이트와 계획 모델 수가 다름

- SBC_28S Sportive: 인사이트는 "5 Panel 칸에 모델 1개를 다시 넣는다", 계획은 4개 유지이고 5 Panel 칸이 없다.
- HAT_28S: 인사이트는 Safari Hat S·denim 버킷햇을 "1개 다시 넣습니다", 계획 모델 수에는 없다. 자료 묶음의 Wide-brim Sun Hat 시장 추가 1개도 계획에 없다.
- UBC Sportive·Oldmoney: 계획은 27F RAW 모델 수 유지, 인사이트는 Sportive D Fit과 Oldmoney S Fit·D Fit 칸을 업그레이드 모델로 다시 채운다.
- WP Oldmoney: 계획은 27F RAW 11개 유지, 인사이트는 Fall × Twill 모델을 뺀다. 중국 칸은 "운영하지 않음"인데 시험 물량에 중국 1,143pcs가 있다.
- ETC Daily: 26F 판매의 94.6%가 Daily에서 나왔는데 계획은 0개. 인사이트는 인형 키링 업그레이드 안을 올린다.
- BGX Oldmoney: 시장 추가 묶음은 2개(smooth_leather 35.6%, Drawstring Bag 32.6%)인데 계획은 5개 유지.
- SMS_28S Street: 시장 추가 묶음 1개(Slide)가 계산돼 있는데 계획은 1개 유지. 28S 중국 물량 1,676pcs가 같은 줄 메모의 상한(모델당 1,400pcs)을 넘는다.
- CRB Outdoor: 1개 시험이 `plan_top`에 행이 없고 시험 물량도 없다.
- DR_28S Street: 판매율 64.0%는 Jacquard, Jacquard (Broken Twill)은 44.8%. 27S 발주에는 Broken Twill 모델 1개뿐이라 인사이트의 "Jacquard 구성을 유지합니다"를 다시 볼 것.

## [나] 더하는 사양이 자사 판매에서 약했음

- WJ_28S Street: Comfortable 핏을 "MLB에 없던" 핏이라며 1개 더하는데, 26S Street 모델 1개가 Comfortable 핏이었고 판매율은 전체 16.0%, 한국 5.7%. 시험 물량은 한국 7pcs.
- WJ Outdoor: 26F Comfortable 핏 판매율 16.9%. WJ_28S Outdoor: 26S Shell Jacket 판매율 32.9%.
- PT Sportive: Semi Wide 35.2%, Wide 52.9%. PT_28S Street: Semi Wide 30.6%(모델 1개), Street 전체 36.7%.
- SK_28S Wellness: A Line 57.3%, Balloon 71.0%.
- SWT Wellness: 풀오버 24.8%, 가디건 42.9%인데 더하는 3개가 모두 풀오버.
- SWT Oldmoney: Round 넥 Wool Blend 2개를 빼면서 Crewneck Sweater 3개를 더한다.
- MT Oldmoney·Sportive의 Comfortable 핏, MT Wellness의 Round 넥, PQ_28S Oldmoney의 Crop 기장: 26F·26S 자사 판매율이 낮았다.
- CRB Wellness: Mini 26F 판매율 12.7%, Medium 19.0%.
- JP_28S Street: plain_woven의 26S 비교 모델 3AJPB0661 판매율 32.1%.
- SOX_28S Sportive: Knee가 26S에 1개 있었고 판매율 21.7%.
- BNE Outdoor: 메모는 Cuff 모델 3ABNB1466(55.7%)의 후속이라는데 시장 추가 묶음은 Uncuffed Beanie(26F 판매율 31.1%).
- DR_28S Oldmoney: Crop 시장 근거는 경쟁사 Premium 50개 상품의 10.0%. 같은 묶음 `(전체)` 행은 차이를 71.4%p로 적어 맞지 않는다.

## [다] 28S 계산 물량과 27S 발주가 크게 다름

| 칸 | 27S 발주 | 28S 계산 물량 |
|---|---|---|
| SBC_28S Wellness 중국 | 5,490pcs | 22,278pcs |
| RUN_28S Street 중국 | 54,100pcs | 29,493pcs |
| RUN_28S Sportive 중국 | 66,870pcs | 33,204pcs |
| RUN_28S Daily 한국 | 4,000pcs | 1,264pcs |
| LNR_28S Basic 중국 | 89,760pcs | 28,590pcs |
| LNR_28S Premium 중국 | 183,030pcs | 71,476pcs |
| UBC_28S Outdoor 중국 | 106,980pcs | 8,474pcs |
| UBC_28S Sportive 중국 | 약 361,600pcs | 45,555pcs |
| HAT_28S Wellness 한국 | 1,500pcs | 6,620pcs |
| POU_28S Daily 한국 | 4,800pcs | 1,740pcs |

용품 물량은 기간 판매와 목표 재고 주수로 계산하므로 27S 발주와 다를 수 있다. 화면이 두 값의 차이를 설명하는지 확인할 것.

- DJ Sportive: 중국 시험 물량 합계 55,932pcs가 27F 중국 선발주 14,650pcs보다 많다.
- WJ_28S Wellness: 26S 중국 판매율이 중국 평균보다 6.8%p 낮은데 시험 모델 3개에 중국 22,998pcs가 잡혀 중국 물량이 33.2% 늘어난다.
- MT_28S Sportive: 26S 한국 판매율 65.8%로 평균보다 10.6%p 높은데 28S 한국 물량은 33.4% 줄어든다.
- SBC_28S Sportive: 문장은 B Fit 물량을 늘린다고 하는데 계획 합계 103,627pcs가 27S 기준 물량(한국 41,500, 중국 71,370)보다 적다.

## [라] 틀 문구가 사실과 달라 새 문장에서 바로잡은 것

- "판매율이 두 해 모두 높은 사양": 용품에서는 칸 등급 "호조"를 뜻했다. HOB Street(26F 20.4%, 평균 24.6%), HOB_28S(25S 마감 Oldmoney 26.6%, Street 44.8%, 평균 47.8%), ETC_28S Daily(한국 판매율 전년보다 20.3%p 낮음), BNE Wellness(25F 모델 없음)는 사실과 달라 뺐다.
- "MLB에 없던": DV Outdoor(Comfortable 1개), DS_28S(A Line 4개), WJ_28S Street, SOX_28S Sportive는 26S·26F에 판매한 모델이 있었다. "27S 발주와 27F RAW에 없다"로 바로잡았다.
- "28S 물량은 27S 발주와 같습니다": HOB_28S, POU_28S Daily는 계획 물량과 달라 뺐다.
- F/W 페이지의 "27F 선발주 N개"는 화면 표기대로 "27F RAW N개"로 썼다.
- CHK_28S Sportive: 원고가 든 3ASHD035N 75.7%는 Street 라벨이고 SEA에서만 판 결과라 쓰지 않았다.

## [마] 자료 값끼리 다름

- BNE Outdoor 한국 판매율: axes 35.7%, 계획 메모 28.8%. 한국에 내지 않는다는 메모와 한국 시험 물량 1,608pcs.
- BNE Street: `models_base` 11개, RAW 12개. 26F 판매의 76.9%를 낸 Ultra Thick 실이 27F RAW 12개 라벨에 없다.
- UBC Wellness: 26F 한국 입고 0pcs인데 한국 판매율 19.3%.
- SBC_28S Street: 계획 설명은 "26S 한국·중국 입고 없음", 판매 자료에는 26S 판매율 한국 2.5%, 중국 30.0%.
- 전체 판매율이 한국·중국 값의 범위를 벗어난 칸: PT_28S Wellness·Street, RS_28S Sportive, SBC Wellness, SK Wellness. SBC Sportive는 중국 판매가 없는데 전체 34.8%, 한국 28.9%(동남아 등 다른 지역 판매가 섞인 것으로 보이나 확인 필요).
- MT Oldmoney: 사양을 바꿀 모델이 원고 13개, `calc.models27` 4개. SWT Oldmoney: 계획 1개, 모델 판정 2개. SM_28S Oldmoney·SP_28S Wellness: 사양 변경 2개가 어느 모델인지 자료에 없다.
- 모델과 물량이 0인데 `share_to`가 남은 칸: HAT_28S Street 49.1, HOB Premium 43.8, JP_28S Outdoor 2.5.
- SNK_28S Street: 계획 요약의 중국 물량 증감률 +376900.0%(26S 중국 입고가 1pcs). 화면에 보이면 고칠 것.
- DK Street: 한국 모델은 본발주 때 정한다는 메모와 한국 시험 물량 84pcs.
- DP_28S Oldmoney: 레귤러 핏 33.3%(1개)로 집계됐지만 27S 모델 3개의 핏은 Curved Wide, Bermuda, Loose.
- ETC Oldmoney: 경쟁사 상품 2,215개가 100.0% Bag Charm(수집 범위 치우침 가능).
- LNR: 27F RAW 16개의 라이프스타일이 모두 TBA. Premium·Street·Daily "0개"는 라벨 미입력이다.
- LNR_28S: 26S Oldmoney 모노그램 라이너와 27S Premium 모노그램 라이너가 라벨만 바뀐 같은 계열일 수 있다.

## [바] 판매 근거와 계획이 반대

- JP Oldmoney: 27F RAW 26개 중 18개가 Small & Medium Logo. 26F Oldmoney 안에서 이 그래픽 판매율은 28.9%, Monogram Aop는 58.9%. 계획은 26개 유지.
- HD_28S Oldmoney: 25S 마감 판매율 50.9%(평균 42.2%)이고 중국 VOC 최고 라이프스타일인데 28S 계획은 0개(모델 1개의 결과).
- SMS_28S Oldmoney: 25S 판매율 60.4%(평균 43.6%, 모델 3개)인데 26S·27S 모두 모델이 없다.
- SP_28S Sportive: 3FSPA3173(중국 발주 20,357pcs)은 빼는 2개와 같은 Hot Summer × Double Knit "낮음" 판정인데 유지.
- SM_28S Wellness: Wellness 안에서 Hot Summer 39.6%, Summer 39.1%로 차이가 없다. "Hot Summer를 줄인다"의 근거는 품목 전체 판정뿐.
- DJ Sportive: 확대 후보 3개는 Ra-Lv3인데 Sportive 안에서 Lv3 판매율 20.2%, Lv1~2는 29.3%.
- HOB Street: 27F RAW 2개가 모두 26F 판매율이 더 낮았던 Denim인데 본발주 우선 후보.

## 새 문장에서 글자 수 때문에 뺀 것

확대 후보·본발주 우선 후보 모델 수(PT, PT_28S, SK_28S, SBC, SM_28S, SP_28S, SWT, DJ)와 DNA 사양 변경 모델 수 일부. 계획은 그대로이고, 화면의 다른 칸(1단계 유지·확대, 매트릭스)에 같은 숫자가 있다.

7조(SWT_28S TOB TOB_28S TO_28S TR TR_28S TS TS_28S) 보고는 도착하면 덧붙인다.

## 7조 보고 (SWT_28S TOB TOB_28S TO_28S TR TR_28S TS TS_28S)

- [바] TS_28S Street: 문장과 인사이트는 앞판 그래픽을 줄인다고 하는데, 제외 후보 13개의 그래픽 위치는 Back 10개, Front 1개, 미표기 2개이고 확대 후보 5개 중 3개가 Front다. 빼는 모델 목록과 근거(앞판 중형 그래픽 판매율 53.5%) 가운데 어느 쪽이 맞는지 정해야 한다.
- [라] SWT_28S(Oldmoney·Wellness·Street), TOB_28S Oldmoney: "28S 물량은 27S 발주와 같습니다"가 계획 물량과 달라 뺐다.
- [마] SWT_28S Street: 메모는 한국에 "28S에도 발주하지 않습니다", 계획 물량은 한국 96pcs.
- [다] TOB_28S Oldmoney: 한국 시험 물량 7,752pcs가 칸 계산식 물량 8,423pcs와 비슷할 만큼 크다.
- [나] TR Sportive: 같은 사양의 WOMEN'S Crop 트랙탑 판매율 24.7%. SWT_28S Sportive: Regular 기장 24.7%, Crop 기장 57.4%. TO_28S Street Comfortable 핏 34.9%, TR Wellness Over 핏 20.8%, TR_28S Wellness Over 핏 56.2%(모두 모델 1개).
- TS_28S는 `ne_ls_ctx.py`에 지역별 판매율·평균·라벨별 판매가 비어 있어, 한국과 중국의 차이를 물량 증감과 모델 판정으로만 적었다.

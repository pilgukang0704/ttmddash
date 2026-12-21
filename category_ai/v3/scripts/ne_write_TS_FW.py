"""12/21 새 판 TS(반팔 티셔츠) FW 원고 — ne_write_HD_FW.py 틀. 28S 원고(ne_write_TS.py → TS_28S)는 건드리지 않는다.
품목 사정(12/20 기준, 매주 다시 돌면 숫자는 자료에서 다시 읽음):
- 26F 모델 62개 · 25F 50개 · 27F RAW 113개(12/13 주간 갱신 101 → 113). 27F 선발주는 한국·중국 모두 0pcs.
- 라벨 판정 칸은 그래픽 종류·조직·반팔/긴팔(TYPE) 3개. 두 해 확인 높은 조합은 Monogram Big Lux × Single Jersey 하나(확대 후보 6개 = Street 빅럭스),
  두 해 확인 낮은 조합은 Big&Mega Logo × Short Sleeve · Big&Mega Logo × Plated Jersey. 중국 긴팔은 두 해 모두 중국 평균보다 낮음.
- 시장 추가 5묶음(라이프스타일마다 레귤러 핏 3개)은 26F Regular 핏 판매율이 가장 낮은 결과와 어긋남 → PART 5 결정.
  NE_PACKS=<abs>/new/r79/override/packs python scripts/ne_write_TS_FW.py  →  analysis/new/TS.json
"""
import os
os.environ["NE_STEM"] = "TS"
from ne_write_fw_kit import *  # noqa: E402,F403

# ── 축 값 ─────────────────────────────────────────────────────────
LS4 = ("Street", "Sportive", "Wellness", "Oldmoney")
ls = {v: AXR("lifestyle", v) for v in LS4}
up_ls = [v for v in LS4 if ls[v]["ly_sw_st"] and ls[v]["cy_st"] > ls[v]["ly_sw_st"]]
dn_ls = [v for v in LS4 if ls[v]["ly_sw_st"] and ls[v]["cy_st"] < ls[v]["ly_sw_st"]]
fso, fsl, fov, frg, fcf = AXR("FIT_INFO1", "Semi Over"), AXR("FIT_INFO1", "Slim"), AXR("FIT_INFO1", "Over"), AXR("FIT_INFO1", "Regular"), AXR("FIT_INFO1", "Comfortable")
tss, tls = AXR("TYPE", "Short Sleeve"), AXR("TYPE", "Long Sleeve")
wsj, wpj, wrb, wjq = AXR("WEAVE", "Single Jersey"), AXR("WEAVE", "Plated Jersey"), AXR("WEAVE", "Rib"), AXR("WEAVE", "Jacquard")
pmid, phv, pml = AXR("PRDT_WEIGHT", "Mid"), AXR("PRDT_WEIGHT", "Heavy"), AXR("PRDT_WEIGHT", "Mid Light")
gsm, gbl, gao, gbm, ggr = (AXR("GRAPHIC", v) for v in ("Small & Medium Logo", "Monogram Big Lux", "Monogram Aop", "Big&Mega Logo", "Graphics"))
pb57, pb89 = AXR("PRICE_BAND", "5~7만"), AXR("PRICE_BAND", "8~9만")
nof = AXR("NECK_TYPE", "Off Shoulder")
pb_tba = AXV("PRICE_BAND", "TBA", "ny_n")
len_tba = AXV("LENGTH_NM", "TBA", "ny_n")
MBL, BMS, BMP, AJQ = "Monogram Big Lux × Single Jersey", "Big&Mega Logo × Short Sleeve", "Big&Mega Logo × Plated Jersey", "Monogram Aop × Jacquard"
SML, SRB = "Small & Medium Logo × Long Sleeve", "Small & Medium Logo × Rib"
sso, spo, sov, wsl_c = "Street × Semi Over", "Sportive × Semi Over", "Street × Over", "Wellness × Slim"
bms27 = [m for m in M if (m["labels"] or {}).get("GRAPHIC") == "Big&Mega Logo" and (m["labels"] or {}).get("TYPE") == "Short Sleeve"]
hits = PK["internal"]["scale"]["hits"]
HE = lambda r, k, label: E(hits["cy"][r][k], label, f"pack.internal.scale.hits.cy.{r}.{k}")
HL = lambda r, k, label: E(hits["ly"][r][k], label, f"pack.internal.scale.hits.ly.{r}.{k}")

# ── PART 1 자사 판매 ─────────────────────────────────────────────
p1_intro = dict(text=f"{S26A} 반팔 티셔츠(TS) 판매율은 전체 {f1(st_now['ALL'])}%, 한국 {f1(st_now['KOR'])}%, 중국 {f1(st_now['CHN'])}%입니다. "
                     f"{SW} 판매율은 전체 {f1(st_sw['ALL'])}%, 한국 {f1(st_sw['KOR'])}%, 중국 {f1(st_sw['CHN'])}%였고, {S25} 마감 판매율은 전체 {f1(st_cl['ALL'])}%, 한국 {f1(st_cl['KOR'])}%, 중국 {f1(st_cl['CHN'])}%였습니다. "
                     f"{SW}와 비교하면 {S26} 판매량은 전체 {f1(abs(yoy['ALL']))}%, 한국 {f1(abs(yoy['KOR']))}%, 중국 {f1(abs(yoy['CHN']))}% {updown(yoy['ALL'])}습니다. "
                     f"{S26} 모델은 {O['n26']}개, {S25} 모델은 {O['n25']}개, {S27} RAW 모델은 {O['n27']}개이고, {BORD}가 있는 모델은 없습니다. "
                     f"라벨 판정에는 그래픽 종류, 조직, 반팔·긴팔 {len(O['cols'])}개 칸을 썼고, 라이프스타일·핏·중량·가격대는 팩의 칸별 판매율을 {SW}와 나란히 봤습니다.",
                ev=now_ev + sw_ev + cl_ev + yoy_ev + [R("own.n26", f"{S26} TS 모델 수"), R("own.n25", f"{S25} TS 모델 수"), R("own.n27", f"{S27} RAW 모델 수"), E(len(O["cols"]), "라벨 판정 칸 수", "calc.own.cols")])
p1_method = dict(text=f"{S26}는 아직 판매 중이라 마감 판매율과 바로 비교하지 않습니다. 라벨값 하나는 {S26} 지금 판매율이 같은 지역 {S26} 평균과 5%p 이상 차이 나고, 해당 모델이 3개 이상이며, 입고량 1위 모델을 빼도 같은 쪽일 때만 높거나 낮다고 판단했습니다. "
                      f"{S25} 마감 판매율도 {S25} 평균과 비교해 같은 쪽이면 '확실', 반대쪽이면 '엇갈림', {S25} 모델이 모자라면 '{S26}만'으로 적었습니다. "
                      f"라이프스타일·핏·중량처럼 팩에 {SW} 판매율이 있는 칸은 {S26} 지금 판매율을 {SW} 판매율과 직접 비교했습니다. "
                      f"긴팔 티셔츠는 가을 뒤에 팔리는 상품이라, 12월 누적 판매율만으로 반팔과 견주지 않고 {S25} 마감 판매율을 함께 봤습니다.",
                 ev=[], nocheck=True)

singles = [
    dict(tag=f"라이프스타일 · {SW} 대비", text=f"라이프스타일별 {S26A} 판매율은 Oldmoney {f1(ls['Oldmoney']['cy_st'])}%({SW} {f1(ls['Oldmoney']['ly_sw_st'])}%), Sportive {f1(ls['Sportive']['cy_st'])}%({f1(ls['Sportive']['ly_sw_st'])}%), "
                                                 f"Street {f1(ls['Street']['cy_st'])}%({f1(ls['Street']['ly_sw_st'])}%), Wellness {f1(ls['Wellness']['cy_st'])}%({f1(ls['Wellness']['ly_sw_st'])}%)입니다. "
                                                 + (f"{SW}보다 판매율이 높은 라이프스타일은 {'·'.join(up_ls)}이고, 낮은 라이프스타일은 {'·'.join(dn_ls)}입니다. " if up_ls and dn_ls else "")
                                                 + f"Oldmoney는 {S26} 모델 {ls['Oldmoney']['cy_n']}개로 판매율이 가장 높았지만, {S25} 마감 판매율은 {f1(ls['Oldmoney']['ly_cl_st'])}%로 {S25} 전체 {f1(st_cl['ALL'])}%보다 낮았습니다. "
                                                 f"{S27} RAW 모델 수는 Oldmoney가 {S26} {ls['Oldmoney']['cy_n']}개에서 {ls['Oldmoney']['ny_n']}개로, Street가 {ls['Street']['cy_n']}개에서 {ls['Street']['ny_n']}개로, "
                                                 f"Wellness가 {ls['Wellness']['cy_n']}개에서 {ls['Wellness']['ny_n']}개로, Sportive가 {ls['Sportive']['cy_n']}개에서 {ls['Sportive']['ny_n']}개로 늘었습니다.",
         ev=[x for v in LS4 for x in AXE("lifestyle", v, "cy_st", "ly_sw_st", "cy_n", "ny_n")] + AXE("lifestyle", "Oldmoney", "ly_cl_st") + [cl_ev[0]]),
    dict(tag="반팔·긴팔 · 중국 긴팔 두 해 낮음", text=f"반팔 모델 {tss['cy_n']}개의 {S26A} 판매율은 {f1(tss['cy_st'])}%({SW} {f1(tss['ly_sw_st'])}%), 긴팔 모델 {tls['cy_n']}개는 {f1(tls['cy_st'])}%({SW} {f1(tls['ly_sw_st'])}%)입니다. "
                                                    f"지역으로 나누면 긴팔 판매율은 한국 {f1(tls['kor_st'])}%로 한국 평균 {f1(st_now['KOR'])}%보다 높고, 중국 {f1(tls['chn_st'])}%로 중국 평균 {f1(st_now['CHN'])}%보다 낮습니다. "
                                                    f"중국 긴팔은 {S25} 마감에서도 {f1(SV('TYPE','Long Sleeve','CHN','ly_st'))}%로 중국 평균보다 낮아 '확실'입니다. "
                                                    f"{S27} RAW에는 반팔 모델 {tss['ny_n']}개, 긴팔 모델 {tls['ny_n']}개가 있습니다.",
         ev=AXE("TYPE", "Short Sleeve", "cy_n", "cy_st", "ly_sw_st", "ny_n") + AXE("TYPE", "Long Sleeve", "cy_n", "cy_st", "ly_sw_st", "kor_st", "chn_st", "ny_n") +
            [now_ev[1], now_ev[2], SR("TYPE", "Long Sleeve", "CHN", "ly_st", f"{S25} 마감 판매율")]),
    dict(tag="핏 · Regular 낮음", text=f"핏별 {S26A} 판매율은 Semi Over 모델 {fso['cy_n']}개가 {f1(fso['cy_st'])}%로 가장 높고, Slim 모델 {fsl['cy_n']}개가 {f1(fsl['cy_st'])}%, Over 모델 {fov['cy_n']}개가 {f1(fov['cy_st'])}%, "
                                         f"Regular 모델 {frg['cy_n']}개가 {f1(frg['cy_st'])}%(한국 {f1(frg['kor_st'])}%)로 가장 낮습니다. Semi Over는 {S26} 판매 수량의 {f1(fso['cy_sale_pct'])}%를 차지했습니다. "
                                         f"{S27} RAW는 Slim 모델 {fsl['ny_n']}개, Semi Over {fso['ny_n']}개, Over {fov['ny_n']}개, Regular {frg['ny_n']}개입니다.",
         ev=AXE("FIT_INFO1", "Semi Over", "cy_n", "cy_st", "cy_sale_pct", "ny_n") + AXE("FIT_INFO1", "Slim", "cy_n", "cy_st", "ny_n") + AXE("FIT_INFO1", "Over", "cy_n", "cy_st", "ny_n") +
            AXE("FIT_INFO1", "Regular", "cy_n", "cy_st", "kor_st", "ny_n")),
    dict(tag="그래픽 종류 · 두 해 확인", text=f"그래픽 종류별 {S26A} 판매율은 Monogram Aop 모델 {gao['cy_n']}개가 {f1(gao['cy_st'])}%, Monogram Big Lux 모델 {gbl['cy_n']}개가 {f1(gbl['cy_st'])}%, Small & Medium Logo 모델 {gsm['cy_n']}개가 {f1(gsm['cy_st'])}%, "
                                               f"Graphics 모델 {ggr['cy_n']}개가 {f1(ggr['cy_st'])}%, Big&Mega Logo 모델 {gbm['cy_n']}개가 {f1(gbm['cy_st'])}%입니다. "
                                               f"Monogram Big Lux는 {S25} 마감도 {f1(gbl['ly_cl_st'])}%로 전체 평균보다 높아 '확실'이고, Big&Mega Logo는 {S25} 마감도 {f1(gbm['ly_cl_st'])}%로 전체 평균보다 낮아 '확실'입니다. "
                                               f"Monogram Aop는 {S25} 마감이 {f1(gao['ly_cl_st'])}%로 평균보다 낮아 '엇갈림'입니다. "
                                               f"{S27} RAW에는 Small & Medium Logo 모델이 {gsm['ny_n']}개로 가장 많고, Graphics {ggr['ny_n']}개, Big&Mega Logo {gbm['ny_n']}개, Monogram Aop {gao['ny_n']}개, Monogram Big Lux {gbl['ny_n']}개가 있습니다.",
         ev=AXE("GRAPHIC", "Monogram Aop", "cy_n", "cy_st", "ly_cl_st", "ny_n") + AXE("GRAPHIC", "Monogram Big Lux", "cy_n", "cy_st", "ly_cl_st", "ny_n") + AXE("GRAPHIC", "Small & Medium Logo", "cy_n", "cy_st", "ny_n") +
            AXE("GRAPHIC", "Graphics", "cy_n", "cy_st", "ny_n") + AXE("GRAPHIC", "Big&Mega Logo", "cy_n", "cy_st", "ly_cl_st", "ny_n")),
    dict(tag=f"조직 · {SW} 대비", text=f"조직별 {S26A} 판매율은 Jacquard 모델 {wjq['cy_n']}개가 {f1(wjq['cy_st'])}%({SW} {f1(wjq['ly_sw_st'])}%)로 가장 높고, Single Jersey 모델 {wsj['cy_n']}개가 {f1(wsj['cy_st'])}%, "
                                          f"Rib 모델 {wrb['cy_n']}개가 {f1(wrb['cy_st'])}%, Plated Jersey 모델 {wpj['cy_n']}개가 {f1(wpj['cy_st'])}%입니다. Jacquard 모델은 대부분 Oldmoney 라이프스타일의 톤톤 모노그램 티입니다. "
                                          f"{S27} RAW에는 Single Jersey 모델이 {wsj['ny_n']}개, Rib {wrb['ny_n']}개, Jacquard {wjq['ny_n']}개가 있고, Plated Jersey 모델은 없습니다.",
         ev=AXE("WEAVE", "Jacquard", "cy_n", "cy_st", "ly_sw_st", "ny_n") + AXE("WEAVE", "Single Jersey", "cy_n", "cy_st", "ny_n") + AXE("WEAVE", "Rib", "cy_n", "cy_st", "ny_n") + AXE("WEAVE", "Plated Jersey", "cy_n", "cy_st")),
    dict(tag=f"중량 · {SW} 대비", text=f"제품 무게감 Heavy 모델 {phv['cy_n']}개의 {S26A} 판매율은 {f1(phv['cy_st'])}%({SW} {f1(phv['ly_sw_st'])}%)로 가장 높고, Mid 모델 {pmid['cy_n']}개는 {f1(pmid['cy_st'])}%, "
                                          f"Mid Light 모델 {pml['cy_n']}개는 {f1(pml['cy_st'])}%({SW} {f1(pml['ly_sw_st'])}%)입니다. {S27} RAW에는 Heavy 모델 {phv['ny_n']}개, Mid {pmid['ny_n']}개, Mid Light {pml['ny_n']}개가 있습니다.",
         ev=AXE("PRDT_WEIGHT", "Heavy", "cy_n", "cy_st", "ly_sw_st", "ny_n") + AXE("PRDT_WEIGHT", "Mid", "cy_n", "cy_st", "ny_n") + AXE("PRDT_WEIGHT", "Mid Light", "cy_n", "cy_st", "ly_sw_st", "ny_n")),
    dict(tag="가격대 · 한국 5~7만 원 높음", text=f"가격대 5~7만 원 모델 {pb57['cy_n']}개의 {S26A} 판매율은 {f1(pb57['cy_st'])}%(한국 {f1(pb57['kor_st'])}%)이고, 8~9만 원 모델 {pb89['cy_n']}개는 {f1(pb89['cy_st'])}%(한국 {f1(pb89['kor_st'])}%)입니다. "
                                                f"한국에서는 낮은 가격대 모델의 판매율이 높았습니다. {S27} RAW 모델 {CNT['n27']}개는 가격대가 {pb_tba}개 모두 TBA입니다.",
         ev=AXE("PRICE_BAND", "5~7만", "cy_n", "cy_st", "kor_st") + AXE("PRICE_BAND", "8~9만", "cy_n", "cy_st", "kor_st") + CE("n27") + [AX("PRICE_BAND", "TBA", "ny_n")]),
]

combos = [
    dict(tag="전체 높음 · 두 해 확인", text=f"두 해 모두 확인된 높은 조합은 {MBL} 하나입니다. 이 조합 모델 {CV('ALL',MBL,'n')}개의 판매율은 {S26A} {f1(CV('ALL',MBL,'st'))}%, {S25} 마감 {f1(CV('ALL',MBL,'ly_st'))}%로 두 해 모두 전체 평균보다 높았고, "
                                         f"입고가 가장 많은 모델을 빼도 {f1(CV('ALL',MBL,'ex_top_st'))}%입니다. {S27} RAW에는 이 조합 모델이 {CV('ALL',MBL,'ny_n')}개 있습니다.",
         ev=[CR("ALL", MBL, "n", f"{S26} 모델 수"), CR("ALL", MBL, "st", f"{S26} 판매율"), CR("ALL", MBL, "ly_st", f"{S25} 마감 판매율"), CR("ALL", MBL, "ex_top_st", "입고 1위 뺀 판매율"), CR("ALL", MBL, "ny_n", f"{S27} RAW 모델 수")]),
    dict(tag="전체 낮음 · 두 해 확인", text=f"두 해 모두 확인된 낮은 조합은 {BMS}와 {BMP}입니다. {BMS} 모델 {CV('ALL',BMS,'n')}개의 판매율은 {S26A} {f1(CV('ALL',BMS,'st'))}%, {S25} 마감 {f1(CV('ALL',BMS,'ly_st'))}%로 두 해 모두 전체 평균보다 낮았고, "
                                         f"{S27} RAW에 이 조합 모델이 {CV('ALL',BMS,'ny_n')}개 있습니다. {BMP} 모델 {CV('ALL',BMP,'n')}개는 {f1(CV('ALL',BMP,'st'))}%({S25} 마감 {f1(CV('ALL',BMP,'ly_st'))}%)였고, {S27} RAW에는 Plated Jersey 모델이 없습니다.",
         ev=[CR("ALL", BMS, "n", f"{S26} 모델 수"), CR("ALL", BMS, "st", f"{S26} 판매율"), CR("ALL", BMS, "ly_st", f"{S25} 마감 판매율"), CR("ALL", BMS, "ny_n", f"{S27} RAW 모델 수"),
             CR("ALL", BMP, "n", f"{S26} 모델 수"), CR("ALL", BMP, "st", f"{S26} 판매율"), CR("ALL", BMP, "ly_st", f"{S25} 마감 판매율")]),
    dict(tag="26F만 · 지역 차이", text=f"{S26}에서만 높게 나온 조합은 {AJQ}(전체 {f1(CV('ALL',AJQ,'st'))}%, 모델 {CV('ALL',AJQ,'n')}개)와 한국 {SML}(한국 {f1(CV('KOR',SML,'st'))}%, 모델 {CV('KOR',SML,'n')}개)입니다. "
                                    f"중국에서는 {SRB} 모델 {CV('CHN',SRB,'n')}개의 판매율이 {f1(CV('CHN',SRB,'st'))}%로 중국 평균보다 낮았습니다. {S25}에 같은 조합 모델이 모자라 두 해 확인은 하지 못했고, "
                                    f"{S27} RAW에는 {AJQ} 모델 {CV('ALL',AJQ,'ny_n')}개, {SML} 모델 {CV('KOR',SML,'ny_n')}개가 있습니다.",
         ev=[CR("ALL", AJQ, "st", f"{S26} 판매율"), CR("ALL", AJQ, "n", f"{S26} 모델 수"), CR("KOR", SML, "st", f"{S26} 판매율"), CR("KOR", SML, "n", f"{S26} 모델 수"),
             CR("CHN", SRB, "n", f"{S26} 모델 수"), CR("CHN", SRB, "st", f"{S26} 판매율"), CR("ALL", AJQ, "ny_n", f"{S27} RAW 모델 수"), CR("KOR", SML, "ny_n", f"{S27} RAW 모델 수")]),
]
effects = []
cells_note = dict(text=f"라이프스타일 × 핏 칸에서는 {spo} 모델 {CELLS[spo]['n']}개의 {S26} 판매율이 {f1(CELLS[spo]['st']['ALL'])}%로 가장 높았고, {S27} RAW에는 이 칸 모델이 {CELLS[spo]['ny_n']}개 있습니다. "
                       f"{sov} 모델 {CELLS[sov]['n']}개는 {f1(CELLS[sov]['st']['ALL'])}%로 가장 낮았고, {S27} RAW에는 이 칸 모델이 {CELLS[sov]['ny_n']}개입니다. "
                       f"한국에서는 {wsl_c} 모델 {CELLS[wsl_c]['n']}개가 {f1(CELLS[wsl_c]['st']['KOR'])}%, {sso} 모델 {CELLS[sso]['n']}개가 {f1(CELLS[sso]['st']['KOR'])}%로 한국 평균보다 높았습니다.",
                  ev=[CEL(spo, "n", f"{S26} 모델 수"), CEL(spo, "st", f"{S26} 판매율"), CEL(spo, "ny_n", f"{S27} RAW 모델 수"), CEL(sov, "n", f"{S26} 모델 수"), CEL(sov, "st", f"{S26} 판매율"),
                      CEL(sov, "ny_n", f"{S27} RAW 모델 수"), CEL(wsl_c, "n", f"{S26} 모델 수"), CEL(wsl_c, "st", f"{S26} 판매율", "KOR"), CEL(sso, "n", f"{S26} 모델 수"), CEL(sso, "st", f"{S26} 판매율", "KOR")])

# ── PART 2 시장 ──────────────────────────────────────────────────
p2 = [
    dict(src="티몰", title="티몰 티셔츠는 긴팔 상품이 3분의 2였고, 스판·슬림 상품의 상품당 판매량이 평균보다 많았습니다",
         saw=f"丰潮 API로 {S26} 판매 기간({md(SN.tmall_win[0])}~{md(SN.tmall_win[1])}) 티몰 티셔츠 신상 판매량 상위 {n0(tm['n'])}개(MLB 제외)를 상품명 키워드로 나눴습니다. "
             f"상품 수로는 긴팔(长袖) 상품이 {f1(tk('Long')['n_pct'])}%, 슬림(修身) {f1(tk('Slim')['n_pct'])}%, 그래픽(印花·字母) {f1(tk('그래픽')['n_pct'])}%, 기능(速干·凉感) {f1(tk('기능')['n_pct'])}%였습니다. "
             f"상품당 판매량을 전체 평균 100으로 놓으면 스판(弹力) {tk('Stretch')['per_vs_all']}, 긴팔 {tk('Long')['per_vs_all']}, 슬림 {tk('Slim')['per_vs_all']}, 여유 핏(宽松) {tk('Over')['per_vs_all']}, "
             f"그래픽 {tk('그래픽')['per_vs_all']}, 크롭(短款) {tk('크롭')['per_vs_all']}, 헤비(重磅) {tk('Heavy')['per_vs_all']}이었습니다.",
         compare=f"티몰은 긴팔 상품이 많고 상품당 판매량도 평균보다 많았지만, MLB {S26} 중국 긴팔 판매율은 중국 평균보다 낮았습니다. "
                 f"헤비 상품의 상품당 판매량이 평균보다 적은 결과도 MLB {S26} Heavy 모델 판매율이 가장 높은 결과와 다릅니다. 슬림 상품이 잘 팔린 결과는 MLB {S26} 중국 Slim 판매율과 비슷합니다.",
         use=f"{PLAN} 중국 본발주에서 긴팔은 {S26} 중국 판매율이 낮아 늘리지 않고, {CHK} 판매율을 보고 다시 정합니다.",
         ev=[R("market.tmall.n", "티몰 상품 수"), E(100, "상품당 판매량 기준값(전체 평균)", "정의")] +
            [TE(k, "n_pct", "상품 수 비중(%)") for k in ("Long", "Slim", "그래픽", "기능")] +
            [TE(k, "per_vs_all", "상품당 판매량(전체 평균 100)") for k in ("Stretch", "Long", "Slim", "Over", "그래픽", "크롭", "Heavy")],
         verdict={"긴팔": "다름", "Slim": "같음", "Heavy": "다름"}),
    dict(src="무신사", title="무신사 티셔츠 랭킹은 기본 티가 가장 많았고, 긴소매 상품이 절반이었습니다",
         saw=f"무신사 티셔츠 랭킹 상품 {mu['n']}개({md(mu['period'][0])}~{md(mu['period'][1])}) 중 디자인 라벨은 Classic T-Shirt가 {f1(D_['classic t-shirt']['pct'])}%(가격 가운데값 {n0(D_['classic t-shirt']['price_med'])}원), "
             f"Graphic Tee가 {f1(D_['Graphic Tee']['pct'])}%(가격 가운데값 {n0(D_['Graphic Tee']['price_med'])}원), Henley Shirt가 {f1(D_['henley shirt']['pct'])}%였습니다. "
             f"카테고리는 긴소매 티셔츠가 {f1(mu['category']['긴소매 티셔츠'])}%였고, 상품명 키워드로는 긴팔·롱슬리브가 {mk_('Long')}개, 그래픽·로고가 {mk_('그래픽')}개, 크롭이 {mk_('크롭')}개, 기능이 {mk_('기능')}개였습니다.",
         compare=f"한국 온라인 시장에서 긴소매 상품이 절반인 결과는 MLB {S26} 한국 긴팔 판매율이 한국 평균보다 높은 결과와 같습니다. "
                 f"기본 티가 그래픽 티보다 많은 결과는 MLB {S26} Big&Mega Logo 모델의 판매율이 낮은 결과와 같은 쪽입니다.",
         use=f"{PLAN} 한국 본발주에서는 긴팔 모델을 먼저 보고, 큰 로고 반팔 물량은 늘리지 않습니다.",
         ev=[R("market.musinsa.n", "무신사 랭킹 상품 수"), R("market.musinsa.design.classic t-shirt.pct", "Classic T-Shirt 비중(%)"), R("market.musinsa.design.classic t-shirt.price_med", "Classic T-Shirt 가격 가운데값(원)"),
             R("market.musinsa.design.Graphic Tee.pct", "Graphic Tee 비중(%)"), R("market.musinsa.design.Graphic Tee.price_med", "Graphic Tee 가격 가운데값(원)"), R("market.musinsa.design.henley shirt.pct", "Henley Shirt 비중(%)"),
             R("market.musinsa.category.긴소매 티셔츠", "긴소매 티셔츠 비중(%)")] + [MKE(k, f"{k} 상품 수") for k in ("Long", "그래픽", "크롭", "기능")],
         verdict={"긴팔": "같음", "그래픽": "같음", "white": "같음"}),
    dict(src="무신사 후기", title="무신사 후기는 핏·사이즈 이야기가 절반이었고, 평점은 세탁·변형이 가장 낮았습니다",
         saw=f"무신사 경쟁 상품 후기 {n0(mu['n_reviews'])}건 중 핏·사이즈를 말한 후기가 {f1(rv['핏·사이즈']['mention_pct'])}%로 가장 많았고, 촉감·소재가 {f1(rv['촉감·소재']['mention_pct'])}%, 색상이 {f1(rv['색상']['mention_pct'])}%, "
             f"기장이 {f1(rv['기장']['mention_pct'])}%, 두께·계절감이 {f1(rv['두께·계절감']['mention_pct'])}%였습니다. 평점이 가장 낮은 주제는 {low_t['theme']}({low_t['avg_grade']:.2f}점)이었고, "
             "낮은 평점 후기에는 세탁 한 번 만에 옷 상태가 변했다는 후기, 해마다 원단이 달라진다는 후기, 보풀이 생겼다는 후기가 있었습니다.",
         compare=f"세탁 뒤 변형은 MLB 판매 자료로 확인할 수 없는 항목이라, MLB {S26} 판매율과 직접 비교하지 않습니다.",
         use=f"{PLAN} 품평에서 세탁 뒤 변형과 보풀을 확인합니다.",
         ev=[R("market.musinsa.n_reviews", "후기 수")] + [E(rv[k]["mention_pct"], f"{k} 언급 비중(%)", "calc.market.musinsa.reviews") for k in ("핏·사이즈", "촉감·소재", "색상", "기장", "두께·계절감")] +
            [E(low_t["avg_grade"], f"{low_t['theme']} 평균 평점", "calc.market.musinsa.reviews")],
         verdict={}),
    dict(src="경쟁사", title="경쟁사 티셔츠는 레귤러 핏이 가장 많았고, Wellness 상품에는 그래픽이 거의 없었습니다",
         saw=f"경쟁 브랜드 {br['n_brand']}개의 티셔츠 상품 {n0(br['n'])}개에서 핏은 레귤러 {f1(GM('fit','레귤러','경쟁사'))}%, 여유(세미오버 이상) {f1(GM('fit','여유(세미오버+)','경쟁사'))}%, 슬림 {f1(GM('fit','슬림','경쟁사'))}%였습니다. "
             f"기장은 숏 {f1(GM('len','숏(엉덩이)','경쟁사'))}%, 크롭 {f1(GM('len','크롭(허리선)','경쟁사'))}%였습니다. 상품명에 그래픽·로고가 들어간 상품은 전체 {f1(bk('그래픽')['pct'])}%였고, "
             f"라이프스타일별로는 Wellness 상품 {br['by_lifestyle']['Wellness']['n']}개 중 {f1(br['by_lifestyle']['Wellness']['graphic_pct'])}%, Oldmoney(Premium) 상품 {br['by_lifestyle']['Premium & Premium sports (Oldmoney)']['n']}개 중 {f1(br['by_lifestyle']['Premium & Premium sports (Oldmoney)']['graphic_pct'])}%였습니다.",
         compare=f"MLB {PLAN} 기본 구성(RAW 모델)은 레귤러 핏이 {f1(GA['fit']['레귤러']['mlb28'])}%로 경쟁사보다 훨씬 적고, 슬림이 {f1(GA['fit']['슬림']['mlb28'])}%로 많습니다. "
                 f"그러나 MLB {S26} Regular 모델의 판매율은 핏 가운데 가장 낮았습니다. 경쟁사 카탈로그는 시즌을 나누지 않은 지금 판매 상품입니다.",
         use=f"시장 추가 계산은 라이프스타일마다 Comfortable 핏 티(시장 라벨 레귤러)를 냈고, 몇 개를 넣을지는 PART 5에서 {S26} Regular·Comfortable 판매율과 견줘 정합니다.",
         ev=[R("market.brands.n_brand", "경쟁 브랜드 수"), R("market.brands.n", "경쟁사 상품 수"), GE("fit", "레귤러", "경쟁사", "경쟁사 레귤러 핏 비중(%)"), GE("fit", "여유(세미오버+)", "경쟁사", "경쟁사 여유 핏 비중(%)"),
             GE("fit", "슬림", "경쟁사", "경쟁사 슬림 핏 비중(%)"), GE("len", "숏(엉덩이)", "경쟁사", "경쟁사 숏 기장 비중(%)"), GE("len", "크롭(허리선)", "경쟁사", "경쟁사 크롭 기장 비중(%)"), BKE("그래픽", "그래픽 상품명"),
             R("market.brands.by_lifestyle.Wellness.n", "경쟁사 Wellness 상품 수"), R("market.brands.by_lifestyle.Wellness.graphic_pct", "경쟁사 Wellness 그래픽 비중(%)"),
             R("market.brands.by_lifestyle.Premium & Premium sports (Oldmoney).n", "경쟁사 Oldmoney 상품 수"), R("market.brands.by_lifestyle.Premium & Premium sports (Oldmoney).graphic_pct", "경쟁사 Oldmoney 그래픽 비중(%)"),
             G28("fit", "레귤러", f"MLB {PLAN} 레귤러 핏 비중(%)"), G28("fit", "슬림", f"MLB {PLAN} 슬림 핏 비중(%)")],
         verdict={"Regular": "다름", "그래픽": "같음", "white": "같음"}),
    dict(src="인스타", title="인스타 티셔츠 착장은 슬림 핏과 기본 티가 많았고, 크롭 기장이 대부분이었습니다",
         saw=f"인스타 {S26} 기간({md(iwin[0])}부터) 티셔츠 게시물 {ig['season_posts']}건(계정 {ig['accounts']}개) 중 핏 라벨이 붙은 {ig['fit']['labeled_posts']}건에서 슬림 핏은 {f1(ig['fit']['dist']['슬림'])}%, "
             f"여유(세미오버 이상)는 {f1(ig['fit']['dist']['여유(세미오버+)'])}%, 레귤러는 {f1(ig['fit']['dist']['레귤러'])}%였습니다(한 게시물에 핏이 여러 개면 각각 셉니다). "
             f"디자인은 Classic T-Shirt {f1(ig['design']['dist']['classic t-shirt'])}%, Graphic Tee {f1(ig['design']['dist']['Graphic Tee'])}%였고, 기장 라벨 {ig['len']['labeled_posts']}건 중 크롭이 {f1(ig['len']['dist']['크롭(허리선)'])}%였습니다. "
             f"컬러는 white {f1(MKC['insta']['season']['dist']['white'])}%, grey {f1(MKC['insta']['season']['dist']['grey'])}%가 많았습니다.",
         compare=f"슬림 비중이 큰 결과는 MLB {S26} 한국 {wsl_c} 판매율이 한국 평균보다 높은 결과와 같은 쪽입니다. 레귤러 비중은 작아, 경쟁사 카탈로그와 다릅니다.",
         use=f"{S27} RAW의 Slim 모델 {fsl['ny_n']}개는 유지하고, 한국 본발주에서 Wellness × Slim 모델을 먼저 봅니다.",
         ev=[R("market.insta.season_posts", "인스타 시즌 게시물 수"), R("market.insta.accounts", "인스타 계정 수"), R("market.insta.fit.labeled_posts", "핏 라벨 게시물 수"),
             R("market.insta.fit.dist.슬림", "슬림 핏 비중(%)"), R("market.insta.fit.dist.여유(세미오버+)", "여유 핏 비중(%)"), R("market.insta.fit.dist.레귤러", "레귤러 핏 비중(%)"),
             R("market.insta.design.dist.classic t-shirt", "Classic T-Shirt 비중(%)"), R("market.insta.design.dist.Graphic Tee", "Graphic Tee 비중(%)"), R("market.insta.len.labeled_posts", "기장 라벨 게시물 수"),
             R("market.insta.len.dist.크롭(허리선)", "크롭 기장 비중(%)"), R("color.market.insta.season.dist.white", "인스타 white 비중(%)"), R("color.market.insta.season.dist.grey", "인스타 grey 비중(%)")] + AXE("FIT_INFO1", "Slim", "ny_n"),
         verdict={"Slim": "같음", "Regular": "같음", "그래픽": "같음", "white": "같음"}),
    dict(src="RED", title="RED 티셔츠 착장은 white가 절반을 넘었고, 슬림 핏과 기본 티가 많았습니다",
         saw=f"샤오홍슈(RED) {S26} 기간 티셔츠 게시물 {rd['posts']}건(작성자 {rd['authors']}명, {md(rd['period'][0])}~{md(rd['period'][1])})에서 핏은 슬림 {f1(rd['fit']['dist']['슬림'])}%, 레귤러 {f1(rd['fit']['dist']['레귤러'])}%, "
             f"여유(세미오버 이상) {f1(rd['fit']['dist']['여유(세미오버+)'])}%였고, 기장은 숏 {f1(rd['len']['dist']['숏(엉덩이)'])}%, 크롭 {f1(rd['len']['dist']['크롭(허리선)'])}%였습니다. "
             f"컬러는 white {f1(rd['color']['dist']['white'])}%, black {f1(rd['color']['dist']['black'])}%, grey {f1(rd['color']['dist']['grey'])}% 순이었고, "
             f"디자인은 Classic T-Shirt {f1(rd['design']['dist']['classic t-shirt'])}%, Graphic Tee {f1(rd['design']['dist']['Graphic Tee'])}%였습니다.",
         compare=f"RED의 white 비중은 MLB {S26} 중국 판매에서 white가 차지한 {f1(FV('CHN','white','sale_pct'))}%와 같은 쪽입니다. "
                 f"중국 grey 컬러 단위 {FV('CHN','grey','n')}개의 판매율은 {f1(FV('CHN','grey','st'))}%로 두 해 모두 중국 평균보다 낮았습니다.",
         use=f"{PLAN} 중국 본발주에서 white 비중은 유지하고, grey 비중은 {S26} 입고 비중보다 늘리지 않습니다.",
         ev=[R("market.red.season.posts", "RED 게시물 수"), R("market.red.season.authors", "RED 작성자 수"), R("market.red.season.fit.dist.슬림", "RED 슬림 핏 비중(%)"),
             R("market.red.season.fit.dist.레귤러", "RED 레귤러 핏 비중(%)"), R("market.red.season.fit.dist.여유(세미오버+)", "RED 여유 핏 비중(%)"), R("market.red.season.len.dist.숏(엉덩이)", "RED 숏 기장 비중(%)"),
             R("market.red.season.len.dist.크롭(허리선)", "RED 크롭 기장 비중(%)")] + [R(f"market.red.season.color.dist.{k}", f"RED {k} 비중(%)") for k in ("white", "black", "grey")] +
            [R("market.red.season.design.dist.classic t-shirt", "RED Classic T-Shirt 비중(%)"), R("market.red.season.design.dist.Graphic Tee", "RED Graphic Tee 비중(%)"),
             FR("CHN", "white", "sale_pct", f"{S26} 판매 비중(%)"), FR("CHN", "grey", "n", f"{S26} 컬러 단위 수"), FR("CHN", "grey", "st", f"{S26} 판매율")],
         verdict={"white": "같음", "Slim": "같음", "Regular": "다름"}),
    dict(src="중국 VOC", title="중국 매장 칭찬은 부드러운 촉감이 가장 많았고, 불만은 사이즈·품이 가장 많았습니다",
         saw=f"MLB 중국 매장 조사 응답 {n0(vc['n_resp'])}건(티셔츠 {vc['n_styles']}개 스타일, 매장 {vc['n_shops']}곳)에서 칭찬은 '촉감이 부드럽고 편하다(手感柔软舒适)'가 {posev('面料与做工', 0)}건, "
             f"'색이 무난하다(颜色百搭耐看)'가 {posev('配色', 0)}건, '통기성이 좋다(透气)'가 {posev('透气', 0)}건이었습니다. 불만은 '기장이 맞지 않는다(长度不合适)'가 {negev('衣长', 0)}건, "
             f"'사이즈·품이 맞지 않는다(尺码/围度不合适)'가 {negev('版型', 0)}건, '디자인이 예년·경쟁사와 비슷하다(款式缺新意)'가 {negev('设计辨识度', 0)}건, '체형을 탄다(挑身材)'가 {negev('版型', 1)}건이었습니다.",
         compare=f"'디자인이 새롭지 않다' 불만은 MLB {S26} Big&Mega Logo 반팔의 판매율이 두 해 모두 낮은 결과와 같은 쪽입니다. 기장 불만은 Sportive 응답에서 많이 나왔습니다.",
         use=f"{PLAN} 중국 큰 로고 반팔은 늘리지 않고, 품평에서 Sportive 모델의 기장과 품을 확인합니다.",
         ev=[R("market.voc_cn.n_resp", "중국 매장 조사 응답 수"), R("market.voc_cn.n_styles", "조사 스타일 수"), R("market.voc_cn.n_shops", "조사 매장 수"), PE("面料与做工", 0, "촉감 칭찬 수"),
             PE("配色", 0, "색 무난 칭찬 수"), PE("透气", 0, "통기성 칭찬 수"), NE("衣长", 0, "기장 불만 수"), NE("版型", 0, "사이즈 불만 수"), NE("设计辨识度", 0, "디자인이 비슷하다 불만 수"), NE("版型", 1, "체형을 탄다 불만 수")],
         verdict={"그래픽": "같음"}),
]

# ── PART 3 합치기 ────────────────────────────────────────────────
claims = [
    dict(key="Regular", claim="레귤러 핏 티는 시장에 많다", own=f"{S26} Regular 모델 {frg['cy_n']}개 {f1(frg['cy_st'])}%로 핏 가운데 가장 낮음, Comfortable {f1(fcf['cy_st'])}%", action="시장 추가 레귤러 핏 모델 수를 PART 5에서 정함"),
    dict(key="긴팔", claim="긴팔 티는 지역마다 다르게 팔린다", own=f"{S26} 긴팔 한국 {f1(tls['kor_st'])}%(한국 평균보다 높음), 중국 {f1(tls['chn_st'])}%(두 해 모두 중국 평균보다 낮음)", action=f"{S27} RAW 긴팔 모델 {tls['ny_n']}개 유지, 한국 본발주에서 먼저 봄"),
    dict(key="Slim", claim="여성 Slim 티는 한국에서 판매율이 높다", own=f"한국 {wsl_c} {f1(CELLS[wsl_c]['st']['KOR'])}%", action=f"{S27} RAW Slim 모델 {fsl['ny_n']}개 유지"),
    dict(key="그래픽", claim="큰 로고 반팔은 판매율이 낮다", own=f"{BMS} {S26} {f1(CV('ALL',BMS,'st'))}%·{S25} 마감 {f1(CV('ALL',BMS,'ly_st'))}%로 두 해 모두 낮음", action=f"{S27} RAW 이 조합 모델 {CV('ALL',BMS,'ny_n')}개는 본발주 때 물량을 늘리지 않음"),
    dict(key="Heavy", claim="Heavy 티는 판매율이 높다", own=f"{S26} Heavy {f1(phv['cy_st'])}%로 중량 가운데 가장 높음", action=f"{S27} RAW Heavy 모델 {phv['ny_n']}개 유지"),
    dict(key="white", claim="white는 시장과 MLB 판매 모두에서 비중이 크다", own=f"{S26} white 판매 비중 한국 {f1(FV('KOR','white','sale_pct'))}%, 중국 {f1(FV('CHN','white','sale_pct'))}%", action="본발주 white 비중 유지"),
]
for cl in claims:
    vs = {c["src"]: c["verdict"].get(cl["key"], "자료 없음") for c in p2}
    same = sum(v == "같음" for v in vs.values())
    diff = sum(v == "다름" for v in vs.values())
    cl["sources"], cl["same"], cl["diff"] = vs, same, diff
    cl["grade"] = "확실" if same >= 2 and diff <= 1 else ("엇갈림" if diff > same else "조건부(자사 판매만)")

# ── PART 4 구성 ─────────────────────────────────────────────────
p4_intro = dict(text=f"{S27} RAW 모델 {CNT['n27']}개를 모두 판정했습니다. {BORD}가 있는 모델이 없어 모든 모델을 한국·중국 두 지역 판정으로 봤습니다. "
                     f"판정 결과는 확대 후보 {CNT['up']}개, 유지(판단 보류) {CNT['hold']}개, 근거 없음 {CNT['nob']}개이고, 제외 후보는 없습니다. "
                     f"확대 후보는 두 해 모두 전체 평균보다 높았던 Monogram Big Lux 그래픽의 Street 모델이고, 유지(판단 보류)는 낮은 조합이 한 지역이나 전체에서만 걸린 모델입니다.",
                ev=CE("n27", "up", "hold", "nob"))
p4_qty = dict(text=f"{BORD}는 한국 {n0(mv['KOR']['total27'])}pcs, 중국 {n0(mv['CHN']['total27'])}pcs로 아직 없습니다. {S26} 발주는 한국 {n0(ordq['KOR'])}pcs, 중국 {n0(ordq['CHN'])}pcs였습니다. "
                   f"제외 후보가 없어 옮길 물량도 없으므로 {PLAN} 물량은 이 페이지에서 정하지 않고, {CHK} 판매율을 보고 본발주 때 정합니다. 시장 추가 모델의 시험 물량 상한은 PART 5에 따로 적었습니다.",
              ev=qty_ev + ord_ev)
ev26 = [s["part_cd"] for s in sorted(CYL, key=lambda s: -(s.get("sale") or 0)) if (s.get("labels") or {}).get("GRAPHIC") == "Monogram Big Lux"][:6]
rec_groups = [dict(title="Street Monogram Big Lux", region="한국 · 중국",
                   why=dict(text=f"이 묶음은 {MBL} 조합 결과로 확대 후보가 됐습니다. 이 조합 모델 {CV('ALL',MBL,'n')}개의 판매율은 {S26} {f1(CV('ALL',MBL,'st'))}%, {S25} 마감 {f1(CV('ALL',MBL,'ly_st'))}%로 두 해 모두 전체 평균보다 높았고, "
                                 f"Monogram Big Lux 모델 {gbl['cy_n']}개 전체의 판매율도 {S26} {f1(gbl['cy_st'])}%, {S25} 마감 {f1(gbl['ly_cl_st'])}%였습니다.",
                            ev=[CR("ALL", MBL, "st", f"{S26} 판매율"), CR("ALL", MBL, "ly_st", f"{S25} 마감 판매율"), CR("ALL", MBL, "n", f"{S26} 모델 수")] + AXE("GRAPHIC", "Monogram Big Lux", "cy_n", "cy_st", "ly_cl_st")),
                   qty=dict(text=f"RAW 모델 {len(up_m)}개 모두 {BORD}가 없어 물량은 정하지 않았습니다. {PLAN} 본발주 우선 후보이고, {CHK} 판매율이 평균보다 높으면 본발주에 먼저 넣습니다.",
                            ev=[E(len(up_m), "이 묶음의 RAW 모델 수", "calc.models27 (센 수)")]),
                   codes=[m["code"] for m in up_m], ev26=ev26)] if up_m else []
rec_intro = dict(text=f"{PLAN}에 추천하는 모델은 {S27} RAW 모델 {CNT['rec']}개 전부입니다. 그중 확대 후보 {CNT['up']}개(Street Monogram Big Lux)는 본발주 우선 후보로 두고, 제외 후보가 없어 뺄 묶음은 없습니다. "
                      f"{BORD}가 없으므로 모든 모델은 {PLAN} 본발주 때 물량을 정합니다.",
                 ev=CE("rec", "up"))

# ── 컬러 ────────────────────────────────────────────────────────
kw_ = CO["region"]["KOR"]["fam"]["white"]
color_blocks = [
    dict(tag="white · 한국 엇갈림", text=f"한국 white 컬러 단위(스타일 × 컬러) {kw_['n']}개의 {S26} 판매율은 {f1(kw_['st'])}%로 한국 평균 {f1(CO['region']['KOR']['avg'])}%보다 높았지만, {S25} 상품 누적 판매율은 {f1(kw_['ly_st'])}%로 {S25} 평균 {f1(CO['region']['KOR']['ly_avg'])}%보다 낮아 '엇갈림'입니다. "
                                      f"{S26} 한국 입고의 {f1(kw_['stor_pct'])}%가 white였고, 한국 판매 비중은 {f1(kw_['sale_pct'])}%였습니다.",
         ev=[FR("KOR", "white", "n", f"{S26} 컬러 단위 수"), FR("KOR", "white", "st", f"{S26} 판매율"), R("color.region.KOR.avg", f"한국 컬러 단위 {S26} 평균 판매율"), FR("KOR", "white", "ly_st", f"{S25} 상품 누적 판매율"),
             R("color.region.KOR.ly_avg", f"한국 {S25} 상품 누적 평균 판매율"), FR("KOR", "white", "stor_pct", f"{S26} 입고 비중(%)"), FR("KOR", "white", "sale_pct", f"{S26} 판매 비중(%)")]),
    dict(tag="black · 한국 입고보다 덜 팔림", text=f"한국 black 컬러 단위 {FV('KOR','black','n')}개의 판매율은 {f1(FV('KOR','black','st'))}%였고, 한국 입고 비중 {f1(FV('KOR','black','stor_pct'))}%에 비해 한국 판매 비중은 {f1(FV('KOR','black','sale_pct'))}%였습니다. "
                                               f"중국은 white 컬러 단위 {FV('CHN','white','n')}개가 {f1(FV('CHN','white','st'))}%, black {FV('CHN','black','n')}개가 {f1(FV('CHN','black','st'))}%였고, 중국 판매 비중은 white {f1(FV('CHN','white','sale_pct'))}%, black {f1(FV('CHN','black','sale_pct'))}%였습니다.",
         ev=[FR("KOR", "black", "n", f"{S26} 컬러 단위 수"), FR("KOR", "black", "st", f"{S26} 판매율"), FR("KOR", "black", "stor_pct", f"{S26} 입고 비중(%)"), FR("KOR", "black", "sale_pct", f"{S26} 판매 비중(%)"),
             FR("CHN", "white", "n", f"{S26} 컬러 단위 수"), FR("CHN", "white", "st", f"{S26} 판매율"), FR("CHN", "black", "n", f"{S26} 컬러 단위 수"), FR("CHN", "black", "st", f"{S26} 판매율"),
             FR("CHN", "white", "sale_pct", f"{S26} 판매 비중(%)"), FR("CHN", "black", "sale_pct", f"{S26} 판매 비중(%)")]),
    dict(tag="grey · brown · 중국 두 해 낮음", text=f"중국 grey 컬러 단위 {FV('CHN','grey','n')}개의 {S26} 판매율은 {f1(FV('CHN','grey','st'))}%, brown {FV('CHN','brown','n')}개는 {f1(FV('CHN','brown','st'))}%로 중국 평균 {f1(CO['region']['CHN']['avg'])}%보다 낮았고, "
                                                f"{S25} 상품 누적 판매율도 grey {f1(FV('CHN','grey','ly_st'))}%, brown {f1(FV('CHN','brown','ly_st'))}%로 {S25} 평균 {f1(CO['region']['CHN']['ly_avg'])}%보다 낮아 '확실'입니다. "
                                                f"중국 입고에서 grey는 {f1(FV('CHN','grey','stor_pct'))}%, brown은 {f1(FV('CHN','brown','stor_pct'))}%였습니다.",
         ev=[FR("CHN", "grey", "n", f"{S26} 컬러 단위 수"), FR("CHN", "grey", "st", f"{S26} 판매율"), FR("CHN", "brown", "n", f"{S26} 컬러 단위 수"), FR("CHN", "brown", "st", f"{S26} 판매율"),
             R("color.region.CHN.avg", f"중국 컬러 단위 {S26} 평균 판매율"), FR("CHN", "grey", "ly_st", f"{S25} 상품 누적 판매율"), FR("CHN", "brown", "ly_st", f"{S25} 상품 누적 판매율"),
             R("color.region.CHN.ly_avg", f"중국 {S25} 상품 누적 평균 판매율"), FR("CHN", "grey", "stor_pct", f"{S26} 입고 비중(%)"), FR("CHN", "brown", "stor_pct", f"{S26} 입고 비중(%)")]),
    dict(tag="시장 컬러 · 중국 VOC", text=f"시장 네 곳 모두 white 비중이 가장 컸습니다. 무신사 티셔츠 랭킹 상품은 white {MKC['musinsa']['dist']['white']}%, black {MKC['musinsa']['dist']['black']}%, grey {MKC['musinsa']['dist']['grey']}%였고, "
                                         f"경쟁사 상품은 white {MKC['competitors']['all']['dist']['white']}%, 인스타 게시물은 white {f1(MKC['insta']['season']['dist']['white'])}%, RED 게시물은 white {f1(rd['color']['dist']['white'])}%였습니다. "
                                         f"중국 매장에서는 '색이 무난하다' 칭찬이 {posev('配色', 0)}건 나왔습니다.",
         ev=[E(MKC["musinsa"]["dist"][k], f"무신사 {k} 비중(%)", f"calc.color.market.musinsa.dist.{k}") for k in ("white", "black", "grey")] +
            [E(MKC["competitors"]["all"]["dist"]["white"], "경쟁사 white 비중(%)", "calc.color.market.competitors.all.dist.white"),
             R("color.market.insta.season.dist.white", "인스타 white 비중(%)"), R("market.red.season.color.dist.white", "RED white 비중(%)"), PE("配色", 0, "색 무난 칭찬 수")]),
]
top_color = dict(text=f"중국 grey·brown 컬러 단위의 {S26} 판매율이 {f1(FV('CHN','grey','st'))}%·{f1(FV('CHN','brown','st'))}%로 중국 평균 {f1(CO['region']['CHN']['avg'])}%보다 낮고 {S25}에도 낮았기 때문에, "
                      f"{PLAN} 중국 본발주에서는 grey·brown 비중을 {S26} 입고 비중보다 늘리지 않습니다. 시장 네 곳에서 비중이 가장 큰 white는 지금 비중을 유지합니다.",
                 ev=[FR("CHN", "grey", "st", f"{S26} 판매율"), FR("CHN", "brown", "st", f"{S26} 판매율"), R("color.region.CHN.avg", f"중국 컬러 단위 {S26} 평균 판매율")])

# ── 컬럼별 순위(라벨값 하나씩 전부) ─────────────────────────────
COLK = {"GRAPHIC": "그래픽 종류", "WEAVE": "조직", "TYPE": "반팔·긴팔"}
col_rank = []
for col, vals in O["singles"].items():
    nm = (lambda t, col=col: (f"{COLK.get(col, col)} 없음" if t == "없음" else t))
    regs, ev = [], []
    for r in ("KOR", "CHN"):
        vs = [(v, x[r]) for v, x in vals.items() if (x.get(r) or {}).get("n", 0) >= 3]
        if len(vs) < 2:
            continue
        vs.sort(key=lambda t: -t[1]["st"])
        (v1, a1), (v9, a9) = vs[0], vs[-1]
        lv = [(v, x) for v, x in vs if x.get("ly_n", 0) >= 2 and x.get("ly_st") is not None]
        same = ""
        if len(lv) >= 2:
            l1 = max(lv, key=lambda t: t[1]["ly_st"])
            same = (f" {S25} 마감에서도 {nm(v1)} 모델 판매율이 {f1(l1[1]['ly_st'])}%로 가장 높았습니다." if l1[0] == v1 else f" {S25} 마감에서는 {nm(l1[0])} 모델 판매율이 {f1(l1[1]['ly_st'])}%로 가장 높았습니다.")
            ev.append({"ref": f"calc.own.singles.{col}.{l1[0]}.{r}.ly_st", "value": l1[1]["ly_st"], "label": f"{RN_[r]} · {nm(l1[0])} · {S25} 마감 판매율"})
        regs.append(f"{RN_[r]} {S26} 판매율은 {nm(v1)} 모델 {a1['n']}개가 {f1(a1['st'])}%로 가장 높고, {nm(v9)} 모델 {a9['n']}개가 {f1(a9['st'])}%로 가장 낮았습니다.{same}")
        ev += [{"ref": f"calc.own.singles.{col}.{v1}.{r}.st", "value": a1["st"], "label": f"{RN_[r]} · {nm(v1)} · {S26} 판매율"}, {"ref": f"calc.own.singles.{col}.{v1}.{r}.n", "value": a1["n"], "label": f"{RN_[r]} · {nm(v1)} · {S26} 모델 수"},
               {"ref": f"calc.own.singles.{col}.{v9}.{r}.st", "value": a9["st"], "label": f"{RN_[r]} · {nm(v9)} · {S26} 판매율"}, {"ref": f"calc.own.singles.{col}.{v9}.{r}.n", "value": a9["n"], "label": f"{RN_[r]} · {nm(v9)} · {S26} 모델 수"}]
    if regs:
        col_rank.append(dict(col=col, tag=COLK.get(col, col), text=" ".join(regs), ev=ev))

# ── 시장 추가 ───────────────────────────────────────────────────
ad_ls = [a["lifestyle"] for a in ADDS]
ad_ev = [AEV(i, "n", f"{a['lifestyle']} 시장 추가 모델 수") for i, a in enumerate(ADDS)]
ai = {a["lifestyle"]: i for i, a in enumerate(ADDS)}
reg_gap = [(a["lifestyle"], g) for a in ADDS for g in a["gaps"][:1] if g.get("axis") == "fit" and g.get("value") == "레귤러"]

# ── 맨 위 결론 · PART 5 결정 ─────────────────────────────────────
top_new = [
    dict(text=f"{MBL} 조합 판매율이 {S26A} {f1(CV('ALL',MBL,'st'))}%, {S25} 마감 {f1(CV('ALL',MBL,'ly_st'))}%로 두 해 모두 전체 평균보다 높았기 때문에, "
              f"{PLAN}는 {S27} RAW {CNT['rec']}개를 모두 추천하고 Street Monogram Big Lux 모델 {CNT['up']}개를 본발주 우선 후보로 둡니다. {BORD}는 한국·중국 모두 없어 물량은 {CHK} 판매율을 보고 본발주 때 정합니다.",
         ev=[CR("ALL", MBL, "st", f"{S26} 판매율"), CR("ALL", MBL, "ly_st", f"{S25} 마감 판매율")] + CE("rec", "up") + qty_ev),
    dict(text=f"{BMS} 조합 판매율이 {S26A} {f1(CV('ALL',BMS,'st'))}%, {S25} 마감 {f1(CV('ALL',BMS,'ly_st'))}%로 두 해 모두 전체 평균보다 낮았기 때문에, "
              f"{S27} RAW의 이 조합 모델 {CV('ALL',BMS,'ny_n')}개는 유지하되 본발주 때 물량을 늘리지 않고, {CHK} 판매율도 평균보다 낮으면 줄입니다.",
         ev=[CR("ALL", BMS, "st", f"{S26} 판매율"), CR("ALL", BMS, "ly_st", f"{S25} 마감 판매율"), CR("ALL", BMS, "ny_n", f"{S27} RAW 모델 수")]),
    dict(text=f"긴팔 판매율이 한국 {f1(tls['kor_st'])}%로 한국 평균 {f1(st_now['KOR'])}%보다 높고 중국 {f1(tls['chn_st'])}%로 두 해 모두 중국 평균보다 낮았기 때문에, "
              f"{S27} RAW 긴팔 모델 {tls['ny_n']}개는 유지하고 본발주 때 한국 물량부터 정하며, 중국 긴팔 물량은 늘리지 않습니다.",
         ev=AXE("TYPE", "Long Sleeve", "kor_st", "chn_st", "ny_n") + [now_ev[1]]),
    top_color,
]

WD = weekly_d()
p5 = [
    dict(text=f"시장 추가 계산은 {'·'.join(ad_ls)} 라이프스타일마다 Comfortable 핏 티셔츠 {ADDS[0]['n']}개씩, 모두 {add_n}개를 냈습니다. MLB Regular·Comfortable 핏이 시장 라벨로는 레귤러 핏입니다. "
              + (f"경쟁사 {reg_gap[0][0]} 상품의 레귤러 핏 비중이 {f1(reg_gap[0][1]['mkt'])}%인데 MLB {PLAN} {reg_gap[0][0]} 구성은 {f1(reg_gap[0][1]['mlb28'])}%인 것처럼, 레귤러 핏은 시장보다 MLB에 적습니다. " if reg_gap else "")
              + f"그러나 {S26} Regular 모델 {frg['cy_n']}개의 판매율은 {f1(frg['cy_st'])}%로 핏 가운데 가장 낮았고, Comfortable 모델 {fcf['cy_n']}개도 {f1(fcf['cy_st'])}%로 전체 {f1(st_now['ALL'])}%보다 낮았습니다. "
              f"시험 물량 상한은 모두 한국 {n0(trial_k_all)}pcs, 중국 {n0(trial_c_all)}pcs입니다. 시장 추가 모델을 계산대로 넣을지, 라이프스타일마다 1개로 줄여 시험할지 정합니다.",
         ev=[AEV(0, "n", "묶음당 시장 추가 모델 수"), E(add_n, "시장 추가 모델 수 합계", "계산: gap adds n 합")] +
            ([AEV(ai[reg_gap[0][0]], "gaps.0.mkt", f"경쟁사 {reg_gap[0][0]} 레귤러 핏 비중(%)"), AEV(ai[reg_gap[0][0]], "gaps.0.mlb28", f"MLB {PLAN} {reg_gap[0][0]} 레귤러 핏 비중(%)")] if reg_gap else []) +
            AXE("FIT_INFO1", "Regular", "cy_n", "cy_st") + AXE("FIT_INFO1", "Comfortable", "cy_n", "cy_st") + [now_ev[0]] + [E(trial_k_all, "시장 추가 한국 시험 물량 상한 합(pcs)", "계산: gap adds trial KOR 합"), E(trial_c_all, "시장 추가 중국 시험 물량 상한 합(pcs)", "계산: gap adds trial CHN 합"), E(1, "줄일 때 모델 수", "결정 대안")]),
    dict(text=f"Oldmoney 티셔츠는 {S26} 모델 {ls['Oldmoney']['cy_n']}개의 판매율이 {f1(ls['Oldmoney']['cy_st'])}%로 라이프스타일 가운데 가장 높았지만, {S25} 마감 판매율은 {f1(ls['Oldmoney']['ly_cl_st'])}%로 {S25} 전체 {f1(st_cl['ALL'])}%보다 낮았습니다. "
              f"{S27} RAW에는 Oldmoney 모델이 {ls['Oldmoney']['ny_n']}개로 {S26}보다 크게 늘었습니다. 본발주 때 Oldmoney 모델을 모두 넣을지, Jacquard 모델 중심으로 줄일지 {CHK} 판매율을 보고 정합니다.",
         ev=AXE("lifestyle", "Oldmoney", "cy_n", "cy_st", "ly_cl_st", "ny_n") + [cl_ev[0]]),
    dict(text=f"{S27} RAW의 {BMS} 모델은 {CV('ALL',BMS,'ny_n')}개입니다. 이 조합은 두 해 모두 판매율이 전체 평균보다 낮았지만, 한 지역 판정이 모자라 제외 후보가 아니라 유지(판단 보류)입니다. "
              f"본발주 때 이 모델들을 넣을지, 그래픽을 작은 로고나 등판 그래픽으로 바꿔 넣을지 정합니다.",
         ev=[CR("ALL", BMS, "ny_n", f"{S27} RAW 모델 수")]),
    dict(text=f"{S27} RAW 모델 {CNT['n27']}개는 기장 라벨이 {len_tba}개 모델에서 TBA이고, 가격대는 {pb_tba}개 모델 모두 TBA입니다. "
              + (f"{WD['wk']} 주간 갱신에서 {S27} RAW 모델은 {WD['a']}개에서 {WD['b']}개로 {WD['add']}개 늘었고 빠진 모델은 {WD['del']}개입니다. " if WD else "")
              + "주간 갱신에서 RAW 모델이 늘거나 라벨이 채워지면 이 페이지의 판정을 다시 계산합니다.",
         ev=CE("n27") + [AX("LENGTH_NM", "TBA", "ny_n"), AX("PRICE_BAND", "TBA", "ny_n")] + wd_ev(WD)),
]
rules = [f"라벨값 하나: 해당 {S26} 모델이 3개 이상이고, {S26} 지금 판매율이 같은 지역 {S26} 평균과 5%p 이상 차이 나며, 입고량 1위 모델을 빼도 같은 쪽이어야 높거나 낮다고 봅니다.",
         f"두 해 확인: 같은 라벨값의 {S25} 마감 모델이 3개 이상이면 {S25} 마감 판매율을 {S25} 평균과 비교합니다. 같은 쪽이면 '확실', 반대쪽이면 '엇갈림'이고, 3개 미만이면 '{S26}만'입니다.",
         "조합: 칸 2·3개를 묶습니다. 같은 묶음의 칸끼리는 묶지 않고, 모델 60% 이상이 가진 값도 뺍니다. 해당 모델이 4개 이상이고, 입고량 1위 모델 비중이 70% 미만이며, 지역 평균과 6%p 이상 차이 나야 합니다.",
         f"{SW} 비교: 라이프스타일·핏·중량·조직·가격대는 팩에 있는 {SW} 판매율과 {S26} 지금 판매율을 직접 비교합니다(스타일 단위 {SW} 값은 없습니다).",
         f"{S27} 모델 판정: {BORD}가 있으면 선발주한 지역만, 없으면 한국·중국 두 지역을 봅니다. 모든 지역에서 판매율이 낮은 조합에만 해당하면 제외 후보, 높은 조합·라벨값에만 해당하면 확대 후보입니다.",
         f"{PLAN} 물량: 제외 후보의 {BORD}를 같은 지역 확대 후보에 선발주 비율대로 나누고 모델마다 50%까지만 늘립니다. {BORD}가 없는 모델의 물량은 정하지 않고 {CHK} 판매율로 본발주 때 정합니다."]
gaps = [f"{S26}는 시즌 진행 중({WK} 기준)이라 판매율이 마감 때보다 낮고, {S25} 마감 판매율과 직접 비교할 수 없습니다. 스타일 단위 {SW} 판매율이 없어 라벨 판정은 {S25} 마감과 비교했습니다.",
        f"{S27} 모델은 RAW 입력 단계이고, {BORD}가 있는 모델이 없습니다. 본발주 물량도 아직 없습니다.",
        f"{S27} RAW의 기장·가격대 라벨은 대부분 TBA입니다.",
        "티몰 상위 상품에는 라이브 방송 할인 상품이 많고, 경쟁사 카탈로그는 시즌을 나누지 않은 1회 수집분입니다.",
        f"무신사 랭킹은 {md(mu['period'][0])}~{md(mu['period'][1])}분이고, 인스타·RED 게시물은 {S26} 판매 시즌 창({md(iwin[0])}부터) 안의 게시물입니다. 인스타 기장 라벨 게시물은 {ig['len']['labeled_posts']}건뿐입니다.",
        f"리드타임 주수({G['lead_weeks']}주)는 임시값이고, 시장 추가 시험 물량은 상한입니다.",
        f"컬러 분석의 {S25} 판매율은 {S25} 상품의 지금까지 누적 판매율이라, 라벨 분석의 {S25} 마감 판매율과 기준이 다릅니다."]

head_lines = [
    f"{MBL} 조합이 두 해 모두 전체 평균보다 많이 팔렸기 때문에, {PLAN}는 {S27} RAW {CNT['rec']}개를 모두 추천하고 Street Monogram Big Lux 모델 {CNT['up']}개를 본발주 우선 후보로 둡니다.",
    f"· 물량 — {BORD}는 한국·중국 모두 없고, 물량은 {CHK} 판매율을 보고 본발주 때 정합니다.",
    f"· 지역 — 한국 판매율은 {SW}보다 {gap_pp(st_now['KOR'], st_sw['KOR'])}%p {hl_(st_now['KOR'], st_sw['KOR'])}고, 중국 판매율은 {gap_pp(st_now['CHN'], st_sw['CHN'])}%p {hl_(st_now['CHN'], st_sw['CHN'])}습니다.",
    f"· 점검 — 두 해 모두 낮았던 {BMS} 모델이 {S27} RAW에 {CV('ALL',BMS,'ny_n')}개 있고, 시장 추가 Comfortable 핏 티셔츠 {add_n}개는 {S26} Regular·Comfortable 판매율이 평균보다 낮아 PART 5에서 정합니다.",
    f"· 컬러 — 중국 grey·brown이 두 해 모두 중국 평균보다 덜 팔렸습니다.",
]
headline = dict(text="\n".join(head_lines),
                ev=[PP("KOR"), PP("CHN")] + CE("rec", "up") + [CR("ALL", BMS, "ny_n", f"{S27} RAW 모델 수"), E(add_n, "시장 추가 모델 수 합계", "계산: gap adds n 합")])

# ── AI 판단 카드(옛 FW 원고 insights I1~I6)의 "그래서" 줄: 새 판 계획(RAW 유지·본발주 우선 후보·시장 추가·결정)에 맞춰 다시 씀 ──
insight_so = {
    "I1": dict(text=f"{S27} RAW의 긴팔 모델 {tls['ny_n']}개는 모두 유지합니다. 긴팔 물량은 {CHK} 판매율을 보고 본발주 때 정하고, 중국 긴팔은 {S26} 중국 판매율이 중국 평균보다 낮아 늘리지 않습니다.",
               ev=AXE("TYPE", "Long Sleeve", "ny_n")),
    "I2": dict(text=f"{S27} RAW의 Regular 핏 모델 {frg['ny_n']}개는 유지하되, 한국 본발주에서는 {S26} 한국 판매율이 낮았던 Regular 반팔의 물량을 늘리지 않습니다.",
               ev=AXE("FIT_INFO1", "Regular", "ny_n")),
    "I3": dict(text=f"{S27} RAW의 Oldmoney 모델 {ls['Oldmoney']['ny_n']}개는 유지합니다. 본발주에 모두 넣을지는 {CHK} 판매율을 보고 PART 5 결정에서 정합니다.",
               ev=AXE("lifestyle", "Oldmoney", "ny_n")),
    "I4": dict(text=f"{S27} RAW의 Off Shoulder 넥 모델 {nof['ny_n']}개는 모두 유지합니다. {S26} Off Shoulder 모델 {nof['cy_n']}개의 판매율이 {f1(nof['cy_st'])}%로 평균보다 낮아, 본발주 때 물량을 늘리지 않습니다.",
               ev=AXE("NECK_TYPE", "Off Shoulder", "ny_n", "cy_n", "cy_st")),
    "I5": dict(text=f"{PLAN} 계획에서는 정가를 바꾸지 않습니다. {S27} RAW 모델의 가격대가 아직 입력되지 않아, 중국 정가는 본발주 때 라인별로 정합니다.",
               ev=[]),
    "I6": dict(text=f"{S27} RAW에는 Plated Jersey 모델이 없고, Big&Mega Logo 모델 {gbm['ny_n']}개는 유지하되 본발주 때 물량을 늘리지 않습니다.",
               ev=AXE("GRAPHIC", "Big&Mega Logo", "ny_n")),
}
# 옛 FW 원고에서 넘어온 화면 문장 교정표(override·r84 단계 FW에서 적용) — 품목 고유 쌍을 먼저, 공통(nopre_fix)을 뒤에
_KC = PK["internal"]["change_decomp"]["total"]
_WV = {r["value"]: r for x_ in PK["internal"]["change_decomp"]["axes"] if x_["key"] == "WEAVE" for r in x_["rows"]}
fw_fix = [
    ['한국 26F 판매율·적중률·입고 비중이 같은 방향이고 무신사 가격대도 같은 방향', '한국 26F 판매율·적중률·입고 비중이 모두 기본 Regular 반팔의 물량이 많았다고 보여 주고, 무신사 가격대 자료도 이와 일치합니다'],   # 12/22 FW 공통 검사(clarity)
    # 옛 FW 레이아웃(PART 01 ①~④)의 지난 숫자 → 지금 팩 숫자(summary·change_decomp·axes·color)
    ["전체 입고는 641,095pcs에서 626,152pcs로 줄었습니다.", f"전체 입고는 {n0(SUMM['TTL']['ly_same_week']['stor'])}pcs에서 {n0(SUMM['TTL']['cy']['stor'])}pcs로 줄었습니다."],
    ["판매율 하락으로 줄어든 판매가 −3,498pcs입니다", f"판매율 하락으로 줄어든 판매가 −{n0(abs(_KC['KOR']['rate_effect']))}pcs입니다"],
    ["Jacquard 판매는 25F보다 20,790pcs 늘었고,", f"Jacquard 판매는 25F 같은 주보다 {n0(_WV['Jacquard']['TTL']['diff'])}pcs 늘었고,"],
    ["누적 25.3%", f"누적 {f1(AXV('TYPE', 'Long Sleeve', 'cy_sale_pct'))}%"],
    ['"한국 판매율", "value": "48.9%", "compare": "25F 같은 주 53.5%"', f'"한국 판매율", "value": "{st_now["KOR"]}%", "compare": "25F 같은 주 {st_sw["KOR"]}%"'],
    ["25F 중국 마감 62.2%", f"25F 중국 마감 {st_cl['CHN']}%"],
    ["컬러는 black이 한국 입고의 51.9%였는데 한국 판매율 40.3%로 가장 낮았습니다.", f"컬러는 black이 한국 입고의 {f1(FV('KOR','black','stor_pct'))}%였는데 한국 판매율은 {f1(FV('KOR','black','st'))}%로 가장 낮았습니다."],
    ["가장 많이 깐 black이 판매율을 끌어내렸습니다.", "입고가 가장 많은 black의 판매율이 낮아 한국 판매율을 끌어내렸습니다."],
    ["인스타 가을 게시물도 화이트가 50.8%입니다.", f"인스타 가을 게시물도 white가 {f1(MKC['insta']['season']['dist']['white'])}%입니다."],
    # 금지 표현(강했·약했·같은 방향)
    ["보온 이너로 옮겨 간 흐름과 같은 방향입니다.", "보온 이너로 옮겨 간 흐름과 맞습니다."],
    ["Regular 핏은 38.3%로 막았습니다", f"Regular 핏 판매율은 {f1(frg['cy_st'])}%로 낮았습니다"],
    ["③Heavy 중량은 두 나라 모두 강했고, Wellness·Slim은 한국에서만, Sportive는 중국에서만 강했습니다",
     "③Heavy 중량은 두 나라 모두 판매율이 지역 평균보다 높았고, Wellness·Slim은 한국에서만, Sportive는 중국에서만 높았습니다"],
    ["Heavy 중량은 두 나라 모두 강했고, Wellness·Slim은 한국에서만, Sportive는 중국에서만 강했습니다",
     "Heavy 중량은 두 나라 모두 판매율이 지역 평균보다 높았고, Wellness·Slim은 한국에서만, Sportive는 중국에서만 높았습니다"],
    ["한국에서 Wellness·Slim·긴팔이 강한 것은", "한국에서 Wellness·Slim·긴팔의 판매율이 높은 것은"],
    ["한국 Sportive가 약한 것은 사양보다", "한국 Sportive 판매율이 낮은 것은 사양보다"],
    ["와 핏 Semi Over(67.8%)가 강했습니다. 27F 모델은 같은 라벨값이라도 한국과 중국에 내는 조합을 나눕니다.",
     f"와 핏 Semi Over(67.8%)의 판매율이 높았습니다. 27FW 본발주 때는 같은 라벨값이라도 한국과 중국의 물량을 따로 정합니다."],
    ["한국에서 강한 대표 모델은", "한국 판매율이 높은 대표 모델은"],
    ["중국에서 강한 대표 모델은", "중국 판매가 많은 대표 모델은"],
    ["두 나라 모두 약한 라벨값은", "두 나라 모두 판매율이 지역 평균보다 낮은 라벨값은"],
    ["중량 Mid Light는 두 나라 모두 약했고,", "중량 Mid Light는 두 나라 모두 판매율이 지역 평균보다 낮았고,"],
    ["Mid Light·플레이티드·Big&Mega Logo가 겹친 반팔이 가장 약했습니다", "Mid Light·플레이티드·Big&Mega Logo가 겹친 반팔의 판매율이 가장 낮았습니다"],
    ["26F 약세는 Big&Mega Logo·플레이티드 조합 탓일 수 있어", "26F Mid Light 판매율이 낮은 것은 Big&Mega Logo·플레이티드 조합 때문일 수 있어"],
    ["MLB Heavy 반팔 판매율 66.8%와 같은 방향 — 27F Heavy 모델은 유지하고 Waffle 헨리넥은 긴팔까지 넓힐지 1차 판매로 봅니다",
     f"MLB Heavy 반팔 판매율 66.8%와 맞습니다 — {S27} RAW의 Heavy 모델은 유지하고, Waffle 헨리넥을 긴팔까지 넓힐지는 1차 판매를 보고 정합니다"],
    ["26F 같은 주 비교는 같은 방향이지만 마감 판매율은 아직 없습니다", "25F 같은 주와 비교한 결론은 같지만 26F 마감 판매율은 아직 없습니다"],
    ["SNS·중국 판매는 같은 방향이지만 한국 1개 스타일 신호와 회의가 반대", "SNS와 중국 판매는 같은 결론을 가리키지만 한국 1개 스타일 결과와 회의 방향은 반대"],
    ["경쟁 상품 가격과 MLB Jacquard 결과는 같은 방향이지만", "경쟁 상품 가격과 MLB Jacquard 결과는 같은 결론을 가리키지만"],
    ["26F 세 축과 중국 VOC는 같은 방향, 25F 마감은 반대", "26F 세 라벨과 중국 VOC는 같은 결론, 25F 마감은 반대"],
    # 옛 FW 원고의 구성안(모델 빼기·긴팔 50%·물량) — 새 판은 RAW 113개 유지·본발주 때 물량
    ["27F 한국은 물량을 26F 한국 입고보다 적은 68,586pcs로 두고 한국 Wellness 모델을 늘리며, 중국은 Sportive × Semi Over·Sportive × Over·Oldmoney × Semi Over처럼 중국 평균보다 잘 팔린 라벨 조합에만 모델을 더합니다.",
     f"{PLAN} 물량은 본발주 때 정합니다. 본발주 때 한국은 판매율이 높은 Wellness 모델을, 중국은 중국 평균보다 잘 팔린 Sportive × Semi Over·Sportive × Over·Oldmoney × Semi Over 조합을 먼저 봅니다."],
    ["권고 물량은 잘 팔린 라벨 조합을 늘리는 판매 극대화 계산식으로 정해 서로 다릅니다.", f"{PLAN} 물량은 {BORD}가 없어 본발주 때 정합니다."],
    ["한국 기본 Regular 반팔 1개만 유지", "본발주 때 한국 기본 Regular 반팔 물량은 늘리지 않음"],
    ["DNA는 반팔 과다·저효율 유니섹스 그래픽 정리를 말하고, 27F 구성은 Big&Mega Logo·Over 반팔을 빼고 긴팔 비중을 50.0%로 올려 맞춥니다.",
     f"DNA는 반팔 과다·저효율 유니섹스 그래픽 정리를 말합니다. {PLAN}는 {S27} RAW 모델을 모두 유지하고, 두 해 모두 판매율이 낮았던 Big&Mega Logo 반팔은 본발주 때 물량을 늘리지 않습니다."],
    ["Off Shoulder 모델 13개 중 9개를 뺍니다", "Off Shoulder 모델은 유지하되 물량을 늘리지 않습니다"],
    ["한국 26F 입고 0pcs — 늘림 % 계산 불가, 한국 1개는 시험(2,457pcs)", f"{BORD} 없음 · 26F 한국 입고 없음"],
    [f"{PLAN} 라이프스타일별 모델 수는 {S27} RAW 대비 Street 55개에서 61개로, Sportive 17개에서 20개로, Wellness 19개에서 22개로, Oldmoney 22개에서 25개로, Outdoor 0개에서 0개로 바꿉니다.",
     f"{PLAN} 라이프스타일별 모델 수는 {S27} RAW보다 Street가 55개에서 61개로, Sportive가 17개에서 20개로, Wellness가 19개에서 22개로, Oldmoney가 22개에서 25개로 늘고, Outdoor는 0개 그대로입니다."],
    ["Oldmoney 22개에서 25개. Outdoor 0개에서 0개.", "Oldmoney 22개에서 25개. Outdoor는 0개 그대로입니다."],
    ["— 27F는 얇은 긴팔을 7월 첫 주에, 겨울용 BRUSHED 긴팔은 9월 9일에 냅니다(중국 6개·한국 4개)", f"— {PLAN} 얇은 긴팔과 겨울용 BRUSHED 긴팔의 출고 시점은 본발주 때 정합니다"],
    ["— 27F 한국 긴팔 첫 출고는 8월 중순 전에 둡니다", f"— {PLAN} 한국 긴팔 첫 출고는 8월 중순 전으로 검토합니다"],
    ["— MLB 한국은 39,000원 기본 반팔 깊이를 줄이고 69,000원 이상 그래픽·기능 긴팔로 갑니다.", "— 한국 본발주에서는 39,000원 기본 반팔 물량을 늘리지 않고, 69,000원 이상 그래픽·기능 긴팔을 먼저 봅니다."],
    ["— Sportive × BRUSHED × Heavy 긴팔 1개를 새로 넣습니다", "— 중국 본발주에서 Sportive × BRUSHED × Heavy 긴팔을 먼저 봅니다"],
    ["— 이 차이는 긴팔·Jacquard에서 나왔으므로 그 조합에 모델을 둡니다", "— 이 차이는 긴팔·Jacquard에서 나왔으므로 본발주 때 그 조합을 먼저 봅니다"],
    ["— MLB는 라인별로 가격을 나눠 Oldmoney × Jacquard만 539~599위안, Sportive × BRUSHED 긴팔은 469위안, Wellness 긴팔은 399위안에 둡니다",
     "— 중국 정가는 본발주 때 라인별로 정합니다(26F 기준 Oldmoney × Jacquard 539~599위안, Sportive × BRUSHED 긴팔 469위안)"],
    ["— MLB 여성 Street 그래픽 티는 13개로 시험하고 판매로 확인합니다", "— 여성 Street 그래픽 티는 시장 추가 모델로 시험하고 판매로 확인합니다"],
    ["27F 여성 레이어드(헨리넥 2-in-1) 긴팔은 26F 3FTSB1564(한국 판매율 76.9%)의 후속을 주력으로 둡니다", f"{PLAN} 본발주 때 여성 레이어드(헨리넥 2-in-1) 긴팔은 26F 3FTSB1564(한국 판매율 76.9%)의 후속을 먼저 봅니다"],
    ["27F는 기능을 겉으로 드러내지 않는 BRUSHED·Waffle·Jacquard 질감 긴팔과 적갈색·짙은 초록 컬러를 시험합니다", f"{PLAN} 본발주 때 기능을 겉으로 드러내지 않는 BRUSHED·Waffle·Jacquard 질감 긴팔과 적갈색·짙은 초록 컬러를 검토합니다"],
    # 표기 · 패턴
    ["26F 62개 중 전체 평균 이상 팔린 22개(적중률 35.5%)에 전체 입고의 48.0%를 실었지만, 한국은 14개에 한국 입고의 41.0%만 실었습니다.",
     f"26F 모델 {hits['cy']['TTL']['n']}개에서 전체 평균 이상 팔린 모델 {hits['cy']['TTL']['hits']}개(적중률 {hits['cy']['TTL']['hit_rate']}%)에 전체 입고의 {hits['cy']['TTL']['hit_stor_share']}%를 실었지만, 한국은 평균 이상 팔린 모델 {hits['cy']['KOR']['hits']}개에 한국 입고의 {hits['cy']['KOR']['hit_stor_share']}%만 실었습니다."],
    ["RED TS 착장 게시물에는 classic t-shirt·슬림 라벨이 많았습니다", "RED 티셔츠 착장 게시물에는 Classic T-Shirt·슬림 라벨이 많았습니다"],
    ["Comfortable classic 티 티셔츠", "Comfortable Classic T-Shirt"],
    ["디자인 classic 티 비중은", "디자인 Classic T-Shirt 비중은"],
    [" 그래픽 티 티셔츠", " 그래픽 티셔츠"],
    ["27FW TS는", f"{PLAN} 티셔츠는"],
    ["라벨 기준 6개 중 0개에서", "라벨 기준 6개를 보면 0개에서"],
    # 시장 비교 표의 밑줄 라벨 이름(정적 글자) → 화면 표기
    ["<b>boat_neck<", "<b>Boat Neck<"],
    ["<b>color_block<", "<b>Color Block<"],
    ["<b>crew_neck<", "<b>Crew Neck<"],
    ["<b>graphic_print<", "<b>Graphic Print<"],
    ["<b>high_neck<", "<b>High Neck<"],
    ["<b>letters_numbers<", "<b>Letters Numbers<"],
    ["<b>off_the_shoulder<", "<b>Off The Shoulder<"],
    ["<b>plain_pattern<", "<b>Plain Pattern<"],
    ["<b>ribbed_knit<", "<b>Ribbed Knit<"],
    ["<b>round_neck<", "<b>Round Neck<"],
    ["<b>scoop_neck<", "<b>Scoop Neck<"],
    ["<b>short_length<", "<b>Short Length<"],
    ["<b>v_neck<", "<b>V Neck<"],
    ["<b>wrist_length<", "<b>Wrist Length<"],
    ["27F RAW 핏(FIT_INFO1)은 대문자", "27F RAW 핏 라벨은 대문자"],
    ["26F·27F 핏 이름을 맞췄습니다(원본은 FIT_RAW).", "26F·27F 핏 이름을 맞췄습니다."],
] + nopre_fix("티셔츠")
cut_note = dict(text=f"제외 후보는 없습니다. {S27} RAW 모델 가운데 판매율이 낮은 조합에만, 그것도 한국·중국 모두에서 걸리는 모델이 없어, 뺄 모델도 옮길 물량도 없습니다.", ev=CE("cut"))
decisions_extra = []

top1 = [dict(label="두 해 높은 조합", value=f"{f1(CV('ALL',MBL,'st'))}%", sub=f"{MBL} · {S25} 마감 {f1(CV('ALL',MBL,'ly_st'))}%")]
out = dict(stem=STEM, title="반팔 티셔츠", as_of=SN.sales_week, top1_label="그래픽·조직",
           top=top_new, rec=dict(intro=rec_intro, groups=rec_groups), headline=headline, color=color_blocks, col_rank=col_rank,
           p1=dict(intro=p1_intro, method=p1_method, singles=singles, combos=combos, effects=effects, cells_note=cells_note),
           p2=p2, p3=claims, p4=dict(intro=p4_intro, qty=p4_qty), p5=p5, gaps=gaps, rules=rules, counts=CNT, decisions_extra=decisions_extra,
           cut_note=cut_note, insight_so=insight_so, fw_fix=fw_fix)
finish(out, [headline, rec_intro, p1_intro, cells_note, p4_intro, p4_qty, top_color, cut_note, *top_new, *singles, *combos, *effects, *color_blocks, *col_rank, *p5,
             *[g[k] for g in rec_groups for k in ("why", "qty")]], p2)
print("claims", [(c["key"], c["grade"]) for c in claims])

"""12/21 새 판 MT(맨투맨) FW 원고 — ne_write_DJ.py 틀·출력 형식(ne_write_HD_FW.py와 같은 구조). 28S 원고(MT_28S)는 건드리지 않는다.
품목 사정(12/20 기준, 매주 다시 돌면 숫자는 자료에서 다시 읽음):
- 26F 모델 45개 · 25F 48개 · 27F RAW 42개. 27F 선발주는 한국·중국 모두 0pcs(선발주 모델 없음) → 물량은 모두 본발주 때.
- 두 해 확인 조합: 높음 Small & Medium Logo × Ra-Lv2(전체·중국), 낮음 Graphics × Round · Double Knit × Round · Big&Mega Logo × Round/French Terry.
  → RAW 42개 = 제외 후보 6 · 확대 후보 5(모두 Wellness) · 사양 변경 6(Ra-Lv3 → Ra-Lv2) · 유지(판단 보류) 6 · 근거 없음 19. 추천 36개.
- 시장 추가 5묶음 11개(Wellness 2 · Oldmoney 3 · Sportive 3 · Street(WOMEN'S) 1 · Street(UNISEX) 2).
- Oldmoney는 26F 판매율이 25F 같은 주보다 크게 낮은데 27F RAW 모델 수는 10개 → 16개로 늘어, Oldmoney 시장 추가는 PART 5 결정으로 둔다.
  NE_PACKS=<abs>/new/r79/override/packs python scripts/ne_write_MT_FW.py  →  analysis/new/MT.json
"""
import os
os.environ["NE_STEM"] = "MT"
from ne_write_fw_kit import *  # noqa: E402,F403

# ── 축 값 ─────────────────────────────────────────────────────────
LS4 = ("Sportive", "Wellness", "Oldmoney", "Street")
ls = {v: AXR("lifestyle", v) for v in LS4}
up_ls = [v for v in LS4 if ls[v]["ly_sw_st"] and ls[v]["cy_st"] > ls[v]["ly_sw_st"]]
dn_ls = [v for v in LS4 if ls[v]["ly_sw_st"] and ls[v]["cy_st"] < ls[v]["ly_sw_st"]]
fov, fso, fco = AXR("FIT_INFO1", "Over"), AXR("FIT_INFO1", "Semi Over"), AXR("FIT_INFO1", "Comfortable")
nhu, nhz, nco, nof = AXR("NECK_TYPE", "Half Zip Up"), AXR("NECK_TYPE", "Half Zip"), AXR("NECK_TYPE", "Collar"), AXR("NECK_TYPE", "Off Shoulder")
wft, wdk, wjq, wfl, wrb = (AXR("WEAVE", v) for v in ("French Terry", "Double Knit", "Jacquard", "Fleece", "Rib"))
sfa, swi = AXR("SLOT1_NM", "Fall"), AXR("SLOT1_NM", "Winter")
sbr = AXR("SLOT2_NM", "Brushed")
gsm, gbm, ggr, gml, gma = (AXR("GRAPHIC", v) for v in ("Small & Medium Logo", "Big&Mega Logo", "Graphics", "Monogram Big Lux", "Monogram Aop"))
pw_mid, pw_ml = AXR("PRDT_WEIGHT", "Mid"), AXR("PRDT_WEIGHT", "Mid Light")
pb57, pb89, pb1014, pb1519 = (AXR("PRICE_BAND", v) for v in ("5~7만", "8~9만", "10~14만", "15~19만"))
len_tba = AXV("LENGTH_NM", "TBA", "ny_n")
pb_tba = AXV("PRICE_BAND", "TBA", "ny_n")
HI = "Small & Medium Logo × Ra-Lv2"
GR, DR, BR_, BF = "Graphics × Round", "Double Knit × Round", "Big&Mega Logo × Round", "Big&Mega Logo × French Terry"
sso, sov, oco, wov = "Sportive × Semi Over", "Street × Over", "Oldmoney × Comfortable", "Wellness × Over"
HZ = "Half Zip Sweatshirt"
add_ls = lambda lsv: next(((i, a) for i, a in enumerate(ADDS) if a["lifestyle"] == lsv), (None, None))
io_, ao = add_ls("Oldmoney")
is_, as_ = add_ls("Sportive")
iu_, au = add_ls("Street(UNISEX)")
iw_, aw = add_ls("Wellness")
cut_ls = Counter(m["lifestyle"] for m in cut_m)

# ── PART 1 자사 판매 ─────────────────────────────────────────────
p1_intro = dict(text=f"{S26A} 맨투맨(MT) 판매율은 전체 {f1(st_now['ALL'])}%, 한국 {f1(st_now['KOR'])}%, 중국 {f1(st_now['CHN'])}%입니다. "
                     f"{SW} 판매율은 전체 {f1(st_sw['ALL'])}%, 한국 {f1(st_sw['KOR'])}%, 중국 {f1(st_sw['CHN'])}%였고, {S25} 마감 판매율은 전체 {f1(st_cl['ALL'])}%, 한국 {f1(st_cl['KOR'])}%, 중국 {f1(st_cl['CHN'])}%였습니다. "
                     f"{SW}와 비교하면 {S26} 판매량은 전체 {f1(abs(yoy['ALL']))}%, 한국 {f1(abs(yoy['KOR']))}%, 중국 {f1(abs(yoy['CHN']))}% {updown(yoy['ALL'])}습니다. "
                     f"{S26} 모델은 {O['n26']}개, {S25} 모델은 {O['n25']}개, {S27} RAW 모델은 {O['n27']}개이고, {BORD}가 있는 모델은 없습니다. "
                     f"라벨 판정에는 그래픽 종류, 제품 무게감, 조직, 텍스처(Ra), 넥 타입 {len(O['cols'])}개 칸을 썼고, 라이프스타일·핏·시즌감·가격대는 팩의 칸별 판매율을 {SW}와 나란히 봤습니다.",
                ev=now_ev + sw_ev + cl_ev + yoy_ev + [R("own.n26", f"{S26} MT 모델 수"), R("own.n25", f"{S25} MT 모델 수"), R("own.n27", f"{S27} RAW 모델 수"), E(len(O["cols"]), "라벨 판정 칸 수", "calc.own.cols")])
p1_method = dict(text=f"{S26}는 아직 판매 중이라 마감 판매율과 바로 비교하지 않습니다. 라벨값 하나는 {S26} 지금 판매율이 같은 지역 {S26} 평균과 5%p 이상 차이 나고, 해당 모델이 3개 이상이며, 입고량 1위 모델을 빼도 같은 쪽일 때만 높거나 낮다고 판단했습니다. "
                      f"{S25} 마감 판매율도 {S25} 평균과 비교해 같은 쪽이면 '확실', 반대쪽이면 '엇갈림', {S25} 모델이 모자라면 '{S26}만'으로 적었습니다. "
                      f"라이프스타일·핏·시즌감처럼 팩에 {SW} 판매율이 있는 칸은 {S26} 지금 판매율을 {SW} 판매율과 직접 비교했습니다.",
                 ev=[], nocheck=True)

singles = [
    dict(tag=f"라이프스타일 · {SW} 대비", text=f"라이프스타일별 {S26A} 판매율은 Sportive {f1(ls['Sportive']['cy_st'])}%({SW} {f1(ls['Sportive']['ly_sw_st'])}%), Wellness {f1(ls['Wellness']['cy_st'])}%({f1(ls['Wellness']['ly_sw_st'])}%), "
                                                 f"Oldmoney {f1(ls['Oldmoney']['cy_st'])}%({f1(ls['Oldmoney']['ly_sw_st'])}%), Street {f1(ls['Street']['cy_st'])}%({f1(ls['Street']['ly_sw_st'])}%)입니다. "
                                                 + (f"{SW}보다 판매율이 높은 라이프스타일은 {'·'.join(up_ls)}이고, 낮은 라이프스타일은 {'·'.join(dn_ls)}입니다. " if up_ls and dn_ls else "")
                                                 + f"Oldmoney 판매율은 {SW}보다 {gap_pp(ls['Oldmoney']['cy_st'], ls['Oldmoney']['ly_sw_st'])}%p 낮아 가장 크게 내렸는데, {S27} RAW의 Oldmoney 모델 수는 {S26} {ls['Oldmoney']['cy_n']}개에서 {ls['Oldmoney']['ny_n']}개로 늘었습니다. "
                                                 f"판매율이 가장 높은 Sportive는 {ls['Sportive']['cy_n']}개에서 {ls['Sportive']['ny_n']}개로, Street는 {ls['Street']['cy_n']}개에서 {ls['Street']['ny_n']}개로 줄었습니다.",
         ev=[x for v in LS4 for x in AXE("lifestyle", v, "cy_st", "ly_sw_st", "cy_n", "ny_n")] +
            [E(round(abs(ls["Oldmoney"]["cy_st"] - ls["Oldmoney"]["ly_sw_st"]), 1), f"Oldmoney {S26}와 {SW} 판매율 차이(%p)", "계산: axes lifestyle Oldmoney cy_st - ly_sw_st")]),
    dict(tag="지역 · 한국 Oldmoney·Wellness 하락", text=f"한국 판매율은 Oldmoney {f1(ls['Oldmoney']['kor_st'])}%({SW} {f1(ls['Oldmoney']['kor_ly_sw_st'])}%), Wellness {f1(ls['Wellness']['kor_st'])}%({f1(ls['Wellness']['kor_ly_sw_st'])}%)로 크게 내렸습니다. "
                                                      f"중국 판매율은 Sportive {f1(ls['Sportive']['chn_st'])}%({SW} {f1(ls['Sportive']['chn_ly_sw_st'])}%), Wellness {f1(ls['Wellness']['chn_st'])}%({f1(ls['Wellness']['chn_ly_sw_st'])}%)로 {SW}보다 높았습니다. "
                                                      f"같은 라이프스타일이라도 한국과 중국의 방향이 달랐습니다.",
         ev=AXE("lifestyle", "Oldmoney", "kor_st", "kor_ly_sw_st") + AXE("lifestyle", "Wellness", "kor_st", "kor_ly_sw_st", "chn_st", "chn_ly_sw_st") + AXE("lifestyle", "Sportive", "chn_st", "chn_ly_sw_st")),
    dict(tag="핏 · Semi Over 높음", text=f"핏별 {S26A} 판매율은 Semi Over 모델 {fso['cy_n']}개가 {f1(fso['cy_st'])}%로 가장 높고, Comfortable 모델 {fco['cy_n']}개가 {f1(fco['cy_st'])}%, Over 모델 {fov['cy_n']}개가 {f1(fov['cy_st'])}%({SW} {f1(fov['ly_sw_st'])}%)입니다. "
                                        f"Over는 {S26} 맨투맨 판매 수량의 {f1(fov['cy_sale_pct'])}%를 차지했지만 판매율은 Semi Over보다 {gap_pp(fso['cy_st'], fov['cy_st'])}%p 낮았습니다. "
                                        f"{S27} RAW는 Semi Over 모델 {fso['ny_n']}개, Comfortable {fco['ny_n']}개, Over {fov['ny_n']}개로 Semi Over 중심으로 바뀌었습니다.",
         ev=AXE("FIT_INFO1", "Semi Over", "cy_n", "cy_st", "ny_n") + AXE("FIT_INFO1", "Comfortable", "cy_n", "cy_st", "ny_n") + AXE("FIT_INFO1", "Over", "cy_n", "cy_st", "ly_sw_st", "cy_sale_pct", "ny_n") +
            [E(round(abs(fso["cy_st"] - fov["cy_st"]), 1), "Semi Over와 Over 판매율 차이(%p)", "계산: axes FIT_INFO1 Semi Over.cy_st - Over.cy_st")]),
    dict(tag="그래픽 종류 · 큰 로고·그래픽 두 해 낮음", text=f"그래픽 종류별 {S26A} 판매율은 Small & Medium Logo 모델 {gsm['cy_n']}개가 {f1(gsm['cy_st'])}%({SW} {f1(gsm['ly_sw_st'])}%), Monogram Big Lux 모델 {gml['cy_n']}개가 {f1(gml['cy_st'])}%, "
                                                         f"Big&Mega Logo 모델 {gbm['cy_n']}개가 {f1(gbm['cy_st'])}%, Graphics 모델 {ggr['cy_n']}개가 {f1(ggr['cy_st'])}%입니다. "
                                                         f"Big&Mega Logo는 {S25} 마감에서도 {f1(SV('GRAPHIC','Big&Mega Logo','ALL','ly_st'))}%로 {S25} 평균보다 낮아 '확실'히 낮은 라벨값입니다. "
                                                         f"{S27} RAW에는 Small & Medium Logo 모델이 {gsm['ny_n']}개로 가장 많고, Big&Mega Logo는 {gbm['ny_n']}개, Graphics는 {ggr['ny_n']}개입니다.",
         ev=AXE("GRAPHIC", "Small & Medium Logo", "cy_n", "cy_st", "ly_sw_st", "ny_n") + AXE("GRAPHIC", "Monogram Big Lux", "cy_n", "cy_st") + AXE("GRAPHIC", "Big&Mega Logo", "cy_n", "cy_st", "ny_n") +
            AXE("GRAPHIC", "Graphics", "cy_n", "cy_st", "ny_n") + [SR("GRAPHIC", "Big&Mega Logo", "ALL", "ly_st", f"{S25} 마감 판매율")]),
    dict(tag="넥 타입 · 조직", text=f"넥 타입 Half Zip Up 모델 {nhu['cy_n']}개의 {S26A} 판매율은 {f1(nhu['cy_st'])}%({SW} {f1(nhu['ly_sw_st'])}%)였고, Off Shoulder 모델 {nof['cy_n']}개는 {f1(nof['cy_st'])}%였습니다. "
                                    f"조직은 Jacquard 모델 {wjq['cy_n']}개가 {f1(wjq['cy_st'])}%(중국 {f1(wjq['chn_st'])}%), French Terry 모델 {wft['cy_n']}개가 {f1(wft['cy_st'])}%, Double Knit 모델 {wdk['cy_n']}개가 {f1(wdk['cy_st'])}%, Fleece 모델 {wfl['cy_n']}개가 {f1(wfl['cy_st'])}%였습니다. "
                                    f"{S27} RAW에는 넥 표기가 Half Zip인 반집업 모델 {nhz['ny_n']}개, Collar 모델 {nco['ny_n']}개가 있고, {S26}에 없던 Rib 조직 모델이 {wrb['ny_n']}개 들어왔습니다.",
         ev=AXE("NECK_TYPE", "Half Zip Up", "cy_n", "cy_st", "ly_sw_st") + AXE("NECK_TYPE", "Off Shoulder", "cy_n", "cy_st") + AXE("WEAVE", "Jacquard", "cy_n", "cy_st", "chn_st") +
            AXE("WEAVE", "French Terry", "cy_n", "cy_st") + AXE("WEAVE", "Double Knit", "cy_n", "cy_st") + AXE("WEAVE", "Fleece", "cy_n", "cy_st") +
            AXE("NECK_TYPE", "Half Zip", "ny_n") + AXE("NECK_TYPE", "Collar", "ny_n") + AXE("WEAVE", "Rib", "ny_n")),
    dict(tag=f"시즌감 · 기모 · {SW} 대비", text=f"시즌감 Winter 모델 {swi['cy_n']}개의 {S26A} 판매율은 {f1(swi['cy_st'])}%({SW} {f1(swi['ly_sw_st'])}%)로 Fall 모델 {sfa['cy_n']}개의 {f1(sfa['cy_st'])}%와 비슷합니다. "
                                                f"{S25} 마감 판매율은 Winter {f1(swi['ly_cl_st'])}%, Fall {f1(sfa['ly_cl_st'])}%로 Winter가 더 높았습니다. 중국 Brushed(기모) 모델 {sbr['chn_n']}개의 판매율은 {f1(sbr['chn_st'])}%로 중국 평균 {f1(st_now['CHN'])}%보다 높고, "
                                                f"한국 Brushed 모델은 {f1(sbr['kor_st'])}%로 한국 평균보다 낮습니다. {S27} RAW에는 Winter 모델 {swi['ny_n']}개가 있습니다.",
         ev=AXE("SLOT1_NM", "Winter", "cy_n", "cy_st", "ly_sw_st", "ly_cl_st", "ny_n") + AXE("SLOT1_NM", "Fall", "cy_n", "cy_st", "ly_cl_st") + AXE("SLOT2_NM", "Brushed", "chn_n", "chn_st", "kor_st") + [now_ev[2]]),
    dict(tag="가격대", text=f"가격대별 {S26A} 판매율은 15~19만 원 모델 {pb1519['cy_n']}개가 {f1(pb1519['cy_st'])}%, 8~9만 원 모델 {pb89['cy_n']}개가 {f1(pb89['cy_st'])}%(중국 {f1(pb89['chn_st'])}%), "
                              f"10~14만 원 모델 {pb1014['cy_n']}개가 {f1(pb1014['cy_st'])}%였습니다. 5~7만 원 모델은 {pb57['cy_n']}개뿐인데 판매율이 {f1(pb57['cy_st'])}%였습니다. "
                              f"15~19만 원 모델은 Jacquard 모델이라 가격과 소재의 영향이 섞여 있습니다. {S27} RAW 모델 {CNT['n27']}개는 가격대가 {pb_tba}개 TBA입니다.",
         ev=AXE("PRICE_BAND", "15~19만", "cy_n", "cy_st") + AXE("PRICE_BAND", "8~9만", "cy_n", "cy_st", "chn_st") + AXE("PRICE_BAND", "10~14만", "cy_n", "cy_st") + AXE("PRICE_BAND", "5~7만", "cy_n", "cy_st") +
            CE("n27") + [AX("PRICE_BAND", "TBA", "ny_n")]),
    dict(tag="제품 무게감 · 엇갈림", text=f"제품 무게감 Mid Light 모델 {pw_ml['cy_n']}개의 {S26A} 판매율은 {f1(pw_ml['cy_st'])}%로 Mid 모델 {pw_mid['cy_n']}개의 {f1(pw_mid['cy_st'])}%보다 낮았지만, {S25} 마감 판매율은 {f1(pw_ml['ly_cl_st'])}%로 높았습니다. "
                                          f"두 해 결과가 반대라 '엇갈림'으로 봅니다. {S27} RAW에는 Mid Light 모델이 {pw_ml['ny_n']}개 있습니다.",
         ev=AXE("PRDT_WEIGHT", "Mid Light", "cy_n", "cy_st", "ly_cl_st", "ny_n") + AXE("PRDT_WEIGHT", "Mid", "cy_n", "cy_st")),
]

combos = [
    dict(tag="두 해 높음 · 전체·중국", text=f"두 해 모두 판매율이 높게 확인된 조합은 {HI} 하나입니다. 이 조합 모델 {CV('ALL',HI,'n')}개의 판매율은 {S26A} {f1(CV('ALL',HI,'st'))}%, {S25} 마감 {f1(CV('ALL',HI,'ly_st'))}%였고, "
                                         f"중국에서는 {f1(CV('CHN',HI,'st'))}%로 중국 평균 {f1(st_now['CHN'])}%보다 높았습니다. 입고가 가장 많은 모델을 빼도 {f1(CV('ALL',HI,'ex_top_st'))}%입니다. "
                                         f"{S27} RAW에는 이 조합 모델이 {CV('ALL',HI,'ny_n')}개 있고, 모두 Wellness 여성 모델입니다.",
         ev=[CR("ALL", HI, "n", f"{S26} 모델 수"), CR("ALL", HI, "st", f"{S26} 판매율"), CR("ALL", HI, "ly_st", f"{S25} 마감 판매율"), CR("CHN", HI, "st", f"{S26} 판매율"), now_ev[2],
             CR("ALL", HI, "ex_top_st", "입고 1위 뺀 판매율"), CR("ALL", HI, "ny_n", f"{S27} RAW 모델 수")]),
    dict(tag="두 해 낮음 · 그래픽·큰 로고", text=f"두 해 모두 판매율이 낮게 확인된 조합은 {GR}({S26} {f1(CV('ALL',GR,'st'))}%, {S25} 마감 {f1(CV('ALL',GR,'ly_st'))}%), "
                                              f"{BR_}({f1(CV('ALL',BR_,'st'))}%, {f1(CV('ALL',BR_,'ly_st'))}%), {BF}({f1(CV('ALL',BF,'st'))}%, {f1(CV('ALL',BF,'ly_st'))}%)입니다. "
                                              f"한국에서도 {BR_} 모델 {CV('KOR',BR_,'n')}개의 판매율이 {f1(CV('KOR',BR_,'st'))}%로 한국 평균 {f1(st_now['KOR'])}%보다 낮았습니다. "
                                              f"{S27} RAW에는 {GR} 모델 {CV('ALL',GR,'ny_n')}개, {BR_} 모델 {CV('ALL',BR_,'ny_n')}개가 있습니다.",
         ev=[CR("ALL", GR, "st", f"{S26} 판매율"), CR("ALL", GR, "ly_st", f"{S25} 마감 판매율"), CR("ALL", BR_, "st", f"{S26} 판매율"), CR("ALL", BR_, "ly_st", f"{S25} 마감 판매율"),
             CR("ALL", BF, "st", f"{S26} 판매율"), CR("ALL", BF, "ly_st", f"{S25} 마감 판매율"), CR("KOR", BR_, "n", f"{S26} 모델 수"), CR("KOR", BR_, "st", f"{S26} 판매율"), now_ev[1],
             CR("ALL", GR, "ny_n", f"{S27} RAW 모델 수"), CR("ALL", BR_, "ny_n", f"{S27} RAW 모델 수")]),
    dict(tag="두 해 낮음 · Double Knit × Round", text=f"{DR} 모델 {CV('ALL',DR,'n')}개의 {S26} 판매율은 {f1(CV('ALL',DR,'st'))}%, {S25} 마감은 {f1(CV('ALL',DR,'ly_st'))}%로 두 해 모두 평균보다 낮았습니다. "
                                                   f"{S27} RAW에는 이 조합 모델이 {CV('ALL',DR,'ny_n')}개 있습니다.",
         ev=[CR("ALL", DR, "n", f"{S26} 모델 수"), CR("ALL", DR, "st", f"{S26} 판매율"), CR("ALL", DR, "ly_st", f"{S25} 마감 판매율"), CR("ALL", DR, "ny_n", f"{S27} RAW 모델 수")]),
]


def eff_ev(reg, name):
    i, f = combo(reg, name)
    return {"ref": f"calc.own.combos.{reg}.{i}.effect", "value": f["effect"], "label": f"{name} · 조합 효과(%p, 음수이면 예상보다 낮음)", "abs": True}


effects = [
    dict(tag="함께 쓰면 따로 볼 때보다 더 낮음", text=f"{DR} 모델 {CV('ALL',DR,'n')}개의 {S26} 판매율 {f1(CV('ALL',DR,'st'))}%는 두 값을 따로 본 차이를 더해 예상한 {f1(CV('ALL',DR,'expect'))}%보다 {f1(abs(CV('ALL',DR,'effect')))}%p 낮았습니다. "
                                              "Double Knit 조직과 Round 넥은 따로 보면 평균과 비슷했지만, 함께 쓴 모델은 덜 팔렸습니다.",
         ev=[CR("ALL", DR, "n", f"{S26} 모델 수"), CR("ALL", DR, "st", f"{S26} 판매율"), CR("ALL", DR, "expect", "단독 값으로 예상한 판매율"), eff_ev("ALL", DR)]),
    dict(tag="함께 쓰면 따로 볼 때보다 더 높음", text=f"중국 {HI} 모델 {CV('CHN',HI,'n')}개의 {S26} 판매율 {f1(CV('CHN',HI,'st'))}%는 예상한 {f1(CV('CHN',HI,'expect'))}%보다 {f1(abs(CV('CHN',HI,'effect')))}%p 높았습니다. "
                                              "작은 로고와 매끈한 텍스처를 함께 쓴 모델이 중국에서 더 많이 팔렸습니다.",
         ev=[CR("CHN", HI, "n", f"{S26} 모델 수"), CR("CHN", HI, "st", f"{S26} 판매율"), CR("CHN", HI, "expect", "단독 값으로 예상한 판매율"), eff_ev("CHN", HI)]),
]
cells_note = dict(text=f"라이프스타일 × 핏 칸에서는 {sso} 모델 {CELLS[sso]['n']}개의 {S26} 판매율이 {f1(CELLS[sso]['st']['ALL'])}%로 가장 높았고, {S27} RAW에는 이 칸 모델이 {CELLS[sso]['ny_n']}개 있습니다. "
                       f"{sov} 모델 {CELLS[sov]['n']}개는 {f1(CELLS[sov]['st']['ALL'])}%였고 {S27} RAW에서는 {CELLS[sov]['ny_n']}개로 줄었습니다. "
                       f"{wov} 모델 {CELLS[wov]['n']}개는 {f1(CELLS[wov]['st']['ALL'])}%로 가장 낮았고, {S27} RAW에는 이 칸 모델이 없습니다.",
                  ev=[CEL(sso, "n", f"{S26} 모델 수"), CEL(sso, "st", f"{S26} 판매율"), CEL(sso, "ny_n", f"{S27} RAW 모델 수"), CEL(sov, "n", f"{S26} 모델 수"), CEL(sov, "st", f"{S26} 판매율"),
                      CEL(sov, "ny_n", f"{S27} RAW 모델 수"), CEL(wov, "n", f"{S26} 모델 수"), CEL(wov, "st", f"{S26} 판매율")])

# ── PART 2 시장 ──────────────────────────────────────────────────
p2 = [
    dict(src="티몰", title="티몰 맨투맨은 기모·긴팔 상품의 상품당 판매량이 많았고, 그래픽·여유 핏 상품은 적었습니다",
         saw=f"丰潮 API로 {S26} 판매 기간({md(SN.tmall_win[0])}~{md(SN.tmall_win[1])}) 티몰 맨투맨 신상 판매량 상위 {n0(tm['n'])}개(MLB 제외)를 상품명 키워드로 나눴습니다. "
             f"상품당 판매량을 전체 평균 100으로 놓으면 기모(加绒) {tk('기모')['per_vs_all']}, 긴팔(长袖) {tk('Long')['per_vs_all']}, 슬림(修身) {tk('Slim')['per_vs_all']}, 여유 핏(宽松) {tk('Over')['per_vs_all']}, "
             f"그래픽(印花·字母) {tk('그래픽')['per_vs_all']}, 크롭(短款) {tk('크롭')['per_vs_all']}, 조직(华夫·罗纹) {tk('조직')['per_vs_all']}이었습니다. 상품 수로는 기모 상품이 {f1(tk('기모')['n_pct'])}%, 여유 핏 상품이 {f1(tk('Over')['n_pct'])}%, 그래픽 상품이 {f1(tk('그래픽')['n_pct'])}%였습니다.",
         compare=f"기모 상품의 상품당 판매량이 많은 결과는 MLB {S26} 중국 Brushed 모델의 판매율이 중국 평균보다 높은 결과와 같습니다. "
                 f"그래픽 상품의 상품당 판매량이 평균의 절반 아래인 결과도 MLB {S26} Graphics 모델의 판매율이 낮은 결과와 같습니다.",
         use=f"{PLAN} 중국 본발주는 Brushed 기모 모델부터 보고, Graphics 그래픽 모델은 늘리지 않습니다.",
         ev=[R("market.tmall.n", "티몰 상품 수"), E(100, "상품당 판매량 기준값(전체 평균)", "정의")] +
            [TE(k, "per_vs_all", "상품당 판매량(전체 평균 100)") for k in ("기모", "Long", "Slim", "Over", "그래픽", "크롭", "조직")] +
            [TE("기모", "n_pct", "상품 수 비중(%)"), TE("Over", "n_pct", "상품 수 비중(%)"), TE("그래픽", "n_pct", "상품 수 비중(%)")],
         verdict={"기모": "같음", "그래픽": "같음", "Semi Over": "다름"}),
    dict(src="무신사", title="무신사 맨투맨 랭킹은 Crewneck이 절반이었고, Half Zip이 그다음이었습니다",
         saw=f"무신사 맨투맨 랭킹 상품 {mu['n']}개({md(mu['period'][0])}~{md(mu['period'][1])}) 중 디자인 라벨이 Crewneck Sweatshirt인 상품은 {f1(D_['Crewneck Sweatshirt']['pct'])}%, Half Zip Sweatshirt는 {f1(D_[HZ]['pct'])}%였고, "
             f"{f1(D_['미분류']['pct'])}%는 디자인 라벨이 붙지 않았습니다. Crewneck 가격 가운데값은 {n0(D_['Crewneck Sweatshirt']['price_med'])}원입니다. "
             f"상품명 키워드로는 그래픽·로고·레터링이 {mk_('그래픽')}개로 가장 많았고, 기모가 {mk_('기모')}개, 워싱이 {mk_('워싱')}개, 와플·립 조직이 {mk_('조직')}개, 크롭이 {mk_('크롭')}개였습니다.",
         compare=f"Half Zip 상품이 랭킹에 꾸준히 있는 결과는 MLB {S27} RAW에 반집업 모델이 {nhz['ny_n']}개 들어온 방향과 같습니다. "
                 f"그래픽 상품명이 가장 많은 결과는 MLB {S26} Graphics·Big&Mega Logo 모델의 판매율이 낮은 결과와 다릅니다.",
         use=f"{PLAN} 한국 반집업 모델은 {S27} RAW대로 유지하고, 한국 정가는 바꾸지 않습니다.",
         ev=[R("market.musinsa.n", "무신사 랭킹 상품 수"), R("market.musinsa.design.Crewneck Sweatshirt.pct", "Crewneck 비중(%)"), R(f"market.musinsa.design.{HZ}.pct", "Half Zip 비중(%)"),
             R("market.musinsa.design.미분류.pct", "디자인 라벨 없음 비중(%)"), R("market.musinsa.design.Crewneck Sweatshirt.price_med", "Crewneck 가격 가운데값(원)")] +
            [MKE(k, f"{k} 상품 수") for k in ("그래픽", "기모", "워싱", "조직", "크롭")] + AXE("NECK_TYPE", "Half Zip", "ny_n"),
         verdict={"반집업": "같음", "그래픽": "다름", "기모": "같음", "grey": "다름"}),
    dict(src="무신사 후기", title="무신사 후기는 핏·사이즈 이야기가 절반을 넘었고, 평점은 마감·품질이 가장 낮았습니다",
         saw=f"무신사 경쟁 상품 후기 {n0(mu['n_reviews'])}건 중 핏·사이즈를 말한 후기가 {f1(rv['핏·사이즈']['mention_pct'])}%로 가장 많았고, 색상이 {f1(rv['색상']['mention_pct'])}%, 촉감·소재가 {f1(rv['촉감·소재']['mention_pct'])}%, "
             f"두께·계절감이 {f1(rv['두께·계절감']['mention_pct'])}%였습니다. 평점이 가장 낮은 주제는 {low_t['theme']}({low_t['avg_grade']:.2f}점)이었습니다.",
         compare=f"핏·사이즈 후기가 가장 많은 결과는 MLB {S26} Semi Over 모델의 판매율이 Over보다 높은 결과와 함께, 핏이 맨투맨 구매를 가르는 기준이라는 뜻입니다.",
         use=f"{PLAN} 품평에서 Semi Over·Comfortable 모델의 사이즈 편차와 봉제 마감을 확인합니다.",
         ev=[R("market.musinsa.n_reviews", "후기 수")] + [E(rv[k]["mention_pct"], f"{k} 언급 비중(%)", "calc.market.musinsa.reviews") for k in ("핏·사이즈", "색상", "촉감·소재", "두께·계절감")] +
            [E(low_t["avg_grade"], f"{low_t['theme']} 평균 평점", "calc.market.musinsa.reviews")],
         verdict={"Semi Over": "같음"}),
    dict(src="경쟁사", title="경쟁사 맨투맨은 여유 핏이 8할이었고, Mock-Neck 디자인이 MLB에는 없었습니다",
         saw=f"경쟁 브랜드 {br['n_brand']}개의 맨투맨 상품 {n0(br['n'])}개에서 핏은 여유(세미오버 이상) {f1(GM('fit','여유(세미오버+)','경쟁사'))}%, 레귤러 {f1(GM('fit','레귤러','경쟁사'))}%였습니다. "
             f"기장은 숏 {f1(GM('len','숏(엉덩이)','경쟁사'))}%, 크롭 {f1(GM('len','크롭(허리선)','경쟁사'))}%였고, 디자인은 Crewneck Sweatshirt {f1(GM('design','Crewneck Sweatshirt','경쟁사'))}%, Mock-Neck Sweatshirt {f1(GM('design','Mock-Neck Sweatshirt','경쟁사'))}%, "
             f"Half Zip Sweatshirt {f1(GM('design',HZ,'경쟁사'))}%였습니다. 상품명에 그래픽·로고가 들어간 상품은 전체 {f1(bk('그래픽')['pct'])}%였고, "
             f"Wellness 상품 {br['by_lifestyle']['Wellness']['n']}개 중에서는 {f1(br['by_lifestyle']['Wellness']['graphic_pct'])}%였습니다.",
         compare=f"MLB {PLAN} 기본 구성(RAW 모델)은 여유 핏이 {f1(GA['fit']['여유(세미오버+)']['mlb28'])}%로 경쟁사보다 조금 적고, Mock-Neck 디자인은 {f1(GA['design']['Mock-Neck Sweatshirt']['mlb28'])}%입니다. "
                 f"Wellness 경쟁 상품에 그래픽이 거의 없는 결과는 MLB {S26} Graphics 모델의 판매율이 낮은 결과와 같은 쪽입니다. 경쟁사 카탈로그는 시즌을 나누지 않은 지금 판매 상품입니다.",
         use=f"{PLAN} 시장 추가 모델은 Mock-Neck·Half Zip 디자인과 레귤러 핏을 라이프스타일별로 넣어 시험합니다.",
         ev=[R("market.brands.n_brand", "경쟁 브랜드 수"), R("market.brands.n", "경쟁사 상품 수"), GE("fit", "여유(세미오버+)", "경쟁사", "경쟁사 여유 핏 비중(%)"), GE("fit", "레귤러", "경쟁사", "경쟁사 레귤러 핏 비중(%)"),
             GE("len", "숏(엉덩이)", "경쟁사", "경쟁사 숏 기장 비중(%)"), GE("len", "크롭(허리선)", "경쟁사", "경쟁사 크롭 기장 비중(%)"), GE("design", "Crewneck Sweatshirt", "경쟁사", "경쟁사 Crewneck 비중(%)"),
             GE("design", "Mock-Neck Sweatshirt", "경쟁사", "경쟁사 Mock-Neck 비중(%)"), GE("design", HZ, "경쟁사", "경쟁사 Half Zip 비중(%)"), BKE("그래픽", "그래픽 상품명"),
             R("market.brands.by_lifestyle.Wellness.n", "경쟁사 Wellness 상품 수"), R("market.brands.by_lifestyle.Wellness.graphic_pct", "경쟁사 Wellness 그래픽 비중(%)"),
             G28("fit", "여유(세미오버+)", f"MLB {PLAN} 여유 핏 비중(%)"), G28("design", "Mock-Neck Sweatshirt", f"MLB {PLAN} Mock-Neck 비중(%)")],
         verdict={"그래픽": "같음", "Semi Over": "같음", "반집업": "다름", "grey": "다름"}),
    dict(src="인스타", title="인스타 맨투맨 착장은 거의 모두 여유 핏이었고, Half Zip이 5분의 1이었습니다",
         saw=f"인스타 {S26} 기간({md(iwin[0])}부터) 맨투맨 게시물 {ig['season_posts']}건(계정 {ig['accounts']}개) 중 핏 라벨이 붙은 {ig['fit']['labeled_posts']}건에서 여유(세미오버 이상) 핏은 {f1(ig['fit']['dist']['여유(세미오버+)'])}%, "
             f"슬림은 {f1(ig['fit']['dist']['슬림'])}%였습니다. 디자인은 Crewneck Sweatshirt {f1(ig['design']['dist']['Crewneck Sweatshirt'])}%, Half Zip Sweatshirt {f1(ig['design']['dist'][HZ])}%, "
             f"Mock-Neck Sweatshirt {f1(ig['design']['dist']['Mock-Neck Sweatshirt'])}%였습니다. 기장 라벨은 {ig['len']['labeled_posts']}건뿐이라 기장 비중은 쓰지 않았습니다. "
             f"컬러는 grey {f1(MKC['insta']['season']['dist']['grey'])}%, navy {f1(MKC['insta']['season']['dist']['navy'])}%가 많았습니다.",
         compare=f"여유 핏 착장이 대부분인 결과는 MLB {S26} Semi Over 모델의 판매율이 가장 높은 결과와 같습니다. Half Zip 비중은 MLB {PLAN} 기본 구성의 Half Zip 비중 {f1(GA['design'][HZ]['mlb28'])}%와 비슷합니다. "
                 "grey 비중이 가장 큰 결과는 MLB grey 판매율이 두 지역 모두 낮은 결과와 다릅니다.",
         use=f"{S27} RAW의 Semi Over 모델 {fso['ny_n']}개와 반집업 모델 {nhz['ny_n']}개는 유지합니다.",
         ev=[R("market.insta.season_posts", "인스타 시즌 게시물 수"), R("market.insta.accounts", "인스타 계정 수"), R("market.insta.fit.labeled_posts", "핏 라벨 게시물 수"),
             R("market.insta.fit.dist.여유(세미오버+)", "여유 핏 비중(%)"), R("market.insta.fit.dist.슬림", "슬림 핏 비중(%)"), R("market.insta.design.dist.Crewneck Sweatshirt", "Crewneck 비중(%)"),
             R(f"market.insta.design.dist.{HZ}", "Half Zip 비중(%)"), R("market.insta.design.dist.Mock-Neck Sweatshirt", "Mock-Neck 비중(%)"), R("market.insta.len.labeled_posts", "기장 라벨 게시물 수"),
             R("color.market.insta.season.dist.grey", "인스타 grey 비중(%)"), R("color.market.insta.season.dist.navy", "인스타 navy 비중(%)"), G28("design", HZ, f"MLB {PLAN} Half Zip 비중(%)")] +
            AXE("FIT_INFO1", "Semi Over", "ny_n") + AXE("NECK_TYPE", "Half Zip", "ny_n"),
         verdict={"Semi Over": "같음", "반집업": "같음", "grey": "다름"}),
    dict(src="RED", title="RED 맨투맨 착장은 여유 핏 숏 기장이 대부분이었고, grey가 3분의 1이었습니다",
         saw=f"샤오홍슈(RED) {S26} 기간 맨투맨 게시물 {rd['posts']}건(작성자 {rd['authors']}명, {md(rd['period'][0])}~{md(rd['period'][1])})에서 핏은 여유(세미오버 이상) {f1(rd['fit']['dist']['여유(세미오버+)'])}%, 레귤러 {f1(rd['fit']['dist']['레귤러'])}%였고, "
             f"기장은 숏 {f1(rd['len']['dist']['숏(엉덩이)'])}%, 크롭 {f1(rd['len']['dist']['크롭(허리선)'])}%였습니다. 디자인은 Half Zip Sweatshirt가 {f1(GM('design',HZ,'RED'))}%였습니다. "
             f"컬러는 grey {f1(rd['color']['dist']['grey'])}%, black {f1(rd['color']['dist']['black'])}%, navy {f1(rd['color']['dist']['navy'])}%, white {f1(rd['color']['dist']['white'])}% 순이었고, 소재는 저지 {f1(rd['mat']['dist']['jersey'])}%였습니다.",
         compare=f"RED의 grey 비중은 MLB {S26} 중국 판매에서 grey가 차지한 {f1(FV('CHN','grey','sale_pct'))}%보다 훨씬 큽니다. 그런데 중국 grey 컬러 단위 {FV('CHN','grey','n')}개의 판매율은 {f1(FV('CHN','grey','st'))}%로 중국 평균보다 낮았습니다. "
                 f"Half Zip 비중은 MLB {PLAN} 기본 구성과 비슷합니다.",
         use=f"{PLAN} 중국 본발주에서 grey 컬러를 늘리지 않고, 반집업 모델은 {S27} RAW대로 둡니다.",
         ev=[R("market.red.season.posts", "RED 게시물 수"), R("market.red.season.authors", "RED 작성자 수"), R("market.red.season.fit.dist.여유(세미오버+)", "RED 여유 핏 비중(%)"),
             R("market.red.season.fit.dist.레귤러", "RED 레귤러 핏 비중(%)"), R("market.red.season.len.dist.숏(엉덩이)", "RED 숏 기장 비중(%)"), R("market.red.season.len.dist.크롭(허리선)", "RED 크롭 기장 비중(%)"),
             GE("design", HZ, "RED", "RED Half Zip 비중(%)")] + [R(f"market.red.season.color.dist.{k}", f"RED {k} 비중(%)") for k in ("grey", "black", "navy", "white")] +
            [R("market.red.season.mat.dist.jersey", "RED 저지 비중(%)"), FR("CHN", "grey", "sale_pct", f"{S26} 판매 비중(%)"), FR("CHN", "grey", "n", f"{S26} 컬러 단위 수"), FR("CHN", "grey", "st", f"{S26} 판매율")],
         verdict={"Semi Over": "같음", "반집업": "같음", "grey": "다름"}),
    dict(src="중국 VOC", title="중국 매장 칭찬은 부드러운 촉감이 가장 많았고, 불만은 '디자인이 새롭지 않다'가 가장 많았습니다",
         saw=f"MLB 중국 매장 조사 응답 {n0(vc['n_resp'])}건(맨투맨 {vc['n_styles']}개 스타일, 매장 {vc['n_shops']}곳)에서 칭찬은 '촉감이 부드럽고 편하다(手感柔软舒适)'가 {posev('面料与做工', 0)}건, "
             f"'색이 무난하다(颜色百搭耐看)'가 {posev('配色', 0)}건, '두께가 알맞다(厚薄适中)'가 {posev('保暖', 0)}건이었습니다. 불만은 '디자인이 예년·경쟁사와 비슷하다(款式缺新意)'가 {negev('设计辨识度', 0)}건, "
             f"'체형을 탄다(挑身材)'가 {negev('版型', 0)}건, '기장이 맞지 않는다(长度不合适)'가 {negev('衣长', 0)}건, '사이즈·품이 맞지 않는다(尺码/围度不合适)'가 {negev('版型', 1)}건이었습니다.",
         compare=f"'디자인이 새롭지 않다' 불만이 가장 많은 결과는 MLB {S26} Big&Mega Logo·Graphics 모델의 판매율이 두 해 모두 낮은 결과와 같은 쪽입니다.",
         use=f"{PLAN} 중국 본발주에서 Big&Mega Logo·Graphics 모델은 늘리지 않고, 시장 추가 모델의 새 디자인(Mock-Neck·Half Zip)을 시험합니다.",
         ev=[R("market.voc_cn.n_resp", "중국 매장 조사 응답 수"), R("market.voc_cn.n_styles", "조사 스타일 수"), R("market.voc_cn.n_shops", "조사 매장 수"), PE("面料与做工", 0, "촉감 칭찬 수"),
             PE("配色", 0, "색 무난 칭찬 수"), PE("保暖", 0, "두께 알맞음 칭찬 수"), NE("设计辨识度", 0, "디자인이 비슷하다 불만 수"), NE("版型", 0, "체형을 탄다 불만 수"), NE("衣长", 0, "기장 불만 수"), NE("版型", 1, "사이즈 불만 수")],
         verdict={"그래픽": "같음"}),
]

# ── PART 3 합치기 ────────────────────────────────────────────────
claims = [
    dict(key="Semi Over", claim="Semi Over 맨투맨은 판매율이 높다", own=f"{S26} Semi Over 모델 {fso['cy_n']}개 {f1(fso['cy_st'])}%로 가장 높음", action=f"{S27} RAW Semi Over 모델 {fso['ny_n']}개 유지"),
    dict(key="그래픽", claim="Big&Mega Logo·Graphics 맨투맨은 판매율이 낮다", own=f"{S26} Big&Mega Logo {f1(gbm['cy_st'])}%, Graphics {f1(ggr['cy_st'])}%, 두 해 모두 낮음", action=f"이 조합에만 해당하는 {S27} RAW 모델 {CNT['cut']}개를 제외 후보로 둠"),
    dict(key="반집업", claim="반집업(Half Zip) 맨투맨은 시장 비중이 크다", own=f"{S26} Half Zip Up {f1(nhu['cy_st'])}%로 평균과 비슷", action=f"{S27} RAW 반집업 모델 {nhz['ny_n']}개 유지"),
    dict(key="기모", claim="기모(Brushed) 맨투맨은 중국에서 판매율이 높다", own=f"중국 Brushed {f1(sbr['chn_st'])}%로 중국 평균보다 높음", action=f"{S27} RAW Winter 모델 {swi['ny_n']}개 유지, 중국 본발주에서 먼저 봄"),
    dict(key="grey", claim="grey는 시장 비중이 가장 크다", own=f"MLB grey 판매율 한국 {f1(FV('KOR','grey','st'))}%·중국 {f1(FV('CHN','grey','st'))}%로 두 해 모두 낮음", action="grey 비중을 늘리지 않음"),
]
for cl in claims:
    vs = {c["src"]: c["verdict"].get(cl["key"], "자료 없음") for c in p2}
    same = sum(v == "같음" for v in vs.values())
    diff = sum(v == "다름" for v in vs.values())
    cl["sources"], cl["same"], cl["diff"] = vs, same, diff
    cl["grade"] = "확실" if same >= 2 and diff <= 1 else ("엇갈림" if diff > same else "조건부(자사 판매만)")

# ── PART 4 구성 ─────────────────────────────────────────────────
p4_intro = dict(text=f"{S27} RAW 모델 {CNT['n27']}개를 모두 판정했습니다. {BORD}가 있는 모델이 없어 모든 모델을 한국·중국 두 지역 판정으로 봤습니다. "
                     f"확대 후보는 {CNT['up']}개, 사양 변경은 {CNT['chg']}개, 유지(판단 보류)는 {CNT['hold']}개, 근거 없음은 {CNT['nob']}개, 제외 후보는 {CNT['cut']}개입니다. "
                     f"제외 후보 {CNT['cut']}개는 두 해 모두 판매율이 낮은 조합({GR}·{DR}·{BR_}·{BF})에만 해당하는 모델이고, 확대 후보 {CNT['up']}개는 두 해 모두 높은 {HI} 조합 모델입니다.",
                ev=CE("n27", "up", "chg", "hold", "nob", "cut"))
p4_qty = dict(text=f"{BORD}는 한국 {n0(mv['KOR']['total27'])}pcs, 중국 {n0(mv['CHN']['total27'])}pcs로 아직 없습니다. {S26} 발주는 한국 {n0(ordq['KOR'])}pcs, 중국 {n0(ordq['CHN'])}pcs였습니다. "
                   f"제외 후보에도 {BORD}가 없어 옮길 물량이 없으므로, {PLAN} 물량은 이 페이지에서 정하지 않고 {CHK} 판매율을 보고 본발주 때 정합니다. 시장 추가 모델의 시험 물량 상한은 PART 5에 따로 적었습니다.",
              ev=qty_ev + ord_ev)
rec_groups = []
if up_m:
    lw = ls["Wellness"]
    rec_groups.append(dict(title=f"Wellness {HI}", region="한국 · 중국",
                           why=dict(text=f"이 묶음은 {HI} 조합이 두 해 모두 판매율이 높아 확대 후보가 됐습니다. 이 조합의 {S26} 판매율은 {f1(CV('ALL',HI,'st'))}%, {S25} 마감은 {f1(CV('ALL',HI,'ly_st'))}%였고, "
                                         f"{S26} Wellness 중국 판매율은 {f1(lw['chn_st'])}%로 {SW} {f1(lw['chn_ly_sw_st'])}%보다 높았습니다.",
                                    ev=[CR("ALL", HI, "st", f"{S26} 판매율"), CR("ALL", HI, "ly_st", f"{S25} 마감 판매율")] + AXE("lifestyle", "Wellness", "chn_st", "chn_ly_sw_st")),
                           qty=dict(text=f"RAW 모델 {len(up_m)}개 모두 {BORD}가 없어 물량은 정하지 않았습니다. {PLAN} 본발주 우선 후보이고, {CHK} 판매율이 지역 평균보다 높으면 이 묶음부터 본발주에 넣습니다.",
                                    ev=[E(len(up_m), "이 묶음의 RAW 모델 수", "calc.models27 (센 수)")]),
                           codes=[m["code"] for m in up_m],
                           ev26=[s["part_cd"] for s in sorted(CYL, key=lambda s: -(s.get("sale") or 0)) if (s.get("labels") or {}).get("lifestyle") == "Wellness"][:6]))
rec_intro = dict(text=f"{PLAN}에 추천하는 모델은 {S27} RAW 모델 {CNT['judged']}개에서 제외 후보 {CNT['cut']}개를 뺀 {CNT['rec']}개입니다. 확대 후보 {CNT['up']}개는 모두 Wellness 모델이라 한 묶음으로 놓았습니다. "
                      f"{BORD}가 없으므로 모든 모델은 {PLAN} 본발주 때 물량을 정합니다.",
                 ev=CE("judged", "cut", "rec", "up"))

# ── 컬러 ────────────────────────────────────────────────────────
kb, kg_, kbr = (CO["region"]["KOR"]["fam"][k] for k in ("black", "grey", "brown"))
color_blocks = [
    dict(tag="black · 한국 두 해 높음", text=f"한국 black 컬러 단위(스타일 × 컬러) {kb['n']}개의 {S26} 판매율은 {f1(kb['st'])}%로 한국 평균 {f1(CO['region']['KOR']['avg'])}%보다 높았고, {S25} 상품 누적 판매율도 {f1(kb['ly_st'])}%로 {S25} 평균 {f1(CO['region']['KOR']['ly_avg'])}%보다 높았습니다. "
                                         f"{S26} 한국 입고의 {f1(kb['stor_pct'])}%가 black이었는데 한국 판매 비중은 {f1(kb['sale_pct'])}%였습니다.",
         ev=[FR("KOR", "black", "n", f"{S26} 컬러 단위 수"), FR("KOR", "black", "st", f"{S26} 판매율"), R("color.region.KOR.avg", f"한국 컬러 단위 {S26} 평균 판매율"), FR("KOR", "black", "ly_st", f"{S25} 상품 누적 판매율"),
             R("color.region.KOR.ly_avg", f"한국 {S25} 상품 누적 평균 판매율"), FR("KOR", "black", "stor_pct", f"{S26} 입고 비중(%)"), FR("KOR", "black", "sale_pct", f"{S26} 판매 비중(%)")]),
    dict(tag="grey · brown · 두 지역 두 해 낮음", text=f"grey 컬러 단위의 {S26} 판매율은 한국 {f1(FV('KOR','grey','st'))}%, 중국 {f1(FV('CHN','grey','st'))}%로 두 지역 모두 평균(한국 {f1(CO['region']['KOR']['avg'])}%, 중국 {f1(CO['region']['CHN']['avg'])}%)보다 낮았고, {S25}에도 낮았습니다. "
                                                    f"brown도 한국 {f1(kbr['st'])}%, 중국 {f1(FV('CHN','brown','st'))}%로 두 해 모두 낮았습니다. 한국 brown은 입고 비중 {f1(kbr['stor_pct'])}%에 판매 비중 {f1(kbr['sale_pct'])}%였습니다.",
         ev=[FR("KOR", "grey", "st", f"{S26} 판매율"), FR("CHN", "grey", "st", f"{S26} 판매율"), R("color.region.KOR.avg", f"한국 컬러 단위 {S26} 평균 판매율"), R("color.region.CHN.avg", f"중국 컬러 단위 {S26} 평균 판매율"),
             FR("KOR", "brown", "st", f"{S26} 판매율"), FR("CHN", "brown", "st", f"{S26} 판매율"), FR("KOR", "brown", "stor_pct", f"{S26} 입고 비중(%)"), FR("KOR", "brown", "sale_pct", f"{S26} 판매 비중(%)")]),
    dict(tag="white · 판매 비중", text=f"white 컬러 단위는 한국 {FV('KOR','white','n')}개가 {f1(FV('KOR','white','st'))}%, 중국 {FV('CHN','white','n')}개가 {f1(FV('CHN','white','st'))}%로 지역 평균과 차이가 작았습니다. "
                                      f"판매 비중은 한국 {f1(FV('KOR','white','sale_pct'))}%, 중국 {f1(FV('CHN','white','sale_pct'))}%로 black과 함께 판매의 대부분을 차지했습니다.",
         ev=[FR("KOR", "white", "n", f"{S26} 컬러 단위 수"), FR("KOR", "white", "st", f"{S26} 판매율"), FR("CHN", "white", "n", f"{S26} 컬러 단위 수"), FR("CHN", "white", "st", f"{S26} 판매율"),
             FR("KOR", "white", "sale_pct", f"{S26} 판매 비중(%)"), FR("CHN", "white", "sale_pct", f"{S26} 판매 비중(%)")]),
    dict(tag="시장 컬러 · grey 1위", text=f"시장 네 곳 모두 grey 비중이 가장 컸습니다. 무신사 맨투맨 랭킹 상품은 grey {MKC['musinsa']['dist']['grey']}%, black {MKC['musinsa']['dist']['black']}%, navy {MKC['musinsa']['dist']['navy']}%였고, "
                                         f"경쟁사 상품은 grey {MKC['competitors']['all']['dist']['grey']}%, 인스타 게시물은 grey {f1(MKC['insta']['season']['dist']['grey'])}%, RED 게시물은 grey {f1(rd['color']['dist']['grey'])}%였습니다. "
                                         "시장에서 가장 많은 grey가 MLB에서는 두 지역 모두 덜 팔렸습니다.",
         ev=[E(MKC["musinsa"]["dist"][k], f"무신사 {k} 비중(%)", f"calc.color.market.musinsa.dist.{k}") for k in ("grey", "black", "navy")] +
            [E(MKC["competitors"]["all"]["dist"]["grey"], "경쟁사 grey 비중(%)", "calc.color.market.competitors.all.dist.grey"),
             R("color.market.insta.season.dist.grey", "인스타 grey 비중(%)"), R("market.red.season.color.dist.grey", "RED grey 비중(%)")]),
]
top_color = dict(text=f"한국 black 컬러 단위의 {S26} 판매율이 {f1(kb['st'])}%로 한국 평균 {f1(CO['region']['KOR']['avg'])}%보다 높고 {S25}에도 높았으며, grey는 시장 비중이 가장 큰데도 두 지역 모두 두 해 낮았기 때문에, "
                      f"{PLAN} 본발주에서는 한국 black 비중을 {S26} 한국 입고 비중 {f1(kb['stor_pct'])}%보다 높일지, grey 비중을 줄일지 {CHK} 판매율로 정합니다.",
                 ev=[FR("KOR", "black", "st", f"{S26} 판매율"), R("color.region.KOR.avg", f"한국 컬러 단위 {S26} 평균 판매율"), FR("KOR", "black", "stor_pct", f"{S26} 입고 비중(%)")])

# ── 컬럼별 순위(라벨값 하나씩 전부) ─────────────────────────────
COLK = {"GRAPHIC": "그래픽 종류", "PRDT_WEIGHT": "제품 무게감", "WEAVE": "조직", "RA": "텍스처(Ra)", "NECK_TYPE": "넥 타입"}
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
    if not regs:
        one = [(v, x) for v, x in vals.items() if (x.get("ALL") or {}).get("n", 0) >= 3]
        if one:
            v, x = one[0]
            regs.append(f"모델 3개 이상인 값이 {nm(v)} 하나뿐이라 값끼리 비교하지 못했습니다. {nm(v)} 모델 {x['ALL']['n']}개의 {S26} 판매율은 {f1(x['ALL']['st'])}%입니다.")
            ev += [{"ref": f"calc.own.singles.{col}.{v}.ALL.n", "value": x["ALL"]["n"], "label": f"{nm(v)} · {S26} 모델 수"}, {"ref": f"calc.own.singles.{col}.{v}.ALL.st", "value": x["ALL"]["st"], "label": f"{nm(v)} · {S26} 판매율"}]
    if regs:
        col_rank.append(dict(col=col, tag=COLK.get(col, col), text=" ".join(regs), ev=ev))

# ── 맨 위 결론 · PART 5 결정 ─────────────────────────────────────
top_new = [
    dict(text=f"두 해 모두 판매율이 낮은 조합({GR}·{DR}·Big&Mega Logo)에만 해당하는 {S27} RAW 모델이 {CNT['cut']}개 있기 때문에, "
              f"{PLAN}는 {S27} RAW {CNT['judged']}개에서 이 {CNT['cut']}개를 빼고 {CNT['rec']}개를 추천합니다. {BORD}는 한국·중국 모두 없어, 물량은 {CHK} 판매율을 보고 본발주 때 정합니다.",
         ev=CE("cut", "judged", "rec") + qty_ev),
    dict(text=f"{HI} 조합의 판매율이 {S26} {f1(CV('ALL',HI,'st'))}%, {S25} 마감 {f1(CV('ALL',HI,'ly_st'))}%로 두 해 모두 높았기 때문에, 이 조합의 {S27} RAW Wellness 모델 {CNT['up']}개를 본발주 우선 후보로 둡니다.",
         ev=[CR("ALL", HI, "st", f"{S26} 판매율"), CR("ALL", HI, "ly_st", f"{S25} 마감 판매율")] + CE("up")),
    top_color,
    dict(text=f"한국 {S26} 판매율이 {f1(st_now['KOR'])}%로 {SW} {f1(st_sw['KOR'])}%보다 낮고 중국은 {f1(st_now['CHN'])}%로 {SW} {f1(st_sw['CHN'])}%보다 높기 때문에, "
              f"{PLAN} 한국 본발주는 {S26} 한국 발주 {n0(ordq['KOR'])}pcs보다 줄일지를 {CHK} 한국 판매율로 정하고, 중국 본발주는 판매율이 오른 Sportive·Wellness 모델부터 봅니다.",
         ev=[now_ev[1], sw_ev[1], now_ev[2], sw_ev[2], ord_ev[0]]),
]

WD = weekly_d()
caps = [(a["lifestyle"], a["fit"], a["n"], trial_k(a), trial_c(a)) for a in ADDS]
cap_txt = ", ".join(f"{l_} × {f_} {n_}개(" + (f"한국 {n0(k_)}pcs · 중국 {n0(c_)}pcs" if k_ else f"중국 {n0(c_)}pcs, 한국은 참고 모델이 없어 두지 않음") + ")" for l_, f_, n_, k_, c_ in caps)
cap_ev = [x for i in range(len(ADDS)) for x in (AEV(i, "n", f"{ADDS[i]['lifestyle']} 시장 추가 모델 수"), E(trial_k(ADDS[i]), f"{ADDS[i]['lifestyle']} 한국 시험 물량 상한(pcs)", f"gap.adds.{i}.trial.KOR.total"),
                                          E(trial_c(ADDS[i]), f"{ADDS[i]['lifestyle']} 중국 시험 물량 상한(pcs)", f"gap.adds.{i}.trial.CHN.total"))]
lo = ls["Oldmoney"]
p5 = [
    dict(text=f"Oldmoney 판매율은 {S26} {f1(lo['cy_st'])}%로 {SW} {f1(lo['ly_sw_st'])}%보다 크게 낮았고, 한국 Oldmoney는 {f1(lo['kor_st'])}%({SW} {f1(lo['kor_ly_sw_st'])}%)였습니다. "
              f"그런데 {S27} RAW의 Oldmoney 모델은 {S26} {lo['cy_n']}개에서 {lo['ny_n']}개로 늘었고, 시장 추가 계산은 Oldmoney × Comfortable 모델 {ao['n']}개를 더 냈습니다. "
              f"{S25} 마감 판매율은 {f1(lo['ly_cl_st'])}%로 높았기 때문에, 이 페이지는 Oldmoney 시장 추가 모델을 계산대로 넣고 시험 물량 상한까지만 발주하는 안을 권합니다. 넣을지, 넣지 않고 {S27} RAW Oldmoney 모델로만 본발주를 정할지 정합니다.",
         ev=AXE("lifestyle", "Oldmoney", "cy_st", "ly_sw_st", "kor_st", "kor_ly_sw_st", "cy_n", "ny_n", "ly_cl_st") + [AEV(io_, "n", "Oldmoney 시장 추가 모델 수")]),
    dict(text=f"사양 변경 모델 {CNT['chg']}개는 텍스처가 Ra-Lv3인 Small & Medium Logo 모델입니다. 한국 Ra-Lv3 판매율은 {S26} {f1(SV('RA','Ra-Lv3','KOR','st'))}%, {S25} 마감 {f1(SV('RA','Ra-Lv3','KOR','ly_st'))}%로 두 해 모두 한국 평균보다 낮았고, "
              f"{HI} 조합은 두 해 모두 높았습니다. 이 {CNT['chg']}개의 텍스처를 Ra-Lv2로 바꿀지 정합니다.",
         ev=CE("chg") + [SR("RA", "Ra-Lv3", "KOR", "st", f"{S26} 판매율"), SR("RA", "Ra-Lv3", "KOR", "ly_st", f"{S25} 마감 판매율")]),
    dict(text=f"시장 추가 모델은 {cap_txt}입니다. 시험 물량 상한은 가장 가까운 MLB {S26} 모델의 판매를 판매 주수로 나누고 리드타임 {G['lead_weeks']}주를 곱한 값이라, "
              f"참고 모델이 {S26} 판매 상위 모델인 Sportive·Street(UNISEX) 묶음은 상한이 큽니다. 이와 별도로 시험 모델이 팔리면 리오더합니다.",
         ev=cap_ev + [E(G["lead_weeks"], "리드타임 주수", "gap.lead_weeks")]),
    dict(text=f"{S27} RAW 모델 {CNT['n27']}개는 기장 라벨이 {len_tba}개 모델에서 TBA이고, 가격대는 {pb_tba}개 모델에서 TBA입니다. "
              + (f"{WD['wk']} 주간 갱신에서 {S27} RAW 모델은 {WD['a']}개에서 {WD['b']}개로 {WD['add']}개 늘었고 빠진 모델은 {WD['del']}개입니다. " if WD else "")
              + "주간 갱신에서 RAW 모델이 늘거나 라벨이 채워지면 이 페이지의 판정을 다시 계산합니다.",
         ev=CE("n27") + [AX("LENGTH_NM", "TBA", "ny_n"), AX("PRICE_BAND", "TBA", "ny_n")] + wd_ev(WD)),
]
rules = [f"라벨값 하나: 해당 {S26} 모델이 3개 이상이고, {S26} 지금 판매율이 같은 지역 {S26} 평균과 5%p 이상 차이 나며, 입고량 1위 모델을 빼도 같은 쪽이어야 높거나 낮다고 봅니다.",
         f"두 해 확인: 같은 라벨값의 {S25} 마감 모델이 3개 이상이면 {S25} 마감 판매율을 {S25} 평균과 비교합니다. 같은 쪽이면 '확실', 반대쪽이면 '엇갈림'이고, 3개 미만이면 '{S26}만'입니다.",
         "조합: 칸 2·3개를 묶습니다. 같은 묶음의 칸끼리는 묶지 않고, 모델 60% 이상이 가진 값도 뺍니다. 해당 모델이 4개 이상이고, 입고량 1위 모델 비중이 70% 미만이며, 지역 평균과 6%p 이상 차이 나야 합니다.",
         f"{SW} 비교: 라이프스타일·핏·시즌감·조직·가격대는 팩에 있는 {SW} 판매율과 {S26} 지금 판매율을 직접 비교합니다(스타일 단위 {SW} 값은 없습니다).",
         f"{S27} 모델 판정: {BORD}가 있으면 선발주한 지역만, 없으면 한국·중국 두 지역을 봅니다. 모든 지역에서 판매율이 낮은 조합에만 해당하면 제외 후보, 높은 조합·라벨값에만 해당하면 확대 후보입니다.",
         f"{PLAN} 물량: 제외 후보의 {BORD}를 같은 지역 확대 후보에 선발주 비율대로 나누고 모델마다 50%까지만 늘립니다. {BORD}가 없는 모델의 물량은 정하지 않고 {CHK} 판매율로 본발주 때 정합니다."]
gaps = [f"{S26}는 시즌 진행 중({WK} 기준)이라 판매율이 마감 때보다 낮고, {S25} 마감 판매율과 직접 비교할 수 없습니다. 스타일 단위 {SW} 판매율이 없어 라벨 판정은 {S25} 마감과 비교했습니다.",
        f"{S27} 모델은 RAW 입력 단계이고, {BORD}가 있는 모델이 없습니다. 본발주 물량도 아직 없습니다.",
        f"{S27} RAW의 기장·가격대 라벨은 대부분 TBA이고, 넥 표기가 {S26}(Half Zip Up)와 달라(Half Zip) 시장 비교에서 같은 디자인으로 묶었습니다.",
        "티몰 상위 상품에는 라이브 방송 할인 상품이 많고, 경쟁사 카탈로그는 시즌을 나누지 않은 1회 수집분입니다.",
        f"무신사 랭킹은 {md(mu['period'][0])}~{md(mu['period'][1])}분이고, 인스타·RED 게시물은 {S26} 판매 시즌 창({md(iwin[0])}부터) 안의 게시물입니다. 인스타 기장 라벨 게시물은 {ig['len']['labeled_posts']}건뿐입니다.",
        f"리드타임 주수({G['lead_weeks']}주)는 임시값이고, 시장 추가 시험 물량은 상한입니다.",
        f"컬러 분석의 {S25} 판매율은 {S25} 상품의 지금까지 누적 판매율이라, 라벨 분석의 {S25} 마감 판매율과 기준이 다릅니다."]

head_lines = [
    f"두 해 모두 판매율이 낮은 그래픽·큰 로고 조합에만 해당하는 {S27} RAW 모델이 {CNT['cut']}개 있기 때문에, {PLAN}는 RAW {CNT['judged']}개에서 이 모델을 빼고 {CNT['rec']}개를 추천하며 시장 추가 모델 {add_n}개를 시험합니다.",
    f"· 물량 — {BORD}는 한국·중국 모두 없고, 물량은 {CHK} 판매율을 보고 본발주 때 정합니다.",
    f"· 지역 — 한국 판매율은 {SW}보다 {gap_pp(st_now['KOR'], st_sw['KOR'])}%p {hl_(st_now['KOR'], st_sw['KOR'])}고, 중국 판매율은 {gap_pp(st_now['CHN'], st_sw['CHN'])}%p {hl_(st_now['CHN'], st_sw['CHN'])}습니다.",
    f"· 확대 — 두 해 모두 판매율이 높은 {HI} 조합의 Wellness 모델 {CNT['up']}개를 본발주 우선 후보로 둡니다.",
    f"· 컬러 — 한국 black은 두 해 모두 한국 평균보다 많이 팔렸고, grey는 두 지역 모두 덜 팔렸습니다.",
]
headline = dict(text="\n".join(head_lines),
                ev=[PP("KOR"), PP("CHN")] + CE("cut", "judged", "rec", "up") + [trial_ev[0]])

# ── AI 판단 카드(옛 FW 원고 insights I1~I7)의 "그래서" 줄: 새 판 계획에 맞춰 다시 씀 ──
insight_so = {
    "I1": dict(text=f"{BORD}가 없어 지금 정할 물량은 없습니다. 본발주는 {S26} 발주(한국 {n0(ordq['KOR'])}pcs, 중국 {n0(ordq['CHN'])}pcs)를 출발점으로 두고, {CHK} 판매율을 보고 늘릴지 줄일지 정합니다.",
               ev=ord_ev),
    "I2": dict(text=f"{S27} RAW의 Oldmoney 모델 {lo['ny_n']}개는 제외 후보 {cut_ls.get('Oldmoney', 0)}개만 빼고 유지하고, Oldmoney 시장 추가 모델 {ao['n']}개는 시험 물량 상한까지만 넣습니다. "
                     f"판매율이 가장 높은 Sportive({f1(ls['Sportive']['cy_st'])}%)는 본발주 때 {sso} 모델 물량을 먼저 정합니다.",
               ev=AXE("lifestyle", "Oldmoney", "ny_n") + [E(cut_ls.get("Oldmoney", 0), "Oldmoney 제외 후보 모델 수", "calc.models27 (센 수)"), AEV(io_, "n", "Oldmoney 시장 추가 모델 수")] + AXE("lifestyle", "Sportive", "cy_st")),
    "I3": dict(text=f"한국 본발주는 한국 판매율이 {SW} {f1(st_sw['KOR'])}%에서 {f1(st_now['KOR'])}%로 내린 점을 보고 {S26} 한국 발주보다 줄일지 정하고, 중국 본발주는 판매율이 오른 Sportive·Wellness 모델부터 봅니다.",
               ev=[sw_ev[1], now_ev[1]]),
    "I4": dict(text=f"{S27} RAW의 Winter 모델 {swi['ny_n']}개는 모두 유지하고, 기모 모델 물량은 {CHK} 판매율을 보고 본발주 때 정합니다.",
               ev=AXE("SLOT1_NM", "Winter", "ny_n")),
    "I5": dict(text=f"{S27} RAW의 Small & Medium Logo 모델 {gsm['ny_n']}개는 유지하고, 그중 {HI} 조합 모델 {CNT['up']}개를 본발주 우선 후보로 둡니다. {PLAN} 계획에서 정가는 바꾸지 않습니다.",
               ev=AXE("GRAPHIC", "Small & Medium Logo", "ny_n") + CE("up")),
    "I6": dict(text=f"{S27} RAW의 반집업(Half Zip) 모델 {nhz['ny_n']}개는 모두 유지합니다. 판정 기준으로 뺄 근거가 없고, 인스타 맨투맨 게시물의 Half Zip Sweatshirt 비중도 {f1(ig['design']['dist'][HZ])}%입니다.",
               ev=AXE("NECK_TYPE", "Half Zip", "ny_n") + [R(f"market.insta.design.dist.{HZ}", "Half Zip 비중(%)")]),
    "I7": dict(text=f"{S27} RAW의 Jacquard 모델 {wjq['ny_n']}개는 유지하고, 본발주 때 중국 물량부터 정합니다. {S26} Jacquard 중국 판매율은 {f1(wjq['chn_st'])}%였습니다.",
               ev=AXE("WEAVE", "Jacquard", "ny_n", "chn_st")),
}
HT = PK["internal"]["scale"]["hits"]["cy"]["TTL"]
fw_fix = [
    ['한국 맨투맨이 특히 약했다기보다 한국 의류 전체가 약했습니다.', '맨투맨만 한국 판매가 줄었다기보다 한국 의류 전체 판매가 줄어든 결과입니다.'],   # 12/22 FW 공통 검사(clarity)
    ['로 실제로 약했습니다.', '로 맨투맨 평균보다 낮았습니다.'],   # 12/22 FW 공통 검사(clarity)
    # 조사 — 옛 화면 틀의 "{품목}는"
    ["맨투맨는 ", "맨투맨은 "],
    # Lifestyle 막대 Street — 줄이는 이유를 시장 빈칸이 아니라 제외 후보로
    [f"시장에 많은데 MLB Street에 없던 Semi Over 기본 기장 맨투맨, Comfortable Half Zip Sweatshirt 맨투맨 구성이 있기 때문에({S26} Street 판매율 {f1(ls['Street']['cy_st'])}%, 맨투맨 전체 {f1(st_now['ALL'])}%), Street 모델 수를 {S27} RAW {ls['Street']['ny_n']}개에서 9개로 줄입니다.",
     f"{S26} Street 판매율이 {f1(ls['Street']['cy_st'])}%로 맨투맨 전체 {f1(st_now['ALL'])}%보다 낮고, 두 해 모두 덜 팔린 그래픽·큰 로고 모델 {cut_ls.get('Street', 0)}개를 빼기 때문에, Street 모델 수를 {S27} RAW {ls['Street']['ny_n']}개에서 9개로 줄입니다."],
    # 옛 FW 레이아웃(PART 01 ①·③) 숫자 → 지금 팩 숫자(scale.hits·axes)
    [f"평균 이상 팔린 스타일은 45개 중 12개(26.7%)로, 25F 39.6%보다 적었습니다.",
     f"평균 이상 팔린 스타일은 {HT['hits']}개로 {S26} 스타일 {HT['n']}개의 {HT['hit_rate']}%이고, 이 비율은 25F 마감 39.6%보다 낮았습니다."],
    [f"26F 45개 중 전체 평균 이상 팔린 12개(적중률 26.7%)에 전체 입고의 55.4%를 실어",
     f"26F 모델 {HT['n']}개에서 전체 평균 이상 팔린 모델 {HT['hits']}개(적중률 {HT['hit_rate']}%)에 전체 입고의 {HT['hit_stor_share']}%를 실어"],
    ["25F 같은 주 한국 48.0%였던 Street", f"25F 같은 주 한국 {f1(ls['Street']['kor_ly_sw_st'])}%였던 Street"],
    ["라이프스타일 Sportive(한국 46.5%·중국 55.3%)", f"라이프스타일 Sportive(한국 {f1(ls['Sportive']['kor_st'])}%·중국 {f1(ls['Sportive']['chn_st'])}%)"],
    ["MLB 한국 판매 비중은 10.7%로 작습니다.", f"MLB 한국 판매 비중은 {f1(FV('KOR', 'grey', 'sale_pct'))}%로 작습니다."],
    # 옛 FW 구성안(한국 Oldmoney 제외·27F 가격 제안·Oldmoney 축소)
    ["27F 한국에는 한국 평균 아래인 Oldmoney의 중국 요청 모델을 내지 않습니다.", f"{S27} RAW Oldmoney 모델의 한국 물량은 {CHK} 한국 판매율을 보고 본발주 때 정합니다."],
    ["Small & Medium Logo 테리 79,000원 유지, 여성 Semi Crop 89,000원", f"{S27} RAW 가격 미입력 · {PLAN} 정가는 바꾸지 않음"],
    ["Wellness × Off Shoulder 92,000원·599위안", f"{S27} RAW 가격 미입력"],
    ["Street × Monogram Big Lux 119,000원, 반집업·Henley 넥 129,000원", f"{S27} RAW 가격 미입력"],
    ["Jacquard × Over 169,000원·999위안만", f"{S27} RAW 가격 미입력 · 중국 Jacquard 물량부터 정함"],
    ["Oldmoney를 줄이는 근거는 한국과 카라·V Neck 넥 유형에 한정됩니다.", "Oldmoney 안에서 판매율이 낮은 쪽은 한국 판매와 카라·V Neck 넥 유형입니다."],
    ["26F 11개에서 7개로 줄였습니다.", f"26F 11개에서 {S27} RAW 7개로 줄었습니다."],
    ["27F RAW 기장(LENGTH_NM)은", "27F RAW 기장 라벨은"],
    [f"{S27} RAW 모델 {CNT['n27']}개 중 {CNT['rec']}개를", f"{S27} RAW 모델 {CNT['n27']}개에서 제외 후보 {CNT['cut']}개를 뺀 {CNT['rec']}개를"],
    ["라벨 기준 5개 중 4개에서", "라벨 기준 5개를 보면 4개에서"],
    # 명확성 금지 표현(강했·약했·같은 방향) — 옛 FW 원고 문장
    ["Over가 약한 것은", "Over 판매율이 낮은 것은"],
    ["Off Shoulder·Jacquard는 두 나라 모두 강했고, 한국은 V Neck, 중국은 Comfortable에서 갈렸습니다",
     "Off Shoulder·Jacquard는 두 지역 모두 판매율이 지역 평균보다 높았고, V Neck은 한국에서만, Comfortable은 중국에서만 높았습니다"],
    ["맨투맨만 약했다기보다 한국 의류 전체가 약했습니다.", "맨투맨만의 문제라기보다 한국 의류 전체 판매가 줄었습니다."],
    ["중국에서만 강한 라벨값은", "중국에서만 판매율이 중국 평균보다 높은 라벨값은"],
    ["두 나라 모두 약한 라벨값은", "두 지역 모두 판매율이 지역 평균보다 낮은 라벨값은"],
    ["중국에서만 강한 쪽으로 분류됩니다.", "'중국만 높음'으로 분류됩니다."],
    ["French Terry는 한국 49.1%로 한국에서 강했고, Fleece는 22.7%로 약했습니다.", "French Terry 한국 판매율은 49.1%로 한국 평균보다 높았고, Fleece 판매율은 22.7%로 낮았습니다."],
    ["25F 같은 주 비교와 이번 주 판매가 같은 방향은 아닙니다.", "25F 같은 주와 비교한 누적 판매율은 비슷하지만, 이번 주 판매량은 25F 같은 주보다 적습니다."],
] + nopre_fix("맨투맨")
cut_note = dict(text=f"제외 후보는 {CNT['cut']}개입니다. 두 해 모두 판매율이 낮은 조합({GR}·{DR}·{BR_}·{BF})에만 해당하는 {S27} RAW 모델이고, "
                     + ", ".join(f"{l_} {n_}개" for l_, n_ in cut_ls.most_common()) + f"입니다. {BORD}가 없어 옮길 물량은 없습니다.",
                ev=CE("cut") + [E(n_, f"{l_} 제외 후보 모델 수", "calc.models27 (센 수)") for l_, n_ in cut_ls.items()])

out = dict(stem=STEM, title=f"MT {PLAN} — {S26} 판매({SW} 비교)와 {S27} RAW로 본 {PLAN} 방향", as_of=SN.sales_week, top1_label="조합·그래픽",
           top=top_new, rec=dict(intro=rec_intro, groups=rec_groups), headline=headline, color=color_blocks, col_rank=col_rank,
           p1=dict(intro=p1_intro, method=p1_method, singles=singles, combos=combos, effects=effects, cells_note=cells_note),
           p2=p2, p3=claims, p4=dict(intro=p4_intro, qty=p4_qty), p5=p5, gaps=gaps, rules=rules, counts=CNT,
           decisions_extra=[
               dict(question=f"Oldmoney 시장 추가 모델 {ao['n']}개를 계산대로 넣을까?", options=["계산대로 넣고 시험 물량 상한까지만 발주합니다", f"넣지 않고 {S27} RAW Oldmoney 모델로만 정합니다"],
                    recommend="계산대로 넣고 시험 물량 상한까지만 발주합니다", why=p5[0]["text"]),
               dict(question=f"Ra-Lv3 모델 {CNT['chg']}개의 텍스처를 Ra-Lv2로 바꿀까?", options=["바꿉니다", "그대로 둡니다"],
                    recommend="바꿉니다", why=p5[1]["text"]),
           ],
           cut_note=cut_note, insight_so=insight_so, fw_fix=fw_fix)
finish(out, [headline, rec_intro, p1_intro, cells_note, p4_intro, p4_qty, top_color, cut_note, *top_new, *singles, *combos, *effects, *color_blocks, *col_rank, *p5,
             *[g[k] for g in rec_groups for k in ("why", "qty")]], p2)
print("claims", [(c["key"], c["grade"]) for c in claims], "adds", add_n, caps)

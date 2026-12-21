"""12/21 새 판 DK_28S(데님 재킷) 원고 — 짧은 판(ne_write_DS.py 와 같은 출력 형식, 시장 블록은 ne_write_JP.py 틀).
숫자는 review/new/DK_28S_calc.json · 팩(override packs/DK_28S.json) · research/ne/gap_DK_28S.json · research/ne/tmall_DK_26S_products.json 에서만 가져오고
블록마다 근거(ev)를 붙인다. 문장 규칙: humanizer-kr · 주어·목적어 · 라벨값 RAW 영어 · 헤드라인 '[근거] 때문에 [결론]' · 물량은 plan.moves·plan.rows·gap trial 숫자만.

DK 사정
  - 모델 26S 5개 · 25S 6개 · 27S 1개(레터링 로고 데님 해링턴 자켓 3ADKS3171, Street × Over, Harrington, Stand Collar, Dark Gray 한 컬러). 모두 Street.
    26S DK 판매율 45.8%(한국 37.5 · 중국 45.2), 25S 마감 49.2%(30.4 · 50.5). 26S 판매량은 25S보다 64.3% 적은데, 입고를 21,735pcs에서 8,324pcs로 줄인 몫이
    6,592pcs(줄어든 판매 6,871pcs의 95.9%)다. 27S 발주(한국 200 · 중국 1,590)는 26S 판매로 계산한 Street × Over 필요 물량(6,215pcs)의 28.8%.
  - 라벨 컬럼 판정 없음(모델이 적음) → 27S 모델 1개 '근거 없음', 제외 후보 0 → 28S 물량 = 27S 발주. 판단은 모두 신호(모델 1~2개)로 쓴다.
  - 26S 기장 칸이 모두 TBA → 상품명 '크롭'으로 기장을 가른다(26S 여성 2개 = 크롭). 25S는 Crop 라벨 2개(둘 다 여성).
  - 디자인: 26S·25S 모두 판매율이 가장 높은 모델이 trucker jacket(26S 3ADKM0261 52.0%, 25S 3ADKM0351 67.1%). 27S trucker 0개.
  - 시장 차이(gap)는 12/21 ne_market_gap DK 대응으로 다시 계산(조직·패턴·넥·소매는 비교 제외, 디자인 = 종류 칸·상품명, 기장 = 상품명 크롭,
    Street(UNISEX)는 경쟁사 Sportive street(Adidas 트랙 재킷 위주) 대신 경쟁사 전체와 비교). 시장 추가 2묶음 2개:
    Street(WOMEN'S) Over × 크롭 trucker 1개(한국 38 · 중국 32pcs, 참고 3FDKB0361) · Street(UNISEX) Comfortable × trucker 1개(한국 31 · 중국 134pcs, 참고 3ADKV0461).
    기본 1개에 시장 추가 2개는 많아 보이지만, 두 묶음 모두 MLB 두 해 판매 1위 디자인(trucker)이고, 27S에 여성 모델이 0개이며, 시험 물량 합계가 27S 발주의 13% 정도라 위험이 작다.
  - 컬러: 27S 발주는 grey(Dark Gray) 100%, 26S 판매에는 grey가 없었다. 시장은 blue가 과반, 26S 중국 blue 컬러 단위 2개 56.8%(중국 컬러 평균 52.2).
  - 비어 있는 자료: 중국 매장 VOC 없음, MLB 한국 고객 후기 없음, 칸 안 사양 결과 없음, 티몰 상위 상품 대부분이 가을 신상(秋), 리드타임 12주는 임시값.
  NE_PACKS=<abs>/new/r79/override/packs python scripts/ne_write_DK.py  →  analysis/new/DK_28S.json
"""
import json
import os
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
STEM, ITEM = "DK_28S", "DK"
C = json.loads((ROOT / f"review/new/{STEM}_calc.json").read_text(encoding="utf-8"))
PACKS = Path(os.environ["NE_PACKS"]) if os.environ.get("NE_PACKS") else ROOT / "packs"
PK = json.loads((PACKS / f"{STEM}.json").read_text(encoding="utf-8"))
G = json.loads((ROOT / f"research/ne/gap_{STEM}.json").read_text(encoding="utf-8"))
I = PK["internal"]
O, MK, PL, M = C["own"], C["market"], C["plan"], C["models27"]
CYL, LYL = I["styles"]["cy_all"], I["styles"]["ly_all"]
CY = {s["part_cd"]: s for s in CYL}
LY = {s["part_cd"]: s for s in LYL}
MM = {m["code"]: m for m in M}
RN_ = {'ALL': '전체', 'KOR': '한국', 'CHN': '중국'}


def get(path, root=None):
    o = C if root is None else root
    for k in path.split("."):
        o = o[int(k)] if isinstance(o, list) else o[k]
    return o


def E(value, label, ref):
    return {"ref": ref, "value": value, "label": label}


R = lambda path, label: {"ref": "calc." + path, "value": get(path), "label": label}
GE = lambda path, label: {"ref": "gap." + path, "value": get(path, G), "label": label}
f1 = lambda x: f"{x:.1f}"
n0 = lambda x: f"{round(x):,}"
nm26 = lambda code: f"{CY[code]['prdt_nm'].strip()}({code})"
nm25 = lambda code: f"{LY[code]['prdt_nm'].strip()}({code})"
nm27 = lambda code: f"{MM[code]['name']}({code})"
S26 = lambda code, field, label: E(CY[code][field], f"{code} · {label}", f"pack.internal.styles.cy_all.{code}.{field}")
S25 = lambda code, field, label: E(LY[code][field], f"{code} · {label}", f"pack.internal.styles.ly_all.{code}.{field}")

AXI = {a["key"]: i for i, a in enumerate(I["axes"])}
AXV = lambda key, val, field: next(r for r in I["axes"][AXI[key]]["rows"] if r["value"] == val)[field]


def AX(key, val, field, label):
    ri = next(i for i, r in enumerate(I["axes"][AXI[key]]["rows"]) if r["value"] == val)
    return E(AXV(key, val, field), f"{val} · {label}", f"pack.internal.axes.{AXI[key]}.rows.{ri}.{field}")


CELLS = I["scale"]["category"]["cells"]["rows"]
ci = lambda ft: next(i for i, x in enumerate(CELLS) if x["lifestyle"] == "Street" and x["fit"] == ft)


def CELLV(ft, *path):
    o = CELLS[ci(ft)]
    for p in path:
        o = o[p]
    return o


CELL = lambda ft, path, label: E(CELLV(ft, *path.split(".")), f"Street × {ft} · {label}", f"pack.internal.scale.category.cells.rows.{ci(ft)}.{path}")

A, LA = O["avg"], O["ly_avg"]
avg_ev = [R("own.avg.ALL", "데님 재킷 전체 26S 판매율(%)"), R("own.avg.KOR", "한국 26S 평균 판매율(%)"), R("own.avg.CHN", "중국 26S 평균 판매율(%)"),
          R("own.ly_avg.ALL", "데님 재킷 전체 25S 마감 판매율(%)"), R("own.ly_avg.KOR", "한국 25S 마감 평균 판매율(%)"), R("own.ly_avg.CHN", "중국 25S 마감 평균 판매율(%)")]
SUM = I["summary"]
SUMR = lambda reg, per, f, label: E(SUM[reg][per][f], label, f"pack.internal.summary.{reg}.{per}.{f}")
CD = I["change_decomp"]["total"]
CDR = lambda reg, f, label: E(CD[reg][f], label, f"pack.internal.change_decomp.total.{reg}.{f}")
mv = PL["moves"]
TOTK, TOTC = mv["KOR"]["total28"], mv["CHN"]["total28"]
qty_ev = [R("plan.moves.KOR.total27", "한국 27S 발주(pcs)"), R("plan.moves.KOR.total28", "한국 28S 제안(pcs)"), R("plan.moves.CHN.total27", "중국 27S 발주(pcs)"), R("plan.moves.CHN.total28", "중국 28S 제안(pcs)")]
HR = "3ADKS3171"   # 27S 유일 모델(해링턴)


# ── 팩 스타일 표 합산(디자인·상품명 묶음) ─────────────────────────
def agg(rows, flt, ly=False):
    fs, fa = ("cl_stor", "cl_sale") if ly else ("stor", "sale")
    s = dict(n=0, stor=0.0, sale=0.0, KORs=0.0, KORa=0.0, CHNs=0.0, CHNa=0.0)
    for x in rows:
        if not flt(x):
            continue
        s["n"] += 1
        s["stor"] += x.get(fs) or 0
        s["sale"] += x.get(fa) or 0
        for r in ("KOR", "CHN"):
            g = (x.get("reg") or {}).get(r) or {}
            s[r + "s"] += g.get(fs) or 0
            s[r + "a"] += g.get(fa) or 0
    st = lambda a, b: round(a * 100 / b, 1) if b else None
    return dict(n=s["n"], st=st(s["sale"], s["stor"]), KOR=st(s["KORa"], s["KORs"]), CHN=st(s["CHNa"], s["CHNs"]), stor=round(s["stor"]), sale=round(s["sale"]))


nmx = lambda x: x.get("prdt_nm") or ""
lb = lambda x, k: (x.get("labels") or {}).get(k)
is_trk = lambda x: lb(x, "TYPE") == "Trucker" or "트러커" in nmx(x)
AGG = {}


def A_(key, desc, flt, ly=False):
    AGG[key] = (desc, agg(LYL if ly else CYL, flt, ly), "pack.internal.styles." + ("ly_all" if ly else "cy_all") + f" (합계: {desc})")
    return AGG[key][1]


def AE(key, field, label):
    desc, v, ref = AGG[key]
    return E(v[field], f"{desc} · {label}", ref)


trk26 = A_("trk26", "26S trucker jacket 모델(종류 Trucker·상품명 트러커)", is_trk)
trk25 = A_("trk25", "25S trucker jacket 모델(종류 Trucker·상품명 트러커)", is_trk, ly=True)
mono26 = A_("mono26", "26S 상품명 모노그램 모델", lambda x: "모노그램" in nmx(x))
mono25 = A_("mono25", "25S 상품명 모노그램 모델", lambda x: "모노그램" in nmx(x), ly=True)
vs26 = A_("vs26", "26S 상품명 바시티 모델", lambda x: "바시티" in nmx(x))
vs25 = A_("vs25", "25S 상품명 바시티 모델", lambda x: "바시티" in nmx(x), ly=True)
wk25 = A_("wk25", "25S 종류 Work 모델", lambda x: lb(x, "TYPE") == "Work", ly=True)
TOP26, TOP25, HOOD26, WC25 = "3ADKM0261", "3ADKM0351", "3ADKV0461", "3FDKM0151"
assert max(CYL, key=lambda s: s["st"])["part_cd"] == TOP26 and max(LYL, key=lambda s: s["cl_st"])["part_cd"] == TOP25
RANK1 = [E(1, "26S DK 판매율 순위(3ADKM0261)", "pack.internal.styles.cy_all (판매율 순)"), E(1, "25S DK 마감 판매율 순위(3ADKM0351)", "pack.internal.styles.ly_all (마감 판매율 순)")]

# 입고 감소 몫·필요 물량 대비 27S 발주
stor_dn = round((1 - CD["TTL"]["cy_stor"] / CD["TTL"]["ly_stor"]) * 100, 1)
stor_share = round(CD["TTL"]["stor_effect"] * 100 / CD["TTL"]["diff"], 1)
need_pct = round(CELLV("Over", "ord_kc") * 100 / CELLV("Over", "demand_kc"), 1)
DECE = [CDR("TTL", "ly_stor", "25S 입고(pcs)"), CDR("TTL", "cy_stor", "26S 입고(pcs)"), E(stor_dn, "26S 입고 감소율(%)", "계산: 1 − 26S 입고 ÷ 25S 입고"),
        CDR("TTL", "diff", "판매량 변화(pcs)") | {"abs": True}, CDR("TTL", "stor_effect", "입고 효과(pcs)") | {"abs": True},
        E(stor_share, "판매 감소 중 입고 효과 비중(%)", "계산: 입고 효과 ÷ 판매량 변화")]
NEEDE = [CELL("Over", "ord_kc", "27S 발주 한국+중국(pcs)"), CELL("Over", "demand_kc", "26S 판매로 계산한 필요 물량 한국+중국(pcs)"),
         E(need_pct, "필요 물량 대비 27S 발주(%)", "계산: 27S 발주 ÷ 필요 물량")]

# 시장 추가(gap) — 두 묶음
ADW = next(a for a in G["adds"] if a["lifestyle"] == "Street(WOMEN'S)")
ADU = next(a for a in G["adds"] if a["lifestyle"] == "Street(UNISEX)")
iW, iU = G["adds"].index(ADW), G["adds"].index(ADU)
NADD = sum(a["n"] for a in G["adds"])
TRK = sum(a["trial"]["KOR"]["total"] for a in G["adds"])
TRC = sum(a["trial"]["CHN"]["total"] for a in G["adds"])
trial_pct = round((TRK + TRC) * 100 / (mv["KOR"]["total27"] + mv["CHN"]["total27"]), 1)


def ADE(i, tag):
    return [GE(f"adds.{i}.n", f"{tag} 시험 모델 수"), GE(f"adds.{i}.trial.KOR.total", f"{tag} 한국 시험 물량(pcs)"), GE(f"adds.{i}.trial.CHN.total", f"{tag} 중국 시험 물량(pcs)")]


ADDE = ADE(iW, "Street(WOMEN'S)") + ADE(iU, "Street(UNISEX)") + [GE("lead_weeks", "리드타임 주수(임시)"), E(NADD, "시장 추가 모델 수 합계", "gap.adds (합계)"),
                                                               E(TRK, "한국 시험 물량 합계(pcs)", "gap.adds (합계)"), E(TRC, "중국 시험 물량 합계(pcs)", "gap.adds (합계)"),
                                                               E(trial_pct, "27S 발주 대비 시험 물량 합계(%)", "계산: 시험 물량 합계 ÷ 27S 발주(한국+중국)")]
GX = {k: {r["value"]: (i, r) for i, r in enumerate(v["rows"])} for k, v in G["axes"].items()}
GV = lambda ax, v, src: GX[ax][v][1]["mkt"][src]
GVE = lambda ax, v, src: E(GV(ax, v, src), f"{src} {v} 비중(%)", f"gap.axes.{ax}.rows.{GX[ax][v][0]}.mkt.{src}")
BL = PK["market"]["competitors"]["by_lifestyle"]
FEM = BL["Feminine"]
FEME = lambda ax, v, label: E(FEM[ax]["dist"][v], f"경쟁사 Feminine {label}", f"pack.market.competitors.by_lifestyle.Feminine.{ax}.dist.{v}")

# ── PART 1 자사 판매 ─────────────────────────────────────────────
W = "WOMEN'S"
p1_intro = dict(text=f"26S 데님 재킷(DK) 판매율은 전체 {f1(A['ALL'])}%, 한국 {f1(A['KOR'])}%, 중국 {f1(A['CHN'])}%였고, 25S 마감 판매율은 전체 {f1(LA['ALL'])}%, 한국 {f1(LA['KOR'])}%, 중국 {f1(LA['CHN'])}%였습니다. "
                     f"26S 판매량은 {n0(SUM['TTL']['cy']['sale'])}pcs로 25S보다 {f1(-SUM['TTL']['sale_yoy_same_week_pct'])}% 적었는데, 26S 입고를 25S {n0(CD['TTL']['ly_stor'])}pcs에서 {n0(CD['TTL']['cy_stor'])}pcs로 {f1(stor_dn)}% 줄였기 때문에 "
                     f"줄어든 판매 {n0(-CD['TTL']['diff'])}pcs 중 {n0(-CD['TTL']['stor_effect'])}pcs({f1(stor_share)}%)가 입고 감소에서 나왔습니다. "
                     f"모델은 26S {O['n26']}개, 25S {O['n25']}개, 27S 발주 {O['n27']}개이고, 모두 Street 라이프스타일입니다. DK는 모델이 적어 컬럼별 라벨 판정을 하지 않고, 디자인·성별·상품명 묶음과 컬러, 시장 비교만 봤습니다.",
                ev=avg_ev + [SUMR("TTL", "cy", "sale", "26S 판매(pcs)"), E(-SUM["TTL"]["sale_yoy_same_week_pct"], "25S 대비 판매 감소(%)", "pack.internal.summary.TTL.sale_yoy_same_week_pct (부호 바꿈)"),
                             R("own.n26", "26S 데님 재킷 모델 수"), R("own.n25", "25S 데님 재킷 모델 수"), R("own.n27", "27S 데님 재킷 발주 모델 수")] + DECE)
p1_method = dict(text="26S 모델이 5개뿐이라 라벨값마다 모델 3개 이상을 모으기 어려워, 디자인(종류 칸·상품명)과 성별·상품명 묶음의 판매율을 데님 재킷 평균과 비교했습니다. "
                      "26S 기장 칸은 모두 비어 있어(TBA) 상품명에 '크롭'이 있는 모델을 크롭 기장으로 봤습니다. 25S 마감에도 같은 쪽이면 '두 해'로 적었고, 모델이 1~2개인 결과는 모두 '신호'로만 적었습니다.",
                 ev=[], nocheck=True)

singles = [
    dict(tag="디자인 · trucker jacket 두 해 판매율 1위(신호)",
         text=f"두 해 모두 판매율이 가장 높은 모델은 trucker jacket이었습니다. 26S {nm26(TOP26)}의 판매율은 {f1(CY[TOP26]['st'])}%, 25S {nm25(TOP25)}의 마감 판매율은 {f1(LY[TOP25]['cl_st'])}%였습니다. "
              f"trucker jacket 모델을 묶으면 26S {trk26['n']}개 {f1(trk26['st'])}%, 25S {trk25['n']}개 {f1(trk25['st'])}%로 두 해 모두 데님 재킷 평균({f1(A['ALL'])}%, {f1(LA['ALL'])}%)보다 높았습니다. "
              f"다만 26S 후드 트러커 {nm26(HOOD26)}는 {f1(CY[HOOD26]['st'])}%로 가장 낮아, trucker jacket 안에서도 결과가 갈렸습니다. 27S 발주에는 trucker jacket 모델이 없습니다.",
         ev=[S26(TOP26, "st", "26S 판매율"), S25(TOP25, "cl_st", "25S 마감 판매율"), AE("trk26", "n", "모델 수"), AE("trk26", "st", "판매율"), AE("trk25", "n", "모델 수"), AE("trk25", "st", "마감 판매율"),
             avg_ev[0], avg_ev[3], S26(HOOD26, "st", "26S 판매율")] + RANK1),
    dict(tag="성별 · 여성 크롭 모델(신호)",
         text=f"여성 모델 {AXV('gender',W,'cy_n')}개(둘 다 상품명에 크롭)의 26S 판매율은 {f1(AXV('gender',W,'cy_st'))}%로 데님 재킷 평균과 비슷했고, 25S 여성 Crop 모델 {AXV('gender',W,'ly_n')}개의 마감 판매율은 {f1(AXV('gender',W,'ly_cl_st'))}%로 평균보다 높았습니다. "
              f"25S 여성 크롭 트러커 {nm25(WC25)}는 Comfortable 핏으로 마감 판매율이 {f1(LY[WC25]['cl_st'])}%였습니다. 27S 발주에는 여성 모델이 {AXV('gender',W,'ny_n')}개입니다.",
         ev=[AX("gender", W, "cy_n", "26S 모델 수"), AX("gender", W, "cy_st", "26S 판매율"), AX("gender", W, "ly_n", "25S 모델 수"), AX("gender", W, "ly_cl_st", "25S 마감 판매율"),
             S25(WC25, "cl_st", "25S 마감 판매율"), AX("gender", W, "ny_n", "27S 모델 수")]),
    dict(tag="상품명 · 모노그램 두 해 높음, 바시티 두 해 낮음(신호)",
         text=f"상품명에 모노그램이 들어간 모델은 26S {mono26['n']}개 {f1(mono26['st'])}%, 25S {mono25['n']}개 마감 {f1(mono25['st'])}%로 두 해 모두 데님 재킷 평균보다 높았습니다. "
              f"바시티 모델은 26S {vs26['n']}개 {f1(vs26['st'])}%, 25S {vs25['n']}개 마감 {f1(vs25['st'])}%로 두 해 모두 평균보다 낮았습니다. "
              f"27S {nm27(HR)}는 레터링 로고 모델이라 두 묶음 어디에도 들지 않습니다.",
         ev=[AE("mono26", "n", "모델 수"), AE("mono26", "st", "판매율"), AE("mono25", "n", "모델 수"), AE("mono25", "st", "마감 판매율"),
             AE("vs26", "n", "모델 수"), AE("vs26", "st", "판매율"), AE("vs25", "n", "모델 수"), AE("vs25", "st", "마감 판매율")]),
    dict(tag="핏 · Mega Over 워크자켓은 중국에서만 높음(신호)",
         text=f"26S Mega Over 핏 모델은 {nm26('3ADKV0261')} {AXV('FIT_INFO1','Mega Over','cy_n')}개였고, 판매율은 한국 {f1(CY['3ADKV0261']['kor_st'])}%, 중국 {f1(CY['3ADKV0261']['chn_st'])}%로 중국에서만 평균보다 높았습니다. "
              f"25S 종류 Work 모델 {wk25['n']}개의 마감 판매율은 {f1(wk25['st'])}%로 데님 재킷 평균보다 낮았고, 27S 발주에는 Mega Over·Work 모델이 없습니다.",
         ev=[AX("FIT_INFO1", "Mega Over", "cy_n", "26S 모델 수"), S26("3ADKV0261", "kor_st", "한국 26S 판매율"), S26("3ADKV0261", "chn_st", "중국 26S 판매율"),
             AE("wk25", "n", "모델 수"), AE("wk25", "st", "마감 판매율")]),
    dict(tag="지역 · 한국은 오르고 중국은 내림",
         text=f"한국 판매율은 25S 마감 {f1(LA['KOR'])}%에서 26S {f1(A['KOR'])}%로 올랐고, 중국은 {f1(LA['CHN'])}%에서 {f1(A['CHN'])}%로 내렸습니다. "
              f"한국 26S 판매 모델은 {SUM['KOR']['cy']['styles']}개, 입고는 {n0(SUM['KOR']['cy']['stor'])}pcs로 중국 입고 {n0(SUM['CHN']['cy']['stor'])}pcs보다 훨씬 적어, 한국 결과는 모두 신호입니다.",
         ev=[avg_ev[4], avg_ev[1], avg_ev[5], avg_ev[2], SUMR("KOR", "cy", "styles", "한국 26S 모델 수"), SUMR("KOR", "cy", "stor", "한국 26S 입고(pcs)"), SUMR("CHN", "cy", "stor", "중국 26S 입고(pcs)")]),
]
combos = [dict(tag="판정 없음", text=f"DK는 26S 모델이 {O['n26']}개뿐이라 라벨 컬럼 판정을 하지 않았고, 그래서 단독 값과 조합 판정이 없습니다. 위 카드는 디자인·성별·상품명으로 직접 묶어 본 결과입니다.",
               ev=[R("own.n26", "26S 모델 수")])]
effects = []
cells_note = dict(text=f"26S Street × Over 모델 {CELLV('Over','n_cy')}개의 판매율은 {f1(CELLV('Over','st_cy'))}%, Street × Mega Over {CELLV('Mega Over','n_cy')}개는 {f1(CELLV('Mega Over','st_cy'))}%였습니다. "
                       f"27S 발주는 Street × Over {CELLV('Over','n_base')}개(한국 {n0(CELLV('Over','reg','KOR','ord'))}pcs, 중국 {n0(CELLV('Over','reg','CHN','ord'))}pcs)뿐입니다. "
                       f"이 칸의 27S 발주 한국+중국 {n0(CELLV('Over','ord_kc'))}pcs는 26S 판매로 계산한 필요 물량 {n0(CELLV('Over','demand_kc'))}pcs의 {f1(need_pct)}%입니다.",
                  ev=[CELL("Over", "n_cy", "26S 모델 수"), CELL("Over", "st_cy", "26S 판매율"), CELL("Mega Over", "n_cy", "26S 모델 수"), CELL("Mega Over", "st_cy", "26S 판매율"),
                      CELL("Over", "n_base", "27S 모델 수"), CELL("Over", "reg.KOR.ord", "한국 27S 발주(pcs)"), CELL("Over", "reg.CHN.ord", "중국 27S 발주(pcs)")] + NEEDE)

# ── PART 2 시장 ──────────────────────────────────────────────────
# 티몰: calc 에 묶음이 없어 상품 파일에서 직접 센다. 데님(牛仔·丹宁) 표기가 없는 면 재킷은 뺀다.
TMF = "research/ne/tmall_DK_26S_products.json"
_tm_all = [r for r in json.loads((ROOT / TMF).read_text(encoding="utf-8"))["body"]["data"] if "MLB" not in str(r.get("brand")).upper()]
TMR = [r for r in _tm_all if re.search(r"牛仔|丹宁|牛夹克|卡车司机", r.get("product_name") or "")]
TM_EX = len(_tm_all) - len(TMR)
TM_TOT = sum(r["sale_qty"] for r in TMR)
TM_PER = TM_TOT / len(TMR)
TKW = {"스탠드": r"立领", "라펠": r"翻领", "짧은": r"短款|短外套|短夹克", "워크": r"工装", "빈티지": r"复古|做旧|水洗|洗水|洗旧", "여성": r"女", "남성": r"男", "가을": r"秋"}
TKN = {"스탠드": "스탠드 칼라(立领)", "라펠": "접힌 칼라(翻领)", "짧은": "짧은 기장(短款·短外套)", "워크": "워크(工装)", "빈티지": "빈티지·워싱(复古·做旧·水洗)",
       "여성": "여성(女)", "남성": "남성(男)", "가을": "가을 신상(秋)"}
TK = {}
for k, rx in TKW.items():
    mm_ = [r for r in TMR if re.search(rx, r.get("product_name") or "")]
    qq = sum(r["sale_qty"] for r in mm_)
    TK[k] = dict(n=len(mm_), n_pct=round(len(mm_) * 100 / len(TMR), 1), qty_pct=round(qq * 100 / TM_TOT, 1), per_vs_all=round((qq / len(mm_)) / TM_PER * 100) if mm_ else None)
TMREF = f"{TMF} (MLB·데님 표기 없는 상품 제외 계산)"
TE = lambda k, f, lb_: E(TK[k][f], f"티몰 {TKN[k]} · {lb_}", TMREF)
TOPS = sorted(TMR, key=lambda r: -r["sale_qty"])
tm_top = TOPS[0]
tm_st = [r for r in TOPS if re.search(TKW["스탠드"], r["product_name"])]
timg = lambda r: dict(name=r["product_name"], brand=r["brand"], qty=r["sale_qty"], img=r.get("main_img_url"), id=r["prdt_id"])
tv = lambda k, hi: "같음" if (TK[k]["per_vs_all"] >= 110) == hi and abs(TK[k]["per_vs_all"] - 100) >= 10 else ("다름" if abs(TK[k]["per_vs_all"] - 100) >= 10 else "확인 필요")

mu, ig, br = MK["musinsa"], MK["insta"], MK["brands"]
rd, rl = MK["red"]["season"], MK["red"]["latest"]
rv = {t["theme"]: t for t in mu["reviews"]}
low_t = min(mu["reviews"], key=lambda t: t["avg_grade"])
MKC = C["color"]["market"]
NV = {x["kwd"]: (i, x) for i, x in enumerate(PK["naver_kwd"]["top"])}
NVE = lambda k, f, label: E(NV[k][1][f], f"네이버 '{k}' {label}", f"pack.naver_kwd.top.{NV[k][0]}.{f}")
up_kw = [k for k, (i, x) in NV.items() if x["yoy"] > 0]

p2 = [
    dict(src="티몰", title="중국 티몰 데님 재킷 신상은 스탠드 칼라 상품의 상품당 판매량이 평균보다 많았고, 판매량이 가장 많은 상품도 스탠드 칼라였습니다",
         saw=f"丰潮 API로 26S 판매 기간(3/1~8/31) 티몰 데님 재킷 신상 판매량 상위 상품을 받아 MLB 상품과 데님 표기가 없는 면 재킷 {TM_EX}개를 빼고 {n0(len(TMR))}개를 상품명 키워드로 나눴습니다. "
             f"상품당 판매량을 전체 평균 100으로 놓으면 스탠드 칼라(立领) {TK['스탠드']['per_vs_all']}, 워크(工装) {TK['워크']['per_vs_all']}, 빈티지·워싱(复古·做旧·水洗) {TK['빈티지']['per_vs_all']}로 평균보다 많았고, "
             f"접힌 칼라(翻领) {TK['라펠']['per_vs_all']}, 짧은 기장(短款·短外套) {TK['짧은']['per_vs_all']}로 평균보다 적었습니다. 스탠드 칼라 상품은 {TK['스탠드']['n']}개로 판매량의 {f1(TK['스탠드']['qty_pct'])}%를 차지했고, "
             f"판매량이 가장 많은 상품은 {tm_top['brand']}의 스탠드 칼라 프린트 데님 재킷({n0(tm_top['sale_qty'])}개)이었습니다. 여성 상품이 판매량의 {f1(TK['여성']['qty_pct'])}%였고, 상위 상품의 {f1(TK['가을']['n_pct'])}%는 가을 신상이었습니다.",
         compare=f"스탠드 칼라가 많이 팔린 결과는 27S {nm27(HR)}의 Stand Collar 사양과 같은 방향입니다. 짧은 기장 상품의 상품당 판매량이 적었던 결과는 크롭 trucker 시험 모델의 중국 물량을 작게 두는 이유입니다. 다만 MLB 26S·25S에는 Stand Collar 데님 재킷 판매 이력이 없고, 티몰 상위 상품이 대부분 가을 신상이라 봄 수요와 다를 수 있습니다.",
         use="27S 해링턴은 중국 발주대로 두고, 2027년 4월 27S 중국 판매율로 Stand Collar 사양을 다시 봅니다.",
         ev=[E(TM_EX, "티몰에서 뺀 데님 표기 없는 상품 수", TMREF), E(len(TMR), "티몰 데님 재킷 상품 수(MLB·면 재킷 제외)", TMREF), E(100, "상품당 판매량 기준값(전체 평균)", "정의")] +
            [TE(k, "per_vs_all", "상품당 판매량(전체 평균 100)") for k in ("스탠드", "짧은", "빈티지", "라펠", "워크")] +
            [TE("스탠드", "n", "상품 수"), TE("스탠드", "qty_pct", "판매량 비중(%)"), E(tm_top["sale_qty"], f"티몰 판매량 최다 상품 {tm_top['brand']} 판매량", TMREF),
             TE("여성", "qty_pct", "판매량 비중(%)"), TE("가을", "n_pct", "상품 수 비중(%)")],
         imgs=[timg(r) for r in tm_st[:2]],
         verdict={"trucker": "확인 필요", "여성 크롭": tv("짧은", True), "Harrington": tv("스탠드", True), "blue": "확인 필요"}),
    dict(src="무신사", title="무신사 데님 재킷 랭킹은 트러커 재킷이 대부분이었습니다",
         saw=f"무신사 데님 재킷 랭킹 상품 {mu['n']}개(8/6~8/27, 26S 판매 기간 중 4주)의 카테고리 비중은 트러커 재킷 {f1(mu['category']['트러커 재킷'])}%, 스타디움 재킷 {f1(mu['category']['스타디움 재킷'])}%였습니다. "
             f"이미지 라벨이 붙은 상품 중 trucker jacket은 {mu['design']['trucker jacket']['n']}개였고 가격 가운데값은 {n0(mu['design']['trucker jacket']['price_med'])}원이었습니다. "
             f"상품명에 크롭이 들어간 상품은 {mu['kw']['크롭(크롭)']}개, 워싱이 들어간 상품은 {mu['kw']['워싱(워싱·피그먼트)']}개였습니다. 컬러 라벨이 붙은 상품의 컬러 비중은 blue {f1(MKC['musinsa']['dist']['blue'])}%, grey {f1(MKC['musinsa']['dist']['grey'])}%였습니다.",
         compare="무신사 랭킹이 트러커 재킷 위주인 결과는 MLB 26S·25S에서 trucker jacket 모델의 판매율이 가장 높았던 결과와 같습니다. MLB 27S 발주는 해링턴 1개라 트러커 재킷이 없습니다. MLB 상품은 무신사에 입점하지 않아 한국 온라인 시장의 참고 지표로만 봅니다.",
         use="28S 시장 추가 모델 2개를 모두 trucker jacket으로 둡니다.",
         ev=[R("market.musinsa.n", "무신사 랭킹 상품 수"), R("market.musinsa.category.트러커 재킷", "트러커 재킷 비중(%)"), R("market.musinsa.category.스타디움 재킷", "스타디움 재킷 비중(%)"),
             R("market.musinsa.design.trucker jacket.n", "trucker jacket 상품 수"), R("market.musinsa.design.trucker jacket.price_med", "trucker jacket 가격 가운데값(원)"),
             R("market.musinsa.kw.크롭(크롭)", "상품명 크롭 상품 수"), R("market.musinsa.kw.워싱(워싱·피그먼트)", "상품명 워싱 상품 수"),
             R("color.market.musinsa.dist.blue", "무신사 blue 비중(%)"), R("color.market.musinsa.dist.grey", "무신사 grey 비중(%)")],
         verdict={"trucker": "같음", "여성 크롭": "자료 적음", "Harrington": "다름", "blue": "같음"}),
    dict(src="무신사 후기", title="무신사 데님 재킷 후기는 핏·사이즈 이야기가 가장 많았고, 낮은 평점 후기에는 포켓 위치·박음질 불만이 있었습니다",
         saw=f"무신사 경쟁 상품 후기 {n0(mu['n_reviews'])}건 중 핏·사이즈를 말한 후기가 {f1(rv['핏·사이즈']['mention_pct'])}%로 가장 많았고(평균 평점 {rv['핏·사이즈']['avg_grade']:.2f}점), 색상 {f1(rv['색상']['mention_pct'])}%, 기장 {f1(rv['기장']['mention_pct'])}% 순이었습니다. "
             f"평점이 가장 낮은 주제는 {low_t['theme']}({low_t['avg_grade']:.2f}점)였고, 마감·품질 후기 중 낮은 평점 후기에는 앞주머니 높이가 좌우로 다르고 접힌 부분의 각이 맞지 않는다는 내용이 있었습니다. "
             "높은 평점 후기에는 살짝 여유 있는 오버핏에 기장이 크롭하게 떨어져 와이드 팬츠와 어울린다는 내용이 많았습니다.",
         compare="여유 있는 핏·짧은 기장을 칭찬한 후기는 시장 추가 모델(Over × 크롭 trucker)의 사양과 같습니다. MLB 한국 고객 후기 자료는 없습니다.",
         use="28S 품평에서 크롭 trucker의 앞주머니 좌우 높이와 스티치 대칭을 확인하고, 크롭 기장은 상세 설명에 총장을 적습니다.",
         ev=[R("market.musinsa.n_reviews", "후기 수"), E(rv["핏·사이즈"]["mention_pct"], "핏·사이즈 언급 비중(%)", "calc.market.musinsa.reviews"), E(rv["핏·사이즈"]["avg_grade"], "핏·사이즈 평균 평점", "calc.market.musinsa.reviews"),
             E(rv["색상"]["mention_pct"], "색상 언급 비중(%)", "calc.market.musinsa.reviews"), E(rv["기장"]["mention_pct"], "기장 언급 비중(%)", "calc.market.musinsa.reviews"),
             E(low_t["avg_grade"], f"{low_t['theme']} 평균 평점", "calc.market.musinsa.reviews")],
         verdict={}),
    dict(src="경쟁사", title="경쟁사 데님 재킷은 trucker jacket이 절반을 넘었고, 기장은 숏·크롭이 대부분이었습니다",
         saw=f"경쟁 브랜드 {br['n_brand']}개의 데님 재킷 상품 {n0(br['n'])}개 중(상품 수 가중) 디자인은 trucker jacket {f1(GV('design','trucker jacket','경쟁사'))}%, track jacket {f1(GV('design','track jacket','경쟁사'))}%, Shirt Jacket {f1(GV('design','Shirt Jacket','경쟁사'))}% 순이었고, Harrington Jacket은 {f1(GV('design','Harrington Jacket','경쟁사'))}%였습니다. "
             f"핏은 여유(세미오버+) {f1(GV('fit','여유(세미오버+)','경쟁사'))}%, 레귤러 {f1(GV('fit','레귤러','경쟁사'))}%였고, 기장은 숏(엉덩이) {f1(GV('len','숏(엉덩이)','경쟁사'))}%, 크롭(허리선) {f1(GV('len','크롭(허리선)','경쟁사'))}%였습니다. "
             f"여성 브랜드 묶음(Feminine)에서는 trucker jacket이 {f1(FEM['design']['dist']['trucker jacket'])}%, 크롭(허리선) 기장이 {f1(FEM['len']['dist']['크롭(허리선)'])}%였습니다. 컬러는 blue {f1(MKC['competitors']['all']['dist']['blue'])}%, black {f1(MKC['competitors']['all']['dist']['black'])}% 순이었습니다.",
         compare="경쟁사에서 가장 많은 trucker jacket은 MLB 두 해 판매율 1위 디자인과 같고, MLB 27S 해링턴과는 다릅니다. track jacket은 대부분 Adidas 데님 트랙 재킷이라 MLB 공용 모델 비교에서는 경쟁사 전체 비중을 썼습니다. 경쟁사 카탈로그는 S/S와 F/W를 나누지 않은 지금 판매 상품입니다.",
         use="Street(WOMEN'S)에는 크롭 기장 trucker jacket을, Street(UNISEX)에는 Comfortable 핏 trucker jacket을 시험 물량으로 추가합니다.",
         ev=[R("market.brands.n_brand", "경쟁 브랜드 수"), R("market.brands.n", "경쟁사 상품 수"), GVE("design", "trucker jacket", "경쟁사"), GVE("design", "track jacket", "경쟁사"),
             GVE("design", "Shirt Jacket", "경쟁사"), GVE("design", "Harrington Jacket", "경쟁사"), GVE("fit", "여유(세미오버+)", "경쟁사"), GVE("fit", "레귤러", "경쟁사"),
             GVE("len", "숏(엉덩이)", "경쟁사"), GVE("len", "크롭(허리선)", "경쟁사"), FEME("design", "trucker jacket", "trucker jacket 비중(%)"), FEME("len", "크롭(허리선)", "크롭 기장 비중(%)"),
             R("color.market.competitors.all.dist.blue", "경쟁사 blue 비중(%)"), R("color.market.competitors.all.dist.black", "경쟁사 black 비중(%)")],
         verdict={"trucker": "같음", "여성 크롭": "같음", "Harrington": "다름", "blue": "같음"}),
    dict(src="인스타", title="인스타 착장 게시물의 데님 재킷은 trucker jacket과 Shirt Jacket이 가장 많았고, 기장은 숏이 대부분이었습니다",
         saw=f"인스타 26S 시즌 게시물 {ig['season_posts']}건 중 디자인 라벨이 붙은 {ig['design']['labeled_posts']}건에서 trucker jacket과 Shirt Jacket이 각각 {f1(ig['design']['dist']['trucker jacket'])}%, Chore Jacket이 {f1(ig['design']['dist']['Chore Jacket'])}%였습니다. "
             f"기장 라벨 게시물 {ig['len']['labeled_posts']}건 중 숏(엉덩이)이 {f1(ig['len']['dist']['숏(엉덩이)'])}%, 크롭(허리선)이 {f1(ig['len']['dist']['크롭(허리선)'])}%였고, 핏 라벨 게시물 {ig['fit']['labeled_posts']}건은 모두 여유(세미오버+) 핏이었습니다. "
             f"컬러 라벨 게시물 {MKC['insta']['season']['labeled_posts']}건에서는 blue가 {f1(MKC['insta']['season']['dist']['blue'])}%였습니다(한 게시물에 여러 벌이 있으면 겹쳐 셉니다).",
         compare="인스타에서 trucker jacket이 가장 많은 결과는 무신사·경쟁사와 같습니다. 크롭 기장은 인스타에서 적어 경쟁사·RED와 다르고, 게시물 수도 적습니다.",
         use="크롭 trucker는 여성 모델 1개에만 두고, 공용 trucker는 숏 기장으로 둡니다.",
         ev=[R("market.insta.season_posts", "인스타 시즌 게시물 수"), R("market.insta.design.labeled_posts", "디자인 라벨 게시물 수"), R("market.insta.design.dist.trucker jacket", "trucker jacket 비중(%)"),
             R("market.insta.design.dist.Chore Jacket", "Chore Jacket 비중(%)"), R("market.insta.len.labeled_posts", "기장 라벨 게시물 수"), R("market.insta.len.dist.숏(엉덩이)", "숏 기장 비중(%)"),
             R("market.insta.len.dist.크롭(허리선)", "크롭 기장 비중(%)"), R("market.insta.fit.labeled_posts", "핏 라벨 게시물 수"),
             R("color.market.insta.season.labeled_posts", "컬러 라벨 게시물 수"), R("color.market.insta.season.dist.blue", "인스타 blue 비중(%)")],
         verdict={"trucker": "같음", "여성 크롭": "다름", "Harrington": "다름", "blue": "같음"}),
    dict(src="RED", title="RED 착장 게시물도 trucker jacket이 절반 이상이었고, 26S 기간 게시물은 크롭 기장이 절반이었습니다",
         saw=f"샤오홍슈(RED) 26S 기간 게시물 {rd['posts']}건(작성자 {rd['authors']}명, 수집은 8/10~8/31만 있음)에서 trucker jacket이 {f1(rd['design']['dist']['trucker jacket'])}%였고, 기장은 크롭(허리선) {f1(rd['len']['dist']['크롭(허리선)'])}%, 숏(엉덩이) {f1(rd['len']['dist']['숏(엉덩이)'])}%였습니다. "
             f"핏은 레귤러 {f1(rd['fit']['dist']['레귤러'])}%, 여유(세미오버+) {f1(rd['fit']['dist']['여유(세미오버+)'])}%였습니다. 9/3~12/17 최근 게시물 {rl['posts']}건에서는 trucker jacket이 {f1(rl['design']['dist']['trucker jacket'])}%로 더 많았습니다. "
             f"26S 기간 컬러는 blue {f1(rd['color']['dist']['blue'])}%였습니다.",
         compare="RED에서 trucker jacket과 크롭 기장이 많은 결과는 경쟁사와 같고, 레귤러 핏 비중이 높은 결과는 MLB 데님 재킷이 모두 Over·Mega Over 핏인 구성과 다릅니다. 게시물 수가 적어 신호로 봅니다.",
         use="중국에도 두 시험 모델을 모두 내고, 공용 trucker는 Comfortable 핏으로 둡니다.",
         ev=[R("market.red.season.posts", "RED 26S 게시물 수"), R("market.red.season.authors", "RED 작성자 수"), R("market.red.season.design.dist.trucker jacket", "RED trucker jacket 비중(%)"),
             R("market.red.season.len.dist.크롭(허리선)", "RED 크롭 기장 비중(%)"), R("market.red.season.len.dist.숏(엉덩이)", "RED 숏 기장 비중(%)"), R("market.red.season.fit.dist.레귤러", "RED 레귤러 핏 비중(%)"),
             R("market.red.season.fit.dist.여유(세미오버+)", "RED 여유 핏 비중(%)"), R("market.red.latest.posts", "RED 최근 게시물 수"), R("market.red.latest.design.dist.trucker jacket", "RED 최근 trucker jacket 비중(%)"),
             R("market.red.season.color.dist.blue", "RED blue 비중(%)")],
         verdict={"trucker": "같음", "여성 크롭": "같음", "Harrington": "다름", "blue": "같음"}),
    dict(src="네이버", title="네이버에서 '청자켓'·'트러커자켓' 검색량은 줄었고, '여성청자켓'·'데님재킷'은 늘었습니다",
         saw=f"네이버 데님 재킷 키워드 상위 {len(NV)}개 중 '청자켓' 검색량은 26S 판매 기간 {n0(NV['청자켓'][1]['cy'])}회로 25S 같은 기간보다 {f1(-NV['청자켓'][1]['yoy'])}% 적었고, '트러커자켓'은 {n0(NV['트러커자켓'][1]['cy'])}회로 {f1(-NV['트러커자켓'][1]['yoy'])}% 적었습니다. "
             f"반면 '여성청자켓'은 {n0(NV['여성청자켓'][1]['cy'])}회로 {f1(NV['여성청자켓'][1]['yoy'])}% 많았고, '데님재킷'은 {n0(NV['데님재킷'][1]['cy'])}회로 {f1(NV['데님재킷'][1]['yoy'])}% 많았습니다. "
             f"'데님자켓'은 {f1(-NV['데님자켓'][1]['yoy'])}% 적었습니다(키워드마다 따로 비교).",
         compare="'여성청자켓' 검색량 증가는 27S에 여성 모델이 없는 구성과 다르고, 시장 추가 여성 크롭 trucker의 근거와 같은 방향입니다. '트러커자켓' 검색량 감소는 trucker jacket 추가와 다른 신호라 시험 물량으로만 둡니다.",
         use="한국 시험 물량은 계산 상한대로 두고, 2027년 4월 27S 한국 판매율을 본 뒤 리오더를 정합니다.",
         ev=[E(len(NV), "네이버 키워드 수", "pack.naver_kwd.top"), NVE("청자켓", "cy", "26S 기간 검색량"), NVE("청자켓", "yoy", "전년 대비(%)") | {"abs": True},
             NVE("트러커자켓", "cy", "26S 기간 검색량"), NVE("트러커자켓", "yoy", "전년 대비(%)") | {"abs": True}, NVE("여성청자켓", "cy", "26S 기간 검색량"), NVE("여성청자켓", "yoy", "전년 대비(%)"),
             NVE("데님재킷", "cy", "26S 기간 검색량"), NVE("데님재킷", "yoy", "전년 대비(%)"), NVE("데님자켓", "yoy", "전년 대비(%)") | {"abs": True}],
         verdict={"trucker": "다름", "여성 크롭": "같음"}),
    dict(src="중국 VOC", title="중국 매장 조사 자료에 데님 재킷 응답이 없습니다",
         saw="중국 지사 매장 조사 자료에는 데님 재킷(DK) 응답이 없어, 중국 고객 평가는 비교하지 않았습니다.",
         compare="중국 시장은 티몰 판매와 RED 게시물로만 확인했습니다.",
         use="28S 판단에는 쓰지 않습니다. 27S 판매 기간 매장 조사에 데님 재킷이 들어오면 다시 비교합니다.",
         ev=[], nocheck=True, verdict={}),
]

# ── PART 3 합치기 ────────────────────────────────────────────────
claims = [
    dict(key="trucker", claim="trucker jacket이 시장에 가장 많고 MLB에서도 두 해 판매율 1위였다",
         own=f"26S {nm26(TOP26)} {f1(CY[TOP26]['st'])}%, 25S {nm25(TOP25)} {f1(LY[TOP25]['cl_st'])}%(모델 1개씩, 신호)",
         action=f"Street(WOMEN'S)·Street(UNISEX)에 trucker jacket을 {NADD}개 시험 물량으로 추가"),
    dict(key="여성 크롭", claim="여성 크롭 데님 재킷 수요가 있는데 MLB 27S에는 여성 모델이 없다",
         own=f"25S 여성 Crop {AXV('gender',W,'ly_n')}개 마감 {f1(AXV('gender',W,'ly_cl_st'))}%, 26S 여성 {AXV('gender',W,'cy_n')}개 {f1(AXV('gender',W,'cy_st'))}%",
         action=f"Street(WOMEN'S)에 크롭 기장 trucker jacket {ADW['n']}개를 시험 물량으로 추가"),
    dict(key="Harrington", claim="27S 해링턴(Stand Collar)은 시장 디자인 비중이 낮다", own="MLB 판매 이력 없음(26S·25S 모두 없음)",
         action=f"{nm27(HR)}는 27S 발주대로 두고 2027년 4월 27S 판매율로 다시 봄"),
    dict(key="blue", claim="시장 데님 재킷은 blue가 과반인데 MLB 27S는 grey 한 컬러다", own=f"26S 중국 blue 컬러 단위 {C['color']['region']['CHN']['fam']['blue']['n']}개 {f1(C['color']['region']['CHN']['fam']['blue']['st'])}%(신호)",
         action="시험 모델은 blue로 두고, 해링턴 blue 추가는 결정 칸에서 정함"),
]
for cl in claims:
    vs = {c["src"]: c["verdict"].get(cl["key"], "자료 없음") for c in p2}
    same = sum(v == "같음" for v in vs.values())
    diff = sum(v == "다름" for v in vs.values())
    cl["sources"] = vs
    cl["same"], cl["diff"] = same, diff
    cl["grade"] = "확실" if same >= 2 and diff <= 1 else ("엇갈림" if diff >= same else "조건부(자사 판매만)")

# ── PART 4 구성 ─────────────────────────────────────────────────
ROWS = PL["rows"]
CNT = {"n27": len(M), "cut": 0, "shift": 0, "up": 0, "hold": 0, "change": len(PL["change"]), "none": 0, "chg_v": 0,
       "nob": sum(m["verdict"] == "근거 없음" for m in M), "wom27": AXV("gender", W, "ny_n"), "trk27": sum("트러커" in m["name"] for m in M), "add": NADD}
CNT["judged"] = CNT["n27"] - CNT["none"]
CNT["rec"] = CNT["judged"] - CNT["cut"]
CNT["keep"] = CNT["rec"]
CL = {"n27": "27S 발주 모델 수", "cut": "제외 후보 모델 수", "shift": "지역 재배정 모델 수", "up": "확대 후보 모델 수", "hold": "유지(판단 보류) 모델 수",
      "change": "사양을 바꿀 수 있는 모델 수", "none": "27S 발주 없는 모델 수", "chg_v": "사양 변경 판정 모델 수", "nob": "근거 없음 모델 수",
      "judged": "판정한 27S 모델 수", "rec": "28S 추천 모델 수", "keep": "27S 발주대로 추천하는 모델 수", "wom27": "27S 여성 모델 수",
      "trk27": "27S trucker jacket 모델 수", "add": "시장 추가 모델 수"}
CE = lambda *ks: [E(CNT[k], CL[k], "calc.models27 (센 수)") for k in ks]
p4_intro = dict(text=f"27S 발주 모델은 {nm27(HR)} {CNT['n27']}개뿐이고, 판정은 '근거 없음'입니다. DK는 라벨 컬럼 판정을 하지 않아 높거나 낮은 라벨값에 걸린 모델이 없고, 그래서 제외 후보·확대 후보·지역 재배정 모델도 없습니다. "
                     f"27S 발주에는 여성 모델이 {CNT['wom27']}개, trucker jacket 모델이 {CNT['trk27']}개입니다.",
                ev=CE("n27", "wom27", "trk27"))
p4_qty = dict(text=f"제외 후보가 없어 옮길 물량이 없으므로, 28S 한국 물량은 27S 한국 발주와 같은 {n0(TOTK)}pcs이고 28S 중국 물량도 27S 중국 발주와 같은 {n0(TOTC)}pcs입니다. "
                   f"시장 추가 trucker jacket {NADD}개의 시험 물량(한국 {n0(TRK)}pcs, 중국 {n0(TRC)}pcs)은 이 물량에 따로 더합니다.",
              ev=qty_ev + ADDE)
rec_groups = [dict(title="Street × Over · 27S 해링턴", region="한국 · 중국",
                   why=dict(text=f"{nm27(HR)}는 Harrington·Stand Collar 사양으로, 26S·25S에 같은 디자인의 판매 이력이 없습니다. 26S Street × Over 모델 {CELLV('Over','n_cy')}개의 판매율은 {f1(CELLV('Over','st_cy'))}%였습니다.",
                            ev=[CELL("Over", "n_cy", "26S 모델 수"), CELL("Over", "st_cy", "26S 판매율")]),
                   qty=dict(text=f"27S 모델 {CNT['n27']}개를 27S 발주대로 한국 {n0(ROWS[HR]['KOR'])}pcs, 중국 {n0(ROWS[HR]['CHN'])}pcs로 추천합니다. 2027년 4월 27S 판매율이 데님 재킷 평균보다 낮으면 28S에서 해링턴 물량을 trucker jacket으로 옮길지 정합니다.",
                            ev=[E(ROWS[HR]["KOR"], "한국 28S 추천(pcs)", f"calc.plan.rows.{HR}.KOR"), E(ROWS[HR]["CHN"], "중국 28S 추천(pcs)", f"calc.plan.rows.{HR}.CHN")] + CE("n27")),
                   codes=[HR], ev26=[c for c in CY if lb(CY[c], "FIT_INFO1") == "Over"])]
rec_intro = dict(text=f"27S 발주 모델 {CNT['judged']}개를 28S에 그대로 추천합니다. 제외 후보가 없어 옮길 물량이 없고, 28S 구성은 이 모델에 시장 추가 trucker jacket {NADD}개를 더한 모양입니다.",
                 ev=CE("judged", "add"))

# ── 컬러 ────────────────────────────────────────────────────────
CO = C["color"]
FV = lambda r, fam, field: CO["region"][r]["fam"][fam][field]
FR = lambda r, fam, field, label: R(f"color.region.{r}.fam.{fam}.{field}", f"{RN_[r]} · {fam} · {label}")


def MX(r, fam):
    return next((i, x) for i, x in enumerate(CO["mix27"][r]) if x["family"] == fam)


MR = lambda r, fam, field, label: R(f"color.mix27.{r}.{MX(r, fam)[0]}.{field}", f"{RN_[r]} · {fam} · {label}")
CC = MKC["competitors"]["all"]["dist"]
color_blocks = [
    dict(tag="grey · 27S 발주 100%, 26S 판매 이력 없음",
         text=f"27S 해링턴의 발주 컬러는 Dark Gray 하나라, 27S 발주의 grey 비중은 한국 {f1(MX('KOR','grey')[1]['ord_pct'])}%, 중국 {f1(MX('CHN','grey')[1]['ord_pct'])}%입니다. "
              f"26S 데님 재킷 판매에는 grey 컬러 단위가 없었고, 시장에서 grey는 경쟁사 {f1(CC['grey'])}%, 무신사 {f1(MKC['musinsa']['dist']['grey'])}%였습니다.",
         ev=[MR("KOR", "grey", "ord_pct", "27S 발주 비중(%)"), MR("CHN", "grey", "ord_pct", "27S 발주 비중(%)"), R("color.market.competitors.all.dist.grey", "경쟁사 grey 비중(%)"),
             R("color.market.musinsa.dist.grey", "무신사 grey 비중(%)")]),
    dict(tag="blue · 26S 판매 비중 가장 큼(신호)",
         text=f"26S blue 계열의 판매 비중은 한국 {f1(MX('KOR','blue')[1]['sale_pct'])}%, 중국 {f1(MX('CHN','blue')[1]['sale_pct'])}%였고, 판매율은 한국 {f1(FV('KOR','blue','st'))}%(한국 컬러 단위 평균 {f1(CO['region']['KOR']['avg'])}%), "
              f"중국 {f1(FV('CHN','blue','st'))}%(중국 평균 {f1(CO['region']['CHN']['avg'])}%)로 두 지역 모두 평균보다 조금 높았습니다. 25S 상품 누적 판매율은 중국 {f1(FV('CHN','blue','ly_st'))}%로 중국 평균 {f1(CO['region']['CHN']['ly_avg'])}%보다 낮아, "
              f"두 해 결과가 엇갈립니다. 컬러 단위가 한국 {FV('KOR','blue','n')}개, 중국 {FV('CHN','blue','n')}개라 신호로 봅니다.",
         ev=[MR("KOR", "blue", "sale_pct", "26S 판매 비중(%)"), MR("CHN", "blue", "sale_pct", "26S 판매 비중(%)"), FR("KOR", "blue", "st", "26S 판매율"), R("color.region.KOR.avg", "한국 컬러 단위 26S 평균"),
             FR("CHN", "blue", "st", "26S 판매율"), R("color.region.CHN.avg", "중국 컬러 단위 26S 평균"), FR("CHN", "blue", "ly_st", "25S 상품 누적 판매율"), R("color.region.CHN.ly_avg", "중국 컬러 단위 25S 평균"),
             FR("KOR", "blue", "n", "컬러 단위 수"), FR("CHN", "blue", "n", "컬러 단위 수")]),
    dict(tag="white·black · 중국 컬러(신호)",
         text=f"26S 중국 white 컬러 단위 {FV('CHN','white','n')}개(여성 바시티 크롭 블루종 Ivory)의 판매율은 {f1(FV('CHN','white','st'))}%였고, 같은 모델 Black은 {f1(FV('CHN','black','st'))}%로 중국 평균보다 낮았습니다.",
         ev=[FR("CHN", "white", "n", "컬러 단위 수"), FR("CHN", "white", "st", "26S 판매율"), FR("CHN", "black", "st", "26S 판매율")]),
    dict(tag="시장 컬러",
         text=f"경쟁사 데님 재킷 {n0(MKC['competitors']['all']['n'])}개의 컬러 비중은 blue {f1(CC['blue'])}%, black {f1(CC['black'])}%, navy {f1(CC['navy'])}% 순이었고, "
              f"인스타 게시물은 blue {f1(MKC['insta']['season']['dist']['blue'])}%, RED 게시물은 blue {f1(MKC['red']['dist']['blue'])}%였습니다.",
         ev=[E(MKC["competitors"]["all"]["n"], "경쟁사 상품 수(컬러)", "calc.color.market.competitors.all.n")] +
            [E(CC[k], f"경쟁사 {k} 비중(%)", f"calc.color.market.competitors.all.dist.{k}") for k in ("blue", "black", "navy")] +
            [E(MKC["insta"]["season"]["dist"]["blue"], "인스타 blue 비중(%)", "calc.color.market.insta.season.dist.blue"), E(MKC["red"]["dist"]["blue"], "RED blue 비중(%)", "calc.color.market.red.dist.blue")]),
    dict(tag="28S 컬러 물량", text="두 해 모두 확인된 컬러 계열이 한국과 중국 모두 없어, 27S 해링턴의 28S 컬러 물량은 27S 컬러 발주(Dark Gray) 그대로 둡니다. 시장 추가 trucker jacket 2개는 blue 워싱으로 두고, 해링턴 blue 추가는 결정 칸에서 정합니다.", ev=[], nocheck=True),
]
top_color = dict(text=f"경쟁사 데님 재킷의 {f1(CC['blue'])}%, RED 게시물의 {f1(MKC['red']['dist']['blue'])}%가 blue이고 26S 중국 blue 판매율도 {f1(FV('CHN','blue','st'))}%로 중국 평균 {f1(CO['region']['CHN']['avg'])}%보다 높았는데 27S 발주는 grey {f1(MX('CHN','grey')[1]['ord_pct'])}%이기 때문에, "
                      f"시장 추가 trucker jacket {NADD}개는 blue 워싱으로 두고 해링턴의 blue 컬러 추가를 후보로 둡니다. 26S blue는 컬러 단위 {FV('CHN','blue','n')}개의 결과라 신호입니다.",
                 ev=[R("color.market.competitors.all.dist.blue", "경쟁사 blue 비중(%)"), R("color.market.red.dist.blue", "RED blue 비중(%)"), FR("CHN", "blue", "st", "26S 판매율"), R("color.region.CHN.avg", "중국 컬러 단위 26S 평균"),
                     MR("CHN", "grey", "ord_pct", "27S 발주 비중(%)"), E(NADD, "시장 추가 모델 수", "gap.adds (합계)"), FR("CHN", "blue", "n", "컬러 단위 수")])

# ── 맨 위 결론 · PART 5 ─────────────────────────────────────────
uw = ADU["ref_weekly"]
ww = ADW["ref_weekly"]
top_new = [
    dict(text=f"26S 판매율 1위는 {nm26(TOP26)} {f1(CY[TOP26]['st'])}%, 25S 1위는 {nm25(TOP25)} 마감 {f1(LY[TOP25]['cl_st'])}%로 두 해 모두 trucker jacket이었고, 무신사 데님 재킷 랭킹 카테고리의 {f1(mu['category']['트러커 재킷'])}%, 경쟁사 데님 재킷의 {f1(GV('design','trucker jacket','경쟁사'))}%가 트러커 재킷인데 "
              f"27S 발주에는 trucker jacket이 {CNT['trk27']}개이기 때문에, Street(UNISEX)에 Comfortable 핏 trucker jacket {ADU['n']}개를 시험 물량(한국 {n0(ADU['trial']['KOR']['total'])}pcs, 중국 {n0(ADU['trial']['CHN']['total'])}pcs)으로 추가합니다.",
         ev=[S26(TOP26, "st", "26S 판매율"), S25(TOP25, "cl_st", "25S 마감 판매율"), R("market.musinsa.category.트러커 재킷", "무신사 트러커 재킷 비중(%)"), GVE("design", "trucker jacket", "경쟁사")] + RANK1 + CE("trk27") + ADE(iU, "Street(UNISEX)")),
    dict(text=f"25S 여성 Crop 모델 {AXV('gender',W,'ly_n')}개의 마감 판매율이 {f1(AXV('gender',W,'ly_cl_st'))}%로 데님 재킷 평균 {f1(LA['ALL'])}%보다 높았고 네이버 '여성청자켓' 검색량이 {f1(NV['여성청자켓'][1]['yoy'])}% 늘었으며 경쟁사 여성 브랜드 데님 재킷의 {f1(FEM['len']['dist']['크롭(허리선)'])}%가 크롭 기장인데 "
              f"27S 발주에는 여성 모델이 {CNT['wom27']}개이기 때문에, Street(WOMEN'S)에 크롭 기장 trucker jacket {ADW['n']}개를 시험 물량(한국 {n0(ADW['trial']['KOR']['total'])}pcs, 중국 {n0(ADW['trial']['CHN']['total'])}pcs)으로 추가합니다.",
         ev=[AX("gender", W, "ly_n", "25S 모델 수"), AX("gender", W, "ly_cl_st", "25S 마감 판매율"), avg_ev[3], NVE("여성청자켓", "yoy", "전년 대비(%)"), FEME("len", "크롭(허리선)", "크롭 기장 비중(%)")] + CE("wom27") + ADE(iW, "Street(WOMEN'S)")),
    dict(text=f"27S {nm27(HR)}는 26S·25S에 같은 디자인의 판매 이력이 없어 판정이 '근거 없음'이기 때문에, 28S 물량은 27S 발주와 같은 한국 {n0(TOTK)}pcs, 중국 {n0(TOTC)}pcs로 두고 2027년 4월 27S 판매율로 다시 정합니다. "
              f"중국 티몰 데님 재킷 신상에서는 스탠드 칼라 상품의 상품당 판매량이 평균의 {TK['스탠드']['per_vs_all']}이라, 중국에서는 Stand Collar 사양을 지켜볼 근거가 있습니다.",
         ev=qty_ev + [TE("스탠드", "per_vs_all", "상품당 판매량(전체 평균 100)")]),
    top_color,
    dict(text=f"26S 판매량이 25S보다 {f1(-SUM['TTL']['sale_yoy_same_week_pct'])}% 줄었지만 판매 감소의 {f1(stor_share)}%가 입고 감소에서 나왔고, 27S 발주 {n0(CELLV('Over','ord_kc'))}pcs는 26S 판매로 계산한 필요 물량의 {f1(need_pct)}%이기 때문에, "
              f"시험 물량(합계 한국 {n0(TRK)}pcs, 중국 {n0(TRC)}pcs)은 상한대로 넣고 27S·시험 모델 판매율이 데님 재킷 평균보다 높으면 리오더부터 늘립니다.",
         ev=[E(-SUM["TTL"]["sale_yoy_same_week_pct"], "25S 대비 판매 감소(%)", "pack.internal.summary.TTL.sale_yoy_same_week_pct (부호 바꿈)")] + DECE + NEEDE + ADDE),
]

p5 = [
    dict(text=f"27S {nm27(HR)}의 28S 물량(한국 {n0(TOTK)}pcs, 중국 {n0(TOTC)}pcs)은 판매 이력 없이 27S 발주를 이은 숫자입니다. 2027년 4월 27S 판매율이 한국 평균 {f1(A['KOR'])}%, 중국 평균 {f1(A['CHN'])}%보다 낮으면 "
              "28S 해링턴 물량을 trucker jacket 쪽으로 옮길지 정합니다.",
         ev=qty_ev + [avg_ev[1], avg_ev[2]]),
    dict(text=f"Street(UNISEX) 시험 물량은 26S 후드 트러커 {nm26(uw['CHN']['part'])}의 주당 판매(한국 {uw['KOR']['per_wk']}pcs, 중국 {uw['CHN']['per_wk']}pcs)에 리드타임 {G['lead_weeks']}주를 곱한 모델당 한국 {n0(ADU['trial']['KOR']['per_model'])}pcs, 중국 {n0(ADU['trial']['CHN']['per_model'])}pcs입니다. "
              f"이 참고 모델의 26S 판매율은 {f1(CY[uw['CHN']['part']]['st'])}%로 데님 재킷 모델 중 가장 낮아, 시험 물량 상한이 보수적으로 잡혔습니다. "
              f"Street(WOMEN'S) 시험 물량은 {nm26(ww['KOR']['part'])}의 주당 판매(한국 {ww['KOR']['per_wk']}pcs, 중국 {ww['CHN']['per_wk']}pcs) 기준 모델당 한국 {n0(ADW['trial']['KOR']['per_model'])}pcs, 중국 {n0(ADW['trial']['CHN']['per_model'])}pcs입니다.",
         ev=[GE(f"adds.{iU}.ref_weekly.KOR.per_wk", "UNISEX 참고 모델 한국 주당 판매(pcs)"), GE(f"adds.{iU}.ref_weekly.CHN.per_wk", "UNISEX 참고 모델 중국 주당 판매(pcs)"), GE("lead_weeks", "리드타임 주수(임시)"),
             GE(f"adds.{iU}.trial.KOR.per_model", "UNISEX 모델당 한국 시험 물량(pcs)"), GE(f"adds.{iU}.trial.CHN.per_model", "UNISEX 모델당 중국 시험 물량(pcs)"), S26(HOOD26, "st", "26S 판매율"),
             GE(f"adds.{iW}.ref_weekly.KOR.per_wk", "WOMEN'S 참고 모델 한국 주당 판매(pcs)"), GE(f"adds.{iW}.ref_weekly.CHN.per_wk", "WOMEN'S 참고 모델 중국 주당 판매(pcs)"),
             GE(f"adds.{iW}.trial.KOR.per_model", "WOMEN'S 모델당 한국 시험 물량(pcs)"), GE(f"adds.{iW}.trial.CHN.per_model", "WOMEN'S 모델당 중국 시험 물량(pcs)")]),
    dict(text=f"28S 기본 모델은 {CNT['n27']}개인데 시장 추가 모델이 {NADD}개라 추가가 기본보다 많습니다. 두 모델 모두 MLB 두 해 판매율 1위 디자인인 trucker jacket이고, 시험 물량 합계는 27S 발주(한국+중국)의 {f1(trial_pct)}%라 재고 부담이 작습니다. "
              "시험 모델 판매율이 데님 재킷 평균보다 낮으면 29S에는 넣지 않습니다.",
         ev=CE("n27") + [E(NADD, "시장 추가 모델 수 합계", "gap.adds (합계)"), E(trial_pct, "27S 발주 대비 시험 물량 합계(%)", "계산: 시험 물량 합계 ÷ 27S 발주(한국+중국)")]),
    dict(text=f"네이버 '트러커자켓' 검색량은 25S 같은 기간보다 {f1(-NV['트러커자켓'][1]['yoy'])}% 줄었고 '청자켓'도 {f1(-NV['청자켓'][1]['yoy'])}% 줄어, 한국 trucker jacket 수요는 시험 물량으로만 확인합니다. "
              f"'여성청자켓'({f1(NV['여성청자켓'][1]['yoy'])}%)과 '데님재킷'({f1(NV['데님재킷'][1]['yoy'])}%)은 늘었습니다.",
         ev=[NVE("트러커자켓", "yoy", "전년 대비(%)") | {"abs": True}, NVE("청자켓", "yoy", "전년 대비(%)") | {"abs": True}, NVE("여성청자켓", "yoy", "전년 대비(%)"), NVE("데님재킷", "yoy", "전년 대비(%)")]),
    dict(text="중국 매장 조사(VOC)에 데님 재킷 응답이 없고 티몰 상위 상품은 대부분 가을 신상이라, 중국 봄 수요는 RED 게시물과 MLB 26S 중국 판매율로만 확인했습니다. 28S 중국 물량은 2027년 4월 27S 중국 판매율을 본 뒤 다시 정합니다.", ev=[], nocheck=True),
]
rules = ["DK는 모델이 적은 품목이라 컬럼별 라벨 판정을 하지 않았습니다. 27S 모델 판정은 '근거 없음'이고, 28S 물량은 27S 발주와 같습니다.",
         "디자인·성별·상품명 묶음: 26S 판매율이 데님 재킷 평균보다 높거나 낮고 25S 마감에도 같은 쪽이면 '두 해'로 봅니다. 모델이 1~2개면 '신호'입니다.",
         "기장: 26S 기장 칸이 모두 비어 있어(TBA) 상품명에 '크롭'이 있으면 크롭(허리선)으로 봤습니다.",
         "디자인: 종류 칸과 상품명으로 나눴습니다. Trucker·상품명 트러커 = trucker jacket, Harrington = Harrington Jacket, Work = Chore Jacket, 상품명 집업 = Zip-front Jacket.",
         "시장 추가: 경쟁사·인스타·RED 중 두 곳 이상에서 시장 비중이 MLB 28S 기본 구성보다 10%p 이상 높은 값을 빈칸으로 보고, 시험 물량은 참고 26S 모델의 주당 판매 × 리드타임 주수까지만 둡니다. MLB 공용 모델은 경쟁사 전체와 비교했습니다(경쟁사 스포티브 묶음은 Adidas 트랙 재킷 위주).",
         "컬러: 컬러 계열은 26S 컬러 단위가 5개 이상이고 지역 평균과 5%p 이상 차이 날 때만 높거나 낮다고 봅니다."]
gaps = ["DK는 모델이 적어 컬럼별 라벨 판정을 하지 않았고, 조합 판정과 칸 안 사양 결과도 없습니다.",
        "26S 기장 칸이 모두 비어 있어(TBA) 상품명으로 크롭 여부를 가렸습니다.",
        "27S 해링턴(Harrington·Stand Collar)은 26S·25S에 같은 디자인이 없어 판매 근거가 없습니다.",
        "중국 매장 조사(VOC)와 MLB 한국 고객 후기 자료가 없습니다. 티몰 상위 상품은 丰潮 수집 점포 신상이고, 대부분 2026년 가을 신상입니다.",
        "RED 26S 기간 게시물은 8/10~8/31만 있고, 무신사 랭킹은 8/6~8/27 4주분입니다. 인스타 26S 시즌 게시물은 16건뿐입니다.",
        "경쟁사 카탈로그는 S/S와 F/W를 나누지 않은 지금 판매 상품이고, 리드타임 주수(12주)는 임시값입니다.",
        "한국 26S 판매 모델은 3개뿐이라 한국 결과는 모두 신호입니다.",
        "컬러 분석의 25S 판매율은 25S 상품의 지금까지 누적 판매율이라, 디자인 분석의 25S 마감 판매율과 기준이 다릅니다."]

head_lines = [
    f"MLB 데님 재킷의 두 해 판매율 1위가 trucker jacket이었고 무신사·경쟁사·RED에서도 트러커 재킷이 가장 많은데 27S 발주는 해링턴 {CNT['n27']}개뿐이기 때문에, 27S 해링턴은 발주대로 두고 trucker jacket {NADD}개(여성 크롭 {ADW['n']}개, 공용 Comfortable {ADU['n']}개)를 시험 물량으로 추가합니다.",
    f"· 물량 — 해링턴의 28S 물량은 한국 {n0(TOTK)}pcs, 중국 {n0(TOTC)}pcs로 27S 발주와 같고, 시험 물량은 한국 {n0(TRK)}pcs, 중국 {n0(TRC)}pcs입니다(리드타임 {G['lead_weeks']}주 기준, 확인 필요).",
    f"· 점검 — 27S 발주는 26S 판매로 계산한 필요 물량의 {f1(need_pct)}%라, 27S 판매율이 평균보다 높으면 리오더부터 늘립니다.",
    f"· 한계 — 26S 모델이 {O['n26']}개뿐이라 모든 판단이 신호이고, 해링턴은 판매 이력이 없습니다.",
]
headline = dict(text="\n".join(head_lines),
                ev=CE("n27") + qty_ev + ADDE + NEEDE + [R("own.n26", "26S 모델 수")])

out = dict(stem=STEM, title="DK 28S — 디자인·성별로 본 26S 판매와 28S 구성", as_of="2026-12-21",
           top=top_new, rec=dict(intro=rec_intro, groups=rec_groups), headline=headline, color=color_blocks, col_rank=[],
           p1=dict(intro=p1_intro, method=p1_method, singles=singles, combos=combos, effects=effects, cells_note=cells_note),
           p2=p2, p3=claims, p4=dict(intro=p4_intro, qty=p4_qty), p5=p5, gaps=gaps, rules=rules, counts=CNT,
           decisions_extra=[
               dict(question=f"28S에 trucker jacket {NADD}개(여성 크롭 {ADW['n']}개, 공용 Comfortable {ADU['n']}개)를 시험 물량으로 추가할까?",
                    options=["추가해 테스트해 봅니다", "여성 크롭 1개만 추가해 테스트해 봅니다", "넣지 않습니다"], recommend="추가해 테스트해 봅니다", why=top_new[0]["text"]),
               dict(question="27S 해링턴에 blue 컬러를 추가할까?", options=["기존 모델에 blue 컬러를 추가해 테스트해 봅니다", "시험 모델 컬러로만 테스트해 봅니다", "넣지 않습니다"],
                    recommend="시험 모델 컬러로만 테스트해 봅니다", why=top_color["text"]),
           ],
           cut_note=dict(text=f"DK에는 28S 추천에서 뺀 27S 모델이 없습니다(제외 후보 {CNT['cut']}개).", ev=CE("cut")))
od = ROOT / "analysis/new"
od.mkdir(parents=True, exist_ok=True)
(od / f"{STEM}.json").write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding="utf-8")
print("ok", CNT, "trk", trk26, trk25, "mono", mono26, mono25, "vs", vs26, vs25, "tmall", len(TMR), TM_EX, {k: TK[k]["per_vs_all"] for k in TK}, "need", need_pct, "trial%", trial_pct, "stor", stor_dn, stor_share)

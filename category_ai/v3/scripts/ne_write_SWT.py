"""12/21 새 판 SWT_28S(스웨터 = 가디건 KC + 풀오버 KP) 원고 — ne_write_MT.py · ne_write_PT.py 와 같은 틀·출력 형식.
숫자는 review/new/SWT_28S_calc.json · 팩(packs/SWT_28S.json) · research/ne/gap_SWT_28S.json 에서 바로 가져오고, 블록마다 근거(ev)를 붙인다.
문장 규칙: humanizer-kr · 주어·목적어(무엇의 무엇이 몇 %) · 라벨값 RAW 영어 · 헤드라인 '[근거] 때문에 [결론]'.
SWT 사정
  - 26S 모델 27개 · 25S 16개 · 27S 30개. 라벨 판정(ne_calc)에 쓴 7개 컬럼으로는 27S 모델에 걸리는 두 해 확인 조합이 없다.
    26S 원사 굵기는 's 단위(2/40's), 27S 는 nm 단위로만 적혀 같은 라벨이 없기 때문이다 → 확대 후보 12개는 라벨값 하나(Semi Fine · 중국 Front Small Logo)로만 판정됐다.
  - 판정 칸 밖의 핏 × 기장(Comfortable × Crop)이 두 해 모두 가장 뚜렷한 차이를 보여, 팩 스타일 표에서 직접 합산해 근거로 쓴다(ref: pack.…).
  - RED 게시물 없음, 27S 광택 칸 30개 모두 미입력.
  NE_PACKS=<abs>/new/r79/override/packs python scripts/ne_write_SWT.py  →  analysis/new/SWT_28S.json
"""
import json
import os
import re
from collections import Counter, defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
STEM, ITEM = "SWT_28S", "SWT"
C = json.loads((ROOT / f"review/new/{STEM}_calc.json").read_text(encoding="utf-8"))
PACKS = Path(os.environ["NE_PACKS"]) if os.environ.get("NE_PACKS") else ROOT / "packs"
PK = json.loads((PACKS / f"{STEM}.json").read_text(encoding="utf-8"))
G = json.loads((ROOT / f"research/ne/gap_{STEM}.json").read_text(encoding="utf-8"))
O, MK, PL, M = C["own"], C["market"], C["plan"], C["models27"]
CYL = PK["internal"]["styles"]["cy_all"]
LYL = PK["internal"]["styles"]["ly_all"]
CY = {s["part_cd"]: s for s in CYL}
NY = {s["part_cd"]: s for s in PK["internal"]["styles"]["ny_all"]}
MM = {m["code"]: m for m in M}
RN_ = {'ALL': '전체', 'KOR': '한국', 'CHN': '중국'}


def get(path):
    o = C
    for k in path.split("."):
        o = o[int(k)] if isinstance(o, list) else o[k]
    return o


def R(path, label):
    return {"ref": "calc." + path, "value": get(path), "label": label}


def E(value, label, ref):
    return {"ref": ref, "value": value, "label": label}


def combo(reg, name):
    for i, f in enumerate(O["combos"][reg]):
        if f["name"] == name:
            return i, f
    raise KeyError((reg, name))


def CR(reg, name, field, label):
    i, f = combo(reg, name)
    return R(f"own.combos.{reg}.{i}.{field}", f"{RN_[reg]} · {name} · {label}")


def CV(reg, name, field):
    return combo(reg, name)[1][field]


def SR(col, val, reg, field, label):
    return R(f"own.singles.{col}.{val}.{reg}.{field}", f"{O['singles'][col][val]['name']} · {RN_[reg]} · {label}")


def SV(col, val, reg, field):
    return O["singles"][col][val][reg][field]


def SN(col, val):
    return R(f"own.singles.{col}.{val}.ny_n", f"{O['singles'][col][val]['name']} · 27S 발주 모델 수")


f1 = lambda x: f"{x:.1f}"
n0 = lambda x: f"{round(x):,}"
nm26 = lambda code: f"{(CY.get(code) or {}).get('prdt_nm', '').strip()}({code})"
nm27 = lambda code: f"{MM[code]['name']}({code})"

# ── 팩 축(라이프스타일·핏·기장) 값 ───────────────────────────────
AXI = {a["key"]: i for i, a in enumerate(PK["internal"]["axes"])}


def AXV(key, val, field):
    return next(r for r in PK["internal"]["axes"][AXI[key]]["rows"] if r["value"] == val)[field]


def AX(key, val, field, label):
    ri = next(i for i, r in enumerate(PK["internal"]["axes"][AXI[key]]["rows"]) if r["value"] == val)
    return E(AXV(key, val, field), f"{val} · {label}", f"pack.internal.axes.{AXI[key]}.rows.{ri}.{field}")


# ── 팩 스타일 표 합산(판정 칸 밖: 핏 × 기장 · 소매 · 가디건/풀오버) ─────
def agg(rows, flt, ly=False):
    s = dict(n=0, stor=0.0, sale=0.0, KORs=0.0, KORa=0.0, CHNs=0.0, CHNa=0.0, KORn=0, CHNn=0)
    fs, fa = ("cl_stor", "cl_sale") if ly else ("stor", "sale")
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
            s[r + "n"] += 1 if (g.get(fs) or 0) > 0 else 0
    st = lambda a, b: round(a * 100 / b, 1) if b else None
    return dict(n=s["n"], st=st(s["sale"], s["stor"]), KOR=st(s["KORa"], s["KORs"]), CHN=st(s["CHNa"], s["CHNs"]), KORn=s["KORn"], CHNn=s["CHNn"], stor=round(s["stor"]))


lab = lambda x, k: (x.get("labels") or {}).get(k)
AGG = {}


def A_(key, desc, flt, ly=False):
    AGG[key] = (desc, agg(LYL if ly else CYL, flt, ly), "pack.internal.styles." + ("ly_all" if ly else "cy_all") + f" (합계: {desc})")
    return AGG[key][1]


def AE(key, field, label):
    desc, v, ref = AGG[key]
    return E(v[field], f"{desc} · {label}", ref)


fl = lambda f, l: (lambda x: lab(x, "FIT_INFO1") == f and lab(x, "LENGTH_NM") == l)
cc26 = A_("cc26", "26S Comfortable × Crop", fl("Comfortable", "Crop"))
cc25 = A_("cc25", "25S Comfortable × Crop", fl("Comfortable", "Crop"), ly=True)
or26 = A_("or26", "26S Over × Regular", fl("Over", "Regular"))
or25 = A_("or25", "25S Over × Regular", fl("Over", "Regular"), ly=True)
lr26 = A_("lr26", "26S Loose × Regular", fl("Loose", "Regular"))
sc26 = A_("sc26", "26S Slim × Crop", fl("Slim", "Crop"))
reg_rest = A_("reg_rest", "26S Regular 기장 중 3AKCM0161 제외", lambda x: lab(x, "LENGTH_NM") == "Regular" and x["part_cd"] != "3AKCM0161")
kc26 = A_("kc26", "26S 가디건(KC)", lambda x: x["part_cd"][2:4] == "KC")
kp26 = A_("kp26", "26S 풀오버(KP)", lambda x: x["part_cd"][2:4] == "KP")
kc25 = A_("kc25", "25S 가디건(KC)", lambda x: x["part_cd"][2:4] == "KC", ly=True)
kp25 = A_("kp25", "25S 풀오버(KP)", lambda x: x["part_cd"][2:4] == "KP", ly=True)
ss26 = A_("ss26", "26S Short Sleeve", lambda x: lab(x, "TYPE") == "Short Sleeve")
ls26 = A_("ls26", "26S Long Sleeve", lambda x: lab(x, "TYPE") == "Long Sleeve")
ss25 = A_("ss25", "25S Short Sleeve", lambda x: lab(x, "TYPE") == "Short Sleeve", ly=True)
ls25 = A_("ls25", "25S Long Sleeve", lambda x: lab(x, "TYPE") == "Long Sleeve", ly=True)
oc_cs = A_("oc_cs", "26S Open Collar × Comfortable × Short Sleeve", lambda x: lab(x, "NECK_TYPE") == "Open Collar" and lab(x, "FIT_INFO1") == "Comfortable" and lab(x, "TYPE") == "Short Sleeve")
co_cs = A_("co_cs", "26S Collar × Comfortable × Short Sleeve", lambda x: lab(x, "NECK_TYPE") == "Collar" and lab(x, "FIT_INFO1") == "Comfortable" and lab(x, "TYPE") == "Short Sleeve")
co_ol = A_("co_ol", "26S Collar·Open Collar × Over·Loose", lambda x: lab(x, "NECK_TYPE") in ("Collar", "Open Collar") and lab(x, "FIT_INFO1") in ("Over", "Loose"))
spc = A_("spc", "26S Sportive × Collar × Comfortable", lambda x: lab(x, "lifestyle") == "Sportive" and lab(x, "NECK_TYPE") == "Collar" and lab(x, "FIT_INFO1") == "Comfortable")
cro26 = A_("cro26", "26S Crochet(모두 Street)", lambda x: lab(x, "WEAVE") == "Crochet")

# 27S 구성(팩 ny_all) — 핏 × 기장 · 소매 · 가디건/풀오버 · 라이프스타일
ny_fl = Counter((lab(s, "FIT_INFO1"), lab(s, "LENGTH_NM")) for s in NY.values())
ny_kc = Counter(c[2:4] for c in NY)
ny_ty = Counter(lab(s, "TYPE") for s in NY.values())
NYE = lambda v, label: E(v, label, "pack.internal.styles.ny_all (센 수)")
reg_m = [m for m in M if lab(NY[m["code"]], "LENGTH_NM") == "Regular"]
loose_m = [m for m in M if m["fit"] == "Loose"]
semi_m = [m for m in M if m["fit"] == "Semi Over"]
cro27 = [m for m in M if m["labels"].get("WEAVE") == "Crochet"]
uf27 = [m for m in M if m["labels"].get("SLOT1_NM") == "Ultra Fine"]
q = lambda ms, r: round(sum(m["ord_kor"] if r == "KOR" else m["ord_chn"] for m in ms))
QE = lambda ms, r, label: E(q(ms, r), label, "calc.models27 (27S 발주 합계)")

A, LA = O["avg"], O["ly_avg"]
avg_ev = [R("own.avg.ALL", "SWT 전체 26S 판매율(%)"), R("own.avg.KOR", "한국 26S 평균 판매율(%)"), R("own.avg.CHN", "중국 26S 평균 판매율(%)"),
          R("own.ly_avg.ALL", "SWT 전체 25S 마감 판매율(%)"), R("own.ly_avg.KOR", "한국 25S 마감 평균 판매율(%)"), R("own.ly_avg.CHN", "중국 25S 마감 평균 판매율(%)")]
cnt = Counter(m["verdict"] for m in M)
ms = lambda v: [m for m in M if m["verdict"] == v]
up_m, hold_m, nob_m = ms("확대 후보"), ms("유지(판단 보류)"), ms("근거 없음")
mv = PL["moves"]
TOTK, TOTC = mv["KOR"]["total28"], mv["CHN"]["total28"]
qty_ev = [R("plan.moves.KOR.total27", "한국 27S 발주(pcs)"), R("plan.moves.KOR.total28", "한국 28S 제안(pcs)"), R("plan.moves.CHN.total27", "중국 27S 발주(pcs)"), R("plan.moves.CHN.total28", "중국 28S 제안(pcs)")]

# 주요 라벨값 이름
Y40, SF, UF, FSL, FL, RD, OC = "2/40's", "Semi Fine", "Ultra Fine", "Front Small Logo", "Front Lettering", "Round", "Open Collar"
Y40SF, Y40FSL, SFRD = "2/40's × Semi Fine", "2/40's × Front Small Logo", "Semi Fine × Round"
up_sf = [m for m in up_m if m["labels"].get("SLOT1_NM") == SF]
up_fsl_only = [m for m in up_m if m not in up_sf]

CNT = {"n27": len(M), "cut": cnt.get("제외 후보", 0), "shift": cnt.get("지역 재배정", 0), "up": cnt.get("확대 후보", 0), "hold": cnt.get("유지(판단 보류)", 0),
       "change": len(PL["change"]), "none": cnt.get("27S 발주 없음", 0), "cut_chn": 0, "chg_v": cnt.get("사양 변경", 0), "nob": cnt.get("근거 없음", 0),
       "up_sf": len(up_sf), "up_fsl": len(up_fsl_only), "hold_round": sum(1 for m in hold_m if m["labels"].get("NECK_TYPE") == RD),
       "reg27": len(reg_m), "loose27": len(loose_m), "semi27": len(semi_m), "cro27": len(cro27), "uf27": len(uf27),
       "up_loose": sum(1 for m in up_m if m["fit"] == "Loose"), "kor_models": sum(1 for m in M if m["ord_kor"] > 0),
       "kor_well": sum(1 for m in M if m["ord_kor"] > 0 and m["lifestyle"] == "Wellness")}
CNT["judged"] = CNT["n27"] - CNT["none"]
CNT["rec"] = CNT["judged"] - CNT["cut"]
CNT["keep"] = CNT["rec"] - CNT["up"] - CNT["shift"]
CL = {"n27": "27S 발주 모델 수", "cut": "제외 후보 모델 수", "shift": "지역 재배정 모델 수", "up": "확대 후보 모델 수", "hold": "유지(판단 보류) 모델 수",
      "change": "사양을 바꿀 수 있는 모델 수", "none": "27S 발주 없는 모델 수", "cut_chn": "제외 후보 중 중국에만 발주한 모델 수", "chg_v": "사양 변경 판정 모델 수", "nob": "근거 없음 모델 수",
      "judged": "판정한 27S 모델 수", "rec": "28S 추천 모델 수", "keep": "27S 발주대로 추천하는 모델 수", "up_sf": "확대 후보 중 Semi Fine 모델 수",
      "up_fsl": "확대 후보 중 중국 Front Small Logo 하나로만 판정된 모델 수", "hold_round": "유지(판단 보류) 중 Round 넥 모델 수",
      "reg27": "27S Regular 기장 모델 수", "loose27": "27S Loose 핏 모델 수", "semi27": "27S Semi Over 핏 모델 수", "cro27": "27S Crochet 조직 모델 수", "uf27": "27S Ultra Fine 모델 수",
      "up_loose": "확대 후보 중 Loose 핏 모델 수", "kor_models": "27S 한국 발주 모델 수", "kor_well": "27S 한국 발주 모델 중 Wellness 모델 수"}
CE = lambda *ks: [E(CNT[k], CL[k], "calc.models27 (센 수)") for k in ks]

# ── PART 1 자사 판매 ─────────────────────────────────────────────
p1_intro = dict(text=f"26S 스웨터(SWT) 판매율은 전체 {f1(A['ALL'])}%, 한국 {f1(A['KOR'])}%, 중국 {f1(A['CHN'])}%였고, 25S 마감 판매율은 전체 {f1(LA['ALL'])}%, 한국 {f1(LA['KOR'])}%, 중국 {f1(LA['CHN'])}%였습니다. "
                     f"스웨터는 26S 모델이 {O['n26']}개, 25S 모델이 {O['n25']}개, 27S 발주 모델이 {O['n27']}개라 라벨값 하나에 모델이 서너 개인 경우가 많습니다. 그래서 모델이 적거나 26S에서만 확인된 값은 '신호'로 적었습니다. "
                     f"라벨 판정에 쓴 컬럼은 원사 굵기, 그래픽 세부, 조직, 니트 두께, 광택, 넥 타입, 비침 {len(O['cols'])}개이고, 핏·기장·소매·가디건과 풀오버 구분은 팩 스타일 표에서 따로 합산했습니다.",
                ev=avg_ev + [R("own.n26", "26S SWT 모델 수"), R("own.n25", "25S SWT 모델 수"), R("own.n27", "27S SWT 발주 모델 수"), E(len(O["cols"]), "라벨 판정 컬럼 수", "calc.own.cols")])
p1_method = dict(text="먼저 라벨값 하나씩, 다음에 컬럼 2·3개 조합, 마지막으로 라이프스타일 × 핏 안의 사양을 봤습니다. 라벨값 하나는 해당 모델이 3개 이상이고, 판매율이 같은 지역 평균과 5%p 이상 차이 나며, 입고량 1위 모델을 빼도 같은 쪽일 때만 높거나 낮다고 판단했습니다. "
                      "25S 마감 판매율도 같은 쪽이면 '확실', 반대쪽이면 '엇갈림', 25S 모델이 모자라면 '26S만'으로 적었습니다. 조합은 해당 모델 4개 이상, 지역 평균과 6%p 이상 차이를 기준으로 판단했습니다. "
                      "니트 두께는 Ultra Fine·Fine·Semi Fine·Medium·Semi Bulky 순서로 실이 굵어지는 라벨입니다.",
                 ev=[], nocheck=True)

singles = [
    dict(tag="핏 × 기장 · 두 해 높음", text=f"Comfortable 핏 × Crop 기장 모델 {cc26['n']}개의 26S 판매율은 {f1(cc26['st'])}%로 SWT 전체 평균 {f1(A['ALL'])}%보다 높았고, 25S 마감에서도 {cc25['n']}개가 {f1(cc25['st'])}%로 평균 {f1(LA['ALL'])}%보다 높았습니다. "
                                    f"한국 판매율은 {f1(cc26['KOR'])}%, 중국 판매율은 {f1(cc26['CHN'])}%로 두 지역 모두 평균보다 높았습니다. 반대로 Over × Regular 모델 {or26['n']}개는 {f1(or26['st'])}%, Loose × Regular 모델 {lr26['n']}개는 {f1(lr26['st'])}%로 평균보다 낮았습니다. "
                                    f"그런데 27S 발주에서 Comfortable × Crop 모델은 {ny_fl[('Comfortable', 'Crop')]}개로 줄었고, 26S에 없던 Semi Over × Regular 모델 {ny_fl[('Semi Over', 'Regular')]}개와 Comfortable × Semi Crop 모델 {ny_fl[('Comfortable', 'Semi Crop')]}개가 새로 들어갔습니다.",
         ev=[AE("cc26", "n", "모델 수"), AE("cc26", "st", "판매율"), AE("cc25", "n", "모델 수"), AE("cc25", "st", "마감 판매율"), AE("cc26", "KOR", "한국 판매율"), AE("cc26", "CHN", "중국 판매율"),
             AE("or26", "n", "모델 수"), AE("or26", "st", "판매율"), AE("lr26", "n", "모델 수"), AE("lr26", "st", "판매율"), avg_ev[0], avg_ev[3],
             NYE(ny_fl[('Comfortable', 'Crop')], "27S Comfortable × Crop 모델 수"), NYE(ny_fl[('Semi Over', 'Regular')], "27S Semi Over × Regular 모델 수"), NYE(ny_fl[('Comfortable', 'Semi Crop')], "27S Comfortable × Semi Crop 모델 수")]),
    dict(tag="소매 · 넥 타입", text=f"Short Sleeve(반팔) 모델 {ss26['n']}개의 26S 판매율은 {f1(ss26['st'])}%로 Long Sleeve 모델 {ls26['n']}개의 {f1(ls26['st'])}%보다 높았고, 한국({f1(ss26['KOR'])}% 대 {f1(ls26['KOR'])}%)과 중국({f1(ss26['CHN'])}% 대 {f1(ls26['CHN'])}%) 모두 같았습니다. 25S 마감에서도 반팔 모델 {ss25['n']}개가 {f1(ss25['st'])}%로 긴팔 모델 {ls25['n']}개의 {f1(ls25['st'])}%보다 조금 높았습니다. "
                             f"반팔 중에서도 Open Collar × Comfortable 모델 {oc_cs['n']}개는 {f1(oc_cs['st'])}%, Collar × Comfortable 모델 {co_cs['n']}개는 {f1(co_cs['st'])}%였습니다. "
                             f"같은 Collar·Open Collar라도 Over·Loose 핏 모델 {co_ol['n']}개는 {f1(co_ol['st'])}%여서, 칼라보다 핏과 기장이 판매율을 가른 것으로 봅니다. 27S 발주 모델 {CNT['n27']}개 중 반팔 모델은 {ny_ty['Short Sleeve']}개입니다.",
         ev=[AE("ss26", "n", "모델 수"), AE("ss26", "st", "판매율"), AE("ls26", "n", "모델 수"), AE("ls26", "st", "판매율"), AE("ss26", "KOR", "한국 판매율"), AE("ls26", "KOR", "한국 판매율"),
             AE("ss26", "CHN", "중국 판매율"), AE("ls26", "CHN", "중국 판매율"), AE("ss25", "n", "모델 수"), AE("ss25", "st", "마감 판매율"), AE("ls25", "n", "모델 수"), AE("ls25", "st", "마감 판매율"), AE("oc_cs", "n", "모델 수"), AE("oc_cs", "st", "판매율"), AE("co_cs", "n", "모델 수"), AE("co_cs", "st", "판매율"),
             AE("co_ol", "n", "모델 수"), AE("co_ol", "st", "판매율"), NYE(ny_ty['Short Sleeve'], "27S 반팔 모델 수")] + CE("n27")),
    dict(tag="가디건 · 풀오버", text=f"26S 판매율은 가디건(KC) 모델 {kc26['n']}개가 {f1(kc26['st'])}%, 풀오버(KP) 모델 {kp26['n']}개가 {f1(kp26['st'])}%로 {f1(kc26['st'] - kp26['st'])}%p 차이였습니다. "
                                f"한국은 26S에 풀오버 판매율({f1(kp26['KOR'])}%)이 가디건({f1(kc26['KOR'])}%)보다 높았지만 25S 마감에는 가디건 {f1(kc25['KOR'])}%, 풀오버 {f1(kp25['KOR'])}%로 반대였고, "
                                f"중국은 두 해 모두 가디건이 조금 높았습니다(26S {f1(kc26['CHN'])}% 대 {f1(kp26['CHN'])}%, 25S 마감 {f1(kc25['CHN'])}% 대 {f1(kp25['CHN'])}%). "
                                f"가디건과 풀오버 구분만으로는 판매율이 두 해 같은 쪽으로 갈리지 않으므로, 28S 구성은 핏·기장·소매로 판단합니다. 27S 발주는 가디건 {ny_kc['KC']}개, 풀오버 {ny_kc['KP']}개입니다.",
         ev=[AE("kc26", "n", "모델 수"), AE("kc26", "st", "판매율"), AE("kp26", "n", "모델 수"), AE("kp26", "st", "판매율"), E(round(kc26['st'] - kp26['st'], 1), "26S 가디건 판매율 − 풀오버 판매율(%p)", "계산: 위 두 값의 차이"),
             AE("kp26", "KOR", "한국 판매율"), AE("kc26", "KOR", "한국 판매율"), AE("kc25", "KOR", "한국 마감 판매율"), AE("kp25", "KOR", "한국 마감 판매율"),
             AE("kc26", "CHN", "중국 판매율"), AE("kp26", "CHN", "중국 판매율"), AE("kc25", "CHN", "중국 마감 판매율"), AE("kp25", "CHN", "중국 마감 판매율"),
             NYE(ny_kc['KC'], "27S 가디건 모델 수"), NYE(ny_kc['KP'], "27S 풀오버 모델 수")]),
    dict(tag="원사 굵기 · 두 해 높음", text=f"원사 굵기 {Y40} 모델의 26S 판매율은 전체 {f1(SV('DENIER_YARN',Y40,'ALL','st'))}%, 한국 {f1(SV('DENIER_YARN',Y40,'KOR','st'))}%, 중국 {f1(SV('DENIER_YARN',Y40,'CHN','st'))}%로 세 기준 모두 같은 지역 평균보다 높았고, "
                                       f"25S 마감 판매율도 전체 {f1(SV('DENIER_YARN',Y40,'ALL','ly_st'))}%, 한국 {f1(SV('DENIER_YARN',Y40,'KOR','ly_st'))}%, 중국 {f1(SV('DENIER_YARN',Y40,'CHN','ly_st'))}%로 평균보다 높았습니다. "
                                       f"그러나 27S 발주 모델은 원사 굵기를 모두 nm 단위로 적어, 26S처럼 's 단위로 적힌 {Y40} 모델이 {O['singles']['DENIER_YARN'][Y40]['ny_n']}개입니다. 그래서 이 결과로는 27S 모델을 고를 수 없고, 28S 작업지시서에서 원사 굵기 단위를 맞춰야 비교할 수 있습니다.",
         ev=[SR("DENIER_YARN", Y40, r, k, l) for r in ("ALL", "KOR", "CHN") for k, l in (("st", "26S 판매율"), ("ly_st", "25S 마감 판매율"))] + [SN("DENIER_YARN", Y40)]),
    dict(tag="니트 두께", text=f"니트 두께 {SF} 모델 {SV('SLOT1_NM',SF,'ALL','n')}개의 전체 판매율은 26S {f1(SV('SLOT1_NM',SF,'ALL','st'))}%, 25S 마감 {f1(SV('SLOT1_NM',SF,'ALL','ly_st'))}%로 두 해 모두 SWT 전체 평균보다 높았습니다. "
                             f"반대로 가장 얇은 {UF} 모델 {SV('SLOT1_NM',UF,'ALL','n')}개의 26S 판매율은 {f1(SV('SLOT1_NM',UF,'ALL','st'))}%로 평균보다 낮았습니다(25S 모델이 없어 26S만). "
                             f"27S 발주에서 {SF} 모델은 {O['singles']['SLOT1_NM'][SF]['ny_n']}개로 줄었고, {UF} 모델은 {O['singles']['SLOT1_NM'][UF]['ny_n']}개로 니트 두께 값 중 가장 많습니다.",
         ev=[SR("SLOT1_NM", SF, "ALL", "n", "26S 모델 수"), SR("SLOT1_NM", SF, "ALL", "st", "26S 판매율"), SR("SLOT1_NM", SF, "ALL", "ly_st", "25S 마감 판매율"),
             SR("SLOT1_NM", UF, "ALL", "n", "26S 모델 수"), SR("SLOT1_NM", UF, "ALL", "st", "26S 판매율"), SN("SLOT1_NM", SF), SN("SLOT1_NM", UF)]),
    dict(tag="그래픽 세부", text=f"{FSL} 모델의 중국 판매율은 26S {f1(SV('GRAPHIC_DETAIL',FSL,'CHN','st'))}%, 25S 마감 {f1(SV('GRAPHIC_DETAIL',FSL,'CHN','ly_st'))}%로 두 해 모두 중국 평균보다 높았습니다. "
                               f"다만 25S 마감 판매율은 중국 25S 마감 평균 {f1(LA['CHN'])}%와 거의 같았고, 입고가 가장 많은 {nm26(SV('GRAPHIC_DETAIL',FSL,'CHN','top'))}를 빼면 26S 판매율이 {f1(SV('GRAPHIC_DETAIL',FSL,'CHN','ex_top_st'))}%로 내려갑니다. "
                               f"{FL} 모델 {SV('GRAPHIC_DETAIL',FL,'ALL','n')}개의 전체 판매율은 26S {f1(SV('GRAPHIC_DETAIL',FL,'ALL','st'))}%, 25S 마감 {f1(SV('GRAPHIC_DETAIL',FL,'ALL','ly_st'))}%로 두 해 모두 평균보다 낮았고, 27S에는 {FL} 모델이 없습니다.",
         ev=[SR("GRAPHIC_DETAIL", FSL, "CHN", "st", "26S 판매율"), SR("GRAPHIC_DETAIL", FSL, "CHN", "ly_st", "25S 마감 판매율"), avg_ev[5], SR("GRAPHIC_DETAIL", FSL, "CHN", "ex_top_st", "입고 1위 모델을 뺀 26S 판매율"),
             SR("GRAPHIC_DETAIL", FL, "ALL", "n", "26S 모델 수"), SR("GRAPHIC_DETAIL", FL, "ALL", "st", "26S 판매율"), SR("GRAPHIC_DETAIL", FL, "ALL", "ly_st", "25S 마감 판매율")]),
    dict(tag="넥 타입 · 두 해 낮음", text=f"{RD} 넥 모델 {SV('NECK_TYPE',RD,'ALL','n')}개의 전체 판매율은 26S {f1(SV('NECK_TYPE',RD,'ALL','st'))}%, 25S 마감 {f1(SV('NECK_TYPE',RD,'ALL','ly_st'))}%로 두 해 모두 평균보다 낮았고, 중국에서도 26S {f1(SV('NECK_TYPE',RD,'CHN','st'))}%, 25S 마감 {f1(SV('NECK_TYPE',RD,'CHN','ly_st'))}%로 낮았습니다. "
                                   f"{OC} 넥 모델의 26S 판매율은 {f1(SV('NECK_TYPE',OC,'ALL','st'))}%였지만, {nm26(SV('NECK_TYPE',OC,'ALL','top'))} 한 모델이 입고의 {f1(SV('NECK_TYPE',OC,'ALL','top_pct'))}%를 차지하고 이 모델을 빼면 {f1(SV('NECK_TYPE',OC,'ALL','ex_top_st'))}%입니다. 27S에는 {RD} 넥 모델과 {OC} 넥 모델이 각각 {O['singles']['NECK_TYPE'][RD]['ny_n']}개 있습니다.",
         ev=[SR("NECK_TYPE", RD, "ALL", "n", "26S 모델 수"), SR("NECK_TYPE", RD, "ALL", "st", "26S 판매율"), SR("NECK_TYPE", RD, "ALL", "ly_st", "25S 마감 판매율"), SR("NECK_TYPE", RD, "CHN", "st", "26S 판매율"), SR("NECK_TYPE", RD, "CHN", "ly_st", "25S 마감 판매율"),
             SR("NECK_TYPE", OC, "ALL", "st", "26S 판매율"), SR("NECK_TYPE", OC, "ALL", "top_pct", "입고 1위 모델 비중(%)"), SR("NECK_TYPE", OC, "ALL", "ex_top_st", "입고 1위 모델을 뺀 26S 판매율"), SN("NECK_TYPE", RD)]),
    dict(tag="조직 · 신호", text=f"26S Crochet 모델 {SV('WEAVE','Crochet','ALL','n')}개의 판매율은 {f1(SV('WEAVE','Crochet','ALL','st'))}%로 평균보다 낮았지만(26S만), 이 모델은 모두 Street 라이프스타일의 레터링 그래픽 모델이었습니다. "
                             f"27S Crochet 모델 {CNT['cro27']}개는 Wellness·Oldmoney의 {FSL} 모델이라 26S Crochet와 라벨이 많이 다릅니다. Pointelle 모델 {SV('WEAVE','Pointelle','ALL','n')}개도 {f1(SV('WEAVE','Pointelle','ALL','st'))}%로 낮았고(26S만), Rib 모델 {SV('WEAVE','Rib','ALL','n')}개는 {f1(SV('WEAVE','Rib','ALL','st'))}%였습니다.",
         ev=[SR("WEAVE", "Crochet", "ALL", "n", "26S 모델 수"), SR("WEAVE", "Crochet", "ALL", "st", "26S 판매율"), SR("WEAVE", "Pointelle", "ALL", "n", "26S 모델 수"), SR("WEAVE", "Pointelle", "ALL", "st", "26S 판매율"),
             SR("WEAVE", "Rib", "ALL", "n", "26S 모델 수"), SR("WEAVE", "Rib", "ALL", "st", "26S 판매율")] + CE("cro27")),
]

combos = [
    dict(tag="전체·중국 높음", text=f"두 해 모두 평균보다 높았던 조합은 {Y40}가 들어간 조합 두 개였습니다. {Y40SF} 모델 {CV('ALL',Y40SF,'n')}개의 전체 판매율은 26S {f1(CV('ALL',Y40SF,'st'))}%, 25S 마감 {f1(CV('ALL',Y40SF,'ly_st'))}%였고, 중국 판매율은 26S {f1(CV('CHN',Y40SF,'st'))}%였습니다. "
                                f"{Y40FSL} 모델 {CV('ALL',Y40FSL,'n')}개도 전체 26S {f1(CV('ALL',Y40FSL,'st'))}%, 25S 마감 {f1(CV('ALL',Y40FSL,'ly_st'))}%였습니다. 두 조합 모두 27S 발주 모델이 {CV('ALL',Y40SF,'ny_n')}개인데, 27S가 원사 굵기를 nm 단위로만 적었기 때문입니다.",
         ev=[CR("ALL", Y40SF, "n", "26S 모델 수"), CR("ALL", Y40SF, "st", "26S 판매율"), CR("ALL", Y40SF, "ly_st", "25S 마감 판매율"), CR("CHN", Y40SF, "st", "26S 판매율"),
             CR("ALL", Y40FSL, "n", "26S 모델 수"), CR("ALL", Y40FSL, "st", "26S 판매율"), CR("ALL", Y40FSL, "ly_st", "25S 마감 판매율"), CR("ALL", Y40SF, "ny_n", "27S 발주 모델 수")]),
    dict(tag="전체·중국 낮음", text=f"{SFRD} 모델 {CV('ALL',SFRD,'n')}개의 전체 판매율은 26S {f1(CV('ALL',SFRD,'st'))}%, 25S 마감 {f1(CV('ALL',SFRD,'ly_st'))}%로 두 해 모두 평균보다 낮았습니다. "
                                f"{SF} 하나는 판매율이 높았지만 {RD} 넥과 함께 쓴 모델은 낮았다는 뜻이고, 이 조합의 26S 모델은 Street·Sportive의 Over·Loose 모델이 대부분이었습니다. 27S에는 이 조합 모델이 {CV('ALL',SFRD,'ny_n')}개입니다.",
         ev=[CR("ALL", SFRD, "n", "26S 모델 수"), CR("ALL", SFRD, "st", "26S 판매율"), CR("ALL", SFRD, "ly_st", "25S 마감 판매율"), CR("ALL", SFRD, "ny_n", "27S 발주 모델 수")]),
]


def eff_ev(reg, name):
    i, f = combo(reg, name)
    return {"ref": f"calc.own.combos.{reg}.{i}.effect", "value": f["effect"], "label": f"{name} · 조합 효과(%p, 음수이면 예상보다 낮음)", "abs": True}


effects = [
    dict(tag="함께 써도 더 오르지 않음", text=f"{Y40}와 {SF}를 함께 쓴 모델 {CV('ALL',Y40SF,'n')}개의 26S 판매율은 {f1(CV('ALL',Y40SF,'st'))}%로, 두 값을 따로 본 차이를 더해 예상한 {f1(CV('ALL',Y40SF,'expect'))}%보다 {f1(-CV('ALL',Y40SF,'effect'))}%p 낮았습니다. "
                                    f"두 라벨값을 가진 26S 모델이 대부분 겹치기 때문이며, 이 조합은 두 사양의 효과를 더한 결과가 아니라 같은 모델 묶음을 두 번 센 결과로 봅니다.",
         ev=[CR("ALL", Y40SF, "n", "26S 모델 수"), CR("ALL", Y40SF, "st", "26S 판매율"), CR("ALL", Y40SF, "expect", "단독 값으로 예상한 판매율"), eff_ev("ALL", Y40SF)]),
]
OMC, SPC = "Oldmoney × Comfortable", "Sportive × Comfortable"
oc, sp = O["cells"][OMC], O["cells"][SPC]
CELLS = PK["internal"]["scale"]["category"]["cells"]["rows"]
ci = lambda ls, ft: next(i for i, x in enumerate(CELLS) if x["lifestyle"] == ls and x["fit"] == ft)
CELL = lambda ls, ft, field, label: E(CELLS[ci(ls, ft)][field], f"{ls} × {ft} · {label}", f"pack.internal.scale.category.cells.rows.{ci(ls, ft)}.{field}")
cells_note = dict(text=f"라이프스타일 × 핏은 28S 구성의 틀로만 씁니다. {OMC} 모델 {oc['n']}개의 26S 판매율은 전체 {f1(oc['st']['ALL'])}%, {SPC} 모델 {sp['n']}개는 {f1(sp['st']['ALL'])}%로 두 라이프스타일 × 핏 모두 SWT 평균보다 높았습니다. "
                       f"두 라이프스타일 × 핏 안에서 평균과 8%p 이상 다른 사양은 모두 모델 2개짜리라 표에는 남기지 않았습니다. 27S 발주 모델은 {OMC}가 {oc['ny_n']}개, {SPC}가 {sp['ny_n']}개이고, "
                       f"{SPC}의 27S 한국·중국 발주 합계는 26S 판매를 25S 마감 판매율로 팔 때 필요한 물량의 {CELLS[ci('Sportive', 'Comfortable')]['ord_vs_demand']}배입니다.",
                  ev=[R(f"own.cells.{OMC}.n", f"{OMC} 26S 모델 수"), R(f"own.cells.{OMC}.st.ALL", f"{OMC} 전체 26S 판매율"), R(f"own.cells.{SPC}.n", f"{SPC} 26S 모델 수"), R(f"own.cells.{SPC}.st.ALL", f"{SPC} 전체 26S 판매율"),
                      R(f"own.cells.{OMC}.ny_n", f"{OMC} 27S 모델 수"), R(f"own.cells.{SPC}.ny_n", f"{SPC} 27S 모델 수"), CELL("Sportive", "Comfortable", "ord_vs_demand", "27S 발주 대비 필요 물량 배수")])

# ── PART 2 시장 ──────────────────────────────────────────────────
tm = MK["tmall"]["kw"]
mu = MK["musinsa"]
ig = MK["insta"]
vc = MK["voc_cn"]
br = MK["brands"]
rv = {t["theme"]: t for t in mu["reviews"]}
low_t = min(mu["reviews"], key=lambda t: t["avg_grade"])
neg = {x["label"]: x for x in vc["overview"]["neg"]}
pos = {x["label"]: x for x in vc["overview"]["pos"]}
K_ = lambda pfx: next(k for k in tm if k.startswith(pfx))
TK = {k: K_(k) for k in ("가디건", "풀오버", "Collar", "Cable", "오픈워크", "Rib", "크롭", "Over", "Slim", "얇은", "울", "반팔")}
TR_ = lambda k, f, lb: R(f"market.tmall.kw.{TK[k]}.{f}", f"티몰 {TK[k]} · {lb}")
BK = lambda pfx: next(k for k in br["kw"] if k.startswith(pfx))
BR_ = lambda pfx: R(f"market.brands.kw.{BK(pfx)}.pct", f"경쟁사 {BK(pfx)} 상품 비중(%)")
D_ = mu["design"]
gl = {x["axis"] + "|" + x["value"]: x for x in G["overall_gaps"]}
gax = {r["value"]: r for r in G["axes"]["len"]["rows"]}
crop_g, short_g = gax["크롭(허리선)"], gax["숏(엉덩이)"]
GE = lambda v, label, path: E(v, label, "gap." + path)
cw = PK["china_weekly"]["mlb_cat_month"]
p2 = [
    dict(src="티몰", title="중국 티몰은 Rib·Crochet·크롭·칼라 니트의 상품당 판매량이 평균보다 많았고, 얇은 여름 원단은 적었습니다",
         saw=f"丰潮 API로 26S 판매 기간(3/1~8/31) 티몰 스웨터(가디건 开衫·풀오버) 신상 판매량 상위 {n0(MK['tmall']['n'])}개(MLB 제외)를 상품명 키워드로 나눴습니다. 상품당 판매량을 전체 평균 100으로 놓으면 "
             f"Rib(罗纹·坑条) {tm[TK['Rib']]['per_vs_all']}, 오픈워크(镂空) {tm[TK['오픈워크']]['per_vs_all']}, 크롭(短款) {tm[TK['크롭']]['per_vs_all']}, 칼라·폴로(翻领·POLO) {tm[TK['Collar']]['per_vs_all']}, 반팔(短袖) {tm[TK['반팔']]['per_vs_all']}이었습니다. "
             f"반면 Over(宽松) {tm[TK['Over']]['per_vs_all']}, 울·캐시미어(羊毛·羊绒) {tm[TK['울']]['per_vs_all']}, 얇은 여름 원단(薄款·冰丝) {tm[TK['얇은']]['per_vs_all']}으로 평균보다 적었습니다. "
             f"가디건(开衫) 상품은 상품 수의 {f1(tm[TK['가디건']]['n_pct'])}%, 판매량의 {f1(tm[TK['가디건']]['qty_pct'])}%였습니다. Cable(麻花) 상품은 상품당 판매량이 {tm[TK['Cable']]['per_vs_all']}이지만 상품이 {tm[TK['Cable']]['n']}개뿐입니다.",
         compare="티몰에서 크롭·칼라·반팔 니트가 많이 팔린 결과는 MLB 26S Comfortable × Crop 모델과 Collar·Open Collar 반팔 모델의 판매율이 높았던 결과와 같습니다. Over 상품이 적게 팔린 결과도 MLB Over·Loose 모델 판매율이 낮았던 결과와 같습니다. "
                 "반면 티몰에서 오픈워크 상품은 평균보다 많이 팔렸는데, MLB 26S Crochet·Pointelle 모델은 판매율이 낮았습니다. MLB Crochet 모델이 Street 레터링 모델이었던 점을 감안해, 조직 판단은 27S 판매율로 미룹니다.",
         use="28S 중국 모델은 Comfortable 핏 × Crop·Semi Crop 기장과 칼라 반팔을 기본으로 두고, 얇은 여름 원단(Ultra Fine) 모델은 27S 판매율을 본 뒤 수를 정합니다.",
         ev=[R("market.tmall.n", "티몰 상품 수"), E(100, "상품당 판매량 기준값(전체 평균)", "정의")] + [TR_(k, "per_vs_all", "상품당 판매량(전체 평균 100)") for k in ("Rib", "오픈워크", "크롭", "Collar", "반팔", "Over", "울", "얇은", "Cable")] +
            [TR_("가디건", "n_pct", "상품 수 비중(%)"), TR_("가디건", "qty_pct", "판매량 비중(%)"), TR_("Cable", "n", "상품 수")],
         imgs=[x for k in ("크롭", "Collar") for x in tm[TK[k]]["top"][:2]], verdict={"Crop": "같음", "반팔·칼라": "같음", "니트 두께": "같음", "조직": "다름", "Wellness": "자료 없음"}),
    dict(src="무신사", title="무신사 랭킹에서 Polo Sweater·반팔 스웨터의 랭킹 점수가 Zip Cardigan보다 높았습니다",
         saw=f"무신사 스웨터 랭킹 상품 {mu['n']}개(8/6~8/27) 중 Button-front Cardigan은 {f1(D_['Button-front Cardigan']['pct'])}%, Polo Sweater는 {f1(D_['Polo Sweater']['pct'])}%였습니다. "
             f"랭킹 점수 가운데값은 Short-sleeve Sweater {D_['Short-sleeve Sweater']['pts_med']:.1f}점, Polo Sweater {D_['Polo Sweater']['pts_med']:.1f}점, Crewneck Sweater {D_['Crewneck Sweater']['pts_med']:.1f}점, Cropped Cardigan {D_['Cropped Cardigan']['pts_med']:.1f}점, "
             f"Button-front Cardigan {D_['Button-front Cardigan']['pts_med']:.1f}점, Zip Cardigan {D_['Zip Cardigan']['pts_med']:.1f}점이었습니다.",
         compare=f"Polo Sweater·반팔 스웨터의 랭킹 점수가 높은 결과는 MLB 26S Collar·Open Collar 반팔 모델의 판매율이 높았던 결과와 같습니다. 27S Zip Up 모델 {sum(1 for s_ in NY.values() if lab(s_, 'NECK_TYPE') == 'Zip Up')}개는 무신사에서 점수가 가장 낮은 Zip Cardigan과 같은 디자인입니다.",
         use="28S 한국 모델은 칼라 반팔 스웨터를 기본으로 두고, Zip Up 가디건은 27S 한국 판매율을 본 뒤 모델 수를 정합니다.",
         ev=[R("market.musinsa.n", "무신사 랭킹 상품 수"), R("market.musinsa.design.Button-front Cardigan.pct", "Button-front Cardigan 비중(%)"), R("market.musinsa.design.Polo Sweater.pct", "Polo Sweater 비중(%)")] +
            [R(f"market.musinsa.design.{k}.pts_med", f"{k} 랭킹 점수 가운데값") for k in ("Short-sleeve Sweater", "Polo Sweater", "Crewneck Sweater", "Cropped Cardigan", "Button-front Cardigan", "Zip Cardigan")] +
            [NYE(sum(1 for s in NY.values() if lab(s, "NECK_TYPE") == "Zip Up"), "27S Zip Up 넥 모델 수")],
         verdict={"반팔·칼라": "같음", "Crop": "확인 필요"}),
    dict(src="무신사 후기", title="무신사 후기는 핏·사이즈 이야기가 가장 많았고, 평점이 가장 낮은 주제는 세탁·변형이었습니다",
         saw=f"무신사 경쟁 상품 후기 {n0(mu['n_reviews'])}건 중 핏·사이즈를 말한 후기가 {f1(rv['핏·사이즈']['mention_pct'])}%로 가장 많았고, 촉감·소재를 말한 후기가 {f1(rv['촉감·소재']['mention_pct'])}%, 기장을 말한 후기가 {f1(rv['기장']['mention_pct'])}%였습니다. "
             f"평점이 가장 낮은 주제는 {low_t['theme']}({low_t['avg_grade']:.2f}점)이었고, 낮은 평점 후기에는 원단에 보풀이 생기고 거칠어졌다는 내용이 있었습니다.",
         compare="무신사 후기에는 MLB Crop·Comfortable 모델 판매율이 높았던 결과를 직접 확인할 내용이 없습니다. 보풀·변형 불만은 중국 매장의 원단 불만(起球·勾丝)과 같은 내용입니다.",
         use="28S 품평에서 보풀과 세탁 후 변형 시험 결과를 모델마다 확인합니다.",
         ev=[R("market.musinsa.n_reviews", "후기 수"), E(rv["핏·사이즈"]["mention_pct"], "핏·사이즈 언급 비중(%)", "calc.market.musinsa.reviews"), E(rv["촉감·소재"]["mention_pct"], "촉감·소재 언급 비중(%)", "calc.market.musinsa.reviews"),
             E(rv["기장"]["mention_pct"], "기장 언급 비중(%)", "calc.market.musinsa.reviews"), E(low_t["avg_grade"], f"{low_t['theme']} 평균 평점", "calc.market.musinsa.reviews")],
         verdict={"Crop": "자료 없음"}),
    dict(src="경쟁사", title="경쟁사 카탈로그의 스웨터는 엉덩이 길이 기장이 가장 많아, MLB의 Crop 비중이 경쟁사보다 높았습니다",
         saw=f"경쟁 브랜드 {br['n_brand']}개의 스웨터 상품 {n0(br['n'])}개 중 엉덩이 길이 기장 상품은 {short_g['mkt']['경쟁사']}%, 허리선 크롭 상품은 {crop_g['mkt']['경쟁사']}%였습니다. "
             f"상품명 키워드로는 가디건 {f1(br['kw'][BK('가디건')]['pct'])}%, 울·캐시미어 {f1(br['kw'][BK('울')]['pct'])}%, 칼라·폴로 {f1(br['kw'][BK('Collar')]['pct'])}%, 크롭 {f1(br['kw'][BK('크롭')]['pct'])}%, 반팔 {f1(br['kw'][BK('반팔')]['pct'])}%였습니다.",
         compare=f"MLB 27S 발주의 Crop·Semi Crop 모델 비중은 {crop_g['mlb27']}%로 경쟁사보다 높습니다. 그러나 MLB 자사 판매에서는 Crop 모델 판매율이 두 해 모두 Regular 모델보다 높았으므로, 경쟁사 비중만으로 Crop 모델을 줄이지 않습니다. "
                 "경쟁사 카탈로그는 S/S와 F/W를 나누지 않아 울·캐시미어 상품이 많습니다.",
         use="경쟁사의 엉덩이 길이 크루넥 비중은 시장 추가 모델(시험 물량)의 근거로만 쓰고, 기본 구성의 기장 비중은 자사 판매로 정합니다.",
         ev=[R("market.brands.n_brand", "경쟁 브랜드 수"), R("market.brands.n", "경쟁사 상품 수"), GE(short_g["mkt"]["경쟁사"], "경쟁사 엉덩이 길이 기장 비중(%)", "axes.len.숏(엉덩이).mkt.경쟁사"),
             GE(crop_g["mkt"]["경쟁사"], "경쟁사 크롭 기장 비중(%)", "axes.len.크롭(허리선).mkt.경쟁사"), BR_("가디건"), BR_("울"), BR_("Collar"), BR_("크롭"), BR_("반팔"),
             GE(crop_g["mlb27"], "MLB 27S Crop·Semi Crop 모델 비중(%)", "axes.len.크롭(허리선).mlb27")],
         verdict={"Crop": "다름", "반팔·칼라": "확인 필요"}),
    dict(src="인스타", title="인스타 착장 게시물의 스웨터는 Button-front Cardigan과 크롭 기장이 가장 많았습니다",
         saw=f"인스타 시즌 게시물 {ig['season_posts']}건 중 디자인 라벨이 붙은 {ig['design']['labeled_posts']}건에서 Button-front Cardigan은 {f1(ig['design']['dist']['Button-front Cardigan'])}%, Crewneck Sweater는 {f1(ig['design']['dist']['Crewneck Sweater'])}%, "
             f"Short-sleeve Sweater는 {f1(ig['design']['dist']['Short-sleeve Sweater'])}%, Polo Sweater는 {f1(ig['design']['dist']['Polo Sweater'])}%였습니다. 기장 라벨 게시물 {ig['len']['labeled_posts']}건에서 크롭(허리선)은 {f1(ig['len']['dist']['크롭(허리선)'])}%였습니다(한 게시물에 여러 벌이 있으면 겹쳐 셉니다).",
         compare="인스타 착장에서 크롭 기장이 가장 많았던 결과는 MLB 26S Crop 모델의 판매율이 높았던 결과와 같습니다. 반팔·폴로 스웨터 게시물은 적어 MLB 칼라 반팔 결과를 확인하기 어렵습니다.",
         use="28S Crop·Semi Crop 기장 모델 비중은 27S 발주 수준으로 유지합니다.",
         ev=[R("market.insta.season_posts", "인스타 시즌 게시물 수"), R("market.insta.design.labeled_posts", "디자인 라벨 게시물 수")] +
            [R(f"market.insta.design.dist.{k}", f"{k} 비중(%)") for k in ("Button-front Cardigan", "Crewneck Sweater", "Short-sleeve Sweater", "Polo Sweater")] +
            [R("market.insta.len.labeled_posts", "기장 라벨 게시물 수"), R("market.insta.len.dist.크롭(허리선)", "크롭 비중(%)")],
         verdict={"Crop": "같음", "반팔·칼라": "자료 적음"}),
    dict(src="RED", title="RED에는 26S 판매 기간의 스웨터 착장 게시물이 없습니다",
         saw="샤오홍슈(RED) 수집 자료에는 26S 판매 기간(2/1~8/31)의 스웨터 착장 게시물이 없어, 중국 SNS 비교는 하지 않았습니다.",
         compare="중국 시장은 티몰 판매와 중국 매장 조사 응답으로만 확인했습니다.",
         use="28S 판단에는 쓰지 않습니다. 27S 판매 기간 RED 게시물이 모이면 다시 비교합니다.",
         ev=[], nocheck=True, verdict={"Crop": "자료 없음", "반팔·칼라": "자료 없음"}),
    dict(src="중국 VOC", title="중국 매장 불만은 핏(부해 보임)이 가장 많았고, 라이프스타일 중 Wellness 평가가 가장 낮았습니다",
         saw=f"MLB 중국 매장 조사 응답 {n0(vc['n_resp'])}건(스웨터 {vc['n_styles']}개 스타일)에서 불만이 가장 많은 주제는 핏({neg['版型']['n']}건), 원단·만듦새({neg['面料与做工']['n']}건), 기장({neg['衣长']['n']}건)이었습니다. "
             f"핏 불만 중 '입으면 부해 보인다(显胖·显壮)'가 {neg['版型']['ev'][0][1]}건, '체형을 탄다(挑身材)'가 {neg['版型']['ev'][1][1]}건이었고, 원단 불만 중 '보풀·올 뜯김·변형(起球·勾丝)'이 {neg['面料与做工']['ev'][0][1]}건이었습니다. "
             f"라이프스타일별 평가는 Wellness가 가장 낮았고(평균 대비 {vc['overview']['worst_ls']['gap']}점), 칭찬은 컬러가 무난하다(配色百搭)는 응답이 {pos['配色']['n']}건으로 가장 많았습니다.",
         compare="Wellness 평가가 가장 낮은 결과는 MLB 26S Wellness 모델 판매율이 SWT 평균보다 낮았던 결과와 같습니다. 핏 불만이 Wellness에 몰려 있어, 27S Wellness Loose 모델의 핏도 같은 불만을 받을 수 있습니다.",
         use="28S Wellness 모델은 품평에서 부해 보이는 정도를 다시 확인하고, 모든 모델의 보풀 시험 결과를 확인합니다.",
         ev=[R("market.voc_cn.n_resp", "중국 매장 조사 응답 수"), R("market.voc_cn.n_styles", "조사 스타일 수"), E(neg["版型"]["n"], "핏 불만 수", "calc.market.voc_cn.overview.neg"),
             E(neg["面料与做工"]["n"], "원단·만듦새 불만 수", "calc.market.voc_cn.overview.neg"), E(neg["衣长"]["n"], "기장 불만 수", "calc.market.voc_cn.overview.neg"),
             E(neg["版型"]["ev"][0][1], "부해 보임 불만 수", "calc.market.voc_cn.overview.neg"), E(neg["版型"]["ev"][1][1], "체형을 탐 불만 수", "calc.market.voc_cn.overview.neg"),
             E(neg["面料与做工"]["ev"][0][1], "보풀·올 뜯김·변형 불만 수", "calc.market.voc_cn.overview.neg"), E(vc["overview"]["worst_ls"]["gap"], "Wellness 평가 평균 대비(점)", "calc.market.voc_cn.overview.worst_ls", ) | {"abs": True},
             E(pos["配色"]["n"], "컬러 칭찬 수", "calc.market.voc_cn.overview.pos")],
         verdict={"Wellness": "같음", "니트 두께": "확인 필요"}),
]

# ── PART 3 합치기 ────────────────────────────────────────────────
claims = [
    dict(key="Crop", claim="Comfortable × Crop 모델은 두 해 모두 판매율이 높다", own="26S·25S 마감 모두 평균보다 높음(한국·중국 같음)", action=f"Comfortable × Crop·Semi Crop 모델 {ny_fl[('Comfortable', 'Crop')] + ny_fl[('Comfortable', 'Semi Crop')]}개를 28S에 유지하고, 리오더는 이 모델부터 늘림"),
    dict(key="반팔·칼라", claim="Collar·Open Collar 반팔 니트(Comfortable)는 판매율이 높다", own="26S만(모델 3개씩, 신호)", action=f"27S Comfortable × Open Collar 모델 {sum(1 for m in up_m if m['fit'] == 'Comfortable' and lab(NY[m['code']], 'NECK_TYPE') == OC)}개를 확대 후보 첫 묶음으로 둠"),
    dict(key="니트 두께", claim="Semi Fine 니트는 판매율이 높고, Ultra Fine 니트는 낮다", own="Semi Fine 두 해 높음, Ultra Fine 26S만", action="Ultra Fine 모델은 2027년 4월 27S 판매율로 다시 판단함"),
    dict(key="조직", claim="Crochet·Pointelle 모델은 판매율이 낮다", own="26S만(Street 레터링 모델 3개)", action="27S Crochet 모델은 27S 판매율로 판단함"),
    dict(key="Wellness", claim="Wellness 모델은 판매율이 평균보다 낮다", own="26S만(모델 3개, 25S 없음)", action=f"Wellness Loose × Regular 모델 {len(loose_m)}개는 27S 판매율 점검 대상"),
]
for cl in claims:
    vs = {c["src"]: c["verdict"].get(cl["key"], "자료 없음") for c in p2}
    same = sum(v == "같음" for v in vs.values())
    diff = sum(v == "다름" for v in vs.values())
    cl["sources"] = vs
    cl["same"], cl["diff"] = same, diff
    cl["grade"] = "확실" if same >= 2 and diff <= 1 else ("엇갈림" if diff > same else "조건부(자사 판매만)")

# ── PART 4 구성 ─────────────────────────────────────────────────
reg_q = {r: q(reg_m, r) for r in ("KOR", "CHN")}
loose_q = {r: q(loose_m, r) for r in ("KOR", "CHN")}
p4_intro = dict(text=f"27S 모델 {CNT['n27']}개를 모두 판정했고, 모델마다 27S 발주가 있는 지역의 판정만 봤습니다. 확대 후보는 {CNT['up']}개, 유지(판단 보류)는 {CNT['hold']}개, 근거 없음은 {CNT['nob']}개이고, 제외 후보·지역 재배정·사양 변경 모델은 없습니다. "
                     f"확대 후보 {CNT['up']}개는 두 해 확인된 조합이 아니라 라벨값 하나로만 판정됐습니다. {CNT['up_sf']}개는 {SF} 니트 두께로, 나머지 {CNT['up_fsl']}개는 중국 {FSL}로 판정됐는데, 중국 {FSL}의 25S 마감 판매율은 중국 평균과 거의 같았습니다. "
                     f"또 확대 후보 중 {CNT['up_loose']}개는 26S 판매율이 낮았던 Loose 핏 × Regular 기장 모델이라, 핏·기장으로 보면 반대 근거가 있습니다. 유지(판단 보류) {CNT['hold']}개 중 {CNT['hold_round']}개는 두 해 모두 판매율이 낮았던 {RD} 넥 모델입니다.",
                ev=CE("n27", "up", "hold", "nob", "up_sf", "up_fsl", "up_loose", "hold_round"))
p4_qty = dict(text=f"27S 발주 모델 {CNT['n27']}개의 28S 물량은 한국 {n0(TOTK)}pcs, 중국 {n0(TOTC)}pcs로 27S 발주와 같습니다. 제외 후보가 없어 확대 후보 모델로 옮길 물량이 없기 때문입니다. "
                   f"확대 후보 모델의 추가 물량은 2027년 4월 27S 판매율을 본 뒤 리오더로 정하고, 시장 추가 모델의 시험 물량은 이 물량에 따로 더합니다.",
              ev=qty_ev + CE("n27"))

# ── 28S 추천 상품(확대 후보 묶음 — 핏 × 기장 × 넥 기준) ─────────────
ROWS = PL["rows"]
GDEF = [
    ("Comfortable × Crop · Open Collar 반팔", lambda m: m["fit"] == "Comfortable" and lab(NY[m["code"]], "NECK_TYPE") == OC,
     lambda: (f"26S Open Collar × Comfortable 반팔 모델 {oc_cs['n']}개의 판매율은 {f1(oc_cs['st'])}%, Collar × Comfortable 반팔 모델 {co_cs['n']}개는 {f1(co_cs['st'])}%로 SWT 평균 {f1(A['ALL'])}%보다 높았고, "
              f"Comfortable × Crop 모델은 25S 마감에서도 {f1(cc25['st'])}%로 평균보다 높았습니다. 이 묶음은 확대 후보 중 핏·기장·넥 근거가 모두 맞는 모델입니다.",
              [AE("oc_cs", "n", "모델 수"), AE("oc_cs", "st", "판매율"), AE("co_cs", "n", "모델 수"), AE("co_cs", "st", "판매율"), avg_ev[0], AE("cc25", "st", "마감 판매율")]),
     [s["part_cd"] for s in CYL if lab(s, "NECK_TYPE") in ("Open Collar", "Collar") and lab(s, "FIT_INFO1") == "Comfortable" and lab(s, "TYPE") == "Short Sleeve"]),
    ("Loose × Regular (Wellness)", lambda m: m["fit"] == "Loose",
     lambda: (f"이 묶음은 {SF} 니트 두께나 중국 {FSL}로 확대 후보가 됐지만, 26S Loose × Regular 모델 {lr26['n']}개의 판매율은 {f1(lr26['st'])}%로 SWT 평균보다 낮았습니다. "
              f"중국 매장 조사에서도 Wellness 모델은 '부해 보인다'는 핏 불만이 가장 많았습니다. 그래서 리오더 순서는 가장 뒤에 둡니다.",
              [AE("lr26", "n", "모델 수"), AE("lr26", "st", "판매율")]),
     [s["part_cd"] for s in CYL if lab(s, "FIT_INFO1") == "Loose"]),
    ("Slim × Crop (Wellness Rib·Jacquard)", lambda m: m["fit"] == "Slim",
     lambda: (f"이 묶음은 중국 {FSL} 하나로 확대 후보가 됐습니다. 26S Slim × Crop 모델 {sc26['n']}개의 판매율은 {f1(sc26['st'])}%로 SWT 평균보다 낮았으므로, 핏 근거는 없습니다.",
              [AE("sc26", "n", "모델 수"), AE("sc26", "st", "판매율")]),
     [s["part_cd"] for s in CYL if lab(s, "FIT_INFO1") == "Slim"]),
    ("Semi Over × Regular", lambda m: m["fit"] == "Semi Over",
     lambda: (f"이 묶음은 중국 {FSL} 하나로 확대 후보가 됐습니다. Semi Over는 26S에 없던 핏이고, 가장 가까운 26S Over × Regular 모델 {or26['n']}개의 판매율은 {f1(or26['st'])}%로 평균보다 낮았습니다.",
              [AE("or26", "n", "모델 수"), AE("or26", "st", "판매율")]),
     [s["part_cd"] for s in CYL if lab(s, "FIT_INFO1") == "Over" and lab(s, "LENGTH_NM") == "Regular"]),
]
rec_groups, used = [], set()
for title, flt, whyf, ev26 in GDEF:
    mm = [m for m in up_m if flt(m) and m["code"] not in used]
    if not mm:
        continue
    used |= {m["code"] for m in mm}
    q27 = {r: q(mm, r) for r in ("KOR", "CHN")}
    q28 = {r: round(sum(ROWS[m["code"]][r] for m in mm)) for r in ("KOR", "CHN")}
    why, wev = whyf()
    qev = [E(q27[r], f"{RN_[r]} 27S 발주 합계(pcs)", "calc.plan.rows (합계)") for r in ("KOR", "CHN")] + [E(q28[r], f"{RN_[r]} 28S 추천 합계(pcs)", "calc.plan.rows (합계)") for r in ("KOR", "CHN")] + \
          [E(len(mm), "이 묶음의 27S 모델 수", "calc.models27 (센 수)")]
    regs = [RN_[r] for r in ("KOR", "CHN") if q28[r] > 0]
    qty_txt = f"27S 모델 {len(mm)}개를 27S 발주대로 " + ", ".join(f"{RN_[r]} {n0(q28[r])}pcs" for r in ("KOR", "CHN") if q28[r] > 0) + "로 추천합니다. 옮겨 받을 물량이 없어 지금은 늘리지 않고, 2027년 4월 27S 판매율이 SWT 평균보다 높으면 리오더 물량을 이 묶음부터 늘립니다." \
        if title.startswith("Comfortable") else \
        f"27S 모델 {len(mm)}개를 27S 발주대로 " + ", ".join(f"{RN_[r]} {n0(q28[r])}pcs" for r in ("KOR", "CHN") if q28[r] > 0) + "로 추천합니다. 2027년 4월 27S 판매율이 SWT 평균보다 낮으면 28S 물량을 다시 판단합니다."
    rec_groups.append(dict(title=title, region=" · ".join(regs), why=dict(text=why, ev=wev), qty=dict(text=qty_txt, ev=qev), codes=[m["code"] for m in mm], ev26=ev26))
add_reg = {r: round(sum(ROWS[m["code"]][r] - (m["ord_kor"] if r == "KOR" else m["ord_chn"]) for m in up_m)) for r in ("KOR", "CHN")}
g0n = len(rec_groups[0]["codes"])
rec_intro = dict(text=f"27S 발주 모델 {CNT['judged']}개 중 28S에 추천하는 모델은 {CNT['rec']}개입니다. 확대 후보 {CNT['up']}개는 제외 후보가 {CNT['cut']}개라 옮겨 받을 물량이 없어 27S 발주대로 추천하며, 확대 후보에 더한 물량은 한국 {n0(add_reg['KOR'])}pcs, 중국 {n0(add_reg['CHN'])}pcs입니다. "
                      f"확대 후보는 라벨값 하나로만 판정됐기 때문에, 아래에서는 핏 × 기장 × 넥으로 다시 묶어 근거가 맞는 순서로 놓았습니다. 첫 묶음인 Comfortable × Crop Open Collar 반팔 모델 {g0n}개가 리오더를 가장 먼저 늘릴 묶음입니다.",
                 ev=CE("judged", "rec", "up", "cut") + [E(add_reg[r], f"{RN_[r]} 확대 후보에 더한 물량(pcs)", "calc.plan.rows (합계)") for r in ("KOR", "CHN")] + [E(g0n, "첫 묶음 모델 수", "calc.models27 (센 수)")])

# ── 컬러 ────────────────────────────────────────────────────────
CO = C["color"]


def FR(r, fam, field, label):
    return R(f"color.region.{r}.fam.{fam}.{field}", f"{RN_[r]} · {fam} · {label}")


def FV(r, fam, field):
    return CO["region"][r]["fam"][fam][field]


def MX(r, fam):
    for i, x in enumerate(CO["mix27"][r]):
        if x["family"] == fam:
            return i, x
    raise KeyError(fam)


def MR(r, fam, field, label):
    return R(f"color.mix27.{r}.{MX(r, fam)[0]}.{field}", f"{RN_[r]} · {fam} · {label}")


MKC = CO["market"]
color_blocks = [
    dict(tag="white 비중", text=f"white 컬러 단위(스타일 × 컬러)는 26S 판매 비중이 한국 {f1(MX('KOR','white')[1]['sale_pct'])}%, 중국 {f1(MX('CHN','white')[1]['sale_pct'])}%로 두 지역 모두 가장 컸습니다. "
                                f"white 판매율은 한국 {f1(FV('KOR','white','st'))}%(평균 {f1(CO['region']['KOR']['avg'])}%), 중국 {f1(FV('CHN','white','st'))}%(평균 {f1(CO['region']['CHN']['avg'])}%)로 평균보다 높았지만 차이가 5%p 넘게 나지 않아 '확실'로 보지 않았습니다. "
                                f"27S 발주의 white 비중은 한국 {f1(MX('KOR','white')[1]['ord_pct'])}%, 중국 {f1(MX('CHN','white')[1]['ord_pct'])}%입니다.",
         ev=[MR("KOR", "white", "sale_pct", "26S 판매 비중(%)"), MR("CHN", "white", "sale_pct", "26S 판매 비중(%)"), FR("KOR", "white", "st", "26S 판매율"), R("color.region.KOR.avg", "한국 컬러 단위 26S 평균 판매율"),
             FR("CHN", "white", "st", "26S 판매율"), R("color.region.CHN.avg", "중국 컬러 단위 26S 평균 판매율"), MR("KOR", "white", "ord_pct", "27S 발주 비중(%)"), MR("CHN", "white", "ord_pct", "27S 발주 비중(%)")]),
    dict(tag="중국 blue", text=f"중국 27S 발주에서 blue 비중은 {f1(MX('CHN','blue')[1]['ord_pct'])}%로, 26S 중국 판매 비중 {f1(MX('CHN','blue')[1]['sale_pct'])}%보다 훨씬 큽니다. "
                               f"26S 중국 blue 컬러 단위는 {FV('CHN','blue','n')}개뿐이고 판매율은 {f1(FV('CHN','blue','st'))}%였으므로, blue 비중을 늘린 27S 결정은 26S 판매로 확인되지 않은 신호입니다.",
         ev=[MR("CHN", "blue", "ord_pct", "27S 발주 비중(%)"), MR("CHN", "blue", "sale_pct", "26S 판매 비중(%)"), FR("CHN", "blue", "n", "26S 컬러 단위 수"), FR("CHN", "blue", "st", "26S 판매율")]),
    dict(tag="한국 navy", text=f"한국 navy 컬러 단위의 26S 판매 비중은 {f1(MX('KOR','navy')[1]['sale_pct'])}%였지만 27S 한국 발주 비중은 {f1(MX('KOR','navy')[1]['ord_pct'])}%입니다. "
                               f"한국 navy 판매율은 26S {f1(FV('KOR','navy','st'))}%로 한국 평균보다 높았고 25S 상품 누적은 {f1(FV('KOR','navy','ly_st'))}%로 낮아, 두 해 결과가 달라 비중을 바꾸지 않습니다.",
         ev=[MR("KOR", "navy", "sale_pct", "26S 판매 비중(%)"), MR("KOR", "navy", "ord_pct", "27S 발주 비중(%)"), FR("KOR", "navy", "st", "26S 판매율"), FR("KOR", "navy", "ly_st", "25S 상품 누적 판매율")]),
    dict(tag="시장 컬러", text=f"무신사 스웨터 랭킹 상품의 컬러 비중은 black {MKC['musinsa']['dist']['black']}%, navy {MKC['musinsa']['dist']['navy']}%, grey {MKC['musinsa']['dist']['grey']}%였고 white는 {MKC['musinsa']['dist']['white']}%였습니다. "
                               f"경쟁사 상품 전체에서도 grey {MKC['competitors']['all']['dist']['grey']}%, black {MKC['competitors']['all']['dist']['black']}%, white {MKC['competitors']['all']['dist']['white']}%로, white 위주인 MLB 구성과 다릅니다.",
         ev=[E(MKC["musinsa"]["dist"][k], f"무신사 {k} 비중(%)", f"calc.color.market.musinsa.dist.{k}") for k in ("black", "navy", "grey", "white")] +
            [E(MKC["competitors"]["all"]["dist"][k], f"경쟁사 {k} 비중(%)", f"calc.color.market.competitors.all.dist.{k}") for k in ("grey", "black", "white")]),
    dict(tag="28S 컬러 물량", text="두 해 모두 확인된 컬러 계열이 한국과 중국 모두 없어, 28S 컬러 물량은 모델마다 27S 컬러 발주 비중 그대로 둡니다. 시장의 black·grey 비중은 시장 추가 모델의 컬러를 정할 때만 씁니다.", ev=[], nocheck=True),
]
top_color = dict(text=f"두 해 모두 확인된 컬러 계열이 없기 때문에, 28S 컬러 물량은 27S 발주 비중(white 한국 {f1(MX('KOR','white')[1]['ord_pct'])}%, 중국 {f1(MX('CHN','white')[1]['ord_pct'])}%)대로 둡니다. "
                      f"중국 blue 비중({f1(MX('CHN','blue')[1]['ord_pct'])}%)은 26S 판매 비중 {f1(MX('CHN','blue')[1]['sale_pct'])}%보다 커서 2027년 4월 27S 판매율로 다시 판단합니다.",
                 ev=[MR("KOR", "white", "ord_pct", "27S 발주 비중(%)"), MR("CHN", "white", "ord_pct", "27S 발주 비중(%)"), MR("CHN", "blue", "ord_pct", "27S 발주 비중(%)"), MR("CHN", "blue", "sale_pct", "26S 판매 비중(%)")])

# ── 컬럼별 순위(라벨값 하나씩 전부) ─────────────────────────────
COLK = {"DENIER_YARN": "원사 굵기", "GRAPHIC_DETAIL": "그래픽 세부", "WEAVE": "조직", "SLOT1_NM": "니트 두께", "GU": "광택", "NECK_TYPE": "넥 타입", "SHEER": "비침"}
SG = O["singles"]
col_rank = []
for col, vals in SG.items():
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
            same = (f" 25S 마감에서도 {nm(v1)} 모델 판매율이 {f1(l1[1]['ly_st'])}%로 가장 높았습니다." if l1[0] == v1 else f" 25S 마감에서는 {nm(l1[0])} 모델 판매율이 {f1(l1[1]['ly_st'])}%로 가장 높았습니다.")
            ev.append({"ref": f"calc.own.singles.{col}.{l1[0]}.{r}.ly_st", "value": l1[1]["ly_st"], "label": f"{RN_[r]} · {nm(l1[0])} · 25S 마감 판매율"})
        dom = ""
        domf = lambda x: x.get("top_pct", 0) >= 50 and x.get("ex_top_st") is not None and abs(x["st"] - x["ex_top_st"]) >= 5
        if domf(a1):
            nx = next(((v, x) for v, x in vs[1:] if not domf(x)), None)
            dom = f" 다만 {nm(v1)} 모델은 입고가 가장 많은 모델 한 개가 입고의 {f1(a1['top_pct'])}%를 차지하고, 이 모델을 빼면 판매율이 {f1(a1['ex_top_st'])}%입니다."
            ev += [{"ref": f"calc.own.singles.{col}.{v1}.{r}.top_pct", "value": a1["top_pct"], "label": f"{RN_[r]} · {nm(v1)} · 입고 1위 모델 비중"},
                   {"ref": f"calc.own.singles.{col}.{v1}.{r}.ex_top_st", "value": a1["ex_top_st"], "label": f"{RN_[r]} · {nm(v1)} · 입고 1위 뺀 판매율"}]
            if nx and nx[0] != v9:
                dom += f" 그래서 실제로 가장 높은 값은 {nm(nx[0])} 모델 {nx[1]['n']}개의 {f1(nx[1]['st'])}%로 봅니다."
                ev += [{"ref": f"calc.own.singles.{col}.{nx[0]}.{r}.st", "value": nx[1]["st"], "label": f"{RN_[r]} · {nm(nx[0])} · 26S 판매율"}, {"ref": f"calc.own.singles.{col}.{nx[0]}.{r}.n", "value": nx[1]["n"], "label": f"{RN_[r]} · {nm(nx[0])} · 26S 모델 수"}]
        regs.append(f"{RN_[r]} 26S 판매율은 {nm(v1)} 모델 {a1['n']}개가 {f1(a1['st'])}%로 가장 높고, {nm(v9)} 모델 {a9['n']}개가 {f1(a9['st'])}%로 가장 낮았습니다.{dom}{same}")
        ev += [{"ref": f"calc.own.singles.{col}.{v1}.{r}.st", "value": a1["st"], "label": f"{RN_[r]} · {nm(v1)} · 26S 판매율"}, {"ref": f"calc.own.singles.{col}.{v1}.{r}.n", "value": a1["n"], "label": f"{RN_[r]} · {nm(v1)} · 26S 모델 수"},
               {"ref": f"calc.own.singles.{col}.{v9}.{r}.st", "value": a9["st"], "label": f"{RN_[r]} · {nm(v9)} · 26S 판매율"}, {"ref": f"calc.own.singles.{col}.{v9}.{r}.n", "value": a9["n"], "label": f"{RN_[r]} · {nm(v9)} · 26S 모델 수"}]
    if col == "DENIER_YARN":
        regs.append(f"27S 발주 모델 {CNT['n27']}개는 원사 굵기를 모두 nm 단위로 적어, 26S에서 판매율이 높았던 's 단위 값과 같은 라벨의 27S 모델이 없습니다.")
        ev.append(E(CNT["n27"], "27S 발주 모델 수", "calc.models27 (센 수)"))
    if col == "GU":
        regs.append("27S 발주 모델 30개는 광택 칸이 모두 미입력이라, 광택 결과로는 27S 모델을 고를 수 없습니다.")
        ev.append(E(CNT["n27"], "27S 발주 모델 수", "calc.models27 (센 수)"))
    if regs:
        col_rank.append(dict(col=col, tag=COLK.get(col, col), text=" ".join(regs), ev=ev))

# ── 라이프스타일(팩 축) ─────────────────────────────────────────
LSV = lambda ls, f: AXV("lifestyle", ls, f)
LSE = lambda ls, f, label: AX("lifestyle", ls, f, label)
SCL = {x["value"]: (i, x) for i, x in enumerate(PK["internal"]["scale"]["lifestyles"])}
VB = lambda ls, r: SCL[ls][1]["regions"][r]["vol_base"]
VBE = lambda ls, r, label: E(VB(ls, r), f"{ls} · {label}", f"pack.internal.scale.lifestyles.{SCL[ls][0]}.regions.{r}.vol_base")
kor_well_q = round(sum(m["ord_kor"] for m in M if m["lifestyle"] == "Wellness"))
SUMC = PK["internal"]["summary"]["CHN"]["cy"]
chn_up = (mv["CHN"]["total27"] / SUMC["stor"] - 1) * 100

# ── 맨 위 결론 · PART 5 결정 ─────────────────────────────────────
top_new = [
    dict(text=f"Comfortable × Crop 모델의 판매율이 26S {f1(cc26['st'])}%, 25S 마감 {f1(cc25['st'])}%로 두 해 모두 SWT 평균(26S {f1(A['ALL'])}%, 25S {f1(LA['ALL'])}%)보다 높았기 때문에, 28S에는 27S 발주 모델 {CNT['judged']}개를 모두 추천하고 리오더는 Comfortable × Crop Open Collar 반팔 모델 {g0n}개부터 늘립니다. "
              f"제외 후보가 없어 27S 발주 모델의 28S 물량은 한국 {n0(TOTK)}pcs, 중국 {n0(TOTC)}pcs로 27S 발주와 같고, 시장 추가 모델의 시험 물량은 이 물량에 따로 더합니다.",
         ev=[AE("cc26", "st", "판매율"), AE("cc25", "st", "마감 판매율"), avg_ev[0], avg_ev[3], E(g0n, "첫 묶음 모델 수", "calc.models27 (센 수)")] + CE("judged") + qty_ev),
    dict(text=f"니트 두께 {SF} 모델의 판매율이 26S {f1(SV('SLOT1_NM',SF,'ALL','st'))}%, 25S 마감 {f1(SV('SLOT1_NM',SF,'ALL','ly_st'))}%로 두 해 모두 SWT 평균보다 높았고 가장 얇은 {UF} 모델은 26S {f1(SV('SLOT1_NM',UF,'ALL','st'))}%로 낮았기 때문에, "
              f"27S에서 {SF} 모델 {O['singles']['SLOT1_NM'][SF]['ny_n']}개는 28S에 유지하고 {UF} 모델 {CNT['uf27']}개(중국 {n0(q(uf27, 'CHN'))}pcs)는 2027년 4월 27S 판매율이 SWT 평균보다 낮으면 28S 물량을 줄이는 점검 대상으로 둡니다. "
              f"원사 굵기는 26S {Y40}가 두 해 모두 높았지만 27S가 nm 단위로만 적혀 있어, 28S 작업지시서에서 단위를 맞춘 뒤 비교합니다.",
         ev=[SR("SLOT1_NM", SF, "ALL", "st", "26S 판매율"), SR("SLOT1_NM", SF, "ALL", "ly_st", "25S 마감 판매율"), SR("SLOT1_NM", UF, "ALL", "st", "26S 판매율"), SN("SLOT1_NM", SF), QE(uf27, "CHN", "27S Ultra Fine 모델 중국 발주(pcs)")] + CE("uf27")),
    top_color,
    dict(text=f"중국 27S 발주 {n0(mv['CHN']['total27'])}pcs는 26S 중국 입고 {n0(SUMC['stor'])}pcs보다 {f1(chn_up)}% 많은데 26S 중국 판매율은 {f1(A['CHN'])}%로 25S 마감 {f1(LA['CHN'])}%보다 {f1(LA['CHN'] - A['CHN'])}%p 낮았기 때문에, 중국 리오더는 27S 판매율을 본 뒤 정합니다. "
              f"한국은 27S 발주 모델 {CNT['kor_models']}개 중 {CNT['kor_well']}개({n0(kor_well_q)}pcs)가 26S 한국 판매율 {f1(LSV('Wellness','kor_st'))}%(한국 평균 {f1(A['KOR'])}%)였던 Wellness 모델이므로, 한국 Wellness 모델 수는 2027년 4월 27S 한국 판매율을 보고 정합니다.",
         ev=[R("plan.moves.CHN.total27", "중국 27S 발주(pcs)"), E(SUMC["stor"], "26S 중국 입고(pcs)", "pack.internal.summary.CHN.cy.stor"), E(round(chn_up, 1), "중국 27S 발주 ÷ 26S 중국 입고 − 1(%)", "계산: 위 두 값"),
             avg_ev[2], avg_ev[5], E(round(LA['CHN'] - A['CHN'], 1), "중국 25S 마감 − 26S 판매율(%p)", "계산: own.ly_avg.CHN − own.avg.CHN"),
             E(kor_well_q, "한국 Wellness 27S 발주(pcs)", "calc.models27 (27S 발주 합계)"), LSE("Wellness", "kor_st", "한국 26S 판매율"), avg_ev[1]] + CE("kor_models", "kor_well")),
]

sp_row = CELLS[ci("Sportive", "Comfortable")]
p5 = [
    dict(text=f"Sportive × Comfortable 모델 {sp['n']}개의 26S 판매율은 {f1(sp['st']['ALL'])}%로 SWT 평균보다 높았고, 그중 Collar × Comfortable 모델 {spc['n']}개는 {f1(spc['st'])}%였습니다. 그런데 27S Sportive × Comfortable 모델은 {sp['ny_n']}개이고 칼라 니트가 없습니다. "
              f"27S 발주 합계는 26S만큼 팔고 25S 마감 판매율을 낼 때 필요한 물량의 {sp_row['ord_vs_demand']}배입니다. 28S Sportive에 Collar 반팔 니트를 새로 더할지 정합니다.",
         ev=[R(f"own.cells.{SPC}.n", f"{SPC} 26S 모델 수"), R(f"own.cells.{SPC}.st.ALL", f"{SPC} 전체 26S 판매율"), AE("spc", "n", "모델 수"), AE("spc", "st", "판매율"), R(f"own.cells.{SPC}.ny_n", f"{SPC} 27S 모델 수"),
             CELL("Sportive", "Comfortable", "ord_vs_demand", "27S 발주 대비 필요 물량 배수")]),
    dict(text=f"확대 후보 {CNT['up']}개는 옮겨 받을 물량이 없어 27S 발주대로 추천했습니다. 2027년 4월 27S 판매율에서 Comfortable × Crop Open Collar 반팔 모델 {g0n}개의 판매율이 SWT 평균보다 높으면, 28S 리오더 물량을 이 모델부터 늘릴지 정합니다. "
              f"확대 후보 중 Loose 핏 모델 {CNT['up_loose']}개는 26S 판매율이 낮았던 핏이라 리오더 순서에서 뒤에 둡니다.",
         ev=CE("up", "up_loose") + [E(g0n, "첫 묶음 모델 수", "calc.models27 (센 수)")]),
    dict(text=f"27S Regular 기장 모델 {CNT['reg27']}개의 발주는 한국 {n0(reg_q['KOR'])}pcs, 중국 {n0(reg_q['CHN'])}pcs입니다. 26S Regular 기장 모델 중 클래식 모노그램 톤톤 가디건(3AKCM0161)은 {f1(CY['3AKCM0161']['st'])}%로 평균에 가까웠지만, 나머지 Regular 모델 {reg_rest['n']}개는 {f1(reg_rest['st'])}%였습니다. "
              f"2027년 4월 27S 판매율에서 모노그램 톤톤 가디건이 아닌 Regular 모델이 SWT 평균보다 낮으면, 28S에서 이 모델들의 물량을 줄일지 정합니다.",
         ev=[E(CNT["reg27"], CL["reg27"], "calc.models27 (센 수)"), QE(reg_m, "KOR", "27S Regular 모델 한국 발주(pcs)"), QE(reg_m, "CHN", "27S Regular 모델 중국 발주(pcs)"),
             E(CY["3AKCM0161"]["st"], "3AKCM0161 26S 판매율", "pack.internal.styles.cy_all.3AKCM0161.st"), AE("reg_rest", "n", "모델 수"), AE("reg_rest", "st", "판매율")]),
    dict(text=f"27S 원사 굵기는 모두 nm 단위로 적혀, 두 해 모두 판매율이 높았던 26S {Y40}(전체 26S {f1(SV('DENIER_YARN',Y40,'ALL','st'))}%) 모델과 같은 라벨의 27S 모델이 없습니다. 28S 작업지시서에서 원사 굵기 단위를 하나로 맞출지 정합니다. "
              f"27S 광택 칸도 모델 {CNT['n27']}개가 모두 미입력이라, 두 해 모두 판매율이 낮았던 Semi Matt 광택 여부를 27S 모델에서 확인할 수 없습니다.",
         ev=[SR("DENIER_YARN", Y40, "ALL", "st", "26S 판매율")] + CE("n27")),
    dict(text="2027년 4월 27S 판매율로는 26S에 없던 Semi Over 핏과 Semi Crop 기장 모델, Wellness·Oldmoney Crochet 모델, Embossed·Cable Mix 조직 모델, 중국 blue 컬러 모델을 확인합니다.", ev=[], nocheck=True),
]
rules = ["라벨값 하나: 해당 26S 모델이 3개 이상이고, 26S 판매율이 같은 지역 평균과 5%p 이상 차이 나며, 입고량 1위 모델을 빼도 같은 쪽이어야 높거나 낮다고 봅니다.",
         "두 해 확인: 같은 라벨값의 25S 마감 모델이 3개 이상이면 25S 마감 판매율도 봅니다. 같은 쪽이면 '확실', 반대쪽이면 '엇갈림'이고, 3개 미만이면 '26S만'입니다.",
         "조합: 컬럼 2·3개를 묶습니다. 같은 묶음의 컬럼끼리는 묶지 않고, 모델 60% 이상이 가진 값도 뺍니다. 해당 모델이 4개 이상이고, 입고량 1위 모델 비중이 70% 미만이며, 지역 평균과 6%p 이상 차이 나야 합니다.",
         "핏 × 기장 · 소매 · 가디건/풀오버: 라벨 판정 컬럼이 아니라서 팩 스타일 표의 26S·25S 입고와 판매를 그대로 더해 판매율을 냈습니다. 가디건과 풀오버는 품번 3~4번째 글자(KC·KP)로 나눴습니다.",
         "27S 모델 판정: 27S 발주가 있는 지역만 봅니다. 발주한 모든 지역에서 판매율이 낮은 조합에만 해당하면 제외 후보, 두 지역에 발주했는데 한 지역만 높으면 지역 재배정, 높은 조합·라벨값에만 해당하면 확대 후보입니다.",
         "28S 물량: 제외 후보 물량을 같은 지역 확대 후보 모델에 27S 발주 비율대로 나누고 모델마다 27S 발주의 50%까지만 늘립니다. 옮길 물량이 없으면 확대 후보도 27S 발주대로 둡니다."]
gaps = [f"27S 발주 모델 {CNT['n27']}개는 원사 굵기를 nm 단위로만 적어, 26S의 's 단위 값({Y40}·2/30's 등)과 같은 라벨이 없습니다. 그래서 두 해 확인된 {Y40} 조합 2개에 해당하는 27S 모델을 찾지 못했습니다.",
        f"27S 발주 모델 {CNT['n27']}개는 광택 칸이 모두 미입력입니다.",
        "핏(Semi Over)과 기장(Semi Crop)은 26S에 없던 값이라, 해당 27S 모델은 26S 판매로 판단하지 못했습니다.",
        f"26S Wellness 모델은 3개, 25S Wellness 모델은 없어 Wellness 판단은 26S 신호입니다. 한국 26S 모델은 {sum(1 for s in CYL if ((s.get('reg') or {}).get('KOR') or {}).get('stor'))}개뿐입니다.",
        "RED(샤오홍슈) 수집 자료에 26S 판매 기간의 스웨터 게시물이 없어 중국 SNS 비교를 하지 못했습니다.",
        "티몰 상위 상품에는 26年 가을·겨울 신상(26秋冬·早秋)이 섞여 있고, 경쟁사 카탈로그도 S/S와 F/W를 나누지 않습니다.",
        "중국 매장 조사 응답에는 가을·겨울용 스웨터 평가(보온 칭찬 등)가 섞여 있어, S/S 모델만의 평가로 보기 어렵습니다.",
        "컬러 분석의 25S 판매율은 25S 상품의 지금까지 누적 판매율이라, 라벨 분석의 25S 마감 판매율과 기준이 다릅니다."]

head_lines = [
    f"Comfortable × Crop 모델의 판매율이 26S·25S 마감 두 해 모두 SWT 평균보다 높았기 때문에, 28S에는 27S 발주 모델 {CNT['judged']}개를 모두 추천하고 리오더는 Comfortable × Crop Open Collar 반팔 모델 {g0n}개부터 늘립니다.",
    f"· 확대 후보 {CNT['up']}개 — 두 해 확인된 조합이 아니라 {SF} 니트 두께·중국 {FSL} 라벨값 하나로만 판정됐고, 그중 {CNT['up_loose']}개는 26S 판매율이 낮았던 Loose × Regular 모델입니다.",
    f"· 물량 — 제외 후보가 {CNT['cut']}개라 옮길 물량이 없어, 27S 발주 모델의 28S 물량은 한국 {n0(TOTK)}pcs, 중국 {n0(TOTC)}pcs로 27S 발주와 같습니다.",
    f"· 구성 — 27S는 Comfortable × Crop 모델을 26S {cc26['n']}개에서 {ny_fl[('Comfortable', 'Crop')]}개로 줄이고 Semi Over·Loose × Regular 모델을 {ny_fl[('Semi Over', 'Regular')] + ny_fl[('Loose', 'Regular')]}개 넣었으므로, 이 {ny_fl[('Semi Over', 'Regular')] + ny_fl[('Loose', 'Regular')]}개는 2027년 4월 27S 판매율로 점검합니다.",
    f"· 지역 — 중국 27S 발주는 26S 중국 입고보다 {f1(chn_up)}% 많고, 한국 27S 발주 모델 {CNT['kor_models']}개 중 {CNT['kor_well']}개는 26S 판매율이 한국 평균보다 낮았던 Wellness 모델입니다.",
]
headline = dict(text="\n".join(head_lines),
                ev=CE("judged", "up", "up_loose", "cut", "kor_models", "kor_well") + [E(round(chn_up, 1), "중국 27S 발주 ÷ 26S 중국 입고 − 1(%)", "계산"), E(g0n, "첫 묶음 모델 수", "calc.models27 (센 수)"), R("plan.moves.KOR.total28", "한국 28S 제안(pcs)"), R("plan.moves.CHN.total28", "중국 28S 제안(pcs)"),
                                                                                      AE("cc26", "n", "모델 수"), NYE(ny_fl[('Comfortable', 'Crop')], "27S Comfortable × Crop 모델 수"),
                                                                                      NYE(ny_fl[('Semi Over', 'Regular')] + ny_fl[('Loose', 'Regular')], "27S Semi Over·Loose × Regular 모델 수")])

out = dict(stem=STEM, title="SWT 28S — 라벨 조합으로 본 26S 판매와 28S 구성", as_of="2026-12-21",
           top=top_new, rec=dict(intro=rec_intro, groups=rec_groups), headline=headline, color=color_blocks, col_rank=col_rank,
           p1=dict(intro=p1_intro, method=p1_method, singles=singles, combos=combos, effects=effects, cells_note=cells_note),
           p2=p2, p3=claims, p4=dict(intro=p4_intro, qty=p4_qty), p5=p5, gaps=gaps, rules=rules, counts=CNT,
           decisions_extra=[
               dict(question="28S Sportive × Comfortable에 Collar 반팔 니트를 신규로 더할까?", options=["2027년 4월 27S 판매율을 보고 더합니다", "더하지 않습니다"], recommend="2027년 4월 27S 판매율을 보고 더합니다", why=p5[0]["text"]),
               dict(question="28S 작업지시서의 원사 굵기 단위를 하나로 맞출까?", options=["한 단위로 맞춥니다", "지금처럼 둡니다"], recommend="한 단위로 맞춥니다", why=p5[3]["text"]),
           ],
           cut_note=dict(text=f"SWT에는 28S 추천에서 뺀 27S 모델이 없습니다(제외 후보 {CNT['cut']}개).", ev=CE("cut")))
od = ROOT / "analysis/new"
od.mkdir(parents=True, exist_ok=True)
(od / f"{STEM}.json").write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding="utf-8")
print("ok", CNT)

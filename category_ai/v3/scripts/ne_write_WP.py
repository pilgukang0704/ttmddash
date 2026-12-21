"""12/21 새 판 WP_28S(우븐 팬츠) 원고 — ne_write_SWT.py · ne_write_PT.py 와 같은 틀·출력 형식.
숫자는 review/new/WP_28S_calc.json · 팩(packs/WP_28S.json) · research/ne/gap_WP_28S.json · research/ne/tmall_WP_26S_products.json 에서 바로 가져오고, 블록마다 근거(ev)를 붙인다.
문장 규칙: humanizer-kr · 주어·목적어(무엇의 무엇이 몇 %) · 라벨값 RAW 영어 · 헤드라인 '[근거] 때문에 [결론]'.
WP 사정
  - 26S 모델 42개 · 25S 32개 · 27S 49개. 26S WP 판매율 67.5%(한국 62.1, 중국 68.5), 25S 마감 64.6%(한국 45.1). 한국이 25S보다 크게 올랐다.
  - 두 해 확인 조합은 70D × N/p/sp(낮음) 하나 → 이 조합에만 걸리는 27S 모델 3개(모두 중국만 발주)가 제외 후보, 중국 17,478pcs가 확대 후보로 옮겨 간다.
  - 확대 후보 6개는 모두 원사 굵기 160d 하나로 판정됐다. 그런데 26S 160d 중 Street × Wide 카고 2개는 판매율이 낮았고, 27S 확대 후보 중 3개가 바로 그 Street × Wide다 → 묶음을 둘로 나눠 반대 근거를 적는다.
  - 라벨 칸의 이상한 값: 기장(LENGTH_NM) 칸에 26S는 Cargo/Non-Cargo가 들어 있고 27S는 48개가 TBA → 카고 여부는 상품명 '카고'로 세 시즌을 같게 센다.
    계절 구분(TYPE) 칸은 26S Spring·Summer 값, 27S 49개 모두 TBA. 가공(FINISHING)은 26S(WR·Wicking + Quick Dry)와 27S(Cd/wr·Cd/wicking Quick Dry) 표기가 달라 같은 라벨로 맞지 않는다.
    원사 굵기에 D·d·'S(면 번수) 단위가 섞여 있다.
  - 27S Oldmoney 7개는 26S에 없던 라이프스타일이고 7개 모두 기능 없음(면·린넨). 26S 기능 없음 모델은 두 해 모두 판매율이 낮았다.
  - 티몰 상품 1,000개는 calc에 없어(ne_calc 실행 뒤 수집) 이 스크립트가 상품명 키워드로 직접 센다. 시장 차이(gap)는 12/21 ne_market_gap WP 대응(디자인·핏)으로 다시 계산했다.
  NE_PACKS=<abs>/new/r79/override/packs python scripts/ne_write_WP.py  →  analysis/new/WP_28S.json
"""
import json
import os
import re
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
STEM, ITEM = "WP_28S", "WP"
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


def LV(*labs):
    """라벨값 이름 속 숫자(160d·70D·9 Length)가 숫자 검사에 걸리지 않게 근거로 둔다."""
    return [E(int(re.match(r"\d+", l).group()), f"라벨값 {l}의 숫자", "라벨값 이름") for l in labs]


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

# ── 팩 축(라이프스타일·핏·성별) 값 ──────────────────────────────
AXI = {a["key"]: i for i, a in enumerate(PK["internal"]["axes"])}


def AXV(key, val, field):
    return next(r for r in PK["internal"]["axes"][AXI[key]]["rows"] if r["value"] == val)[field]


def AX(key, val, field, label):
    ri = next(i for i, r in enumerate(PK["internal"]["axes"][AXI[key]]["rows"]) if r["value"] == val)
    return E(AXV(key, val, field), f"{val} · {label}", f"pack.internal.axes.{AXI[key]}.rows.{ri}.{field}")


# ── 팩 스타일 표 합산(판정 칸 밖: 카고 여부 · 160d 안 나누기) ───────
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


is_cargo = lambda x: "카고" in (x.get("prdt_nm") or "")
cg26 = A_("cg26", "26S 상품명 카고 모델", is_cargo)
nc26 = A_("nc26", "26S 상품명 카고 아닌 모델", lambda x: not is_cargo(x))
cg25 = A_("cg25", "25S 상품명 카고 모델", is_cargo, ly=True)
nc25 = A_("nc25", "25S 상품명 카고 아닌 모델", lambda x: not is_cargo(x), ly=True)
sw160 = A_("sw160", "26S 160d × Street × Wide", lambda x: lab(x, "DENIER_YARN") == "160d" and lab(x, "lifestyle") == "Street" and lab(x, "FIT_INFO1") == "Wide")
rest160 = A_("rest160", "26S 160d 중 Street × Wide를 뺀 모델", lambda x: lab(x, "DENIER_YARN") == "160d" and not (lab(x, "lifestyle") == "Street" and lab(x, "FIT_INFO1") == "Wide"))
cot26 = A_("cot26", "26S 면 혼용(Cotton Blend·C100) 모델", lambda x: lab(x, "FABRIC_BLEND") in ("Cotton Blend", "C100"))
fw26 = A_("fw26", "26S Feminine Wide", lambda x: lab(x, "FIT_INFO1") == "Feminine Wide")
wd26 = A_("wd26", "26S Wide", lambda x: lab(x, "FIT_INFO1") == "Wide")
fl25 = A_("fl25", "25S 상품명 플레어 모델", lambda x: "플레어" in (x.get("prdt_nm") or ""), ly=True)
sp26 = A_("sp26", "26S Sportive", lambda x: lab(x, "lifestyle") == "Sportive")

# 27S 구성(팩 ny_all · calc models27)
NYE = lambda v, label: E(v, label, "pack.internal.styles.ny_all (센 수)")
ny_cargo = [c for c in NY if is_cargo(NY[c])]
ny_fit = Counter(lab(s, "FIT_INFO1") for s in NY.values())
q = lambda ms, r: round(sum(m["ord_kor"] if r == "KOR" else m["ord_chn"] for m in ms))
QE = lambda ms, r, label: E(q(ms, r), label, "calc.models27 (27S 발주 합계)")
om_m = [m for m in M if m["lifestyle"] == "Oldmoney"]
nf_m = [m for m in M if m["labels"].get("FUNCTION_G") == "기능 없음"]
om_nf = [m for m in om_m if m["labels"].get("FUNCTION_G") == "기능 없음"]
wk_m = [m for m in M if "wicking" in (m["labels"].get("FINISHING") or "").lower()]
fw_m = [m for m in M if m["fit"] == "Feminine Wide"]
twill_m = [m for m in M if m["labels"].get("WEAVE") == "Twill"]
matt_m = [m for m in M if m["labels"].get("GU") == "Matt"]

A, LA = O["avg"], O["ly_avg"]
avg_ev = [R("own.avg.ALL", "WP 전체 26S 판매율(%)"), R("own.avg.KOR", "한국 26S 평균 판매율(%)"), R("own.avg.CHN", "중국 26S 평균 판매율(%)"),
          R("own.ly_avg.ALL", "WP 전체 25S 마감 판매율(%)"), R("own.ly_avg.KOR", "한국 25S 마감 평균 판매율(%)"), R("own.ly_avg.CHN", "중국 25S 마감 평균 판매율(%)")]
cnt = Counter(m["verdict"] for m in M)
ms = lambda v: [m for m in M if m["verdict"] == v]
up_m, hold_m, nob_m, cut_m = ms("확대 후보"), ms("유지(판단 보류)"), ms("근거 없음"), ms("제외 후보")
mv = PL["moves"]
TOTK, TOTC = mv["KOR"]["total28"], mv["CHN"]["total28"]
qty_ev = [R("plan.moves.KOR.total27", "한국 27S 발주(pcs)"), R("plan.moves.KOR.total28", "한국 28S 제안(pcs)"), R("plan.moves.CHN.total27", "중국 27S 발주(pcs)"), R("plan.moves.CHN.total28", "중국 28S 제안(pcs)")]
mv_ev = [R("plan.moves.CHN.cut_qty", "중국 제외 후보 27S 발주 합계(pcs)"), R("plan.moves.CHN.moved", "중국 확대 후보 모델로 옮긴 물량(pcs)"), R("plan.moves.CHN.to_n", "중국 물량을 받는 확대 후보 모델 수")]
cut_codes = "·".join(m["code"] for m in cut_m)

# 주요 라벨값 이름
WM = "WOMEN'S"
D160, D70, D40, NPSP, CTWR, NF, WQD = "160d", "70D", "40D", "N/p/sp", "Cool Touch + Water repellent", "기능 없음", "Wicking + Quick Dry"
C70 = "70D × N/p/sp"
C160 = "160d × Cool Touch + Water repellent"
CCN = "Cool Touch + Water repellent × N/p/sp"
up_sw = [m for m in up_m if m["lifestyle"] == "Street" and m["fit"] == "Wide"]
up_cw = [m for m in up_m if m not in up_sw]

CNT = {"n27": len(M), "cut": cnt.get("제외 후보", 0), "shift": cnt.get("지역 재배정", 0), "up": cnt.get("확대 후보", 0), "hold": cnt.get("유지(판단 보류)", 0),
       "change": len(PL["change"]), "none": cnt.get("27S 발주 없음", 0), "cut_chn": sum(1 for m in cut_m if not m["ord_kor"]), "chg_v": cnt.get("사양 변경", 0), "nob": cnt.get("근거 없음", 0),
       "up_sw": len(up_sw), "up_cw": len(up_cw), "om27": len(om_m), "om_nf": len(om_nf), "nf27": len(nf_m), "wk27": len(wk_m), "fw27": len(fw_m),
       "cargo27": len(ny_cargo), "twill27": len(twill_m), "matt27": len(matt_m), "kor_models": sum(1 for m in M if m["ord_kor"] > 0),
       "hold_nf": sum(1 for m in hold_m if m["labels"].get("FUNCTION_G") == "기능 없음")}
CNT["judged"] = CNT["n27"] - CNT["none"]
CNT["rec"] = CNT["judged"] - CNT["cut"]
CNT["keep"] = CNT["rec"] - CNT["up"] - CNT["shift"]
CL = {"n27": "27S 발주 모델 수", "cut": "제외 후보 모델 수", "shift": "지역 재배정 모델 수", "up": "확대 후보 모델 수", "hold": "유지(판단 보류) 모델 수",
      "change": "사양을 바꿀 수 있는 모델 수", "none": "27S 발주 없는 모델 수", "cut_chn": "제외 후보 중 중국에만 발주한 모델 수", "chg_v": "사양 변경 판정 모델 수", "nob": "근거 없음 모델 수",
      "judged": "판정한 27S 모델 수", "rec": "28S 추천 모델 수", "keep": "27S 발주대로 추천하는 모델 수", "up_sw": "확대 후보 중 Street × Wide 모델 수",
      "up_cw": "확대 후보 중 Curved Wide 모델 수", "om27": "27S Oldmoney 모델 수", "om_nf": "27S Oldmoney 중 기능 없음 모델 수", "nf27": "27S 기능 없음 모델 수",
      "wk27": "27S 가공에 wicking Quick Dry가 적힌 모델 수", "fw27": "27S Feminine Wide 모델 수", "cargo27": "27S 상품명 카고 모델 수", "twill27": "27S Twill 조직 모델 수",
      "matt27": "27S Matt 광택 모델 수", "kor_models": "27S 한국 발주 모델 수", "hold_nf": "유지(판단 보류) 중 기능 없음 모델 수"}
CE = lambda *ks: [E(CNT[k], CL[k], "calc.models27 (센 수)") for k in ks]
SUMK, SUMC = PK["internal"]["summary"]["KOR"]["cy"], PK["internal"]["summary"]["CHN"]["cy"]
kor_up = (mv["KOR"]["total27"] / SUMK["stor"] - 1) * 100
chn_up = (mv["CHN"]["total27"] / SUMC["stor"] - 1) * 100

# ── PART 1 자사 판매 ─────────────────────────────────────────────
p1_intro = dict(text=f"26S 우븐 팬츠(WP) 판매율은 전체 {f1(A['ALL'])}%, 한국 {f1(A['KOR'])}%, 중국 {f1(A['CHN'])}%였고, 25S 마감 판매율은 전체 {f1(LA['ALL'])}%, 한국 {f1(LA['KOR'])}%, 중국 {f1(LA['CHN'])}%였습니다. "
                     f"한국 판매율이 25S 마감보다 {f1(A['KOR'] - LA['KOR'])}%p 올랐고, 중국은 25S 마감과 비슷했습니다. 26S 모델은 {O['n26']}개, 25S 모델은 {O['n25']}개, 27S 발주 모델은 {O['n27']}개입니다. "
                     f"라벨 판정에는 원사 굵기, 기능, 가공, 광택, 계절 구분, 조직, 혼용 {len(O['cols'])}개 컬럼을 썼고, 카고 여부와 핏은 팩 스타일 표에서 따로 합산했습니다.",
                ev=avg_ev + [E(round(A['KOR'] - LA['KOR'], 1), "한국 26S − 25S 마감 판매율(%p)", "계산: own.avg.KOR − own.ly_avg.KOR"), R("own.n26", "26S WP 모델 수"), R("own.n25", "25S WP 모델 수"),
                             R("own.n27", "27S WP 발주 모델 수"), E(len(O["cols"]), "라벨 판정 컬럼 수", "calc.own.cols")])
p1_method = dict(text="먼저 라벨값 하나씩, 다음에 컬럼 2·3개 조합, 마지막으로 라이프스타일 × 핏 안의 사양을 봤습니다. 라벨값 하나는 해당 모델이 3개 이상이고, 판매율이 같은 지역 평균과 5%p 이상 차이 나며, 입고량 1위 모델을 빼도 같은 쪽일 때만 높거나 낮다고 판단했습니다. "
                      "25S 마감 판매율도 같은 쪽이면 '확실', 반대쪽이면 '엇갈림', 25S 모델이 모자라면 '26S만'으로 적었습니다. 조합은 해당 모델 4개 이상, 지역 평균과 6%p 이상 차이를 기준으로 판단했습니다. "
                      "기장 칸에는 26S에 Cargo·Non-Cargo가 적혀 있고 27S는 대부분 비어 있어, 카고 여부는 세 시즌 모두 상품명에 '카고'가 들어 있는지로 셌습니다.",
                 ev=[], nocheck=True)

singles = [
    dict(tag="원사 굵기 · 두 해 확인", text=f"원사 굵기 {D160} 모델 {SV('DENIER_YARN',D160,'ALL','n')}개의 판매율은 26S {f1(SV('DENIER_YARN',D160,'ALL','st'))}%, 25S 마감 {f1(SV('DENIER_YARN',D160,'ALL','ly_st'))}%로 두 해 모두 WP 평균보다 높았고, 중국에서도 26S {f1(SV('DENIER_YARN',D160,'CHN','st'))}%, 25S 마감 {f1(SV('DENIER_YARN',D160,'CHN','ly_st'))}%였습니다. "
                                         f"반대로 {D70} 모델 {SV('DENIER_YARN',D70,'ALL','n')}개는 26S {f1(SV('DENIER_YARN',D70,'ALL','st'))}%, 25S 마감 {f1(SV('DENIER_YARN',D70,'ALL','ly_st'))}%로 두 해 모두 평균보다 낮았습니다. "
                                         f"다만 {D160} 안에서도 Street × Wide 카고 모델 {sw160['n']}개는 26S 판매율이 {f1(sw160['st'])}%였고, 나머지 {D160} 모델 {rest160['n']}개는 {f1(rest160['st'])}%였습니다. 27S 발주에는 {D160} 모델과 {D70} 모델이 각각 {O['singles']['DENIER_YARN'][D160]['ny_n']}개 있습니다.",
         ev=[SR("DENIER_YARN", D160, "ALL", "n", "26S 모델 수"), SR("DENIER_YARN", D160, "ALL", "st", "26S 판매율"), SR("DENIER_YARN", D160, "ALL", "ly_st", "25S 마감 판매율"),
             SR("DENIER_YARN", D160, "CHN", "st", "26S 판매율"), SR("DENIER_YARN", D160, "CHN", "ly_st", "25S 마감 판매율"), SR("DENIER_YARN", D70, "ALL", "n", "26S 모델 수"),
             SR("DENIER_YARN", D70, "ALL", "st", "26S 판매율"), SR("DENIER_YARN", D70, "ALL", "ly_st", "25S 마감 판매율"), AE("sw160", "n", "모델 수"), AE("sw160", "st", "판매율"),
             AE("rest160", "n", "모델 수"), AE("rest160", "st", "판매율"), SN("DENIER_YARN", D160), SN("DENIER_YARN", D70)] + LV(D160, D70)),
    dict(tag="기능 · 두 해 낮음", text=f"기능이 없는 모델 {SV('FUNCTION_G',NF,'ALL','n')}개의 판매율은 26S {f1(SV('FUNCTION_G',NF,'ALL','st'))}%, 25S 마감 {f1(SV('FUNCTION_G',NF,'ALL','ly_st'))}%로 두 해 모두 WP 평균보다 낮았고, "
                                   f"한국(26S {f1(SV('FUNCTION_G',NF,'KOR','st'))}%, 25S 마감 {f1(SV('FUNCTION_G',NF,'KOR','ly_st'))}%)과 중국(26S {f1(SV('FUNCTION_G',NF,'CHN','st'))}%, 25S 마감 {f1(SV('FUNCTION_G',NF,'CHN','ly_st'))}%) 모두 같았습니다. "
                                   f"반면 {CTWR} 모델 {SV('FUNCTION_G',CTWR,'ALL','n')}개는 26S {f1(SV('FUNCTION_G',CTWR,'ALL','st'))}%로 높았습니다(25S 모델이 없어 26S만). "
                                   f"27S 발주 모델 {CNT['n27']}개 중 기능 없음 모델은 {CNT['nf27']}개이고, 그중 {CNT['om_nf']}개가 26S에 없던 Oldmoney 모델입니다.",
         ev=[SR("FUNCTION_G", NF, "ALL", "n", "26S 모델 수"), SR("FUNCTION_G", NF, "ALL", "st", "26S 판매율"), SR("FUNCTION_G", NF, "ALL", "ly_st", "25S 마감 판매율"),
             SR("FUNCTION_G", NF, "KOR", "st", "26S 판매율"), SR("FUNCTION_G", NF, "KOR", "ly_st", "25S 마감 판매율"), SR("FUNCTION_G", NF, "CHN", "st", "26S 판매율"), SR("FUNCTION_G", NF, "CHN", "ly_st", "25S 마감 판매율"),
             SR("FUNCTION_G", CTWR, "ALL", "n", "26S 모델 수"), SR("FUNCTION_G", CTWR, "ALL", "st", "26S 판매율")] + CE("n27", "nf27", "om_nf")),
    dict(tag="카고 · 두 해 높음(중국)", text=f"상품명에 '카고'가 들어간 모델 {cg26['n']}개의 26S 판매율은 {f1(cg26['st'])}%로 카고가 아닌 모델 {nc26['n']}개의 {f1(nc26['st'])}%보다 높았고, 25S 마감에서도 카고 모델 {cg25['n']}개가 {f1(cg25['st'])}%로 카고가 아닌 모델 {nc25['n']}개의 {f1(nc25['st'])}%보다 높았습니다. "
                                        f"중국은 두 해 모두 카고 모델이 높았고(26S {f1(cg26['CHN'])}% 대 {f1(nc26['CHN'])}%, 25S 마감 {f1(cg25['CHN'])}% 대 {f1(nc25['CHN'])}%), 한국은 26S에 카고 모델이 높았지만({f1(cg26['KOR'])}% 대 {f1(nc26['KOR'])}%) 25S 마감에는 반대였습니다({f1(cg25['KOR'])}% 대 {f1(nc25['KOR'])}%). "
                                        f"그런데 27S 발주에서 카고 모델은 {len(ny_cargo)}개로, 26S {cg26['n']}개보다 줄었고 27S 모델 {CNT['n27']}개 중 비중도 작아졌습니다.",
         ev=[AE("cg26", "n", "모델 수"), AE("cg26", "st", "판매율"), AE("nc26", "n", "모델 수"), AE("nc26", "st", "판매율"), AE("cg25", "n", "모델 수"), AE("cg25", "st", "마감 판매율"), AE("nc25", "n", "모델 수"), AE("nc25", "st", "마감 판매율"),
             AE("cg26", "CHN", "중국 판매율"), AE("nc26", "CHN", "중국 판매율"), AE("cg25", "CHN", "중국 마감 판매율"), AE("nc25", "CHN", "중국 마감 판매율"), AE("cg26", "KOR", "한국 판매율"), AE("nc26", "KOR", "한국 판매율"),
             AE("cg25", "KOR", "한국 마감 판매율"), AE("nc25", "KOR", "한국 마감 판매율"), NYE(len(ny_cargo), "27S 상품명 카고 모델 수")] + CE("n27")),
    dict(tag="가공 · 두 해 낮음", text=f"가공 {WQD} 모델 {SV('FINISHING',WQD,'ALL','n')}개의 판매율은 26S {f1(SV('FINISHING',WQD,'ALL','st'))}%, 25S 마감 {f1(SV('FINISHING',WQD,'ALL','ly_st'))}%로 두 해 모두 WP 평균보다 낮았습니다. 다만 25S 마감은 평균과 {f1(LA['ALL'] - SV('FINISHING',WQD,'ALL','ly_st'))}%p 차이라 크지 않았습니다. "
                                   f"27S 가공 칸은 26S와 표기가 달라(Cd/wicking Quick Dry) 이 결과가 27S 모델 판정에 걸리지 않았습니다. 같은 가공으로 보이는 27S 모델은 {CNT['wk27']}개이고, 중국 27S 발주 {n0(q(wk_m, 'CHN'))}pcs가 이 모델들에 실려 있습니다.",
         ev=[SR("FINISHING", WQD, "ALL", "n", "26S 모델 수"), SR("FINISHING", WQD, "ALL", "st", "26S 판매율"), SR("FINISHING", WQD, "ALL", "ly_st", "25S 마감 판매율"),
             E(round(LA['ALL'] - SV('FINISHING', WQD, 'ALL', 'ly_st'), 1), "25S 마감 평균 − Wicking + Quick Dry 25S 마감 판매율(%p)", "계산"), QE(wk_m, "CHN", "27S wicking Quick Dry 모델 중국 발주(pcs)")] + CE("wk27")),
    dict(tag="핏 · 26S만", text=f"Feminine Wide 핏 모델 {fw26['n']}개의 26S 판매율은 {f1(fw26['st'])}%로 WP 평균보다 낮았고, 한국 {f1(fw26['KOR'])}%, 중국 {f1(fw26['CHN'])}%로 두 지역 모두 낮았습니다. "
                             f"25S에는 Feminine Wide 라벨이 없지만, 상품명에 '플레어'가 들어간 25S 모델 {fl25['n']}개도 마감 판매율이 {f1(fl25['st'])}%였습니다. 반대로 Wide 핏 모델 {wd26['n']}개는 {f1(wd26['st'])}%로 평균보다 높았습니다. "
                             f"27S 발주에는 Feminine Wide 모델이 {CNT['fw27']}개 있고, 26S 한국 판매율 {f1(AXV('FIT_INFO1','Mega Wide','kor_st'))}%였던 Mega Wide 모델은 27S에 없습니다.",
         ev=[AE("fw26", "n", "모델 수"), AE("fw26", "st", "판매율"), AE("fw26", "KOR", "한국 판매율"), AE("fw26", "CHN", "중국 판매율"), AE("fl25", "n", "모델 수"), AE("fl25", "st", "마감 판매율"),
             AE("wd26", "n", "모델 수"), AE("wd26", "st", "판매율"), AX("FIT_INFO1", "Mega Wide", "kor_st", "한국 26S 판매율")] + CE("fw27")),
    dict(tag="광택 · 조직 · 한국 두 해 낮음", text=f"Matt 광택 모델의 한국 판매율은 26S {f1(SV('GU','Matt','KOR','st'))}%, 25S 마감 {f1(SV('GU','Matt','KOR','ly_st'))}%였고, Twill 조직 모델의 한국 판매율은 26S {f1(SV('WEAVE','Twill','KOR','st'))}%, 25S 마감 {f1(SV('WEAVE','Twill','KOR','ly_st'))}%로 두 해 모두 한국 평균보다 낮았습니다. "
                                          f"Matt 모델은 중국에서도 26S {f1(SV('GU','Matt','CHN','st'))}%, 25S 마감 {f1(SV('GU','Matt','CHN','ly_st'))}%로 낮았습니다. 26S Matt·Twill 모델은 대부분 기능이 없는 면 모델이라, 기능 없음 결과와 겹칩니다. "
                                          f"27S에는 Matt 모델이 {CNT['matt27']}개, Twill 모델이 {CNT['twill27']}개 있습니다.",
         ev=[SR("GU", "Matt", "KOR", "st", "26S 판매율"), SR("GU", "Matt", "KOR", "ly_st", "25S 마감 판매율"), SR("WEAVE", "Twill", "KOR", "st", "26S 판매율"), SR("WEAVE", "Twill", "KOR", "ly_st", "25S 마감 판매율"),
             SR("GU", "Matt", "CHN", "st", "26S 판매율"), SR("GU", "Matt", "CHN", "ly_st", "25S 마감 판매율")] + CE("matt27", "twill27")),
    dict(tag="성별 · 라이프스타일", text=f"UNISEX 모델 {AXV('gender','UNISEX','cy_n')}개의 26S 판매율은 {f1(AXV('gender','UNISEX','cy_st'))}%, WOMEN'S 모델 {AXV('gender',WM,'cy_n')}개는 {f1(AXV('gender',WM,'cy_st'))}%였습니다. "
                                    f"라이프스타일별로는 Outdoor {f1(AXV('lifestyle','Outdoor','cy_st'))}%가 가장 높고 Sportive 모델 {sp26['n']}개가 {f1(sp26['st'])}%로 가장 낮았습니다. "
                                    f"27S 발주는 WOMEN'S 모델이 {AXV('gender',WM,'ny_n')}개로 UNISEX {AXV('gender','UNISEX','ny_n')}개보다 많습니다.",
         ev=[AX("gender", "UNISEX", "cy_n", "26S 모델 수"), AX("gender", "UNISEX", "cy_st", "26S 판매율"), AX("gender", "WOMEN'S", "cy_n", "26S 모델 수"), AX("gender", "WOMEN'S", "cy_st", "26S 판매율"),
             AX("lifestyle", "Outdoor", "cy_st", "26S 판매율"), AE("sp26", "n", "모델 수"), AE("sp26", "st", "판매율"), AX("gender", "WOMEN'S", "ny_n", "27S 모델 수"), AX("gender", "UNISEX", "ny_n", "27S 모델 수")]),
]

combos = [
    dict(tag="전체·중국 낮음 · 두 해 확인", text=f"두 해 모두 확인된 조합은 {C70} 하나였습니다. 이 조합 모델 {CV('ALL',C70,'n')}개의 전체 판매율은 26S {f1(CV('ALL',C70,'st'))}%, 25S 마감 {f1(CV('ALL',C70,'ly_st'))}%였고, 중국 판매율은 26S {f1(CV('CHN',C70,'st'))}%, 25S 마감 {f1(CV('CHN',C70,'ly_st'))}%였습니다. "
                                             f"입고가 가장 많은 모델을 빼도 26S 판매율은 {f1(CV('ALL',C70,'ex_top_st'))}%로 평균보다 낮습니다. 27S에는 이 조합 모델이 {CV('ALL',C70,'ny_n')}개({cut_codes}) 있고, 모두 중국에만 발주했습니다.",
         ev=[CR("ALL", C70, "n", "26S 모델 수"), CR("ALL", C70, "st", "26S 판매율"), CR("ALL", C70, "ly_st", "25S 마감 판매율"), CR("CHN", C70, "st", "26S 판매율"), CR("CHN", C70, "ly_st", "25S 마감 판매율"),
             CR("ALL", C70, "ex_top_st", "입고 1위 뺀 판매율"), CR("ALL", C70, "ny_n", "27S 발주 모델 수")] + LV(D70)),
    dict(tag="전체·중국 높음 · 26S만", text=f"26S에서만 확인된 높은 조합은 {CCN}(모델 {CV('ALL',CCN,'n')}개, 26S {f1(CV('ALL',CCN,'st'))}%)과 {C160}(모델 {CV('ALL',C160,'n')}개, 26S {f1(CV('ALL',C160,'st'))}%)입니다. "
                                         f"{CCN}은 한국에서도 {f1(CV('KOR',CCN,'st'))}%로 높았습니다. 25S에는 {CTWR} 라벨이 없어 두 해 확인은 하지 못했고, 27S에는 두 조합 모델이 각각 {CV('ALL',CCN,'ny_n')}개, {CV('ALL',C160,'ny_n')}개 있습니다.",
         ev=[CR("ALL", CCN, "n", "26S 모델 수"), CR("ALL", CCN, "st", "26S 판매율"), CR("ALL", C160, "n", "26S 모델 수"), CR("ALL", C160, "st", "26S 판매율"), CR("KOR", CCN, "st", "26S 판매율"),
             CR("ALL", CCN, "ny_n", "27S 발주 모델 수"), CR("ALL", C160, "ny_n", "27S 발주 모델 수")] + LV(D160)),
]


def eff_ev(reg, name):
    i, f = combo(reg, name)
    return {"ref": f"calc.own.combos.{reg}.{i}.effect", "value": f["effect"], "label": f"{name} · 조합 효과(%p, 음수이면 예상보다 낮음)", "abs": True}


effects = [
    dict(tag="함께 써도 더 오르지 않음", text=f"{D160}와 {CTWR}을 함께 쓴 모델 {CV('ALL',C160,'n')}개의 26S 판매율은 {f1(CV('ALL',C160,'st'))}%로, 두 값을 따로 본 차이를 더해 예상한 {f1(CV('ALL',C160,'expect'))}%보다 {f1(-CV('ALL',C160,'effect'))}%p 낮았습니다. "
                                    f"두 라벨값을 가진 26S 모델이 대부분 겹치기 때문이며, 이 조합은 두 사양의 효과를 더한 결과가 아니라 같은 모델 묶음을 두 번 센 결과로 봅니다.",
         ev=[CR("ALL", C160, "n", "26S 모델 수"), CR("ALL", C160, "st", "26S 판매율"), CR("ALL", C160, "expect", "단독 값으로 예상한 판매율"), eff_ev("ALL", C160)] + LV(D160)),
]
OWC, SWC = "Outdoor × Wide", "Street × Wide"
ow, sw = O["cells"][OWC], O["cells"][SWC]
CELLS = PK["internal"]["scale"]["category"]["cells"]["rows"]
ci = lambda ls, ft: next(i for i, x in enumerate(CELLS) if x["lifestyle"] == ls and x["fit"] == ft)
CELL = lambda ls, ft, field, label: E(CELLS[ci(ls, ft)][field], f"{ls} × {ft} · {label}", f"pack.internal.scale.category.cells.rows.{ci(ls, ft)}.{field}")
CRG = lambda ls, ft, r, field, label: E(CELLS[ci(ls, ft)]["reg"][r][field], f"{ls} × {ft} · {RN_[r]} {label}", f"pack.internal.scale.category.cells.rows.{ci(ls, ft)}.reg.{r}.{field}")
ow_row, sw_row, ws_row = CELLS[ci("Outdoor", "Wide")], CELLS[ci("Street", "Wide")], CELLS[ci("Wellness", "Semi Wide")]
cells_note = dict(text=f"라이프스타일 × 핏은 28S 구성의 틀로만 씁니다. {OWC} 모델 {ow['n']}개의 26S 판매율은 전체 {f1(ow['st']['ALL'])}%로 가장 높았고, {SWC} 모델 {sw['n']}개는 {f1(sw['st']['ALL'])}%로 WP 평균보다 낮았습니다. "
                       f"{OWC}의 27S 중국 발주 {n0(ow_row['reg']['CHN']['ord'])}pcs는 26S 중국 입고 {n0(ow_row['reg']['CHN']['stor'])}pcs보다 적어, 27S 한국·중국 발주 합계가 26S 판매를 25S 마감 판매율로 팔 때 필요한 물량의 {ow_row['ord_vs_demand']}배입니다. "
                       f"반대로 {SWC}의 27S 발주는 필요한 물량의 {sw_row['ord_vs_demand']}배, Wellness × Semi Wide는 {ws_row['ord_vs_demand']}배입니다. 두 라이프스타일 × 핏 안에서 평균과 8%p 이상 다른 사양은 모두 모델이 {max(x['n'] for c in O['cells'].values() for x in c['spec'])}개 이하라 신호로만 봅니다.",
                  ev=[R(f"own.cells.{OWC}.n", f"{OWC} 26S 모델 수"), R(f"own.cells.{OWC}.st.ALL", f"{OWC} 전체 26S 판매율"), R(f"own.cells.{SWC}.n", f"{SWC} 26S 모델 수"), R(f"own.cells.{SWC}.st.ALL", f"{SWC} 전체 26S 판매율"),
                      CRG("Outdoor", "Wide", "CHN", "ord", "27S 발주(pcs)"), CRG("Outdoor", "Wide", "CHN", "stor", "26S 입고(pcs)"), CELL("Outdoor", "Wide", "ord_vs_demand", "27S 발주 ÷ 필요 물량(배)"),
                      CELL("Street", "Wide", "ord_vs_demand", "27S 발주 ÷ 필요 물량(배)"), CELL("Wellness", "Semi Wide", "ord_vs_demand", "27S 발주 ÷ 필요 물량(배)"),
                      E(max(x['n'] for c in O['cells'].values() for x in c['spec']), "칸 안 사양의 최대 모델 수", "calc.own.cells.*.spec (센 수)")])

# ── PART 2 시장 ──────────────────────────────────────────────────
# 티몰: calc 에 없어 상품 파일에서 직접 센다(ne_calc market() 과 같은 계산식)
_tf = ROOT / "research/ne" / f"tmall_{ITEM}_26S_products.json"
TMR = [r for r in json.loads(_tf.read_text(encoding="utf-8"))["body"]["data"] if "MLB" not in str(r.get("brand")).upper()]
TM_TOT = sum(r["sale_qty"] for r in TMR)
TM_PER = TM_TOT / len(TMR)
TKW = {"여성": r"女", "카고": r"工装|多口袋|口袋", "파라슈트": r"降落伞|伞兵", "와이드": r"阔腿", "스트레이트": r"直筒", "슬랙스": r"西裤|西装裤", "플레어": r"喇叭|微喇",
       "조거": r"束脚|运动|卫裤|跑步", "냉감": r"冰丝|凉感|速干|冰感", "발수": r"防泼水|防水|拒水", "배럴": r"弯刀|香蕉|灯笼|桶"}
TM = {}
for k, rx in TKW.items():
    mm_ = [r for r in TMR if re.search(rx, r.get("product_name") or "")]
    qq = sum(r["sale_qty"] for r in mm_)
    TM[k] = dict(n=len(mm_), n_pct=round(len(mm_) * 100 / len(TMR), 1), qty_pct=round(qq * 100 / TM_TOT, 1), per_vs_all=round(qq / len(mm_) / TM_PER * 100) if mm_ else None,
                 top=[dict(name=r["product_name"], brand=r["brand"], qty=r["sale_qty"], img=r.get("main_img_url"), id=r["prdt_id"]) for r in sorted(mm_, key=lambda r: -r["sale_qty"])[:3]])
_sl_noalo = [r for r in TMR if re.search(TKW["슬랙스"], r.get("product_name") or "") and r.get("brand") != "ALO"]
TM["슬랙스_ALO제외"] = dict(n=len(_sl_noalo), per_vs_all=round(sum(r["sale_qty"] for r in _sl_noalo) / len(_sl_noalo) / TM_PER * 100) if _sl_noalo else None)
alo_top = max(TMR, key=lambda r: r["sale_qty"])
TMREF = "research/ne/tmall_WP_26S_products.json (상품명 키워드, MLB 제외)"
TE = lambda k, f, lb: E(TM[k][f], f"티몰 {k} · {lb}", TMREF)

mu = MK["musinsa"]
ig = MK["insta"]
vc = MK["voc_cn"]
br = MK["brands"]
rd = MK["red"]["season"]
rv = {t["theme"]: t for t in mu["reviews"]}
low_t = min(mu["reviews"], key=lambda t: t["avg_grade"])
neg = {x["label"]: x for x in vc["overview"]["neg"]}
pos = {x["label"]: x for x in vc["overview"]["pos"]}
D_ = mu["design"]
gd = {r["value"]: r for r in G["axes"]["design"]["rows"]}
TT = gd["Tailored Trousers"]
GE = lambda v, label, path: E(v, label, "gap." + path)
CW_ = PK["market"]["competitors"]["all_product_weighted"]["design"]["dist"]
vcross = {r["val"]: r for r in vc["cross"][0]["rows"]}
p2 = [
    dict(src="티몰", title="중국 티몰은 슬랙스(西裤)·스트레이트 상품의 상품당 판매량이 평균보다 많았고, 카고·발수·냉감 상품은 적었습니다",
         saw=f"丰潮 API로 26S 판매 기간(3/1~8/31) 티몰 우븐 팬츠 신상 판매량 상위 {n0(len(TMR))}개(MLB 제외)를 상품명 키워드로 나눴습니다. 상품당 판매량을 전체 평균 100으로 놓으면 "
             f"슬랙스(西裤) {TM['슬랙스']['per_vs_all']}, 스트레이트(直筒) {TM['스트레이트']['per_vs_all']}, 플레어(喇叭) {TM['플레어']['per_vs_all']}, 와이드(阔腿) {TM['와이드']['per_vs_all']}였고, "
             f"카고(工装·口袋) {TM['카고']['per_vs_all']}, 냉감·속건(冰丝·速干) {TM['냉감']['per_vs_all']}, 발수(防泼水) {TM['발수']['per_vs_all']}로 평균보다 적었습니다. "
             f"슬랙스 결과는 ALO 슬랙스 한 상품({n0(alo_top['sale_qty'])}개)의 영향이 커서, ALO를 빼면 슬랙스 상품당 판매량은 {TM['슬랙스_ALO제외']['per_vs_all']}입니다. 여성(女) 상품은 상품 수의 {f1(TM['여성']['n_pct'])}%, 판매량의 {f1(TM['여성']['qty_pct'])}%였습니다.",
         compare="티몰에서 카고·발수 상품이 적게 팔린 결과는 MLB 26S 중국 카고 모델과 기능 있는 모델의 판매율이 높았던 결과와 다릅니다. 티몰 상위 상품은 ZARA·UR 같은 패션 브랜드가 많아, 기능 팬츠를 파는 MLB와 손님층이 다르기 때문으로 봅니다. "
                 "플레어 상품이 많이 팔린 결과도 MLB Feminine Wide 모델 판매율이 낮았던 결과와 다릅니다.",
         use="28S 중국 기본 구성은 MLB 자사 판매(카고·기능·160d)로 정하고, 티몰의 슬랙스 결과는 시장 추가 모델(Tailored Trousers)의 근거로만 씁니다.",
         ev=[E(len(TMR), "티몰 상품 수", TMREF), E(100, "상품당 판매량 기준값(전체 평균)", "정의")] + [TE(k, "per_vs_all", "상품당 판매량(전체 평균 100)") for k in ("슬랙스", "스트레이트", "플레어", "와이드", "카고", "냉감", "발수")] +
            [E(alo_top["sale_qty"], "티몰 ALO 슬랙스 한 상품 판매량", TMREF), TE("슬랙스_ALO제외", "per_vs_all", "ALO를 뺀 상품당 판매량"), TE("여성", "n_pct", "상품 수 비중(%)"), TE("여성", "qty_pct", "판매량 비중(%)")],
         imgs=[x for k in ("슬랙스", "카고") for x in TM[k]["top"][:2]], verdict={"160d": "자료 없음", "카고": "다름", "기능": "다름", "Feminine Wide": "다름", "Tailored": "같음"}),
    dict(src="무신사", title="무신사 랭킹은 Tailored Trousers·Pleated Trousers가 가장 많았고, 카고 팬츠는 상품 수의 1할 남짓이었습니다",
         saw=f"무신사 우븐 팬츠 랭킹 상품 {mu['n']}개(8/6~8/27) 중 Tailored Trousers는 {f1(D_['Tailored Trousers']['pct'])}%, Pleated Trousers는 {f1(D_['Pleated Trousers']['pct'])}%, cargo pants는 {f1(D_['cargo pants']['pct'])}%, Barrel-leg Pants는 {f1(D_['Barrel-leg Pants']['pct'])}%였습니다. "
             f"랭킹 점수 가운데값은 Pleated Trousers {D_['Pleated Trousers']['pts_med']:.1f}점, Tailored Trousers {D_['Tailored Trousers']['pts_med']:.1f}점, cargo pants {D_['cargo pants']['pts_med']:.1f}점, Chino Pants {D_['Chino Pants']['pts_med']:.1f}점이었고, "
             f"cargo pants의 가격 가운데값은 {n0(D_['cargo pants']['price_med'])}원으로 Tailored Trousers {n0(D_['Tailored Trousers']['price_med'])}원보다 높았습니다.",
         compare="무신사에 Tailored·Pleated 슬랙스가 많은 결과는 MLB 27S 구성에 슬랙스형 모델이 없다는 점과 대비됩니다. 카고 팬츠는 랭킹 점수가 중간이어서, MLB 카고 모델의 판매율이 높았던 결과를 한국 시장에서 그대로 확인하지는 못했습니다.",
         use="28S 한국 시장 추가 모델은 Tailored Trousers로 두고, 카고 모델 수는 2027년 4월 27S 한국 판매율을 본 뒤 정합니다.",
         ev=[R("market.musinsa.n", "무신사 랭킹 상품 수")] + [R(f"market.musinsa.design.{k}.pct", f"{k} 비중(%)") for k in ("Tailored Trousers", "Pleated Trousers", "cargo pants", "Barrel-leg Pants")] +
            [R(f"market.musinsa.design.{k}.pts_med", f"{k} 랭킹 점수 가운데값") for k in ("Pleated Trousers", "Tailored Trousers", "cargo pants", "Chino Pants")] +
            [R("market.musinsa.design.cargo pants.price_med", "cargo pants 가격 가운데값(원)"), R("market.musinsa.design.Tailored Trousers.price_med", "Tailored Trousers 가격 가운데값(원)")],
         verdict={"카고": "확인 필요", "Tailored": "같음"}),
    dict(src="무신사 후기", title="무신사 후기는 핏·사이즈 이야기가 가장 많았고, 평점이 가장 낮은 주제는 세탁·변형이었습니다",
         saw=f"무신사 경쟁 상품 후기 {n0(mu['n_reviews'])}건 중 핏·사이즈를 말한 후기가 {f1(rv['핏·사이즈']['mention_pct'])}%로 가장 많았고, 색상을 말한 후기가 {f1(rv['색상']['mention_pct'])}%, 기장을 말한 후기가 {f1(rv['기장']['mention_pct'])}%였습니다. "
             f"평점이 가장 낮은 주제는 {low_t['theme']}({low_t['avg_grade']:.2f}점)이었고, 낮은 평점 후기에는 한 번 세탁한 뒤 실밥이 터졌다는 내용과 같은 사이즈인데 컬러마다 총장이 달랐다는 내용이 있었습니다.",
         compare="무신사 후기에는 MLB 카고·기능 모델의 판매율 결과를 직접 확인할 내용이 없습니다. 기장 불만은 중국 매장의 '체형을 탄다' 불만과 같은 내용입니다.",
         use="28S 품평에서 컬러별 총장 편차와 세탁 후 봉제 상태를 모델마다 확인합니다.",
         ev=[R("market.musinsa.n_reviews", "후기 수"), E(rv["핏·사이즈"]["mention_pct"], "핏·사이즈 언급 비중(%)", "calc.market.musinsa.reviews"), E(rv["색상"]["mention_pct"], "색상 언급 비중(%)", "calc.market.musinsa.reviews"),
             E(rv["기장"]["mention_pct"], "기장 언급 비중(%)", "calc.market.musinsa.reviews"), E(low_t["avg_grade"], f"{low_t['theme']} 평균 평점", "calc.market.musinsa.reviews")],
         verdict={"카고": "자료 없음", "기능": "자료 없음"}),
    dict(src="경쟁사", title="경쟁사 카탈로그의 팬츠는 Tailored Trousers가 가장 많고, 카고 팬츠는 1할 남짓이었습니다",
         saw=f"경쟁 브랜드 {br['n_brand']}개의 우븐 팬츠 상품 {n0(br['n'])}개 중 Tailored Trousers는 {f1(CW_['Tailored Trousers'])}%, Technical Pants는 {f1(CW_['Technical Pants'])}%, Pull-On Trousers는 {f1(CW_['Pull-On Trousers'])}%, cargo pants는 {f1(CW_['cargo pants'])}%였습니다(상품 수 가중). "
             f"상품명 키워드로는 스트레치(스판) {f1(br['kw']['Stretch(스판)']['pct'])}%, 기능(쿨·드라이·UV) {f1(br['kw']['기능(쿨·드라이·UV)']['pct'])}%였습니다.",
         compare=f"MLB 27S 발주에는 Tailored Trousers로 볼 모델이 없고(시장 차이 계산의 MLB 비중 {TT['mlb28']}%), 카고 모델은 {len(ny_cargo)}개로 경쟁사 비중보다 많습니다. "
                 "그러나 MLB 자사 판매에서는 카고 모델 판매율이 두 해 모두 카고가 아닌 모델보다 높았으므로, 경쟁사 비중만으로 카고 모델을 줄이지 않습니다. 경쟁사 카탈로그는 S/S와 F/W를 나누지 않은 지금 판매 상품입니다.",
         use="경쟁사의 Tailored Trousers 비중은 시장 추가 모델(시험 물량)의 근거로만 쓰고, 기본 구성의 카고 비중은 자사 판매로 정합니다.",
         ev=[R("market.brands.n_brand", "경쟁 브랜드 수"), R("market.brands.n", "경쟁사 상품 수")] + [E(CW_[k], f"경쟁사 {k} 비중(%, 상품 수 가중)", "pack.market.competitors.all_product_weighted.design.dist") for k in ("Tailored Trousers", "Technical Pants", "Pull-On Trousers", "cargo pants")] +
            [R("market.brands.kw.Stretch(스판).pct", "경쟁사 스판 키워드 비중(%)"), R("market.brands.kw.기능(쿨·드라이·UV).pct", "경쟁사 기능 키워드 비중(%)"), GE(TT["mlb28"], "MLB 28S 기본 구성 Tailored Trousers 비중(%)", "axes.design.Tailored Trousers.mlb28"),
             NYE(len(ny_cargo), "27S 상품명 카고 모델 수")],
         verdict={"카고": "확인 필요", "기능": "자료 적음", "Tailored": "같음"}),
    dict(src="인스타", title="인스타 착장 게시물의 팬츠는 Palazzo Pants·Tailored Trousers가 가장 많았고, 카고 팬츠가 그다음이었습니다",
         saw=f"인스타 시즌 게시물 {ig['season_posts']}건 중 디자인 라벨이 붙은 {ig['design']['labeled_posts']}건에서 Palazzo Pants는 {f1(ig['design']['dist']['Palazzo Pants'])}%, Tailored Trousers는 {f1(ig['design']['dist']['Tailored Trousers'])}%, "
             f"cargo pants는 {f1(ig['design']['dist']['cargo pants'])}%, capri pants는 {f1(ig['design']['dist']['capri pants'])}%였습니다(한 게시물에 여러 벌이 있으면 겹쳐 셉니다). "
             f"핏 라벨 게시물 {ig['fit']['labeled_posts']}건 중 여유(Semi Over 이상) 핏은 {f1(ig['fit']['dist']['여유(세미오버+)'])}%였습니다.",
         compare="인스타 착장에서 카고 팬츠가 세 번째로 많았던 결과는 MLB 26S 카고 모델의 판매율이 높았던 결과와 같습니다. Tailored Trousers 게시물이 많은 결과는 MLB 구성에 슬랙스형 모델이 없다는 점과 대비됩니다. "
                 "Palazzo Pants는 MLB의 Feminine Wide와 비슷한 통 넓은 바지인데, MLB Feminine Wide 모델은 판매율이 낮아 이 결과를 그대로 따르지 않습니다.",
         use="28S 카고 모델은 27S 발주 수만큼 유지하고, Tailored Trousers는 시장 추가 모델로 시험합니다.",
         ev=[R("market.insta.season_posts", "인스타 시즌 게시물 수"), R("market.insta.design.labeled_posts", "디자인 라벨 게시물 수")] +
            [R(f"market.insta.design.dist.{k}", f"{k} 비중(%)") for k in ("Palazzo Pants", "Tailored Trousers", "cargo pants", "capri pants")] +
            [R("market.insta.fit.labeled_posts", "핏 라벨 게시물 수"), R("market.insta.fit.dist.여유(세미오버+)", "여유 핏 비중(%)")],
         verdict={"카고": "같음", "Feminine Wide": "확인 필요", "Tailored": "같음"}),
    dict(src="RED", title="RED 착장 게시물의 팬츠는 카고 팬츠가 가장 많았고, Parachute Pants가 그다음이었습니다",
         saw=f"샤오홍슈(RED) 26S 기간 게시물 {rd['posts']}건(작성자 {rd['authors']}명, 수집은 8/5~8/31만 있음)에서 cargo pants는 {f1(rd['design']['dist']['cargo pants'])}%, Parachute Pants는 {f1(rd['design']['dist']['Parachute Pants'])}%, "
             f"Tailored Trousers는 {f1(rd['design']['dist']['Tailored Trousers'])}%, Pleated Trousers는 {f1(rd['design']['dist']['Pleated Trousers'])}%였습니다. 핏은 여유(Semi Over 이상)가 {f1(rd['fit']['dist']['여유(세미오버+)'])}%였습니다.",
         compare="RED에서 카고·파라슈트 팬츠가 가장 많았던 결과는 MLB 26S 중국 카고 모델의 판매율이 두 해 모두 카고가 아닌 모델보다 높았던 결과와 같습니다. 다만 RED 게시물은 26S 판매 기간 끝의 4주만 모여 있어 표본이 작습니다.",
         use="28S 중국 카고 모델은 27S 발주 수만큼 유지하고, 2027년 4월 27S 중국 판매율로 카고 모델 수를 다시 봅니다.",
         ev=[R("market.red.season.posts", "RED 26S 게시물 수"), R("market.red.season.authors", "RED 작성자 수")] +
            [R(f"market.red.season.design.dist.{k}", f"RED {k} 비중(%)") for k in ("cargo pants", "Parachute Pants", "Tailored Trousers", "Pleated Trousers")] +
            [R("market.red.season.fit.dist.여유(세미오버+)", "RED 여유 핏 비중(%)")],
         verdict={"카고": "같음", "Tailored": "같음"}),
    dict(src="중국 VOC", title="중국 매장 칭찬은 방풍·발수가 가장 많았고, 불만은 '체형을 탄다'는 핏 이야기가 가장 많았습니다",
         saw=f"MLB 중국 매장 조사 응답 {n0(vc['n_resp'])}건(우븐 팬츠 {vc['n_styles']}개 스타일)에서 기능 칭찬은 '방풍·발수(防风防泼水)'가 {pos['防风防护与功能']['n']}건, 원단 칭찬은 '촉감이 부드럽고 편하다(手感柔软舒适)'가 {pos['面料与做工']['ev'][0][1]}건이었습니다. "
             f"불만은 '체형을 탄다(挑身材)'가 {neg['版型']['ev'][0][1]}건, '신축성이 부족하다(弹力不足)'가 {neg['版型']['ev'][1][1]}건, '통이 넓어 부해 보인다(版型偏宽大)'가 {neg['版型']['ev'][2][1]}건이었고, "
             f"Outdoor 스타일에는 '통기성이 부족하다(不透气)'는 불만이 {vcross['Outdoor']['neg1']['ev'][0][1]}건 있었습니다. 라이프스타일별 평가는 Street가 가장 높고 Outdoor가 가장 낮았습니다.",
         compare="방풍·발수 칭찬이 가장 많은 결과는 MLB 26S 기능 있는 모델의 판매율이 기능 없는 모델보다 높았던 결과와 같습니다. 그러나 판매율이 가장 높았던 Outdoor의 매장 평가가 가장 낮았고, 통기성 불만이 함께 나왔습니다.",
         use="28S 기능 없는 모델은 Cool Touch·발수 기능 추가를 검토하고, Outdoor 모델은 품평에서 통기성을 확인합니다.",
         ev=[R("market.voc_cn.n_resp", "중국 매장 조사 응답 수"), R("market.voc_cn.n_styles", "조사 스타일 수"), E(pos["防风防护与功能"]["n"], "방풍·발수 칭찬 수", "calc.market.voc_cn.overview.pos"),
             E(pos["面料与做工"]["ev"][0][1], "촉감 칭찬 수", "calc.market.voc_cn.overview.pos"), E(neg["版型"]["ev"][0][1], "체형을 탐 불만 수", "calc.market.voc_cn.overview.neg"),
             E(neg["版型"]["ev"][1][1], "신축성 부족 불만 수", "calc.market.voc_cn.overview.neg"), E(neg["版型"]["ev"][2][1], "부해 보임 불만 수", "calc.market.voc_cn.overview.neg"),
             E(vcross["Outdoor"]["neg1"]["ev"][0][1], "Outdoor 통기성 불만 수", "calc.market.voc_cn.cross.lifestyle")],
         verdict={"기능": "같음", "Feminine Wide": "확인 필요"}),
]

# ── PART 3 합치기 ────────────────────────────────────────────────
claims = [
    dict(key="160d", claim="원사 굵기 160d 모델은 두 해 모두 판매율이 높다", own="26S·25S 마감 모두 평균보다 높음(전체·중국)", action=f"160d 모델 {CNT['up']}개를 확대 후보로 두고 중국 제외 후보 물량을 옮김, Street × Wide {CNT['up_sw']}개는 리오더 순서를 뒤에 둠"),
    dict(key="카고", claim="카고 모델은 카고가 아닌 모델보다 판매율이 높다", own="중국 두 해 높음, 한국은 26S만 높음", action=f"27S 카고 모델 {len(ny_cargo)}개를 28S에 유지하고, 2027년 4월 27S 판매율로 카고 모델 수를 다시 봄"),
    dict(key="기능", claim="기능 없는 모델은 판매율이 낮다", own="26S·25S 마감 모두 낮음(한국·중국)", action=f"기능 없음 27S 모델 {CNT['nf27']}개(Oldmoney {CNT['om_nf']}개 포함)는 Cool Touch·발수 추가를 결정 항목으로 둠"),
    dict(key="Feminine Wide", claim="Feminine Wide 핏은 판매율이 낮다", own="26S만(모델 7개, 25S 라벨 없음)", action=f"27S Feminine Wide 모델 {CNT['fw27']}개는 2027년 4월 27S 판매율 점검 대상"),
    dict(key="Tailored", claim="시장에 많은 Tailored Trousers가 MLB에 없다", own="26S·27S 모두 해당 모델 없음", action="Wellness·Street 라이프스타일에 Tailored Trousers를 시험 물량으로 추가"),
]
for cl in claims:
    vs = {c["src"]: c["verdict"].get(cl["key"], "자료 없음") for c in p2}
    same = sum(v == "같음" for v in vs.values())
    diff = sum(v == "다름" for v in vs.values())
    cl["sources"] = vs
    cl["same"], cl["diff"] = same, diff
    cl["grade"] = "확실" if same >= 2 and diff <= 1 else ("엇갈림" if diff > same else "조건부(자사 판매만)")

# ── PART 4 구성 ─────────────────────────────────────────────────
ROWS = PL["rows"]
p4_intro = dict(text=f"27S 모델 {CNT['n27']}개를 모두 판정했고, 모델마다 27S 발주가 있는 지역의 판정만 봤습니다. 확대 후보는 {CNT['up']}개, 유지(판단 보류)는 {CNT['hold']}개, 근거 없음은 {CNT['nob']}개, 제외 후보는 {CNT['cut']}개이고, 지역 재배정·사양 변경 모델은 없습니다. "
                     f"확대 후보 {CNT['up']}개는 모두 원사 굵기 {D160} 하나로 판정됐고, 그중 {CNT['up_sw']}개는 26S {D160} 모델 중 판매율이 낮았던 Street × Wide 모델입니다. "
                     f"제외 후보 {CNT['cut']}개는 두 해 모두 판매율이 낮은 {C70} 조합에만 해당하고, 모두 중국에만 발주한 모델입니다. 유지(판단 보류) {CNT['hold']}개 중 {CNT['hold_nf']}개는 두 해 모두 판매율이 낮았던 기능 없음 모델입니다.",
                ev=CE("n27", "up", "hold", "nob", "cut", "up_sw", "hold_nf") + LV(D160, D70))
p4_qty = dict(text=f"28S 한국 물량은 27S 한국 발주와 같은 {n0(TOTK)}pcs이고, 28S 중국 물량도 27S 중국 발주와 같은 {n0(TOTC)}pcs입니다. 중국 제외 후보 모델 {CNT['cut']}개의 27S 발주 {n0(mv['CHN']['cut_qty'])}pcs를 같은 지역 확대 후보 모델 {mv['CHN']['to_n']}개에 27S 발주 비율대로 나눴고, "
                   f"모델마다 27S 발주의 50%까지만 늘리는 상한 안에 모두 들어가 옮긴 물량은 {n0(mv['CHN']['moved'])}pcs입니다. 한국은 제외 후보가 없어 옮길 물량이 없습니다. 시장 추가 모델의 시험 물량은 이 물량에 따로 더합니다.",
              ev=qty_ev + mv_ev + CE("cut"))


def grp_q(mm):
    q27 = {r: q(mm, r) for r in ("KOR", "CHN")}
    q28 = {r: round(sum(ROWS[m["code"]][r] for m in mm)) for r in ("KOR", "CHN")}
    return q27, q28


GDEF = [
    ("160d × Curved Wide (Street·Outdoor)", up_cw,
     (f"26S {D160} 모델 중 Street × Wide를 뺀 {rest160['n']}개의 판매율은 {f1(rest160['st'])}%로 WP 평균 {f1(A['ALL'])}%보다 높았고, 그중 코튼터치 스트링 커브드 와이드 팬츠(3AWPB1063)는 {f1(CY['3AWPB1063']['st'])}%였습니다. "
      f"이 묶음은 {D160} 판정과 26S 판매 모델의 핏이 함께 맞는 모델입니다.",
      [AE("rest160", "n", "모델 수"), AE("rest160", "st", "판매율"), avg_ev[0], E(CY["3AWPB1063"]["st"], "3AWPB1063 26S 판매율", "pack.internal.styles.cy_all.3AWPB1063.st")] + LV(D160)),
     [s["part_cd"] for s in CYL if lab(s, "DENIER_YARN") == "160d" and not (lab(s, "lifestyle") == "Street" and lab(s, "FIT_INFO1") == "Wide")]),
    ("160d × Street Wide 카고", up_sw,
     (f"이 묶음은 {D160} 하나로 확대 후보가 됐지만, 26S {D160} × Street × Wide 모델 {sw160['n']}개의 판매율은 {f1(sw160['st'])}%로 WP 평균보다 낮았습니다. "
      f"또 Street × Wide의 27S 발주는 26S 판매를 25S 마감 판매율로 팔 때 필요한 물량의 {sw_row['ord_vs_demand']}배라, 리오더 순서는 가장 뒤에 둡니다.",
      [AE("sw160", "n", "모델 수"), AE("sw160", "st", "판매율"), CELL("Street", "Wide", "ord_vs_demand", "27S 발주 ÷ 필요 물량(배)")] + LV(D160)),
     [s["part_cd"] for s in CYL if lab(s, "DENIER_YARN") == "160d" and lab(s, "lifestyle") == "Street" and lab(s, "FIT_INFO1") == "Wide"]),
]
rec_groups = []
for title, mm, (why, wev), ev26 in GDEF:
    if not mm:
        continue
    q27, q28 = grp_q(mm)
    qev = [E(q27[r], f"{RN_[r]} 27S 발주 합계(pcs)", "calc.plan.rows (합계)") for r in ("KOR", "CHN")] + [E(q28[r], f"{RN_[r]} 28S 추천 합계(pcs)", "calc.plan.rows (합계)") for r in ("KOR", "CHN")] + \
          [E(len(mm), "이 묶음의 27S 모델 수", "calc.models27 (센 수)"), E(q28["CHN"] - q27["CHN"], "중국에 더한 물량(pcs)", "calc.plan.rows (합계)")]
    regs = [RN_[r] for r in ("KOR", "CHN") if q28[r] > 0]
    tail = ("2027년 4월 27S 판매율이 WP 평균보다 높으면 리오더 물량을 이 묶음부터 늘립니다." if mm is up_cw else
            "2027년 4월 27S 중국 판매율이 WP 중국 평균보다 낮으면 이 묶음에 옮긴 물량을 Curved Wide 묶음으로 돌릴지 정합니다.")
    qty_txt = (f"27S 모델 {len(mm)}개의 중국 물량을 27S 발주 {n0(q27['CHN'])}pcs에서 28S {n0(q28['CHN'])}pcs로 {n0(q28['CHN'] - q27['CHN'])}pcs 늘리고, 한국은 27S 발주대로 {n0(q28['KOR'])}pcs를 추천합니다. " + tail)
    rec_groups.append(dict(title=title, region=" · ".join(regs), why=dict(text=why, ev=wev), qty=dict(text=qty_txt, ev=qev), codes=[m["code"] for m in mm], ev26=ev26))
add_reg = {r: round(sum(ROWS[m["code"]][r] - (m["ord_kor"] if r == "KOR" else m["ord_chn"]) for m in up_m)) for r in ("KOR", "CHN")}
g0n = len(rec_groups[0]["codes"])
rec_intro = dict(text=f"27S 발주 모델 {CNT['judged']}개 중 28S에 추천하는 모델은 {CNT['rec']}개입니다. 중국에만 발주한 제외 후보 {CNT['cut']}개({cut_codes})를 빼고, 그 물량을 확대 후보 {CNT['up']}개에 옮겨 확대 후보 중국 물량을 {n0(add_reg['CHN'])}pcs 늘렸습니다. 한국은 늘린 물량이 {n0(add_reg['KOR'])}pcs입니다. "
                      f"확대 후보는 원사 굵기 {D160} 하나로 판정됐기 때문에, 아래에서는 라이프스타일 × 핏으로 다시 나눠 26S 판매 근거가 맞는 순서로 놓았습니다. 첫 묶음인 {D160} × Curved Wide 모델 {g0n}개가 리오더를 가장 먼저 늘릴 묶음입니다.",
                 ev=CE("judged", "rec", "cut", "up") + [E(add_reg[r], f"{RN_[r]} 확대 후보에 더한 물량(pcs)", "calc.plan.rows (합계)") for r in ("KOR", "CHN")] + [E(g0n, "첫 묶음 모델 수", "calc.models27 (센 수)")] + LV(D160))

# 결정용 대안 계산: 제외 후보 중국 물량을 Curved Wide 묶음에만 같은 규칙(27S 발주 비례 · 모델당 +50% 상한)으로 나눌 때
_cutq = mv["CHN"]["cut_qty"]
_base = sum(m["ord_chn"] for m in up_cw)
alt_cw = {m["code"]: min(round(_cutq * m["ord_chn"] / _base), round(m["ord_chn"] * 0.5)) for m in up_cw}
alt_sum = sum(alt_cw.values())
sw_add = sum(ROWS[m["code"]]["CHN"] - m["ord_chn"] for m in up_sw)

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
    dict(tag="black 비중", text=f"black 컬러 단위(스타일 × 컬러)는 26S 판매 비중이 한국 {f1(MX('KOR','black')[1]['sale_pct'])}%, 중국 {f1(MX('CHN','black')[1]['sale_pct'])}%로 두 지역 모두 가장 컸습니다. "
                                f"black 판매율은 한국 {f1(FV('KOR','black','st'))}%(평균 {f1(CO['region']['KOR']['avg'])}%), 중국 {f1(FV('CHN','black','st'))}%(평균 {f1(CO['region']['CHN']['avg'])}%)로 평균과 5%p 넘게 차이 나지 않았습니다. "
                                f"27S 발주의 black 비중은 한국 {f1(MX('KOR','black')[1]['ord_pct'])}%, 중국 {f1(MX('CHN','black')[1]['ord_pct'])}%입니다.",
         ev=[MR("KOR", "black", "sale_pct", "26S 판매 비중(%)"), MR("CHN", "black", "sale_pct", "26S 판매 비중(%)"), FR("KOR", "black", "st", "26S 판매율"), R("color.region.KOR.avg", "한국 컬러 단위 26S 평균 판매율"),
             FR("CHN", "black", "st", "26S 판매율"), R("color.region.CHN.avg", "중국 컬러 단위 26S 평균 판매율"), MR("KOR", "black", "ord_pct", "27S 발주 비중(%)"), MR("CHN", "black", "ord_pct", "27S 발주 비중(%)")]),
    dict(tag="중국 white·brown", text=f"중국 27S 발주에서 white 비중은 {f1(MX('CHN','white')[1]['ord_pct'])}%로 26S 중국 판매 비중 {f1(MX('CHN','white')[1]['sale_pct'])}%보다 크고, brown 비중은 {f1(MX('CHN','brown')[1]['ord_pct'])}%로 26S 판매 비중 {f1(MX('CHN','brown')[1]['sale_pct'])}%보다 작습니다. "
                                      f"26S 중국 판매율은 white {f1(FV('CHN','white','st'))}%, brown {f1(FV('CHN','brown','st'))}%로 둘 다 중국 평균과 비슷해, 27S가 white를 늘리고 brown을 줄인 결정은 26S 판매로 확인되지 않은 결정입니다. "
                                      f"26S 중국 판매 비중 {f1(MX('CHN','purple')[1]['sale_pct'])}%였던 purple은 27S 중국 발주에 없습니다.",
         ev=[MR("CHN", "white", "ord_pct", "27S 발주 비중(%)"), MR("CHN", "white", "sale_pct", "26S 판매 비중(%)"), MR("CHN", "brown", "ord_pct", "27S 발주 비중(%)"), MR("CHN", "brown", "sale_pct", "26S 판매 비중(%)"),
             FR("CHN", "white", "st", "26S 판매율"), FR("CHN", "brown", "st", "26S 판매율"), MR("CHN", "purple", "sale_pct", "26S 판매 비중(%)")]),
    dict(tag="한국 grey·beige", text=f"한국 grey 컬러 단위의 26S 판매 비중은 {f1(MX('KOR','grey')[1]['sale_pct'])}%였지만 27S 한국 발주 비중은 {f1(MX('KOR','grey')[1]['ord_pct'])}%이고, beige는 26S 판매 비중 {f1(MX('KOR','beige')[1]['sale_pct'])}%에서 27S 발주 비중 {f1(MX('KOR','beige')[1]['ord_pct'])}%로 커졌습니다. "
                                     f"한국 beige 판매율은 26S {f1(FV('KOR','beige','st'))}%, 25S 상품 누적 {f1(FV('KOR','beige','ly_st'))}%로 낮았지만, 26S beige 컬러 단위가 {FV('KOR','beige','n')}개뿐이라 신호로 봅니다.",
         ev=[MR("KOR", "grey", "sale_pct", "26S 판매 비중(%)"), MR("KOR", "grey", "ord_pct", "27S 발주 비중(%)"), MR("KOR", "beige", "sale_pct", "26S 판매 비중(%)"), MR("KOR", "beige", "ord_pct", "27S 발주 비중(%)"),
             FR("KOR", "beige", "st", "26S 판매율"), FR("KOR", "beige", "ly_st", "25S 상품 누적 판매율"), FR("KOR", "beige", "n", "26S 컬러 단위 수")]),
    dict(tag="시장 컬러", text=f"무신사 우븐 팬츠 랭킹 상품의 컬러 비중은 black {MKC['musinsa']['dist']['black']}%, beige {MKC['musinsa']['dist']['beige']}%, grey {MKC['musinsa']['dist']['grey']}%였습니다. "
                               f"경쟁사 상품 전체에서도 black {MKC['competitors']['all']['dist']['black']}%, grey {MKC['competitors']['all']['dist']['grey']}%, beige {MKC['competitors']['all']['dist']['beige']}%, brown {MKC['competitors']['all']['dist']['brown']}% 순이었고 white는 {MKC['competitors']['all']['dist']['white']}%였습니다.",
         ev=[E(MKC["musinsa"]["dist"][k], f"무신사 {k} 비중(%)", f"calc.color.market.musinsa.dist.{k}") for k in ("black", "beige", "grey")] +
            [E(MKC["competitors"]["all"]["dist"][k], f"경쟁사 {k} 비중(%)", f"calc.color.market.competitors.all.dist.{k}") for k in ("black", "grey", "beige", "brown", "white")]),
    dict(tag="28S 컬러 물량", text="두 해 모두 확인된 컬러 계열이 한국과 중국 모두 없어, 28S 컬러 물량은 모델마다 27S 컬러 발주 비중 그대로 둡니다. 중국 확대 후보 모델은 늘린 물량도 27S 컬러 비중대로 나눕니다.", ev=[], nocheck=True),
]
top_color = dict(text=f"두 해 모두 확인된 컬러 계열이 없기 때문에, 28S 컬러 물량은 27S 발주 비중(black 한국 {f1(MX('KOR','black')[1]['ord_pct'])}%, 중국 {f1(MX('CHN','black')[1]['ord_pct'])}%)대로 둡니다. "
                      f"중국 white 비중({f1(MX('CHN','white')[1]['ord_pct'])}%)은 26S 판매 비중 {f1(MX('CHN','white')[1]['sale_pct'])}%보다 커서 2027년 4월 27S 판매율로 다시 판단합니다.",
                 ev=[MR("KOR", "black", "ord_pct", "27S 발주 비중(%)"), MR("CHN", "black", "ord_pct", "27S 발주 비중(%)"), MR("CHN", "white", "ord_pct", "27S 발주 비중(%)"), MR("CHN", "white", "sale_pct", "26S 판매 비중(%)")])

# ── 컬럼별 순위(라벨값 하나씩 전부) ─────────────────────────────
COLK = {"DENIER_YARN": "원사 굵기", "FUNCTION_G": "기능", "FINISHING": "가공", "GU": "광택", "TYPE": "계절 구분", "WEAVE": "조직", "FABRIC_BLEND": "혼용"}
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
        regs.append("원사 굵기 칸에는 데니어(D·d)와 면 번수('S) 단위가 섞여 있어, 단위가 다른 값끼리는 굵기 순서로 비교하지 않았습니다.")
        ev += LV("160", "70", "40", "20", "21", "90", "110")
    if col == "FINISHING":
        regs.append(f"27S 가공 칸은 Cd/wr·Pd/wr처럼 염색 방식과 가공을 함께 적어 26S 값과 같은 라벨이 없습니다. 그래서 가공 결과로는 27S 모델 {CNT['n27']}개를 고를 수 없습니다.")
        ev.append(E(CNT["n27"], "27S 발주 모델 수", "calc.models27 (센 수)"))
    if col == "TYPE":
        regs.append(f"27S 발주 모델 {CNT['n27']}개는 계절 구분 칸이 모두 미입력이라, 계절 구분 결과로는 27S 모델을 고를 수 없습니다.")
        ev.append(E(CNT["n27"], "27S 발주 모델 수", "calc.models27 (센 수)"))
    if regs:
        col_rank.append(dict(col=col, tag=COLK.get(col, col), text=" ".join(regs), ev=ev))

# ── 라이프스타일(팩 축) ─────────────────────────────────────────
LSV = lambda ls, f: AXV("lifestyle", ls, f)
LSE = lambda ls, f, label: AX("lifestyle", ls, f, label)
om_kq, om_cq = q(om_m, "KOR"), q(om_m, "CHN")
wk_cq = q(wk_m, "CHN")
o1473 = MM["3AWPO1473"]

# ── 맨 위 결론 · PART 5 결정 ─────────────────────────────────────
top_new = [
    dict(text=f"원사 굵기 {D160} 모델의 판매율이 26S {f1(SV('DENIER_YARN',D160,'ALL','st'))}%, 25S 마감 {f1(SV('DENIER_YARN',D160,'ALL','ly_st'))}%로 두 해 모두 WP 평균(26S {f1(A['ALL'])}%, 25S {f1(LA['ALL'])}%)보다 높고 {C70} 모델은 두 해 모두 낮았기 때문에, "
              f"28S에는 27S 발주 모델 {CNT['judged']}개 중 {CNT['rec']}개를 추천하고 중국 제외 후보 {CNT['cut']}개의 물량 {n0(mv['CHN']['moved'])}pcs를 {D160} 모델 {CNT['up']}개로 옮깁니다. "
              f"28S 물량은 한국 {n0(TOTK)}pcs, 중국 {n0(TOTC)}pcs로 27S 발주와 같고, 시장 추가 모델의 시험 물량은 이 물량에 따로 더합니다.",
         ev=[SR("DENIER_YARN", D160, "ALL", "st", "26S 판매율"), SR("DENIER_YARN", D160, "ALL", "ly_st", "25S 마감 판매율"), avg_ev[0], avg_ev[3]] + CE("judged", "rec", "cut", "up") + qty_ev + mv_ev + LV(D160, D70)),
    dict(text=f"기능 없는 모델의 판매율이 26S {f1(SV('FUNCTION_G',NF,'ALL','st'))}%, 25S 마감 {f1(SV('FUNCTION_G',NF,'ALL','ly_st'))}%로 두 해 모두 WP 평균보다 낮았기 때문에, 27S Oldmoney 모델 {CNT['om27']}개(한국 {n0(om_kq)}pcs, 중국 {n0(om_cq)}pcs)는 모두 기능 없음이라 Cool Touch·발수 추가를 결정 항목으로 둡니다. "
              f"26S에 두 해 모두 판매율이 낮았던 {WQD}과 같은 가공으로 보이는 27S 모델 {CNT['wk27']}개(중국 {n0(wk_cq)}pcs)는 2027년 4월 27S 중국 판매율이 WP 중국 평균보다 낮으면 28S 물량을 줄이는 점검 대상으로 둡니다.",
         ev=[SR("FUNCTION_G", NF, "ALL", "st", "26S 판매율"), SR("FUNCTION_G", NF, "ALL", "ly_st", "25S 마감 판매율"), QE(om_m, "KOR", "27S Oldmoney 한국 발주(pcs)"), QE(om_m, "CHN", "27S Oldmoney 중국 발주(pcs)"),
             QE(wk_m, "CHN", "27S wicking Quick Dry 모델 중국 발주(pcs)")] + CE("om27", "wk27")),
    top_color,
    dict(text=f"한국 26S 판매율이 {f1(A['KOR'])}%로 25S 마감 {f1(LA['KOR'])}%보다 {f1(A['KOR'] - LA['KOR'])}%p 올랐고 한국 27S 발주 {n0(mv['KOR']['total27'])}pcs는 26S 한국 입고 {n0(SUMK['stor'])}pcs보다 {f1(kor_up)}% 많기 때문에, 한국은 27S 발주대로 두고 리오더는 27S 판매율을 본 뒤 정합니다. "
              f"중국 27S 발주 {n0(mv['CHN']['total27'])}pcs도 26S 중국 입고보다 {f1(chn_up)}% 많고, 그중 Street × Wide의 27S 발주는 26S 판매 기준 필요 물량의 {sw_row['ord_vs_demand']}배라 중국 리오더는 Outdoor × Wide부터 봅니다.",
         ev=[avg_ev[1], avg_ev[4], E(round(A['KOR'] - LA['KOR'], 1), "한국 26S − 25S 마감 판매율(%p)", "계산"), R("plan.moves.KOR.total27", "한국 27S 발주(pcs)"), E(SUMK["stor"], "26S 한국 입고(pcs)", "pack.internal.summary.KOR.cy.stor"),
             E(round(kor_up, 1), "한국 27S 발주 ÷ 26S 한국 입고 − 1(%)", "계산"), R("plan.moves.CHN.total27", "중국 27S 발주(pcs)"), E(round(chn_up, 1), "중국 27S 발주 ÷ 26S 중국 입고 − 1(%)", "계산"),
             CELL("Street", "Wide", "ord_vs_demand", "27S 발주 ÷ 필요 물량(배)")]),
]

p5 = [
    dict(text=f"확대 후보 중 {D160} × Street Wide 카고 모델 {CNT['up_sw']}개는 26S 같은 칸 모델 판매율이 {f1(sw160['st'])}%로 WP 평균보다 낮았는데, 규칙대로 중국 물량 {n0(sw_add)}pcs를 받았습니다. "
              f"같은 규칙(27S 발주 비례로 나누고 모델마다 27S 발주의 50%까지만 늘림)을 Curved Wide 모델 {CNT['up_cw']}개에만 적용하면 중국 {n0(alt_sum)}pcs를 옮길 수 있습니다. 중국 제외 후보 물량을 Street Wide 카고 모델에도 나눌지 정합니다.",
         ev=CE("up_sw", "up_cw") + [AE("sw160", "st", "판매율"), E(sw_add, "Street Wide 카고 모델에 더한 중국 물량(pcs)", "calc.plan.rows (합계)"),
                                    E(alt_sum, "Curved Wide 모델에만 나눌 때 옮기는 중국 물량(pcs)", "계산: plan.moves.CHN.cut_qty 를 Curved Wide 3개에 27S 발주 비례 · +50% 상한")] + LV(D160)),
    dict(text=f"27S Oldmoney 모델 {CNT['om27']}개는 26S에 없던 라이프스타일이고 7개 모두 기능이 없는 면·린넨 모델입니다. 26S 면 혼용 모델 {cot26['n']}개의 판매율은 {f1(cot26['st'])}%였습니다. "
              f"28S Oldmoney 모델에 Cool Touch·발수 기능을 더할지, 2027년 4월 27S 판매율을 본 뒤 정할지 결정합니다.",
         ev=CE("om27") + [AE("cot26", "n", "모델 수"), AE("cot26", "st", "판매율")]),
    dict(text=f"27S 가공에 wicking Quick Dry가 적힌 모델 {CNT['wk27']}개의 중국 발주는 {n0(wk_cq)}pcs이고, 그중 {nm27('3AWPO1473')} 한 모델이 {n0(o1473['ord_chn'])}pcs입니다. "
              f"26S 같은 가공 모델의 판매율은 {f1(SV('FINISHING',WQD,'ALL','st'))}%였습니다. 2027년 4월 27S 중국 판매율이 WP 중국 평균보다 낮으면, 28S에서 이 모델들의 가공을 발수(WR)로 바꿀지 정합니다.",
         ev=CE("wk27") + [QE(wk_m, "CHN", "27S wicking Quick Dry 모델 중국 발주(pcs)"), E(o1473["ord_chn"], "3AWPO1473 중국 27S 발주(pcs)", "calc.models27.3AWPO1473.ord_chn"), SR("FINISHING", WQD, "ALL", "st", "26S 판매율")]),
    dict(text=f"27S 카고 모델은 {len(ny_cargo)}개로 26S {cg26['n']}개보다 줄었습니다. 2027년 4월 27S 판매율에서 카고 모델의 중국 판매율이 카고가 아닌 모델보다 높으면, 28S 카고 모델 수를 26S 수준으로 되돌릴지 정합니다. "
              f"27S Feminine Wide 모델 {CNT['fw27']}개도 같은 시점에 판매율이 WP 평균보다 낮으면 28S 물량을 줄일지 정합니다.",
         ev=[NYE(len(ny_cargo), "27S 상품명 카고 모델 수"), AE("cg26", "n", "모델 수")] + CE("fw27")),
    dict(text=f"27S 작업지시서는 계절 구분 칸이 모델 {CNT['n27']}개 모두 미입력이고, 가공 칸은 26S와 다른 표기로 적혀 있습니다. 28S 작업지시서에서 가공 표기를 26S 방식(WR·Wicking + Quick Dry)으로 맞출지 정합니다.",
         ev=CE("n27")),
]
rules = ["라벨값 하나: 해당 26S 모델이 3개 이상이고, 26S 판매율이 같은 지역 평균과 5%p 이상 차이 나며, 입고량 1위 모델을 빼도 같은 쪽이어야 높거나 낮다고 봅니다.",
         "두 해 확인: 같은 라벨값의 25S 마감 모델이 3개 이상이면 25S 마감 판매율도 봅니다. 같은 쪽이면 '확실', 반대쪽이면 '엇갈림'이고, 3개 미만이면 '26S만'입니다.",
         "조합: 컬럼 2·3개를 묶습니다. 같은 묶음의 컬럼끼리는 묶지 않고, 모델 60% 이상이 가진 값도 뺍니다. 해당 모델이 4개 이상이고, 입고량 1위 모델 비중이 70% 미만이며, 지역 평균과 6%p 이상 차이 나야 합니다.",
         "카고 여부 · 핏 · 160d 안 나누기: 라벨 판정 컬럼이 아니라서 팩 스타일 표의 26S·25S 입고와 판매를 그대로 더해 판매율을 냈습니다. 카고 여부는 상품명에 '카고'가 들어 있는지로 셌습니다.",
         "27S 모델 판정: 27S 발주가 있는 지역만 봅니다. 발주한 모든 지역에서 판매율이 낮은 조합에만 해당하면 제외 후보, 두 지역에 발주했는데 한 지역만 높으면 지역 재배정, 높은 조합·라벨값에만 해당하면 확대 후보입니다.",
         "28S 물량: 제외 후보 물량을 같은 지역 확대 후보 모델에 27S 발주 비율대로 나누고 모델마다 27S 발주의 50%까지만 늘립니다. 넘는 양은 줄입니다."]
gaps = [f"27S 발주 모델 {CNT['n27']}개는 계절 구분 칸이 모두 미입력이고, 기장 칸도 대부분 미입력입니다. 26S 기장 칸에는 기장 대신 Cargo·Non-Cargo가 적혀 있어, 카고 여부는 상품명으로 셌습니다.",
        "27S 가공 칸은 Cd/wr·Cd/wicking Quick Dry처럼 26S와 다른 표기로 적혀, 두 해 모두 판매율이 낮았던 Wicking + Quick Dry 결과가 27S 모델 판정에 걸리지 않았습니다.",
        "원사 굵기 칸에 데니어(D·d)와 면 번수('S) 단위가 섞여 있습니다.",
        f"27S Oldmoney 모델 {CNT['om27']}개와 Balloon·Barrel·Straight 핏 모델은 26S에 없던 값이라, 26S 판매로 판단하지 못했습니다.",
        "RED(샤오홍슈) 26S 기간 게시물은 8/5~8/31 4주분만 있습니다.",
        "티몰 상위 상품에는 기모(加绒) 같은 가을·겨울 상품이 섞여 있고, 경쟁사 카탈로그도 S/S와 F/W를 나누지 않습니다.",
        "무신사 랭킹은 26S 기간 중 8/6~8/27 4주분만 있습니다.",
        "컬러 분석의 25S 판매율은 25S 상품의 지금까지 누적 판매율이라, 라벨 분석의 25S 마감 판매율과 기준이 다릅니다."]

head_lines = [
    f"원사 굵기 {D160} 모델의 판매율이 26S·25S 마감 두 해 모두 WP 평균보다 높고 {C70} 모델은 두 해 모두 낮았기 때문에, 28S에는 27S 발주 모델 {CNT['judged']}개 중 {CNT['rec']}개를 추천하고 중국 제외 후보 {CNT['cut']}개의 물량을 {D160} 모델 {CNT['up']}개로 옮깁니다.",
    f"· 확대 후보 {CNT['up']}개 — 모두 {D160} 하나로 판정됐고, 그중 Street × Wide 카고 {CNT['up_sw']}개는 26S 같은 칸 모델의 판매율이 WP 평균보다 낮아 리오더 순서를 뒤에 둡니다.",
    f"· 물량 — 중국 제외 후보 물량 {n0(mv['CHN']['moved'])}pcs를 확대 후보로 옮겨, 28S 물량은 한국 {n0(TOTK)}pcs, 중국 {n0(TOTC)}pcs로 27S 발주와 같습니다.",
    f"· 구성 — 카고 모델은 26S·25S 중국 판매율이 두 해 모두 높았는데 27S에서 {cg26['n']}개에서 {len(ny_cargo)}개로 줄었으므로, 2027년 4월 27S 판매율로 28S 카고 모델 수를 다시 봅니다.",
    f"· 기능 — 27S Oldmoney 모델 {CNT['om27']}개는 모두 두 해 판매율이 낮았던 기능 없음 모델이고, wicking Quick Dry 가공 모델 {CNT['wk27']}개에 중국 {n0(wk_cq)}pcs가 실려 있어 둘 다 점검 대상으로 둡니다.",
]
headline = dict(text="\n".join(head_lines),
                ev=CE("judged", "rec", "cut", "up", "up_sw", "om27", "wk27") + [R("plan.moves.CHN.moved", "중국 확대 후보 모델로 옮긴 물량(pcs)"), R("plan.moves.KOR.total28", "한국 28S 제안(pcs)"), R("plan.moves.CHN.total28", "중국 28S 제안(pcs)"),
                                                                              AE("cg26", "n", "모델 수"), NYE(len(ny_cargo), "27S 상품명 카고 모델 수"), QE(wk_m, "CHN", "27S wicking Quick Dry 모델 중국 발주(pcs)")] + LV(D160, D70))

out = dict(stem=STEM, title="WP 28S — 라벨 조합으로 본 26S 판매와 28S 구성", as_of="2026-12-21", top1_label="기능",
           top=top_new, rec=dict(intro=rec_intro, groups=rec_groups), headline=headline, color=color_blocks, col_rank=col_rank,
           p1=dict(intro=p1_intro, method=p1_method, singles=singles, combos=combos, effects=effects, cells_note=cells_note),
           p2=p2, p3=claims, p4=dict(intro=p4_intro, qty=p4_qty), p5=p5, gaps=gaps, rules=rules, counts=CNT,
           decisions_extra=[
               dict(question=f"중국 제외 후보 물량을 160d × Street Wide 카고 모델 {CNT['up_sw']}개에도 나눌까?", options=["규칙대로 6개 모두에 나눕니다", "Curved Wide 3개에만 나눕니다"], recommend="규칙대로 6개 모두에 나눕니다", why=p5[0]["text"]),
               dict(question=f"28S Oldmoney 모델 {CNT['om27']}개에 Cool Touch·발수 기능을 더할까?", options=["기능을 더합니다", "2027년 4월 27S 판매율을 보고 정합니다"], recommend="2027년 4월 27S 판매율을 보고 정합니다", why=p5[1]["text"]),
           ],
           cut_note=dict(text=f"27S 모델 {CNT['cut']}개({cut_codes})는 발주한 중국에서 판매율이 두 해 모두 낮은 {C70} 조합에만 해당해 28S 추천에서 뺐습니다. {CNT['cut_chn']}개 모두 중국에만 발주한 모델이고, 27S 중국 발주 {n0(mv['CHN']['cut_qty'])}pcs는 {D160} 확대 후보 모델로 옮겼습니다.",
                         ev=CE("cut", "cut_chn") + [R("plan.moves.CHN.cut_qty", "중국 제외 후보 27S 발주 합계(pcs)")] + LV(D70, D160)))
od = ROOT / "analysis/new"
od.mkdir(parents=True, exist_ok=True)
(od / f"{STEM}.json").write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding="utf-8")
print("ok", CNT, "alt", alt_cw, alt_sum, "sw_add", sw_add)

"""12/21 새 판 SK_28S(우븐 스커트) 원고 — ne_write_DP.py(제외 후보 0 · 확대 후보 = 리오더 순서) · ne_write_SM.py(하의 어휘·티몰 직접 집계)와 같은 출력 형식.
숫자는 review/new/SK_28S_calc.json · 팩(packs/SK_28S.json) · research/ne/gap_SK_28S.json · research/ne/tmall_SK_26S_products.json 에서 바로 가져오고, 블록마다 근거(ev)를 붙인다.
문장 규칙: humanizer-kr · 주어·목적어(무엇의 무엇이 몇 %) · 라벨값 RAW 영어 · 헤드라인 '[근거] 때문에 [결론]' · 물량은 계산식(plan.rows·gap trial) 숫자만.

SK 사정
  - 모델 수: 26S 14개 · 25S 13개 · 27S 19개(모두 발주 있음). 26S SK 판매율 65.3%(한국 57.9 · 중국 69.1), 25S 마감 52.7%(42.8 · 54.5). 26S 판매 수량은 25S 같은 주보다 29.7% 많다.
  - 조합: 전체·중국 N/p/sp × Semi Matt 하나만 '확실 높음'(26S 78.3%, 25S 마감 53.8%). 다만 25S 마감은 평균(52.7%)보다 1.1%p 높은 데 그친다 → 문장으로 밝힌다.
    한국 조합은 0개. 단독 '확실'은 Semi Matt(세 지역 높음), N/p/sp(전체·중국 높음), 기능 없음(세 지역 낮음).
  - 27S 판정: 확대 후보 10(조합 8 + Semi Matt 단독 2) · 유지(판단 보류) 3(기능 없음 + Matt 면 혼방, 낮은 단독 값만) · 근거 없음 6 · 제외 후보 0.
    → 옮길 물량이 없어 28S 물량 = 27S 발주(한국 30,400 · 중국 95,145pcs). 확대 후보는 리오더 순서로만 쓴다(DP와 같은 처리).
  - 가장 큰 위험: 두 해 낮은 '기능 없음' 모델이 27S에 5개(한국 7,400 · 중국 30,912pcs). 그중 3FSKO0373(Outdoor 랩스코트)은 27S 발주가 가장 큰 모델이고,
    Semi Matt(높음)도 함께 가져 '근거 없음'으로 빠졌다. 이 모델이 든 Outdoor × A Line 칸의 27S 발주는 26S 판매 기준 필요 물량의 2.16배.
  - 반대로 26S 판매율이 가장 높았던 Street × A Line(한국 85.7% · 중국 83.4%)의 27S 발주는 필요 물량의 0.39배 → 리오더 1순위.
  - 26S Long 모델 4개 = H Line 모델 4개(같은 모델) → 기장 탓인지 핏 탓인지 가를 수 없다. 27S에는 26S에 없던 Flare 4 · Oldmoney 1 · Midi 2 · Micro 1 · Glossy 2.
  - 비어 있거나 이상한 자료: 칸 안 사양(cells) 결과 없음 → 팩 scale 칸으로 라이프스타일 × 핏을 본다 · 중국 매장 VOC 없음 ·
    27S 광택·비침 TBA 2개, 스트레치 TBA 1개 · 원사 굵기 단위 혼재(160d·40D·32S·100/2+40/2) · 소재 구성 표기 혼재(100% Poly·100% Polyester) ·
    인스타·RED 기장 라벨은 상의 기준(롱 100%)이라 스커트 기장 비교에 쓰지 않는다(경쟁사 기장·무신사 카테고리만) ·
    티몰은 calc 묶음이 없어 상품 파일에서 직접 센다(데님 스커트 牛仔는 DS 품목이라 자료 단계에서 뺌, 가을 신상 秋 섞임).
  - 시장 차이(gap)는 12/21 ne_market_gap SK 대응(디자인 = 상품명·핏, 조직 = 혼용, 패턴 = 상품명, Street(UNISEX) 칸 없음)으로 다시 계산했다.
    시장 추가: Wellness A Line Skirt(plain_woven) 3개 · Street A Line Skirt(tailored_cloth·graphic_print) 3개, 참고 모델이 없는 Oldmoney·Sportive는 후보로만.
  NE_PACKS=<abs>/new/r79/override/packs python scripts/ne_write_SK.py  →  analysis/new/SK_28S.json
"""
import json
import os
import re
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
STEM, ITEM = "SK_28S", "SK"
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
lab = lambda x, k: (x.get("labels") or {}).get(k)
disp = lambda v: " ".join(w[:1].upper() + w[1:] for w in str(v).replace("_", " ").split())   # 시장 라벨 화면 표기(plain_woven → Plain Woven)

# ── 팩 축(라이프스타일·핏·기장·광택 등) ─────────────────────────────
AXI = {a["key"]: i for i, a in enumerate(PK["internal"]["axes"])}


def AXV(key, val, field):
    return next(r for r in PK["internal"]["axes"][AXI[key]]["rows"] if r["value"] == val)[field]


def AX(key, val, field, label):
    ri = next(i for i, r in enumerate(PK["internal"]["axes"][AXI[key]]["rows"]) if r["value"] == val)
    return E(AXV(key, val, field), f"{val} · {label}", f"pack.internal.axes.{AXI[key]}.rows.{ri}.{field}")


LS = lambda v, f: AXV("lifestyle", v, f)
LSE = lambda v, f, l: AX("lifestyle", v, f, l)
FT = lambda v, f: AXV("FIT_INFO1", v, f)
FTE = lambda v, f, l: AX("FIT_INFO1", v, f, l)
LN = lambda v, f: AXV("LENGTH_NM", v, f)
LNE = lambda v, f, l: AX("LENGTH_NM", v, f, l)


# ── 팩 스타일 표 합산(상품명 묶음: 카고 · 스코트/치마바지) ───────────────
def agg(rows, flt, ly=False):
    s = dict(n=0, stor=0.0, sale=0.0)
    fs, fa = ("cl_stor", "cl_sale") if ly else ("stor", "sale")
    for x in rows:
        if flt(x):
            s["n"] += 1
            s["stor"] += x.get(fs) or 0
            s["sale"] += x.get(fa) or 0
    return dict(n=s["n"], st=round(s["sale"] * 100 / s["stor"], 1) if s["stor"] else None)


AGG = {}


def A_(key, desc, flt, ly=False):
    AGG[key] = (desc, agg(LYL if ly else CYL, flt, ly), "pack.internal.styles." + ("ly_all" if ly else "cy_all") + f" (합계: {desc})")
    return AGG[key][1]


def AE(key, field, label):
    desc, v, ref = AGG[key]
    return E(v[field], f"{desc} · {label}", ref)


nmx = lambda x: x.get("prdt_nm") or ""
cg26 = A_("cg26", "26S 상품명 카고 모델", lambda x: "카고" in nmx(x))
cg25 = A_("cg25", "25S 상품명 카고 모델", lambda x: "카고" in nmx(x), ly=True)
sk26 = A_("sk26", "26S 상품명 스코트·치마바지 모델", lambda x: re.search("스코트|치마바지", nmx(x)))
sk25 = A_("sk25", "25S 상품명 스코트·치마바지 모델", lambda x: re.search("스코트|치마바지", nmx(x)), ly=True)

A, LA = O["avg"], O["ly_avg"]
avg_ev = [R("own.avg.ALL", "SK 전체 26S 판매율(%)"), R("own.avg.KOR", "한국 26S 평균 판매율(%)"), R("own.avg.CHN", "중국 26S 평균 판매율(%)"),
          R("own.ly_avg.ALL", "SK 전체 25S 마감 판매율(%)"), R("own.ly_avg.KOR", "한국 25S 마감 평균 판매율(%)"), R("own.ly_avg.CHN", "중국 25S 마감 평균 판매율(%)")]
cnt = Counter(m["verdict"] for m in M)
ms = lambda v: [m for m in M if m["verdict"] == v]
up_m, hold_m, nob_m, cut_m = ms("확대 후보"), ms("유지(판단 보류)"), ms("근거 없음"), ms("제외 후보")
mv = PL["moves"]
TOTK, TOTC = mv["KOR"]["total28"], mv["CHN"]["total28"]
qty_ev = [R("plan.moves.KOR.total27", "한국 27S 발주(pcs)"), R("plan.moves.KOR.total28", "한국 28S 제안(pcs)"), R("plan.moves.CHN.total27", "중국 27S 발주(pcs)"), R("plan.moves.CHN.total28", "중국 28S 제안(pcs)")]
q = lambda ms_, r: round(sum(m["ord_kor"] if r == "KOR" else m["ord_chn"] for m in ms_))
QE = lambda ms_, r, label: E(q(ms_, r), label, "calc.models27 (27S 발주 합계)")

# 주요 라벨값
SM_, NPS, NS = "Semi Matt", "N/p/sp", "N/p/sp × Semi Matt"
NOF, CB, MT_ = "기능 없음", "Cotton Blend", "Matt"
S2X = "SR-Lv2 × Stretch X"
up_combo = [m for m in up_m if m["KOR"]["high"] or m["CHN"]["high"]]
up_single = [m for m in up_m if m not in up_combo]
nofn27 = [m for m in M if m["labels"].get("FUNCTION_G") == NOF]
cb27 = [m for m in M if m["labels"].get("FABRIC_BLEND") == CB]
big = max(M, key=lambda m: m["ord_kor"] + m["ord_chn"])          # 27S 발주가 가장 큰 모델
assert big["labels"].get("FUNCTION_G") == NOF, big["code"]
nob_nf = [m for m in nob_m if m["labels"].get("FUNCTION_G") == NOF]
nob_gl = [m for m in nob_m if m["labels"].get("GU") == "Glossy"]
nob_new = [m for m in nob_m if m not in nob_nf and m not in nob_gl]
ny_ls = Counter(m["lifestyle"] for m in M)
ny_fit = Counter(m["fit"] for m in M)
flare27 = [m for m in M if m["fit"] == "Flare"]
cargo27 = [m for m in M if "카고" in m["name"]]
skort27 = [m for m in M if re.search("스코트|치마바지", m["name"])]
up_nofn_hit = sum(1 for m in up_m if m["labels"].get("FUNCTION_G") == NOF)
D_SM = {r: round(SV("GU", SM_, r, "ly_st") - LA[r], 1) for r in ("ALL", "KOR", "CHN")}
D_C = round(CV("ALL", NS, "ly_st") - LA["ALL"], 1)

CNT = {"n27": len(M), "cut": cnt.get("제외 후보", 0), "shift": cnt.get("지역 재배정", 0), "up": cnt.get("확대 후보", 0), "hold": cnt.get("유지(판단 보류)", 0),
       "change": len(PL["change"]), "none": cnt.get("27S 발주 없음", 0), "chg_v": cnt.get("사양 변경", 0), "nob": cnt.get("근거 없음", 0),
       "up_combo": len(up_combo), "up_single": len(up_single), "nofn27": len(nofn27), "cb27": len(cb27), "nob_nf": len(nob_nf), "nob_gl": len(nob_gl),
       "flare27": len(flare27), "cargo27": len(cargo27), "skort27": len(skort27), "om27": ny_ls.get("Oldmoney", 0), "up_nofn": up_nofn_hit,
       "kor_models": sum(1 for m in M if m["ord_kor"] > 0), "chn_models": sum(1 for m in M if m["ord_chn"] > 0)}
CNT["judged"] = CNT["n27"] - CNT["none"]
CNT["rec"] = CNT["judged"] - CNT["cut"]
CL = {"n27": "27S 발주 모델 수", "cut": "제외 후보 모델 수", "shift": "지역 재배정 모델 수", "up": "확대 후보 모델 수", "hold": "유지(판단 보류) 모델 수",
      "change": "사양을 바꿀 수 있는 모델 수", "none": "27S 발주 없는 모델 수", "chg_v": "사양 변경 판정 모델 수", "nob": "근거 없음 모델 수",
      "up_combo": "조합(N/p/sp × Semi Matt)으로 확대 후보가 된 모델 수", "up_single": "Semi Matt 단독 값으로 확대 후보가 된 모델 수", "nofn27": "27S 기능 없음 모델 수",
      "cb27": "27S 혼용 Cotton Blend 모델 수", "nob_nf": "근거 없음 중 기능 없음 모델 수", "nob_gl": "근거 없음 중 Glossy 모델 수", "flare27": "27S Flare 핏 모델 수",
      "cargo27": "27S 상품명 카고 모델 수", "skort27": "27S 상품명 스코트 모델 수", "om27": "27S Oldmoney 모델 수", "up_nofn": "확대 후보 중 기능 없음 모델 수",
      "kor_models": "27S 한국 발주 모델 수", "chn_models": "27S 중국 발주 모델 수", "judged": "판정한 27S 모델 수", "rec": "28S 추천 모델 수"}
CE = lambda *ks: [E(CNT[k], CL[k], "calc.models27 (센 수)") for k in ks]
SUM = PK["internal"]["summary"]
SUMK, SUMC = SUM["KOR"]["cy"], SUM["CHN"]["cy"]
k_ratio = round(mv["KOR"]["total27"] / SUMK["stor"], 2)
c_ratio = round(mv["CHN"]["total27"] / SUMC["stor"], 2)
kc_ratio = round((mv["KOR"]["total27"] + mv["CHN"]["total27"]) / (SUMK["stor"] + SUMC["stor"]), 2)
nf_k, nf_c = q(nofn27, "KOR"), q(nofn27, "CHN")
nf_kp, nf_cp = round(nf_k * 100 / mv["KOR"]["total27"], 1), round(nf_c * 100 / mv["CHN"]["total27"], 1)
KUP = round(A["KOR"] - LA["KOR"], 1)

# 회의(DNA) 문장
DNAI = {k: next(i for i, x in enumerate(PK["dna"]) if any(k in ln for ln in x["lines"])) for k in ("이미 +", "3배 이상 확대 검토", "카고 스커트 중심")}
DNA27 = int(re.search(r"\+(\d+)%", " ".join(PK["dna"][DNAI["이미 +"]]["lines"])).group(1))
DNA3X = int(re.search(r"(\d+)배 이상 확대 검토", " ".join(PK["dna"][DNAI["3배 이상 확대 검토"]]["lines"])).group(1))
DNAE = lambda k, v, label: E(v, label, f"pack.dna.{DNAI[k]}.lines")

# 라이프스타일 × 핏 칸(팩 scale)
CELLS = PK["internal"]["scale"]["category"]["cells"]["rows"]
ci = lambda ls, ft: next(i for i, x in enumerate(CELLS) if x["lifestyle"] == ls and x["fit"] == ft)
CELL = lambda ls, ft, field, label: E(CELLS[ci(ls, ft)][field], f"{ls} × {ft} · {label}", f"pack.internal.scale.category.cells.rows.{ci(ls, ft)}.{field}")
CRG = lambda ls, ft, r, field, label: E(CELLS[ci(ls, ft)]["reg"][r][field], f"{ls} × {ft} · {RN_[r]} {label}", f"pack.internal.scale.category.cells.rows.{ci(ls, ft)}.reg.{r}.{field}")
CV_ = lambda ls, ft, r, field: CELLS[ci(ls, ft)]["reg"][r][field]
CL_ = lambda ls, ft, field: CELLS[ci(ls, ft)][field]

# ── PART 1 자사 판매 ─────────────────────────────────────────────
p1_intro = dict(text=f"26S 우븐 스커트(SK) 판매율은 전체 {f1(A['ALL'])}%, 한국 {f1(A['KOR'])}%, 중국 {f1(A['CHN'])}%였고, 25S 마감 판매율은 전체 {f1(LA['ALL'])}%, 한국 {f1(LA['KOR'])}%, 중국 {f1(LA['CHN'])}%였습니다. "
                     f"26S 판매 수량은 25S 같은 주보다 {f1(SUM['TTL']['sale_yoy_same_week_pct'])}% 많았습니다. SK 모델은 26S {O['n26']}개, 25S {O['n25']}개, 27S 발주 {O['n27']}개입니다. "
                     f"라벨 판정에 쓴 칸은 혼용, 광택, 기능, 원사 굵기, 소재 구성, 비침, 스트레치 {len(O['cols'])}개이고, 라이프스타일·핏·기장은 자료 묶음의 축 표에서 따로 읽었습니다.",
                ev=avg_ev + [E(SUM["TTL"]["sale_yoy_same_week_pct"], "26S 판매 수량의 25S 같은 주 대비 증감(%)", "pack.internal.summary.TTL.sale_yoy_same_week_pct"),
                             R("own.n26", "26S SK 모델 수"), R("own.n25", "25S SK 모델 수"), R("own.n27", "27S SK 발주 모델 수"), E(len(O["cols"]), "라벨 판정 칸 수", "calc.own.cols")])
p1_method = dict(text="먼저 라벨값 하나씩, 다음에 칸 2·3개 조합을 봤습니다. 라벨값 하나는 해당 모델이 3개 이상이고, 판매율이 같은 지역 평균과 5%p 이상 차이 나며, 입고량 1위 모델을 빼도 같은 쪽일 때만 높거나 낮다고 판단했습니다. "
                      "25S 마감 판매율도 같은 쪽이면 '확실', 반대쪽이면 '엇갈림', 25S 모델이 모자라면 '26S만'으로 적었습니다. 조합은 해당 모델 4개 이상, 지역 평균과 6%p 이상 차이를 기준으로 판단했습니다. "
                      "광택 Semi Matt는 은은하게 빛나는 원단, Matt는 광이 없는 원단이고, 혼용 N/p/sp는 나일론·폴리에스터·스판덱스를 섞은 우븐 원단입니다.",
                 ev=[], nocheck=True)

singles = [
    dict(tag="광택 · 혼용 · 두 해 높음",
         text=f"광택 {SM_} 모델의 26S 판매율은 전체 {f1(SV('GU',SM_,'ALL','st'))}%(모델 {SV('GU',SM_,'ALL','n')}개), 한국 {f1(SV('GU',SM_,'KOR','st'))}%, 중국 {f1(SV('GU',SM_,'CHN','st'))}%로 세 기준 모두 평균보다 높았고, "
              f"25S 마감 판매율도 전체 {f1(SV('GU',SM_,'ALL','ly_st'))}%, 한국 {f1(SV('GU',SM_,'KOR','ly_st'))}%, 중국 {f1(SV('GU',SM_,'CHN','ly_st'))}%로 평균보다 높았습니다. "
              f"다만 25S 마감 판매율은 평균보다 전체 {f1(D_SM['ALL'])}%p, 한국 {f1(D_SM['KOR'])}%p, 중국 {f1(D_SM['CHN'])}%p 높은 데 그쳐, 두 해 확인의 실제 근거는 26S 쪽이 큽니다. "
              f"혼용 {NPS} 모델도 26S 전체 {f1(SV('FABRIC_BLEND',NPS,'ALL','st'))}%, 중국 {f1(SV('FABRIC_BLEND',NPS,'CHN','st'))}%로 높았습니다. 광이 없는 {MT_} 모델 {SV('GU',MT_,'ALL','n')}개는 26S {f1(SV('GU',MT_,'ALL','st'))}%로 낮았지만 26S 한 해 결과입니다. "
              f"27S에는 {SM_} 모델이 {O['singles']['GU'][SM_]['ny_n']}개, {NPS} 모델이 {O['singles']['FABRIC_BLEND'][NPS]['ny_n']}개 있습니다.",
         ev=[SR("GU", SM_, "ALL", "st", "26S 판매율"), SR("GU", SM_, "ALL", "n", "26S 모델 수"), SR("GU", SM_, "KOR", "st", "26S 판매율"), SR("GU", SM_, "CHN", "st", "26S 판매율"),
             SR("GU", SM_, "ALL", "ly_st", "25S 마감 판매율"), SR("GU", SM_, "KOR", "ly_st", "25S 마감 판매율"), SR("GU", SM_, "CHN", "ly_st", "25S 마감 판매율")] +
            [E(D_SM[r], f"{RN_[r]} Semi Matt 25S 마감 − 평균(%p)", f"계산: own.singles.GU.Semi Matt.{r}.ly_st − own.ly_avg.{r}") for r in ("ALL", "KOR", "CHN")] +
            [SR("FABRIC_BLEND", NPS, "ALL", "st", "26S 판매율"), SR("FABRIC_BLEND", NPS, "CHN", "st", "26S 판매율"), SR("GU", MT_, "ALL", "n", "26S 모델 수"), SR("GU", MT_, "ALL", "st", "26S 판매율"),
             SN("GU", SM_), SN("FABRIC_BLEND", NPS)]),
    dict(tag="기능 · 두 해 낮음",
         text=f"기능이 없는 모델의 판매율은 전체 26S {f1(SV('FUNCTION_G',NOF,'ALL','st'))}%, 25S 마감 {f1(SV('FUNCTION_G',NOF,'ALL','ly_st'))}%로 두 해 모두 SK 평균보다 크게 낮았고, "
              f"한국(26S {f1(SV('FUNCTION_G',NOF,'KOR','st'))}%, 25S 마감 {f1(SV('FUNCTION_G',NOF,'KOR','ly_st'))}%)과 중국(26S {f1(SV('FUNCTION_G',NOF,'CHN','st'))}%, 25S 마감 {f1(SV('FUNCTION_G',NOF,'CHN','ly_st'))}%)도 같은 쪽이었습니다. "
              f"반대로 {('Cool Touch + Water repellent')} 모델 {SV('FUNCTION_G','Cool Touch + Water repellent','ALL','n')}개의 26S 판매율은 {f1(SV('FUNCTION_G','Cool Touch + Water repellent','ALL','st'))}%였습니다(26S만). "
              f"27S에는 기능 없음 모델이 {CNT['nofn27']}개 있고, 이 모델들의 27S 발주는 한국 {n0(nf_k)}pcs(한국 발주의 {f1(nf_kp)}%), 중국 {n0(nf_c)}pcs(중국 발주의 {f1(nf_cp)}%)입니다.",
         ev=[SR("FUNCTION_G", NOF, "ALL", "st", "26S 판매율"), SR("FUNCTION_G", NOF, "ALL", "ly_st", "25S 마감 판매율"), SR("FUNCTION_G", NOF, "KOR", "st", "26S 판매율"),
             SR("FUNCTION_G", NOF, "KOR", "ly_st", "25S 마감 판매율"), SR("FUNCTION_G", NOF, "CHN", "st", "26S 판매율"), SR("FUNCTION_G", NOF, "CHN", "ly_st", "25S 마감 판매율"),
             SR("FUNCTION_G", "Cool Touch + Water repellent", "ALL", "n", "26S 모델 수"), SR("FUNCTION_G", "Cool Touch + Water repellent", "ALL", "st", "26S 판매율"),
             QE(nofn27, "KOR", "27S 기능 없음 모델 한국 발주(pcs)"), QE(nofn27, "CHN", "27S 기능 없음 모델 중국 발주(pcs)"),
             E(nf_kp, "기능 없음 모델 한국 발주 비중(%)", "계산"), E(nf_cp, "기능 없음 모델 중국 발주 비중(%)", "계산")] + CE("nofn27")),
    dict(tag="혼용 · 26S만 낮음",
         text=f"혼용 {CB}(면 혼방) 모델 {SV('FABRIC_BLEND',CB,'ALL','n')}개의 26S 판매율은 전체 {f1(SV('FABRIC_BLEND',CB,'ALL','st'))}%, 중국 {f1(SV('FABRIC_BLEND',CB,'CHN','st'))}%로 낮았고, 25S에는 이 값의 모델이 없어 26S 한 해 결과입니다. "
              f"26S 예로는 {nm26('3FSKB1263')}의 판매율이 {f1(CY['3FSKB1263']['st'])}%, {nm26('3FSKB4263')}의 판매율이 {f1(CY['3FSKB4263']['st'])}%였습니다. "
              f"27S에는 {CB} 모델이 {CNT['cb27']}개로 26S {AXV('FABRIC_BLEND',CB,'cy_n')}개보다 늘었습니다.",
         ev=[SR("FABRIC_BLEND", CB, "ALL", "n", "26S 모델 수"), SR("FABRIC_BLEND", CB, "ALL", "st", "26S 판매율"), SR("FABRIC_BLEND", CB, "CHN", "st", "26S 판매율"),
             E(CY["3FSKB1263"]["st"], "3FSKB1263 26S 판매율", "pack.internal.styles.cy_all.3FSKB1263.st"), E(CY["3FSKB4263"]["st"], "3FSKB4263 26S 판매율", "pack.internal.styles.cy_all.3FSKB4263.st"),
             AX("FABRIC_BLEND", CB, "cy_n", "26S 모델 수")] + CE("cb27")),
    dict(tag="라이프스타일",
         text=f"라이프스타일별 26S 판매율은 Street {f1(LS('Street','cy_st'))}%(모델 {LS('Street','cy_n')}개), Wellness {f1(LS('Wellness','cy_st'))}%({LS('Wellness','cy_n')}개), Outdoor {f1(LS('Outdoor','cy_st'))}%({LS('Outdoor','cy_n')}개)였습니다. "
              f"Street는 한국 {f1(LS('Street','kor_st'))}%, 중국 {f1(LS('Street','chn_st'))}%로 두 지역 모두 가장 높았고, Wellness 한국 판매율은 {f1(LS('Wellness','kor_st'))}%로 한국 평균보다 낮았습니다. "
              f"Outdoor 판매율은 25S 마감 {f1(LS('Outdoor','ly_cl_st'))}%에서 26S {f1(LS('Outdoor','cy_st'))}%로 내려가, 라이프스타일 중 유일하게 25S 마감보다 낮았습니다. "
              f"27S 발주 모델은 Street {ny_ls.get('Street', 0)}개, Wellness {ny_ls.get('Wellness', 0)}개, Outdoor {ny_ls.get('Outdoor', 0)}개이고, 26S에 없던 Oldmoney 모델이 {CNT['om27']}개 들어갔습니다.",
         ev=[LSE("Street", "cy_st", "26S 판매율"), LSE("Street", "cy_n", "26S 모델 수"), LSE("Wellness", "cy_st", "26S 판매율"), LSE("Wellness", "cy_n", "26S 모델 수"),
             LSE("Outdoor", "cy_st", "26S 판매율"), LSE("Outdoor", "cy_n", "26S 모델 수"), LSE("Street", "kor_st", "한국 26S 판매율"), LSE("Street", "chn_st", "중국 26S 판매율"),
             LSE("Wellness", "kor_st", "한국 26S 판매율"), LSE("Outdoor", "ly_cl_st", "25S 마감 판매율")] +
            [E(ny_ls.get(k, 0), f"27S {k} 모델 수", "calc.models27 (센 수)") for k in ("Street", "Wellness", "Outdoor")] + CE("om27")),
    dict(tag="핏 · 기장",
         text=f"핏별 26S 판매율은 A Line 모델 {FT('A Line','cy_n')}개가 {f1(FT('A Line','cy_st'))}%였고 25S 마감에서도 {f1(FT('A Line','ly_cl_st'))}%로 평균보다 높았습니다. "
              f"Balloon 모델 {FT('Balloon','cy_n')}개는 {f1(FT('Balloon','cy_st'))}%, H Line 모델 {FT('H Line','cy_n')}개는 {f1(FT('H Line','cy_st'))}%, Pleats 모델 {FT('Pleats','cy_n')}개는 {f1(FT('Pleats','cy_st'))}%였습니다. "
              f"기장에서는 Mini 모델 {LN('Mini','cy_n')}개가 {f1(LN('Mini','cy_st'))}%, Long 모델 {LN('Long','cy_n')}개가 {f1(LN('Long','cy_st'))}%였는데, 26S Long 모델 {LN('Long','cy_n')}개는 H Line 모델 {FT('H Line','cy_n')}개와 같은 모델이라 "
              f"낮은 판매율이 기장 탓인지 핏 탓인지 가를 수 없습니다. 27S에는 26S에 없던 Flare 모델이 {CNT['flare27']}개 들어갔고, H Line 모델은 {FT('H Line','ny_n')}개입니다.",
         ev=[FTE("A Line", "cy_n", "26S 모델 수"), FTE("A Line", "cy_st", "26S 판매율"), FTE("A Line", "ly_cl_st", "25S 마감 판매율"), FTE("Balloon", "cy_n", "26S 모델 수"),
             FTE("Balloon", "cy_st", "26S 판매율"), FTE("H Line", "cy_n", "26S 모델 수"), FTE("H Line", "cy_st", "26S 판매율"), FTE("Pleats", "cy_n", "26S 모델 수"), FTE("Pleats", "cy_st", "26S 판매율"),
             LNE("Mini", "cy_n", "26S 모델 수"), LNE("Mini", "cy_st", "26S 판매율"), LNE("Long", "cy_n", "26S 모델 수"), LNE("Long", "cy_st", "26S 판매율"), FTE("H Line", "ny_n", "27S 모델 수")] + CE("flare27")),
    dict(tag="상품명 묶음 · 카고 · 스코트",
         text=f"상품명에 '카고'가 들어간 모델은 26S {cg26['n']}개로 SK 모델의 절반이 넘었고, 판매율은 {f1(cg26['st'])}%로 평균과 비슷했습니다. 25S 마감에는 카고 모델 {cg25['n']}개가 {f1(cg25['st'])}%였습니다. "
              f"27S 발주에서 카고 모델은 {CNT['cargo27']}개로 줄었습니다. 상품명에 스코트·치마바지가 들어간 모델은 26S {sk26['n']}개가 {f1(sk26['st'])}%로 높았지만 모델이 적어 신호로 봅니다(25S 마감은 {sk25['n']}개 {f1(sk25['st'])}%). "
              f"27S에는 스코트 모델이 {CNT['skort27']}개 있습니다.",
         ev=[AE("cg26", "n", "모델 수"), AE("cg26", "st", "판매율"), AE("cg25", "n", "모델 수"), AE("cg25", "st", "마감 판매율"), AE("sk26", "n", "모델 수"), AE("sk26", "st", "판매율"),
             AE("sk25", "n", "모델 수"), AE("sk25", "st", "마감 판매율")] + CE("cargo27", "skort27")),
]

combos = [
    dict(tag="전체·중국 높음 · 25S 차이 작음",
         text=f"두 해 모두 평균보다 높았던 조합은 {NS} 하나였습니다. 이 조합 모델 {CV('ALL',NS,'n')}개의 전체 판매율은 26S {f1(CV('ALL',NS,'st'))}%, 25S 마감 {f1(CV('ALL',NS,'ly_st'))}%였고, "
              f"중국 모델 {CV('CHN',NS,'n')}개의 중국 판매율은 26S {f1(CV('CHN',NS,'st'))}%, 25S 마감 {f1(CV('CHN',NS,'ly_st'))}%였습니다. 입고가 가장 많은 모델을 빼도 전체 26S 판매율은 {f1(CV('ALL',NS,'ex_top_st'))}%입니다. "
              f"다만 전체 25S 마감 판매율은 25S 마감 평균보다 {f1(D_C)}%p 높은 데 그칩니다. 27S에는 이 조합 모델이 {CV('ALL',NS,'ny_n')}개 있고, 모두 확대 후보입니다. 한국에서는 기준을 넘는 조합이 없었습니다.",
         ev=[CR("ALL", NS, "n", "26S 모델 수"), CR("ALL", NS, "st", "26S 판매율"), CR("ALL", NS, "ly_st", "25S 마감 판매율"), CR("CHN", NS, "n", "26S 모델 수"), CR("CHN", NS, "st", "26S 판매율"),
             CR("CHN", NS, "ly_st", "25S 마감 판매율"), CR("ALL", NS, "ex_top_st", "입고 1위 뺀 26S 판매율"), E(D_C, "조합 25S 마감 − 25S 마감 평균(%p)", "계산: own.combos.ALL.ly_st − own.ly_avg.ALL"),
             CR("ALL", NS, "ny_n", "27S 발주 모델 수")]),
    dict(tag="전체·중국 낮음 · 26S만",
         text=f"{S2X}(조금 비치고 스트레치가 없는 원단) 모델 {CV('ALL',S2X,'n')}개의 26S 판매율은 전체 {f1(CV('ALL',S2X,'st'))}%, 중국 {f1(CV('CHN',S2X,'st'))}%로 평균보다 낮았지만, 25S 모델이 모자라 26S 한 해 결과입니다. "
              f"27S에는 이 조합 모델이 {CV('ALL',S2X,'ny_n')}개({nm27('3FSKO0273')}, {nm27('3FSKO0473')}) 있고, 두 모델은 26S에 없던 광택 Glossy 모델이라 근거 없음으로 남겼습니다.",
         ev=[CR("ALL", S2X, "n", "26S 모델 수"), CR("ALL", S2X, "st", "26S 판매율"), CR("CHN", S2X, "st", "26S 판매율"), CR("ALL", S2X, "ny_n", "27S 발주 모델 수")]),
]


def eff_ev(reg, name):
    i, f = combo(reg, name)
    return {"ref": f"calc.own.combos.{reg}.{i}.effect", "value": f["effect"], "label": f"{RN_[reg]} · {name} · 조합 효과(%p, 음수이면 예상보다 낮음)", "abs": True}


effects = [
    dict(tag="같은 모델 묶음",
         text=f"{NS} 모델의 전체 26S 판매율은 {f1(CV('ALL',NS,'st'))}%로, {NPS}와 {SM_}를 따로 본 차이를 더해 예상한 {f1(CV('ALL',NS,'expect'))}%보다 {f1(-CV('ALL',NS,'effect'))}%p 낮았습니다. "
              f"27S 모델 기준으로 {NPS} 모델은 모두 {SM_}이라 두 라벨값이 같은 모델 묶음을 가리킵니다. 그래서 이 조합은 두 효과가 더해진 결과가 아니라, 은은한 광택의 나일론 스판 기능 원단 한 묶음의 결과로 봅니다.",
         ev=[CR("ALL", NS, "st", "26S 판매율"), CR("ALL", NS, "expect", "단독 값으로 예상한 판매율"), eff_ev("ALL", NS)]),
]

sa, oa, wh, wb = (CELLS[ci(*k)] for k in (("Street", "A Line"), ("Outdoor", "A Line"), ("Wellness", "H Line"), ("Wellness", "Balloon")))
cells_note = dict(text=f"라이프스타일 × 핏은 28S 구성의 틀로만 씁니다. 26S Street × A Line 모델 {sa['n_cy']}개의 판매율은 한국 {f1(CV_('Street','A Line','KOR','st'))}%, 중국 {f1(CV_('Street','A Line','CHN','st'))}%로 가장 높았지만, "
                       f"이 칸의 27S 발주(한국+중국 {n0(sa['ord_kc'])}pcs)는 26S 판매를 25S 마감 판매율로 팔 때 필요한 물량 {n0(sa['demand_kc'])}pcs의 {sa['ord_vs_demand']}배입니다. "
                       f"반대로 Outdoor × A Line의 27S 발주 {n0(oa['ord_kc'])}pcs는 필요 물량 {n0(oa['demand_kc'])}pcs의 {oa['ord_vs_demand']}배이고, 26S 이 칸의 판매율은 한국 {f1(CV_('Outdoor','A Line','KOR','st'))}%, 중국 {f1(CV_('Outdoor','A Line','CHN','st'))}%였습니다. "
                       f"Wellness × H Line의 27S 발주는 필요 물량의 {wh['ord_vs_demand']}배인데 26S 판매율은 한국 {f1(CV_('Wellness','H Line','KOR','st'))}%, 중국 {f1(CV_('Wellness','H Line','CHN','st'))}%였습니다.",
                  ev=[CELL("Street", "A Line", "n_cy", "26S 모델 수"), CRG("Street", "A Line", "KOR", "st", "26S 판매율"), CRG("Street", "A Line", "CHN", "st", "26S 판매율"),
                      CELL("Street", "A Line", "ord_kc", "27S 발주 한국+중국(pcs)"), CELL("Street", "A Line", "demand_kc", "필요 물량 한국+중국(pcs)"), CELL("Street", "A Line", "ord_vs_demand", "27S 발주 ÷ 필요 물량(배)"),
                      CELL("Outdoor", "A Line", "ord_kc", "27S 발주 한국+중국(pcs)"), CELL("Outdoor", "A Line", "demand_kc", "필요 물량 한국+중국(pcs)"), CELL("Outdoor", "A Line", "ord_vs_demand", "27S 발주 ÷ 필요 물량(배)"),
                      CRG("Outdoor", "A Line", "KOR", "st", "26S 판매율"), CRG("Outdoor", "A Line", "CHN", "st", "26S 판매율"), CELL("Wellness", "H Line", "ord_vs_demand", "27S 발주 ÷ 필요 물량(배)"),
                      CRG("Wellness", "H Line", "KOR", "st", "26S 판매율"), CRG("Wellness", "H Line", "CHN", "st", "26S 판매율")])

# ── PART 2 시장 ──────────────────────────────────────────────────
# 티몰: calc 에 묶음이 없어 상품 파일에서 직접 센다. 데님 스커트(牛仔)는 DS 품목이라 뺀다.
TMF = "research/ne/tmall_SK_26S_products.json"
_tm_all = [r for r in json.loads((ROOT / TMF).read_text(encoding="utf-8"))["body"]["data"] if "MLB" not in str(r.get("brand")).upper()]
TMR = [r for r in _tm_all if "牛仔" not in (r.get("product_name") or "")]
TM_EX = len(_tm_all) - len(TMR)
TM_TOT = sum(r["sale_qty"] for r in TMR)
TM_PER = TM_TOT / len(TMR)
TKW = {"테니스": r"网球", "운동": r"运动|训练|跑步|瑜伽", "A라인": r"A字", "플리츠": r"百褶|压褶|褶皱|打褶", "티어드": r"蛋糕|层叠|叠层", "도트": r"波点",
       "프린트": r"碎花|印花|花卉", "새틴": r"缎", "속바지": r"二合一|裙裤|安全裤|防走光", "짧은": r"短裙|超短|短款", "카고": r"工装", "면": r"棉",
       "벌룬": r"灯笼|花苞|泡泡|蓬蓬", "기능": r"防晒|凉感|速干|冰丝", "가을": r"秋"}
TKN = {"테니스": "테니스(网球)", "운동": "운동(运动)", "A라인": "A라인(A字)", "플리츠": "플리츠(百褶·压褶)", "티어드": "티어드(蛋糕·层叠)", "도트": "도트(波点)",
       "프린트": "꽃무늬·프린트(碎花·印花)", "새틴": "새틴(缎)", "속바지": "속바지·치마바지(二合一·裙裤)", "짧은": "짧은 기장(短裙·超短)", "카고": "카고(工装)",
       "면": "면(棉)", "벌룬": "벌룬(灯笼·花苞)", "기능": "기능(防晒·凉感·速干)", "가을": "가을 신상(秋)"}
TK = {}
for k, rx in TKW.items():
    mm_ = [r for r in TMR if re.search(rx, r.get("product_name") or "")]
    qq = sum(r["sale_qty"] for r in mm_)
    TK[k] = dict(n=len(mm_), n_pct=round(len(mm_) * 100 / len(TMR), 1), qty_pct=round(qq * 100 / TM_TOT, 1), per_vs_all=round((qq / len(mm_)) / TM_PER * 100) if mm_ else None)
TMREF = f"{TMF} (MLB·데님 스커트 제외 계산)"
TE = lambda k, f, lb: E(TK[k][f], f"티몰 {TKN[k]} · {lb}", TMREF)
TOPS = sorted(TMR, key=lambda r: -r["sale_qty"])
tm1 = TOPS[0]
assert "网球" in tm1["product_name"], tm1["product_name"]
tm_sk = next(r for r in TOPS if re.search(TKW["속바지"], r["product_name"]))
timg = lambda r: dict(name=r["product_name"], brand=r["brand"], qty=r["sale_qty"], img=r.get("main_img_url"), id=r["prdt_id"])
tv = lambda k, hi: "같음" if (TK[k]["per_vs_all"] >= 110) == hi and abs(TK[k]["per_vs_all"] - 100) >= 10 else ("다름" if abs(TK[k]["per_vs_all"] - 100) >= 10 else "확인 필요")

mu = MK["musinsa"]
ig = MK["insta"]
rd = MK["red"]["season"]
rl = MK["red"]["latest"]
br = MK["brands"]
rv = {t["theme"]: t for t in mu["reviews"]}
D_ = mu["design"]
gax = {k: {r["value"]: r for r in v["rows"]} for k, v in G["axes"].items()}
GE = lambda v, label, path: E(v, label, "gap." + path)
MKC = C["color"]["market"]
NV = {x["kwd"]: (i, x) for i, x in enumerate(PK["naver_kwd"]["top"])}
NVE = lambda k, f, label: E(NV[k][1][f], f"네이버 '{k}' {label}", f"pack.naver_kwd.top.{NV[k][0]}.{f}")
mu_rank = sorted([(k, v) for k, v in D_.items() if k != "미분류"], key=lambda kv: -kv[1]["pts_med"])
mu_top, mu_low = mu_rank[0], mu_rank[-1]
gd, gm, gf, gpt = gax["design"], gax["mat"], gax["fit"], gax["pattern"]

p2 = [
    dict(src="티몰", title="중국 티몰은 테니스·운동 스커트와 속바지가 달린 스커트의 상품당 판매량이 평균보다 많았고, A라인·면·카고 스커트는 적었습니다",
         saw=f"丰潮 API로 26S 판매 기간(3/1~8/31) 티몰 스커트 신상 판매량 상위 상품을 받아 MLB 상품과 데님 스커트 {TM_EX}개를 빼고 {n0(len(TMR))}개를 상품명 키워드로 나눴습니다. 상품당 판매량을 전체 평균 100으로 놓으면 "
             f"테니스(网球) {TK['테니스']['per_vs_all']}, 도트(波点) {TK['도트']['per_vs_all']}, 운동(运动) {TK['운동']['per_vs_all']}, 속바지·치마바지(二合一·裙裤) {TK['속바지']['per_vs_all']}, 짧은 기장(短裙·超短) {TK['짧은']['per_vs_all']}이었고, "
             f"A라인(A字) {TK['A라인']['per_vs_all']}, 기능(防晒·凉感·速干) {TK['기능']['per_vs_all']}, 면(棉) {TK['면']['per_vs_all']}, 벌룬(灯笼·花苞) {TK['벌룬']['per_vs_all']}, 카고(工装) {TK['카고']['per_vs_all']}로 평균보다 적었습니다. "
             f"A라인 상품은 상품 수의 {f1(TK['A라인']['n_pct'])}%였지만 판매량의 {f1(TK['A라인']['qty_pct'])}%였습니다. 판매량이 가장 많은 상품은 {tm1['brand']}의 테니스 스커트({n0(tm1['sale_qty'])}개)였고, "
             f"속바지가 달린 상품 중에서는 {tm_sk['brand']}의 랩 스커트 겸 반바지({n0(tm_sk['sale_qty'])}개)가 가장 많이 팔렸습니다.",
         compare=f"티몰에서 테니스·운동 스커트가 많이 팔린 결과는 MLB 중국 {NS} 기능 원단 스커트의 판매율이 높았던 결과와 같은 방향입니다. 면 스커트의 상품당 판매량이 적었던 결과도 MLB 기능 없는 면 혼방 스커트의 판매율이 낮았던 결과와 같습니다. "
                 f"반면 A라인 스커트는 상품 수는 많지만 상품당 판매량이 적어, 경쟁사·RED에서 A Line Skirt가 가장 많았던 결과와 다릅니다. 기능(防晒·凉感) 키워드 상품도 적게 팔렸는데, 티몰 상위 상품의 {f1(TK['가을']['n_pct'])}%가 가을 신상이라 여름 기능 키워드가 적게 잡혔을 수 있습니다.",
         use="28S 중국 배정은 Semi Matt 나일론 스판 기능 원단 모델을 기본으로 두고, 기능 없는 면 혼방 모델은 2027년 4월 27S 중국 판매율로 다시 봅니다.",
         ev=[E(TM_EX, "티몰에서 뺀 데님 스커트 상품 수", TMREF), E(len(TMR), "티몰 스커트 상품 수(MLB·데님 제외)", TMREF), E(100, "상품당 판매량 기준값(전체 평균)", "정의")] +
            [TE(k, "per_vs_all", "상품당 판매량(전체 평균 100)") for k in ("테니스", "도트", "운동", "속바지", "짧은", "A라인", "기능", "면", "벌룬", "카고")] +
            [TE("A라인", "n_pct", "상품 수 비중(%)"), TE("A라인", "qty_pct", "판매량 비중(%)"), E(tm1["sale_qty"], f"티몰 판매량 최다 상품 {tm1['brand']} 판매량", TMREF),
             E(tm_sk["sale_qty"], f"티몰 {tm_sk['brand']} 속바지 스커트 판매량", TMREF), TE("가을", "n_pct", "상품 수 비중(%)")],
         imgs=[timg(tm1), timg(tm_sk)],
         verdict={"Semi Matt": "같음" if TK["운동"]["per_vs_all"] >= 110 else "확인 필요", "기능 없음": tv("면", False), "A Line": tv("A라인", True), "Skort": tv("속바지", True),
                  "Pleated·Satin": "확인 필요"}),
    dict(src="무신사", title=f"무신사 랭킹에서 랭킹 점수 가운데값이 가장 높은 디자인은 {mu_top[0]}였고, {mu_low[0]}는 가장 낮았습니다",
         saw=f"무신사 스커트 랭킹 상품 {mu['n']}개(8/6~8/27, 26S 판매 기간 중 4주)의 랭킹 점수 가운데값은 {mu_top[0]} {mu_top[1]['pts_med']:.1f}점, Column Skirt {D_['Column Skirt']['pts_med']:.1f}점, "
             f"A Line Skirt {D_['A Line Skirt']['pts_med']:.1f}점, Pleated Skirt {D_['Pleated Skirt']['pts_med']:.1f}점, {mu_low[0]} {mu_low[1]['pts_med']:.1f}점이었습니다. "
             f"상품 수 비중은 Tiered Skirt {f1(D_['Tiered Skirt']['pct'])}%, Slip Skirt {f1(D_['Slip Skirt']['pct'])}%, A Line Skirt {f1(D_['A Line Skirt']['pct'])}% 순이었고, "
             f"무신사 카테고리 비중은 미니스커트 {f1(mu['category']['미니스커트'])}%, 미디스커트 {f1(mu['category']['미디스커트'])}%, 롱스커트 {f1(mu['category']['롱스커트'])}%로 비슷했습니다.",
         compare=f"skort 점수가 가장 높은 결과는 MLB 26S 스코트·치마바지 모델의 판매율({f1(sk26['st'])}%)이 높았던 결과와 같습니다. cargo skirt 점수가 가장 낮은 결과는 MLB 27S가 카고 모델을 26S {cg26['n']}개에서 {CNT['cargo27']}개로 줄인 방향과 같지만, "
                 f"MLB 26S 카고 모델 판매율({f1(cg26['st'])}%)은 평균과 비슷했습니다. 무신사는 미니·미디·롱이 고르게 팔리는데, MLB 27S 발주는 Mini 모델이 {LN('Mini','ny_n')}개로 대부분입니다.",
         use=f"28S 한국 스코트 모델은 27S 구성대로 두고, Midi·Long 모델 수는 2027년 4월 27S 한국 판매율을 본 뒤 정합니다.",
         ev=[R("market.musinsa.n", "무신사 랭킹 상품 수"), E(mu_top[1]["pts_med"], f"{mu_top[0]} 랭킹 점수 가운데값", f"calc.market.musinsa.design.{mu_top[0]}.pts_med"),
             R("market.musinsa.design.Column Skirt.pts_med", "Column Skirt 랭킹 점수 가운데값"), R("market.musinsa.design.A Line Skirt.pts_med", "A Line Skirt 랭킹 점수 가운데값"),
             R("market.musinsa.design.Pleated Skirt.pts_med", "Pleated Skirt 랭킹 점수 가운데값"), E(mu_low[1]["pts_med"], f"{mu_low[0]} 랭킹 점수 가운데값", f"calc.market.musinsa.design.{mu_low[0]}.pts_med"),
             R("market.musinsa.design.Tiered Skirt.pct", "Tiered Skirt 비중(%)"), R("market.musinsa.design.Slip Skirt.pct", "Slip Skirt 비중(%)"), R("market.musinsa.design.A Line Skirt.pct", "A Line Skirt 비중(%)"),
             R("market.musinsa.category.미니스커트", "미니스커트 비중(%)"), R("market.musinsa.category.미디스커트", "미디스커트 비중(%)"), R("market.musinsa.category.롱스커트", "롱스커트 비중(%)"),
             E(4, "무신사 반영 주수", "pack.meta.limits")],
         verdict={"Skort": "같음" if mu_top[0] == "skort" else "확인 필요", "A Line": "확인 필요", "Pleated·Satin": "확인 필요"}),
    dict(src="무신사 후기", title="무신사 스커트 후기는 핏·사이즈와 기장 이야기가 가장 많았고, 낮은 평점 후기에는 너무 짧다·속이 비친다는 불만이 있었습니다",
         saw=f"무신사 경쟁 상품 후기 {n0(mu['n_reviews'])}건 중 핏·사이즈를 말한 후기가 {f1(rv['핏·사이즈']['mention_pct'])}%, 기장을 말한 후기가 {f1(rv['기장']['mention_pct'])}%로 가장 많았고, "
             f"색상 {f1(rv['색상']['mention_pct'])}%, 촉감·소재 {f1(rv['촉감·소재']['mention_pct'])}%, 두께·계절감 {f1(rv['두께·계절감']['mention_pct'])}% 순이었습니다. "
             f"낮은 평점 후기에는 '길이가 많이 짧아 뒤에서 보면 드러나고, 내장된 속바지도 같이 짧다', '속바지가 있어도 안이 다 비친다', '허리가 큰데 끈으로 조절이 안 된다'는 내용이 있었습니다.",
         compare=f"속이 비친다·너무 짧다는 불만은 회의에서 말한 '몸을 과하게 드러내지 않고 라인을 살리는 스커트' 방향과 같습니다. MLB 27S 발주 모델은 Mini·Micro 기장이 대부분이라 품평에서 확인할 내용이고, 후기 표본이 작아 신호로 봅니다.",
         use="28S 품평에서 Mini 모델의 속바지 기장, 밝은 컬러의 비침, 허리 조절 방식을 모델마다 확인합니다.",
         ev=[R("market.musinsa.n_reviews", "후기 수"), E(rv["핏·사이즈"]["mention_pct"], "핏·사이즈 언급 비중(%)", "calc.market.musinsa.reviews"), E(rv["기장"]["mention_pct"], "기장 언급 비중(%)", "calc.market.musinsa.reviews"),
             E(rv["색상"]["mention_pct"], "색상 언급 비중(%)", "calc.market.musinsa.reviews"), E(rv["촉감·소재"]["mention_pct"], "촉감·소재 언급 비중(%)", "calc.market.musinsa.reviews"),
             E(rv["두께·계절감"]["mention_pct"], "두께·계절감 언급 비중(%)", "calc.market.musinsa.reviews")],
         verdict={}),
    dict(src="경쟁사", title="경쟁사 스커트는 A Line Skirt가 가장 많았고, 소재는 일반 우븐과 테일러드 원단이 대부분이었습니다",
         saw=f"경쟁 브랜드 {br['n_brand']}개의 스커트 상품 {n0(br['n'])}개를 사진 라벨로 나누면 디자인은 A Line Skirt {gd['A Line Skirt']['mkt']['경쟁사']}%, sheath skirt {gd['sheath skirt']['mkt']['경쟁사']}%, skort {gd['skort']['mkt']['경쟁사']}%였고, "
             f"소재는 일반 우븐(plain_woven) {gm['plain_woven']['mkt']['경쟁사']}%, 테일러드 원단(tailored_cloth) {gm['tailored_cloth']['mkt']['경쟁사']}%, 나일론 기능 원단(nylon_shell) {gm['nylon_shell']['mkt']['경쟁사']}%였습니다. "
             f"핏은 레귤러가 {gf['레귤러']['mkt']['경쟁사']}%였고, 상품명에 기능(쿨·드라이·UV)을 적은 상품은 {f1(br['kw']['기능(쿨·드라이·UV)']['pct'])}%뿐이었습니다.",
         compare=f"MLB 28S 기본 구성은 나일론 기능 원단이 {gm['nylon_shell']['mlb28']}%, A Line Skirt가 {gd['A Line Skirt']['mlb28']}%로 경쟁사와 반대입니다. 그러나 MLB 26S에서는 나일론 기능 원단 모델의 판매율({gm['nylon_shell']['sale26']['st']}%)이 "
                 f"일반 우븐 모델({gm['plain_woven']['sale26']['st']}%)보다 높았으므로, 경쟁사 비중만으로 기본 원단을 바꾸지 않습니다. 경쟁사 카탈로그는 지금(2026년 11월) 파는 상품이라 26S 당시 구성과 다를 수 있습니다.",
         use="경쟁사 A Line Skirt·테일러드 원단 비중은 시장 추가 모델(시험 물량)의 근거로만 쓰고, 기본 구성의 원단은 27S 판매율을 보고 정합니다.",
         ev=[R("market.brands.n_brand", "경쟁 브랜드 수"), R("market.brands.n", "경쟁사 상품 수"), GE(gd["A Line Skirt"]["mkt"]["경쟁사"], "경쟁사 A Line Skirt 비중(%)", "axes.design.A Line Skirt.mkt.경쟁사"),
             GE(gd["sheath skirt"]["mkt"]["경쟁사"], "경쟁사 sheath skirt 비중(%)", "axes.design.sheath skirt.mkt.경쟁사"), GE(gd["skort"]["mkt"]["경쟁사"], "경쟁사 skort 비중(%)", "axes.design.skort.mkt.경쟁사"),
             GE(gm["plain_woven"]["mkt"]["경쟁사"], "경쟁사 plain_woven 비중(%)", "axes.mat.plain_woven.mkt.경쟁사"), GE(gm["tailored_cloth"]["mkt"]["경쟁사"], "경쟁사 tailored_cloth 비중(%)", "axes.mat.tailored_cloth.mkt.경쟁사"),
             GE(gm["nylon_shell"]["mkt"]["경쟁사"], "경쟁사 nylon_shell 비중(%)", "axes.mat.nylon_shell.mkt.경쟁사"), GE(gf["레귤러"]["mkt"]["경쟁사"], "경쟁사 레귤러 핏 비중(%)", "axes.fit.레귤러.mkt.경쟁사"),
             R("market.brands.kw.기능(쿨·드라이·UV).pct", "경쟁사 기능 키워드 상품 비중(%)"), GE(gm["nylon_shell"]["mlb28"], "MLB 28S nylon_shell 모델 비중(%)", "axes.mat.nylon_shell.mlb28"),
             GE(gd["A Line Skirt"]["mlb28"], "MLB 28S A Line Skirt 모델 비중(%)", "axes.design.A Line Skirt.mlb28"), GE(gm["nylon_shell"]["sale26"]["st"], "MLB 26S nylon_shell 판매율(%)", "axes.mat.nylon_shell.sale26.st"),
             GE(gm["plain_woven"]["sale26"]["st"], "MLB 26S plain_woven 판매율(%)", "axes.mat.plain_woven.sale26.st"), E(2026, "카탈로그 수집 연도", "pack.meta.limits"), E(11, "카탈로그 수집 월", "pack.meta.limits")],
         verdict={"Semi Matt": "다름", "기능 없음": "다름", "A Line": "같음", "Skort": "같음" if gd["skort"]["mkt"]["경쟁사"] >= 10 else "자료 적음", "Pleated·Satin": "다름"}),
    dict(src="인스타", title="인스타 착장 게시물의 스커트는 Column Skirt가 가장 많았고, 패턴은 무지와 꽃무늬가 비슷했습니다",
         saw=f"인스타 시즌 게시물 {ig['season_posts']}건 중 디자인 라벨이 붙은 {ig['design']['labeled_posts']}건에서 Column Skirt는 {f1(ig['design']['dist']['Column Skirt'])}%, sheath skirt는 {f1(ig['design']['dist']['sheath skirt'])}%, "
             f"Slip Skirt는 {f1(ig['design']['dist']['Slip Skirt'])}%, wrap skirt는 {f1(ig['design']['dist']['wrap skirt'])}%였습니다. 패턴 라벨 게시물 {ig['pattern']['labeled_posts']}건 중 무지는 {f1(ig['pattern']['dist']['plain_pattern'])}%, "
             f"꽃무늬는 {f1(ig['pattern']['dist']['floral'])}%였고, 소재는 새틴(satin)이 {gm['satin']['mkt']['인스타']}%로 가장 많았습니다(한 게시물에 여러 벌이 있으면 겹쳐 셉니다).",
         compare=f"인스타에서 Column·sheath 같은 일자형 스커트가 많은 결과는 MLB 26S H Line 모델 판매율({f1(FT('H Line','cy_st'))}%)이 낮았던 결과와 다릅니다. MLB 26S H Line 모델은 카고·파라슈트·저지 롱 스커트였고, 인스타의 일자형 스커트는 새틴·슬립 소재가 많아 같은 상품군으로 보기 어렵습니다. "
                 "MLB 28S 기본 구성에는 꽃무늬·새틴 스커트가 없습니다.",
         use="새틴·꽃무늬는 시장 추가 모델의 사양 후보로만 두고, MLB H Line 모델 수는 2027년 4월 27S 판매율로 다시 정합니다.",
         ev=[R("market.insta.season_posts", "인스타 시즌 게시물 수"), R("market.insta.design.labeled_posts", "디자인 라벨 게시물 수"), R("market.insta.design.dist.Column Skirt", "Column Skirt 비중(%)"),
             R("market.insta.design.dist.sheath skirt", "sheath skirt 비중(%)"), R("market.insta.design.dist.Slip Skirt", "Slip Skirt 비중(%)"), R("market.insta.design.dist.wrap skirt", "wrap skirt 비중(%)"),
             R("market.insta.pattern.labeled_posts", "패턴 라벨 게시물 수"), R("market.insta.pattern.dist.plain_pattern", "무지 비중(%)"), R("market.insta.pattern.dist.floral", "꽃무늬 비중(%)"),
             GE(gm["satin"]["mkt"]["인스타"], "인스타 satin 비중(%)", "axes.mat.satin.mkt.인스타"), FTE("H Line", "cy_st", "26S 판매율")],
         verdict={"Semi Matt": "다름", "A Line": "다름", "Pleated·Satin": "같음"}),
    dict(src="RED", title="RED 착장 게시물은 A Line Skirt와 Pleated Skirt가 가장 많았고, 9월 이후에는 두 디자인의 비중이 더 커졌습니다",
         saw=f"26S 판매 기간 끝(8/3~8/31) RED 스커트 착장 게시물 {rd['posts']}건 중 A Line Skirt는 {f1(rd['design']['dist']['A Line Skirt'])}%, Pleated Skirt는 {f1(rd['design']['dist']['Pleated Skirt'])}%, "
             f"Ruffle Skirt는 {f1(rd['design']['dist']['Ruffle Skirt'])}%, sheath skirt는 {f1(rd['design']['dist']['sheath skirt'])}%였습니다. 9월 이후 게시물 {rl['posts']}건에서는 A Line Skirt가 {f1(rl['design']['dist']['A Line Skirt'])}%, "
             f"Pleated Skirt가 {f1(rl['design']['dist']['Pleated Skirt'])}%였습니다. 소재 라벨 게시물 {rd['mat']['labeled_posts']}건 중 일반 우븐은 {f1(rd['mat']['dist']['plain_woven'])}%, 테일러드 원단은 {f1(rd['mat']['dist']['tailored_cloth'])}%, "
             f"새틴은 {f1(rd['mat']['dist']['satin'])}%였고, 핏은 레귤러가 {f1(rd['fit']['dist']['레귤러'])}%였습니다.",
         compare=f"RED에서 A Line Skirt가 가장 많은 결과는 MLB 26S A Line 핏 모델의 판매율({f1(FT('A Line','cy_st'))}%)이 높았던 결과와 같습니다. 나일론 기능 원단 게시물이 거의 없는 결과는 나일론 스판 위주인 MLB 구성과 다르고, "
                 f"Pleated Skirt 게시물이 많은 결과는 MLB 27S에 플리츠 모델이 없는 점과 대비됩니다. RED 기장 라벨은 상의 기준이라 스커트 기장 판단에는 쓰지 않습니다.",
         use="중국 시장 추가 모델은 A Line Skirt로 시험하고, Pleated Skirt는 2027년 4월 27S 판매율을 본 뒤 추가 후보로 다시 봅니다.",
         ev=[R("market.red.season.posts", "RED 시즌 게시물 수"), R("market.red.season.design.dist.A Line Skirt", "A Line Skirt 비중(%)"), R("market.red.season.design.dist.Pleated Skirt", "Pleated Skirt 비중(%)"),
             R("market.red.season.design.dist.Ruffle Skirt", "Ruffle Skirt 비중(%)"), R("market.red.season.design.dist.sheath skirt", "sheath skirt 비중(%)"), R("market.red.latest.posts", "RED 9월 이후 게시물 수"),
             R("market.red.latest.design.dist.A Line Skirt", "9월 이후 A Line Skirt 비중(%)"), R("market.red.latest.design.dist.Pleated Skirt", "9월 이후 Pleated Skirt 비중(%)"),
             R("market.red.season.mat.labeled_posts", "소재 라벨 게시물 수"), R("market.red.season.mat.dist.plain_woven", "plain_woven 비중(%)"), R("market.red.season.mat.dist.tailored_cloth", "tailored_cloth 비중(%)"),
             R("market.red.season.mat.dist.satin", "satin 비중(%)"), R("market.red.season.fit.dist.레귤러", "레귤러 핏 비중(%)"), FTE("A Line", "cy_st", "26S 판매율")],
         verdict={"Semi Matt": "다름", "A Line": "같음", "Pleated·Satin": "같음"}),
    dict(src="네이버", title="네이버에서 '새틴스커트'·'플리츠스커트' 검색량은 25S 같은 기간보다 늘었고, '치마바지'·'플레어스커트'는 줄었습니다",
         saw=f"네이버 스커트 키워드 상위 {len(NV)}개 중 '플리츠스커트' 검색량은 26S 판매 기간 {n0(NV['플리츠스커트'][1]['cy'])}회로 25S 같은 기간보다 {f1(NV['플리츠스커트'][1]['yoy'])}% 많았고, "
             f"'새틴스커트'는 {n0(NV['새틴스커트'][1]['cy'])}회로 {f1(NV['새틴스커트'][1]['yoy'])}% 많았습니다. 반면 '치마바지'는 {n0(NV['치마바지'][1]['cy'])}회로 {f1(-NV['치마바지'][1]['yoy'])}% 적었고, "
             f"'플레어스커트'는 {f1(-NV['플레어스커트'][1]['yoy'])}%, 'H라인스커트'는 {f1(-NV['H라인스커트'][1]['yoy'])}% 적었습니다(키워드마다 따로 비교).",
         compare=f"'치마바지' 검색량이 줄어든 결과는 MLB 26S 스코트·치마바지 모델의 판매율({f1(sk26['st'])}%)이 높았던 결과와 다릅니다. '플레어스커트' 검색량 감소는 MLB 27S가 26S에 없던 Flare 모델 {CNT['flare27']}개를 넣은 방향과 다릅니다. "
                 "'새틴스커트'·'플리츠스커트' 검색량 증가는 인스타·RED의 새틴·플리츠 결과와 같습니다.",
         use="28S Flare 모델 수와 스코트 모델 수는 2027년 4월 27S 한국 판매율로 다시 정하고, 새틴·플리츠는 시장 추가 후보로 둡니다.",
         ev=[E(len(NV), "네이버 키워드 수", "pack.naver_kwd.top"), NVE("플리츠스커트", "cy", "26S 기간 검색량"), NVE("플리츠스커트", "yoy", "전년 대비(%)"), NVE("새틴스커트", "cy", "26S 기간 검색량"),
             NVE("새틴스커트", "yoy", "전년 대비(%)"), NVE("치마바지", "cy", "26S 기간 검색량"), NVE("치마바지", "yoy", "전년 대비(%)") | {"abs": True},
             NVE("플레어스커트", "yoy", "전년 대비(%)") | {"abs": True}, NVE("H라인스커트", "yoy", "전년 대비(%)") | {"abs": True}],
         verdict={"Skort": "다름", "Pleated·Satin": "같음"}),
    dict(src="중국 VOC", title="중국 매장 조사 자료에 스커트 응답이 없습니다",
         saw="중국 지사 매장 조사 자료에는 스커트(SK) 응답이 없어, 중국 고객 평가는 비교하지 않았습니다.",
         compare="중국 시장은 티몰 판매와 RED 게시물로만 확인했습니다.",
         use="28S 판단에는 쓰지 않습니다. 27S 판매 기간 매장 조사에 스커트가 들어오면 다시 비교합니다.",
         ev=[], nocheck=True, verdict={}),
]

# ── PART 3 합치기 ────────────────────────────────────────────────
claims = [
    dict(key="Semi Matt", claim=f"광택 {SM_}의 나일론 스판({NPS}) 스커트는 판매율이 높다", own="전체·중국 두 해 높음(25S 마감 차이는 작음), 한국은 Semi Matt 단독만 높음",
         action=f"이 조합의 27S 모델 {CV('ALL',NS,'ny_n')}개를 확대 후보로 두고 리오더를 먼저 늘림"),
    dict(key="기능 없음", claim="기능 없는 면 혼방 스커트는 판매율이 낮다", own="전체·한국·중국 두 해 낮음",
         action=f"27S 기능 없음 모델 {CNT['nofn27']}개를 2027년 4월 가장 먼저 점검하고, 28S 원단을 기능 원단으로 바꿀지 정함"),
    dict(key="A Line", claim="A Line 스커트가 시장에서 가장 많고 MLB에서도 잘 팔렸다", own=f"26S A Line 핏 {f1(FT('A Line','cy_st'))}%, 25S 마감 {f1(FT('A Line','ly_cl_st'))}%(축 표, 라벨 판정 칸 아님)",
         action="Wellness·Street에 A Line Skirt를 시험 물량으로 추가하고, Street × A Line 리오더를 먼저 봄"),
    dict(key="Skort", claim="스코트(치마바지)는 판매율이 높다", own=f"26S 모델 {sk26['n']}개 {f1(sk26['st'])}%(신호)", action=f"27S 스코트 모델 {CNT['skort27']}개를 27S 발주대로 둠"),
    dict(key="Pleated·Satin", claim="Pleated·새틴 스커트 수요가 늘고 있다", own=f"26S Pleats 모델 {FT('Pleats','cy_n')}개 {f1(FT('Pleats','cy_st'))}%(신호), 새틴 모델 없음",
         action="28S 기본 구성에 넣지 않고 시장 추가 후보로만 둠"),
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
p4_intro = dict(text=f"27S 모델 {CNT['n27']}개를 모두 판정했고, 모델마다 27S 발주가 있는 지역의 판정만 봤습니다. 확대 후보는 {CNT['up']}개, 유지(판단 보류)는 {CNT['hold']}개, 근거 없음은 {CNT['nob']}개이고, 제외 후보·지역 재배정·사양 변경 모델은 없습니다. "
                     f"확대 후보 {CNT['up']}개 중 {CNT['up_combo']}개는 {NS} 조합, {CNT['up_single']}개는 {SM_} 단독 값으로 골랐습니다. 유지(판단 보류) {CNT['hold']}개는 판매율이 낮은 단독 값(기능 없음·{MT_})에만 해당하지만, "
                     f"낮은 조합에는 걸리지 않아 빼지 않았습니다. 근거 없음 {CNT['nob']}개 중 {CNT['nob_nf']}개는 기능 없음(낮음)과 {SM_}(높음)를 함께 가진 모델입니다.",
                ev=CE("n27", "up", "hold", "nob", "up_combo", "up_single", "nob_nf"))
p4_qty = dict(text=f"제외 후보가 없어 옮길 물량이 없으므로, 28S 한국 물량은 27S 한국 발주와 같은 {n0(TOTK)}pcs이고 28S 중국 물량도 27S 중국 발주와 같은 {n0(TOTC)}pcs입니다. "
                   f"확대 후보는 물량을 미리 더하지 않고, 2027년 4월 27S 판매율을 본 뒤 리오더를 먼저 늘릴 순서로 씁니다. 시장 추가 모델의 시험 물량은 이 물량에 따로 더합니다.",
              ev=qty_ev)


def grp_q(mm):
    q27 = {r: q(mm, r) for r in ("KOR", "CHN")}
    q28 = {r: round(sum(ROWS[m["code"]][r] for m in mm)) for r in ("KOR", "CHN")}
    return q27, q28


GDEF = [
    (f"{NS} · 확대 후보", up_combo,
     (f"{NS} 모델의 26S 판매율은 전체 {f1(CV('ALL',NS,'st'))}%, 중국 {f1(CV('CHN',NS,'st'))}%로 SK 평균보다 높았고, 25S 마감에서도 평균보다 조금 높았습니다. "
      f"26S 예로는 {nm26('3FSKB0463')}의 판매율이 {f1(CY['3FSKB0463']['st'])}%, {nm26('3FSKB0763')}이 {f1(CY['3FSKB0763']['st'])}%였습니다. 이 묶음은 모두 Cool Touch·Water repellent 같은 기능이 있는 모델입니다.",
      [CR("ALL", NS, "st", "26S 판매율"), CR("CHN", NS, "st", "26S 판매율"), E(CY["3FSKB0463"]["st"], "3FSKB0463 26S 판매율", "pack.internal.styles.cy_all.3FSKB0463.st"),
       E(CY["3FSKB0763"]["st"], "3FSKB0763 26S 판매율", "pack.internal.styles.cy_all.3FSKB0763.st")]),
     combo("ALL", NS)[1]["models"],
     "2027년 4월 27S 판매율이 지역 평균보다 높으면 리오더 물량을 이 묶음부터 늘립니다."),
    (f"{SM_} 단독 · 확대 후보 (H Line)", up_single,
     (f"이 묶음은 광택 {SM_} 하나로 확대 후보가 된 모델입니다. 그러나 두 모델 모두 H Line 핏이고, 26S H Line 모델 {FT('H Line','cy_n')}개의 판매율은 {f1(FT('H Line','cy_st'))}%로 낮았습니다. "
      f"{nm27('3FSKA9173')}은 26S 판매가 없는 Oldmoney 모델이라 판정을 신호로 읽습니다.",
      [FTE("H Line", "cy_n", "26S 모델 수"), FTE("H Line", "cy_st", "26S 판매율")]),
     [s["part_cd"] for s in CYL if lab(s, "GU") == SM_],
     "H Line 판매율이 낮았으므로, 27S 판매율이 지역 평균보다 높을 때만 리오더합니다."),
    (f"기능 없음 · {MT_} · 유지(판단 보류)", hold_m,
     (f"이 묶음은 기능이 없고 광이 없는 {MT_} 면 혼방 모델입니다. 기능 없음 모델의 판매율은 26S {f1(SV('FUNCTION_G',NOF,'ALL','st'))}%, 25S 마감 {f1(SV('FUNCTION_G',NOF,'ALL','ly_st'))}%로 두 해 모두 낮았지만, "
      f"낮은 조합에는 걸리지 않아 빼지 않았습니다.",
      [SR("FUNCTION_G", NOF, "ALL", "st", "26S 판매율"), SR("FUNCTION_G", NOF, "ALL", "ly_st", "25S 마감 판매율")]),
     [s["part_cd"] for s in CYL if lab(s, "FUNCTION_G") == NOF],
     "2027년 4월 27S 판매율이 지역 평균보다 낮으면 28S 물량을 줄일지 정합니다."),
    ("근거 없음 (기능 없음 Outdoor · Glossy · 새 원단)", nob_m,
     (f"이 묶음 {CNT['nob']}개 중 {CNT['nob_nf']}개({nm27('3FSKO0373')} 등)는 기능 없음(낮음)과 {SM_}(높음)를 함께 가져 판정이 상쇄됐고, {CNT['nob_gl']}개는 26S에 없던 광택 Glossy 모델입니다. "
      f"나머지는 26S에 없던 혼용(Jersey·P100)이나 라벨이 비어 있는(TBA) 모델입니다.",
      CE("nob", "nob_nf", "nob_gl")),
     [s["part_cd"] for s in CYL if lab(s, "lifestyle") == "Outdoor"],
     "26S 판매 근거가 약해 2027년 4월 27S 판매율을 본 뒤 28S 물량을 정합니다."),
]
rec_groups = []
for title, mm, (why, wev), ev26, tail in GDEF:
    if not mm:
        continue
    q27, q28 = grp_q(mm)
    qev = [E(q27[r], f"{RN_[r]} 27S 발주 합계(pcs)", "calc.plan.rows (합계)") for r in ("KOR", "CHN")] + [E(q28[r], f"{RN_[r]} 28S 추천 합계(pcs)", "calc.plan.rows (합계)") for r in ("KOR", "CHN")] + \
          [E(len(mm), "이 묶음의 27S 모델 수", "calc.models27 (센 수)")]
    regs = [RN_[r] for r in ("KOR", "CHN") if q28[r] > 0]
    parts = [f"{RN_[r]} {n0(q28[r])}pcs" for r in ("KOR", "CHN") if q28[r] > 0]
    qty_txt = f"27S 모델 {len(mm)}개를 27S 발주대로 {', '.join(parts)}로 추천합니다. " + tail
    rec_groups.append(dict(title=title, region=" · ".join(regs), why=dict(text=why, ev=wev), qty=dict(text=qty_txt, ev=qev), codes=[m["code"] for m in mm], ev26=ev26))
nob_q = {r: q(nob_m, r) for r in ("KOR", "CHN")}
rec_intro = dict(text=f"27S 발주 모델 {CNT['judged']}개를 모두 28S에 추천합니다. 제외 후보가 없어 옮길 물량이 없고, 아래 네 묶음은 26S 판매 근거가 강한 순서로 나눈 것입니다. "
                      f"첫 묶음인 {NS} 모델 {CNT['up_combo']}개가 리오더를 가장 먼저 늘릴 묶음이고, 마지막 묶음 {CNT['nob']}개(한국 {n0(nob_q['KOR'])}pcs, 중국 {n0(nob_q['CHN'])}pcs)는 27S 판매율을 본 뒤 28S 물량을 정합니다.",
                 ev=CE("judged", "up_combo", "nob") + [E(nob_q[r], f"근거 없음 모델 {RN_[r]} 27S 발주 합계(pcs)", "calc.models27 (27S 발주 합계)") for r in ("KOR", "CHN")])

# ── 컬러(scripts/ne_color.py 결과) ─────────────────────────────────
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


color_blocks = [
    dict(tag="한국 컬러", text=f"한국 컬러 단위(스타일 × 컬러) 26S 판매율은 black {f1(FV('KOR','black','st'))}%, grey {f1(FV('KOR','grey','st'))}%, white {f1(FV('KOR','white','st'))}%, brown {f1(FV('KOR','brown','st'))}%로 "
                                f"모두 한국 평균 {f1(CO['region']['KOR']['avg'])}%와 5%p 넘게 차이 나지 않았습니다. 한국 black은 26S 판매의 {f1(MX('KOR','black')[1]['sale_pct'])}%를 차지한 가장 큰 컬러입니다.",
         ev=[FR("KOR", "black", "st", "26S 판매율"), FR("KOR", "grey", "st", "26S 판매율"), FR("KOR", "white", "st", "26S 판매율"), FR("KOR", "brown", "st", "26S 판매율"),
             R("color.region.KOR.avg", "한국 컬러 단위 26S 평균 판매율"), MR("KOR", "black", "sale_pct", "26S 판매 비중(%)")]),
    dict(tag="중국 컬러", text=f"중국 brown 컬러 단위의 26S 판매율은 {f1(FV('CHN','brown','st'))}%로 중국 평균 {f1(CO['region']['CHN']['avg'])}%보다 높았지만, 입고가 가장 많은 컬러 단위를 빼면 {f1(FV('CHN','brown','ex_top_st'))}%로 평균과 비슷했습니다. "
                                f"black도 26S {f1(FV('CHN','black','st'))}%였지만 같은 기준으로 빼면 {f1(FV('CHN','black','ex_top_st'))}%입니다. grey는 26S {f1(FV('CHN','grey','st'))}%로 낮았고 25S 상품 누적은 {f1(FV('CHN','grey','ly_st'))}%로 높아 두 해 결과가 엇갈립니다.",
         ev=[FR("CHN", "brown", "st", "26S 판매율"), R("color.region.CHN.avg", "중국 컬러 단위 26S 평균 판매율"), FR("CHN", "brown", "ex_top_st", "입고 1위 뺀 판매율"), FR("CHN", "black", "st", "26S 판매율"),
             FR("CHN", "black", "ex_top_st", "입고 1위 뺀 판매율"), FR("CHN", "grey", "st", "26S 판매율"), FR("CHN", "grey", "ly_st", "25S 상품 누적 판매율")]),
    dict(tag="27S 발주 컬러 비중", text=f"26S 판매 비중이 한국 {f1(MX('KOR','brown')[1]['sale_pct'])}%, 중국 {f1(MX('CHN','brown')[1]['sale_pct'])}%였던 brown은 27S 발주 비중이 한국 {f1(MX('KOR','brown')[1]['ord_pct'])}%, 중국 {f1(MX('CHN','brown')[1]['ord_pct'])}%로 거의 빠졌습니다. "
                                       f"반대로 중국 beige는 26S 판매 비중 {f1(MX('CHN','beige')[1]['sale_pct'])}%에서 27S 발주 비중 {f1(MX('CHN','beige')[1]['ord_pct'])}%로 커졌고, 한국 black은 26S 판매 비중 {f1(MX('KOR','black')[1]['sale_pct'])}%에서 27S 발주 비중 {f1(MX('KOR','black')[1]['ord_pct'])}%로 커졌습니다.",
         ev=[MR("KOR", "brown", "sale_pct", "26S 판매 비중(%)"), MR("CHN", "brown", "sale_pct", "26S 판매 비중(%)"), MR("KOR", "brown", "ord_pct", "27S 발주 비중(%)"), MR("CHN", "brown", "ord_pct", "27S 발주 비중(%)"),
             MR("CHN", "beige", "sale_pct", "26S 판매 비중(%)"), MR("CHN", "beige", "ord_pct", "27S 발주 비중(%)"), MR("KOR", "black", "sale_pct", "26S 판매 비중(%)"), MR("KOR", "black", "ord_pct", "27S 발주 비중(%)")]),
    dict(tag="시장 컬러", text=f"무신사 스커트 랭킹 상품의 컬러 비중은 black {MKC['musinsa']['dist']['black']}%, grey {MKC['musinsa']['dist']['grey']}%, white {MKC['musinsa']['dist']['white']}%, brown {MKC['musinsa']['dist']['brown']}%였고, "
                                f"경쟁사 상품 전체에서는 black {MKC['competitors']['all']['dist']['black']}%, white {MKC['competitors']['all']['dist']['white']}%, grey {MKC['competitors']['all']['dist']['grey']}%, brown {MKC['competitors']['all']['dist']['brown']}%였습니다. "
                                f"RED 착장 게시물은 black {f1(rd['color']['dist']['black'])}%, white {f1(rd['color']['dist']['white'])}%, beige {f1(rd['color']['dist']['beige'])}%, brown {f1(rd['color']['dist']['brown'])}%였습니다.",
         ev=[E(MKC["musinsa"]["dist"][k], f"무신사 {k} 비중(%)", f"calc.color.market.musinsa.dist.{k}") for k in ("black", "grey", "white", "brown")] +
            [E(MKC["competitors"]["all"]["dist"][k], f"경쟁사 {k} 비중(%)", f"calc.color.market.competitors.all.dist.{k}") for k in ("black", "white", "grey", "brown")] +
            [R(f"market.red.season.color.dist.{k}", f"RED {k} 비중(%)") for k in ("black", "white", "beige", "brown")]),
    dict(tag="28S 컬러 물량", text="두 해 모두 확인된 컬러 계열이 한국과 중국 모두 없어, 28S 컬러 물량은 모델마다 27S 컬러 발주 비중 그대로 둡니다. brown은 새 모델이 아니라 기존 모델의 컬러 추가 후보로 둡니다.", ev=[], nocheck=True),
]
top_color = dict(text=f"두 해 모두 확인된 컬러 계열이 없기 때문에, 28S 컬러 물량은 27S 발주 비중(black 한국 {f1(MX('KOR','black')[1]['ord_pct'])}%, 중국 {f1(MX('CHN','black')[1]['ord_pct'])}%)대로 둡니다. "
                      f"26S 판매 비중이 한국 {f1(MX('KOR','brown')[1]['sale_pct'])}%, 중국 {f1(MX('CHN','brown')[1]['sale_pct'])}%였던 brown이 27S 발주에서 거의 빠졌으므로, brown은 기존 모델 컬러 추가 후보로 둡니다.",
                 ev=[MR("KOR", "black", "ord_pct", "27S 발주 비중(%)"), MR("CHN", "black", "ord_pct", "27S 발주 비중(%)"), MR("KOR", "brown", "sale_pct", "26S 판매 비중(%)"), MR("CHN", "brown", "sale_pct", "26S 판매 비중(%)")])

# ── 칸별 순위(라벨값 하나씩 전부) ─────────────────────────────
COLK = {"FABRIC_BLEND": "혼용", "GU": "광택", "FUNCTION_G": "기능", "DENIER_YARN": "원사 굵기", "FIBER_CONTENT": "소재 구성", "SHEER": "비침", "STRECH": "스트레치"}
SG = O["singles"]
col_rank = []
for col, vals in SG.items():
    nm = (lambda t, col=col: (f"{COLK.get(col, col)} 없음" if t == "없음" else SG[col][t]["name"]))
    regs, ev = [], []
    for r in ("KOR", "CHN"):
        vs = [(v, x[r]) for v, x in vals.items() if (x.get(r) or {}).get("n", 0) and (x.get(r) or {}).get("n", 0) >= 3]
        if len(vs) < 2:
            continue
        vs.sort(key=lambda t: -t[1]["st"])
        (v1, a1), (v9, a9) = vs[0], vs[-1]
        lv = [(v, x) for v, x in vs if (x.get("ly_n") or 0) >= 2 and x.get("ly_st") is not None]
        same = ""
        if len(lv) >= 2:
            l1 = max(lv, key=lambda t: t[1]["ly_st"])
            same = (f" 25S 마감에서도 {nm(v1)} 모델 판매율이 {f1(l1[1]['ly_st'])}%로 가장 높았습니다." if l1[0] == v1 else f" 25S 마감에서는 {nm(l1[0])} 모델 판매율이 {f1(l1[1]['ly_st'])}%로 가장 높았습니다.")
            ev.append({"ref": f"calc.own.singles.{col}.{l1[0]}.{r}.ly_st", "value": l1[1]["ly_st"], "label": f"{RN_[r]} · {nm(l1[0])} · 25S 마감 판매율"})
        dom = ""
        domf = lambda x: (x.get("top_pct") or 0) >= 50 and x.get("ex_top_st") is not None and abs(x["st"] - x["ex_top_st"]) >= 5
        if domf(a1):
            dom = f" 다만 {nm(v1)} 모델은 입고가 가장 많은 모델 한 개가 입고의 {f1(a1['top_pct'])}%를 차지하고, 이 모델을 빼면 판매율이 {f1(a1['ex_top_st'])}%입니다."
            ev += [{"ref": f"calc.own.singles.{col}.{v1}.{r}.top_pct", "value": a1["top_pct"], "label": f"{RN_[r]} · {nm(v1)} · 입고 1위 모델 비중"},
                   {"ref": f"calc.own.singles.{col}.{v1}.{r}.ex_top_st", "value": a1["ex_top_st"], "label": f"{RN_[r]} · {nm(v1)} · 입고 1위 뺀 판매율"}]
        regs.append(f"{RN_[r]} 26S 판매율은 {nm(v1)} 모델 {a1['n']}개가 {f1(a1['st'])}%로 가장 높고, {nm(v9)} 모델 {a9['n']}개가 {f1(a9['st'])}%로 가장 낮았습니다.{dom}{same}")
        ev += [{"ref": f"calc.own.singles.{col}.{v1}.{r}.st", "value": a1["st"], "label": f"{RN_[r]} · {nm(v1)} · 26S 판매율"}, {"ref": f"calc.own.singles.{col}.{v1}.{r}.n", "value": a1["n"], "label": f"{RN_[r]} · {nm(v1)} · 26S 모델 수"},
               {"ref": f"calc.own.singles.{col}.{v9}.{r}.st", "value": a9["st"], "label": f"{RN_[r]} · {nm(v9)} · 26S 판매율"}, {"ref": f"calc.own.singles.{col}.{v9}.{r}.n", "value": a9["n"], "label": f"{RN_[r]} · {nm(v9)} · 26S 모델 수"}]
    if col == "DENIER_YARN":
        regs.append("원사 굵기 칸은 데니어(160d·40D)와 면 번수(32S·40S), 두 원사를 합친 표기가 섞여 있어 굵기 순서로 비교하지 않았습니다.")
    if col == "FIBER_CONTENT":
        regs.append("소재 구성 칸은 같은 소재도 '100% Poly'와 '100% Polyester'처럼 다르게 적힌 값이 있어, 혼용 칸과 함께 읽었습니다.")
    if regs:
        col_rank.append(dict(col=col, tag=COLK.get(col, col), text=" ".join(regs), ev=ev))

# ── 시장 추가(gap adds) ─────────────────────────────────────────
ADDS = G["adds"]
ADD = {a["lifestyle"]: (i, a) for i, a in enumerate(ADDS)}
aw, ast = ADD["Wellness"][1], ADD["Street(WOMEN'S)"][1]
iw, ist = ADD["Wellness"][0], ADD["Street(WOMEN'S)"][0]
NOSZ = [a["lifestyle"] for a in G["adds_nosize"]]
spec_txt = lambda a: " · ".join(f"{ {'mat': '조직', 'design': '디자인', 'pattern': '패턴', 'len': '기장'}.get(k, k)} {disp(v)}" for k, v in a["spec"].items())
AEV = lambda i, path, label: E(eval("ADDS[i]" + "".join(f"[{json.dumps(p)}]" for p in path.split("."))), label, f"gap.adds.{i}.{path}")

# ── 맨 위 결론 · PART 5 결정 ─────────────────────────────────────
top_new = [
    dict(text=f"광택 {SM_}의 나일론 스판({NPS}) 스커트 판매율이 26S {f1(CV('ALL',NS,'st'))}%, 25S 마감 {f1(CV('ALL',NS,'ly_st'))}%로 두 해 모두 SK 평균보다 높았고 판매율이 낮은 조합에 걸린 27S 모델이 없기 때문에, "
              f"27S 발주 모델 {CNT['judged']}개를 모두 28S에 추천하고 28S 물량은 한국 {n0(TOTK)}pcs, 중국 {n0(TOTC)}pcs로 27S 발주와 같게 둡니다. "
              f"확대 후보 {CNT['up']}개는 물량을 미리 더하지 않고, 2027년 4월 27S 판매율을 본 뒤 리오더를 먼저 늘릴 순서로 씁니다.",
         ev=[CR("ALL", NS, "st", "26S 판매율"), CR("ALL", NS, "ly_st", "25S 마감 판매율")] + CE("judged", "up") + qty_ev),
    dict(text=f"기능 없는 스커트의 판매율이 26S {f1(SV('FUNCTION_G',NOF,'ALL','st'))}%, 25S 마감 {f1(SV('FUNCTION_G',NOF,'ALL','ly_st'))}%로 두 해 모두 SK 평균(26S {f1(A['ALL'])}%, 25S {f1(LA['ALL'])}%)보다 크게 낮았기 때문에, "
              f"27S 기능 없음 모델 {CNT['nofn27']}개(한국 {n0(nf_k)}pcs, 중국 {n0(nf_c)}pcs)를 2027년 4월 가장 먼저 점검합니다. "
              f"그중 {nm27(big['code'])}은 27S 발주가 한국 {n0(big['ord_kor'])}pcs, 중국 {n0(big['ord_chn'])}pcs로 SK에서 가장 큰 모델이라, 28S에는 원단을 기능 원단으로 바꿀지 함께 정합니다.",
         ev=[SR("FUNCTION_G", NOF, "ALL", "st", "26S 판매율"), SR("FUNCTION_G", NOF, "ALL", "ly_st", "25S 마감 판매율"), avg_ev[0], avg_ev[3], QE(nofn27, "KOR", "27S 기능 없음 모델 한국 발주(pcs)"),
             QE(nofn27, "CHN", "27S 기능 없음 모델 중국 발주(pcs)"), E(big["ord_kor"], f"{big['code']} 한국 27S 발주(pcs)", "calc.models27"), E(big["ord_chn"], f"{big['code']} 중국 27S 발주(pcs)", "calc.models27")] + CE("nofn27")),
    top_color,
    dict(text=f"한국 26S 판매율이 {f1(A['KOR'])}%로 25S 마감 {f1(LA['KOR'])}%보다 {f1(KUP)}%p 올랐고 27S 한국 발주 {n0(mv['KOR']['total27'])}pcs가 26S 한국 입고 {n0(SUMK['stor'])}pcs의 {f1(k_ratio)}배이기 때문에, "
              f"한국 28S 물량은 27S 발주대로 두고 리오더는 27S 한국 판매율을 본 뒤 정합니다. 중국 27S 발주 {n0(mv['CHN']['total27'])}pcs는 26S 중국 입고 {n0(SUMC['stor'])}pcs의 {f1(c_ratio)}배입니다.",
         ev=[avg_ev[1], avg_ev[4], E(KUP, "한국 26S − 25S 마감 판매율(%p)", "계산: own.avg.KOR − own.ly_avg.KOR"), R("plan.moves.KOR.total27", "한국 27S 발주(pcs)"), E(SUMK["stor"], "26S 한국 입고(pcs)", "pack.internal.summary.KOR.cy.stor"),
             E(k_ratio, "한국 27S 발주 ÷ 26S 한국 입고(배)", "계산"), R("plan.moves.CHN.total27", "중국 27S 발주(pcs)"), E(SUMC["stor"], "26S 중국 입고(pcs)", "pack.internal.summary.CHN.cy.stor"),
             E(c_ratio, "중국 27S 발주 ÷ 26S 중국 입고(배)", "계산")]),
]

p5 = [
    dict(text=f"27S 기능 없음 모델 {CNT['nofn27']}개의 27S 발주는 한국 {n0(nf_k)}pcs, 중국 {n0(nf_c)}pcs이고, 그중 {nm27(big['code'])} 한 모델이 한국 {n0(big['ord_kor'])}pcs, 중국 {n0(big['ord_chn'])}pcs입니다. "
              f"이 모델이 든 Outdoor × A Line의 27S 발주는 26S 판매 기준 필요 물량의 {oa['ord_vs_demand']}배입니다. 2027년 4월 27S 판매율이 지역 평균보다 낮으면 28S 물량을 줄이고, 같은 디자인을 남기려면 Cool Touch·UV-Protection 같은 기능 원단으로 바꿀지 정합니다.",
         ev=CE("nofn27") + [QE(nofn27, "KOR", "27S 기능 없음 모델 한국 발주(pcs)"), QE(nofn27, "CHN", "27S 기능 없음 모델 중국 발주(pcs)"), E(big["ord_kor"], f"{big['code']} 한국 27S 발주(pcs)", "calc.models27"),
                            E(big["ord_chn"], f"{big['code']} 중국 27S 발주(pcs)", "calc.models27"), CELL("Outdoor", "A Line", "ord_vs_demand", "27S 발주 ÷ 필요 물량(배)")]),
    dict(text=f"26S Street × A Line의 판매율은 한국 {f1(CV_('Street','A Line','KOR','st'))}%, 중국 {f1(CV_('Street','A Line','CHN','st'))}%로 가장 높았지만, 27S 발주는 필요 물량의 {sa['ord_vs_demand']}배입니다. "
              f"2027년 4월 27S 판매율에서 이 칸의 모델({nm27('3FSKS0373')}, {nm27('3FSKS9373')})이 지역 평균보다 높으면 28S 리오더를 이 칸부터 늘릴지 정합니다.",
         ev=[CRG("Street", "A Line", "KOR", "st", "26S 판매율"), CRG("Street", "A Line", "CHN", "st", "26S 판매율"), CELL("Street", "A Line", "ord_vs_demand", "27S 발주 ÷ 필요 물량(배)")]),
    dict(text=f"Wellness × H Line의 27S 발주는 필요 물량의 {wh['ord_vs_demand']}배이고, 26S 판매율은 한국 {f1(CV_('Wellness','H Line','KOR','st'))}%였습니다. Wellness × Balloon도 {wb['ord_vs_demand']}배입니다. "
              f"2027년 4월 27S 판매율이 지역 평균보다 낮으면 28S 물량을 줄일지 정합니다.",
         ev=[CELL("Wellness", "H Line", "ord_vs_demand", "27S 발주 ÷ 필요 물량(배)"), CRG("Wellness", "H Line", "KOR", "st", "26S 판매율"), CELL("Wellness", "Balloon", "ord_vs_demand", "27S 발주 ÷ 필요 물량(배)")]),
    dict(text=f"경쟁사 스커트의 {gd['A Line Skirt']['mkt']['경쟁사']}%, RED 게시물의 {gd['A Line Skirt']['mkt']['RED']}%가 A Line Skirt인데 MLB 28S 기본 구성에는 {gd['A Line Skirt']['mlb28']}%뿐입니다. "
              f"그래서 Wellness에 {aw['fit']} 핏 A Line Skirt {aw['n']}개({spec_txt(aw)})를 시험 물량 한국 {n0(aw['trial']['KOR']['total'])}pcs, 중국 {n0(aw['trial']['CHN']['total'])}pcs로, "
              f"Street에 {ast['fit']} 핏 A Line Skirt {ast['n']}개({spec_txt(ast)})를 한국 {n0(ast['trial']['KOR']['total'])}pcs, 중국 {n0(ast['trial']['CHN']['total'])}pcs로 추가할지 정합니다. "
              f"다만 MLB 26S 일반 우븐(면 혼방) 모델의 판매율은 {gm['plain_woven']['sale26']['st']}%였고 Street 참고 모델인 {nm26(ast['ref']['part'])}의 판매율은 {f1(ast['ref']['st'])}%였으므로, 시험 모델에도 기능 원단을 쓸지 함께 봅니다. "
              f"시험 물량은 같은 라이프스타일 26S 모델의 주당 판매에 리드타임 {G['lead_weeks']}주를 곱한 값입니다.",
         ev=[GE(gd["A Line Skirt"]["mkt"]["경쟁사"], "경쟁사 A Line Skirt 비중(%)", "axes.design.A Line Skirt.mkt.경쟁사"), GE(gd["A Line Skirt"]["mkt"]["RED"], "RED A Line Skirt 비중(%)", "axes.design.A Line Skirt.mkt.RED"),
             GE(gd["A Line Skirt"]["mlb28"], "MLB 28S A Line Skirt 비중(%)", "axes.design.A Line Skirt.mlb28"),
             AEV(iw, "n", "Wellness 시장 추가 모델 수"), AEV(iw, "trial.KOR.total", "Wellness 한국 시험 물량(pcs)"), AEV(iw, "trial.CHN.total", "Wellness 중국 시험 물량(pcs)"),
             AEV(ist, "n", "Street 시장 추가 모델 수"), AEV(ist, "trial.KOR.total", "Street 한국 시험 물량(pcs)"), AEV(ist, "trial.CHN.total", "Street 중국 시험 물량(pcs)"),
             GE(gm["plain_woven"]["sale26"]["st"], "MLB 26S plain_woven 판매율(%)", "axes.mat.plain_woven.sale26.st"), AEV(ist, "ref.st", "Street 참고 모델 26S 판매율"),
             E(G["lead_weeks"], "리드타임 주수(임시)", "gap.lead_weeks")]),
    dict(text=f"27S에는 26S에 없던 Flare 모델 {CNT['flare27']}개와 스코트 모델 {CNT['skort27']}개가 있는데, 네이버 '플레어스커트' 검색량은 25S 같은 기간보다 {f1(-NV['플레어스커트'][1]['yoy'])}%, '치마바지'는 {f1(-NV['치마바지'][1]['yoy'])}% 줄었습니다. "
              f"2027년 4월 27S 한국 판매율에서 Flare·스코트 모델이 한국 평균보다 낮으면 28S 한국 물량을 줄일지 정합니다.",
         ev=CE("flare27", "skort27") + [NVE("플레어스커트", "yoy", "전년 대비(%)") | {"abs": True}, NVE("치마바지", "yoy", "전년 대비(%)") | {"abs": True}]),
    dict(text=f"26S 판매 비중이 한국 {f1(MX('KOR','brown')[1]['sale_pct'])}%, 중국 {f1(MX('CHN','brown')[1]['sale_pct'])}%였던 brown은 27S 발주 비중이 한국 {f1(MX('KOR','brown')[1]['ord_pct'])}%, 중국 {f1(MX('CHN','brown')[1]['ord_pct'])}%입니다. "
              f"경쟁사 스커트의 brown 비중은 {MKC['competitors']['all']['dist']['brown']}%, RED 게시물은 {f1(rd['color']['dist']['brown'])}%입니다. 28S에 기존 모델의 brown 컬러를 추가할지 정합니다.",
         ev=[MR("KOR", "brown", "sale_pct", "26S 판매 비중(%)"), MR("CHN", "brown", "sale_pct", "26S 판매 비중(%)"), MR("KOR", "brown", "ord_pct", "27S 발주 비중(%)"), MR("CHN", "brown", "ord_pct", "27S 발주 비중(%)"),
             R("color.market.competitors.all.dist.brown", "경쟁사 brown 비중(%)"), R("market.red.season.color.dist.brown", "RED brown 비중(%)")]),
    dict(text="27S 작업지시서에는 광택·비침·스트레치 칸이 비어 있는(TBA) 모델이 있고, 원사 굵기는 데니어와 면 번수가 섞여 있습니다. 28S 작업지시서에서 이 칸을 26S 라벨과 같은 방식으로 채울지 정합니다.",
         ev=[], nocheck=True),
]
rules = ["라벨값 하나: 해당 26S 모델이 3개 이상이고, 26S 판매율이 같은 지역 평균과 5%p 이상 차이 나며, 입고량 1위 모델을 빼도 같은 쪽이어야 높거나 낮다고 봅니다.",
         "두 해 확인: 같은 라벨값의 25S 마감 모델이 3개 이상이면 25S 마감 판매율도 봅니다. 같은 쪽이면 '확실', 반대쪽이면 '엇갈림'이고, 3개 미만이면 '26S만'입니다. 같은 쪽인지 여부만 보므로, 25S 마감 차이가 1%p 안팎이어도 '확실'이 될 수 있습니다.",
         "조합: 칸 2·3개를 묶습니다. 같은 묶음의 칸끼리는 묶지 않고, 모델 60% 이상이 가진 값도 뺍니다. 해당 모델이 4개 이상이고, 입고량 1위 모델 비중이 70% 미만이며, 지역 평균과 6%p 이상 차이 나야 합니다.",
         "라이프스타일·핏·기장 · 카고·스코트: 라벨 판정 칸이 아니라서 자료 묶음 축 표의 판매율을 읽거나, 팩 스타일 표의 입고와 판매를 상품명으로 묶어 더했습니다.",
         "27S 모델 판정: 27S 발주가 있는 지역만 봅니다. 발주한 모든 지역에서 판매율이 낮은 조합에만 해당하면 제외 후보, 높은 조합·라벨값에만 해당하면 확대 후보, 낮은 단독 값에만 해당하면 유지(판단 보류), 높은 값과 낮은 값을 함께 가지면 근거 없음입니다.",
         "28S 물량: 제외 후보 물량을 같은 지역 확대 후보 모델에 27S 발주 비율대로 나누고 모델마다 27S 발주의 50%까지만 늘립니다. SK는 제외 후보가 없어 27S 발주와 같습니다."]
gaps = [f"조합(칸 2·3개)은 기준을 넘는 것이 전체·중국 {NS} 하나였고 한국은 없었습니다. 이 조합의 25S 마감 판매율은 평균보다 {f1(D_C)}%p 높은 데 그칩니다.",
        "라벨 판정 칸에는 핏·기장이 들어 있지 않아 자료 묶음 축 표의 판매율로 따로 봤고, 26S Long 모델과 H Line 모델은 같은 모델이라 두 결과를 나눌 수 없습니다.",
        "칸 안 사양 비교는 기준을 넘는 결과가 없어, 라이프스타일 × 핏은 큰 전략 물량 표(필요 물량 대비 27S 발주)로 봤습니다.",
        f"27S에 새로 들어간 Flare 모델 {CNT['flare27']}개, Oldmoney 모델 {CNT['om27']}개, Midi·Micro 기장 모델, 광택 Glossy 모델은 26S 판매가 없어 판정 근거가 라벨값 하나뿐이거나 없습니다.",
        "27S 광택·비침·스트레치 칸이 비어 있는(TBA) 모델이 있고, 원사 굵기 칸은 데니어·면 번수·합사 표기가 섞여 있으며, 소재 구성 칸은 같은 소재를 다르게 적은 값이 있습니다.",
        "중국 매장 조사(VOC) 자료에 스커트가 없고, MLB 한국 고객 후기 자료도 없어 무신사 경쟁 상품 후기로 대신했습니다.",
        "인스타·RED 기장 라벨은 상의 기준(엉덩이·허벅지·무릎)이라 스커트 기장 비교에 쓰지 않았고, 기장은 경쟁사 라벨과 무신사 카테고리 비중만 봤습니다.",
        f"티몰 묶음은 계산 파일에 없어 상품 파일에서 직접 셌고, 데님 스커트 {TM_EX}개는 데님 스커트(DS) 페이지에서 보므로 뺐습니다. 티몰 상위 상품의 {f1(TK['가을']['n_pct'])}%는 2026년 가을 신상입니다.",
        "무신사 랭킹은 26S 판매 기간 중 8/6~8/27 4주만 반영됐고, RED 26S 게시물은 8/3~8/31만 있으며, 경쟁사 카탈로그는 지금(2026년 11월) 파는 상품입니다. 리드타임 주수(12주)는 임시값입니다.",
        "컬러 분석의 25S 판매율은 25S 상품의 지금까지 누적 판매율이라, 라벨 분석의 25S 마감 판매율과 기준이 다릅니다."]

head_lines = [
    f"광택 {SM_}의 나일론 스판({NPS}) 스커트 판매율이 26S·25S 마감 두 해 모두 SK 평균보다 높았고 판매율이 낮은 조합에 걸린 27S 모델이 없기 때문에, 27S 발주 모델 {CNT['judged']}개를 모두 28S에 추천합니다.",
    f"· 물량 — 제외 후보가 없어 28S 물량은 한국 {n0(TOTK)}pcs, 중국 {n0(TOTC)}pcs로 27S 발주와 같고, 확대 후보 {CNT['up']}개는 리오더 순서로만 씁니다.",
    f"· 점검 — 기능 없음 모델은 두 해 모두 판매율이 낮았는데 27S에 {CNT['nofn27']}개(한국 {n0(nf_k)}pcs, 중국 {n0(nf_c)}pcs)가 있어 2027년 4월 가장 먼저 확인합니다.",
    f"· 구성 — 26S 판매율이 가장 높았던 Street × A Line의 27S 발주는 필요 물량의 {sa['ord_vs_demand']}배이고, Outdoor × A Line은 {oa['ord_vs_demand']}배입니다.",
    f"· 시장 — 경쟁사·RED에서 가장 많은 A Line Skirt가 MLB 28S 기본 구성에는 {gd['A Line Skirt']['mlb28']}%뿐이라, Wellness·Street에 A Line Skirt를 {aw['n']}개씩 시험 물량으로 추가합니다.",
]
headline = dict(text="\n".join(head_lines),
                ev=CE("judged", "up", "nofn27") + qty_ev + [QE(nofn27, "KOR", "27S 기능 없음 모델 한국 발주(pcs)"), QE(nofn27, "CHN", "27S 기능 없음 모델 중국 발주(pcs)"),
                                                     CELL("Street", "A Line", "ord_vs_demand", "27S 발주 ÷ 필요 물량(배)"), CELL("Outdoor", "A Line", "ord_vs_demand", "27S 발주 ÷ 필요 물량(배)"),
                                                     GE(gd["A Line Skirt"]["mlb28"], "MLB 28S A Line Skirt 비중(%)", "axes.design.A Line Skirt.mlb28"), AEV(iw, "n", "Wellness 시장 추가 모델 수")])

# 라벨값 이름에 든 숫자(160d·40D·95% Nylon·SR-Lv2 등)를 근거 숫자로 붙인다 — 숫자 검사기가 라벨값 이름 속 숫자를 근거 없는 숫자로 보지 않게
LBL_RX = [r"(\d+)[Dd]\b", r"(\d+(?:\.\d+)?)% ?(?:Nylon|Spandex|Polyester|Poly|Cotton)", r"SR-Lv(\d)", r"(\d+)S\b", r"(\d+)/2"]


def add_lbl(b, keys=("text", "saw")):
    if not isinstance(b, dict) or b.get("nocheck"):
        return
    t = " ".join(b.get(k) or "" for k in keys)
    seen = set()
    for rx in LBL_RX:
        for m in re.finditer(rx, t):
            d = m.group(1)
            if d in seen:
                continue
            seen.add(d)
            b.setdefault("ev", []).append({"ref": "calc.own.cols (라벨값 이름)", "value": float(d) if "." in d else int(d), "label": f"라벨값 이름에 든 숫자 — {m.group(0)}"})


for b in [headline, rec_intro, p1_intro, cells_note, p4_intro, p4_qty, *top_new, *singles, *combos, *effects, *color_blocks, *col_rank, *p5,
          *[g[k] for g in rec_groups for k in ("why", "qty")]]:
    add_lbl(b)
for x in p2:
    if not x.get("nocheck"):
        add_lbl(x, ("saw",))

out = dict(stem=STEM, title="SK 28S — 라벨 조합으로 본 26S 판매와 28S 구성", as_of="2026-12-21", top1_label="원단",
           top=top_new, rec=dict(intro=rec_intro, groups=rec_groups), headline=headline, color=color_blocks, col_rank=col_rank,
           p1=dict(intro=p1_intro, method=p1_method, singles=singles, combos=combos, effects=effects, cells_note=cells_note),
           p2=p2, p3=claims, p4=dict(intro=p4_intro, qty=p4_qty), p5=p5, gaps=gaps, rules=rules, counts=CNT,
           decisions_extra=[
               dict(question=f"27S 기능 없음 모델 {CNT['nofn27']}개의 28S 원단을 기능 원단으로 바꿀까?", options=["2027년 4월 27S 판매율을 보고 정합니다", "27S 원단대로 둡니다"],
                    recommend="2027년 4월 27S 판매율을 보고 정합니다", why=p5[0]["text"]),
               dict(question="28S 스커트에 brown 컬러를 추가할까?", options=["기존 모델에 brown 컬러를 추가해 테스트해 봅니다", "넣지 않습니다"],
                    recommend="기존 모델에 brown 컬러를 추가해 테스트해 봅니다", why=p5[5]["text"]),
           ],
           cut_note=dict(text=f"SK에는 28S 추천에서 뺀 27S 모델이 없습니다(제외 후보 {CNT['cut']}개).", ev=CE("cut")))
od = ROOT / "analysis/new"
od.mkdir(parents=True, exist_ok=True)
(od / f"{STEM}.json").write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding="utf-8")
print("ok", CNT, "tmall", len(TMR), "ex", TM_EX, "big", big["code"], "adds", [(a["lifestyle"], a["n"], a["trial"]) for a in ADDS], "nosize", NOSZ)

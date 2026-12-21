"""12/21 FW 새 판 원고 공용 도구 — PT·WP·SK·DP(하의) FW 원고 생성기(ne_write_<IT>_FW.py)가 같이 쓴다.
틀·출력 형식은 scripts/ne_write_DJ.py(FW 시범)와 같다. 이 파일은 숫자를 읽고 근거(ev)를 붙이는 도구와, 품목과 상관없이 같은 모양으로 쓰는 블록
(26F 요약·판정 방법·라벨 칸별 순위·조합·27F RAW 판정·구성·컬러·시장 추가·판정 규칙·자료 빈칸)만 만든다.
품목 사정에 따라 달라지는 문장(헤드라인·맨 위 결론·시장 해석·PART 5 결정·AI 판단 카드 '그래서' 줄)은 품목 생성기가 쓴다.
숫자는 review/new/<IT>_calc.json · 팩(new/r79/override/packs/<IT>.json) · research/ne/gap_<IT>.json 에서만 가져온다(손으로 적은 숫자 없음).
28S 원고(ne_write_PT.py 등)와 28S 출력에는 쓰지 않는다.
"""
import json
import os
import re
import sys
from collections import Counter
from pathlib import Path

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import ne_season

ROOT = Path(__file__).resolve().parents[1]
RN_ = {"ALL": "전체", "KOR": "한국", "CHN": "중국"}
REG = {"ALL": "TTL", "KOR": "KOR", "CHN": "CHN"}
f1 = lambda x: f"{x:.1f}"
n0 = lambda x: f"{round(x):,}"
disp = lambda v: " ".join(w[:1].upper() + w[1:] for w in str(v).replace("_", " ").split())
md = lambda d: f"{int(d[5:7])}/{int(d[8:10])}"
COLN = {"PRDT_WEIGHT": "제품 무게감", "WEAVE": "조직", "RA": "텍스처(Ra)", "SLOT1_NM": "시즌감", "FIT_INFO1": "핏", "LENGTH_NM": "기장", "GU": "광택",
        "FABRIC_BLEND": "혼용", "FUNCTION_G": "기능", "STRECH": "스트레치", "FINISHING_G": "후가공", "FB_BAND": "원단 중량", "YARN_BAND": "원사 굵기",
        "GRAPHIC": "그래픽", "WASHED": "워싱", "DETAIL1": "디테일", "TYPE": "형태", "SLOT2_NM": "세부 조직", "lifestyle": "라이프스타일", "SHEER": "비침",
        "GFX_SIZE": "그래픽 크기", "GRAPHIC_DETAIL": "그래픽 세부", "DENIER_YARN": "원사 굵기", "FB_WEIGHT": "원단 중량", "FINISHING": "후가공", "FIBER_CONTENT": "혼용률"}
# 시장 라벨 화면 표기(밑줄 이름 금지)
MKT_KO = {"여유(세미오버+)": "여유(세미오버 이상)", "레귤러": "레귤러", "슬림": "슬림", "롱(무릎+)": "롱(무릎 아래)", "미드(허벅지)": "미드(허벅지)", "크롭(허리선)": "크롭(허리선)",
          "숏(엉덩이)": "숏(엉덩이)"}
mk_disp = lambda v: MKT_KO.get(v, disp(v))


class Ctx:
    """품목 하나의 자료와 근거 도구."""

    def __init__(self, stem, item_ko):
        self.stem = self.item = stem
        self.item_ko = item_ko
        self.SN = SN = ne_season.get(stem)
        self.S26, self.S25, self.S27, self.PLAN, self.BORD = SN.sales, SN.ly, SN.base, SN.plan, SN.base_ord
        self.WK = f"{int(SN.sales_week[5:7])}/{int(SN.sales_week[8:10])}"
        self.S26A = f"{self.S26}({self.WK} 기준)"
        self.SW = f"{self.S25} 같은 주"
        self.CHK = SN.chk1
        self.C = json.loads((ROOT / f"review/new/{stem}_calc.json").read_text(encoding="utf-8"))
        packs = Path(os.environ["NE_PACKS"]) if os.environ.get("NE_PACKS") else ROOT / "packs"
        self.PK = json.loads((packs / f"{stem}.json").read_text(encoding="utf-8"))
        self.G = json.loads((ROOT / f"research/ne/gap_{stem}.json").read_text(encoding="utf-8"))
        C = self.C
        self.O, self.MK, self.PL, self.M = C["own"], C["market"], C["plan"], C["models27"]
        self.CYL = self.PK["internal"]["styles"]["cy_all"]
        self.CY = {s["part_cd"]: s for s in self.CYL}
        self.MM = {m["code"]: m for m in self.M}
        self.SUMM = self.PK["internal"]["summary"]
        self.AXI = {a["key"]: i for i, a in enumerate(self.PK["internal"]["axes"])}
        S = self.SUMM
        self.st_now = {r: S[REG[r]]["cy"]["st"] for r in REG}
        self.st_sw = {r: S[REG[r]]["ly_same_week"]["st"] for r in REG}
        self.st_cl = {r: S[REG[r]]["ly_close"]["st"] for r in REG}
        self.yoy = {r: S[REG[r]]["sale_yoy_same_week_pct"] for r in REG}
        self.ordq = {r: S[REG[r]]["cy"]["ord"] for r in ("KOR", "CHN")}
        self.now_ev = [self.SE(REG[r], "cy.st", f"{self.S26A} 판매율(%)") for r in REG]
        self.sw_ev = [self.SE(REG[r], "ly_same_week.st", f"{self.SW} 판매율(%)") for r in REG]
        self.cl_ev = [self.SE(REG[r], "ly_close.st", f"{self.S25} 마감 판매율(%)") for r in REG]
        self.yoy_ev = [dict(self.SE(REG[r], "sale_yoy_same_week_pct", f"{self.SW} 대비 판매량 증감(%)"), abs=True) for r in REG]
        self.ord_ev = [self.SE(r, "cy.ord", f"{self.S26} 발주(pcs)") for r in ("KOR", "CHN")]
        # 27F RAW 판정 센 수
        M = self.M
        cnt = Counter(m["verdict"] for m in M)
        ms = lambda v: [m for m in M if m["verdict"] == v]
        self.up_m, self.hold_m, self.nob_m, self.cut_m = ms("확대 후보"), ms("유지(판단 보류)"), ms("근거 없음"), ms("제외 후보")
        self.pre_m = [m for m in M if m["pre"]]
        self.tba_m = [m for m in M if m["lifestyle"] in (None, "TBA")]
        self.mv = self.PL["moves"]
        self.TOTK, self.TOTC = self.mv["KOR"]["total28"], self.mv["CHN"]["total28"]
        self.CNT = {"n27": len(M), "cut": cnt.get("제외 후보", 0), "up": len(self.up_m), "hold": len(self.hold_m), "nob": len(self.nob_m),
                    "none": cnt.get(f"{self.S27} 발주 없음", 0), "pre": len(self.pre_m), "nopre": len(M) - len(self.pre_m),
                    "up_pre": sum(1 for m in self.up_m if m["pre"]), "tba": len(self.tba_m),
                    "shift": cnt.get("지역 재배정", 0), "change": len(self.PL.get("change") or [])}
        self.CNT["judged"] = self.CNT["n27"] - self.CNT["none"]
        self.CNT["rec"] = self.CNT["judged"] - self.CNT["cut"]
        B = self.BORD
        self.CL = {"n27": f"{self.S27} RAW 모델 수", "cut": "제외 후보 모델 수", "up": "확대 후보 모델 수", "hold": "유지(판단 보류) 모델 수", "nob": "근거 없음 모델 수",
                   "none": f"{self.S27} 발주 없는 모델 수", "pre": f"{B}가 있는 모델 수", "nopre": f"{B}가 없는 RAW 모델 수", "up_pre": f"확대 후보 중 {B}가 있는 모델 수",
                   "tba": "라이프스타일 라벨이 TBA인 RAW 모델 수", "shift": "지역 재배정 모델 수", "change": "사양을 바꿀 수 있는 모델 수", "judged": f"판정한 {self.S27} RAW 모델 수", "rec": f"{self.PLAN} 추천 모델 수"}
        self.qty_ev = [self.R("plan.moves.KOR.total27", f"한국 {B}(pcs)"), self.R("plan.moves.CHN.total27", f"중국 {B}(pcs)")]
        self.HAS_PRE = self.CNT["pre"] > 0
        # gap
        self.GA = {k: {r["value"]: r for r in v["rows"]} for k, v in self.G["axes"].items()}
        self.ADDS = self.G["adds"]
        self.add_n = sum(a["n"] for a in self.ADDS)
        tk = lambda a, r: (a["trial"].get(r) or {}).get("total", 0)
        self.trial = {r: sum(tk(a, r) for a in self.ADDS) for r in ("KOR", "CHN")}
        self.tk = tk
        self.mwin = SN.windows.get("musinsa") or ["", ""]
        self.iwin = SN.windows.get("instagram") or ["", ""]

    # ── 근거 도구 ──
    def get(self, path):
        o = self.C
        for k in path.split("."):
            o = o[int(k)] if isinstance(o, list) else o[k]
        return o

    def R(self, path, label):
        return {"ref": "calc." + path, "value": self.get(path), "label": label}

    @staticmethod
    def E(value, label, ref):
        return {"ref": ref, "value": value, "label": label}

    def SE(self, r, path, label):
        o = self.SUMM[r]
        for k in path.split("."):
            o = o[k]
        return self.E(o, f"{RN_[r if r != 'TTL' else 'ALL']} · {label}", f"pack.internal.summary.{r}.{path}")

    def CE(self, *ks):
        return [self.E(self.CNT[k], self.CL[k], "calc.models27 (센 수)") for k in ks]

    def AXR(self, key, val):
        return next(r for r in self.PK["internal"]["axes"][self.AXI[key]]["rows"] if r["value"] == val)

    def AXV(self, key, val, field):
        return self.AXR(key, val)[field]

    def AX(self, key, val, field, label):
        ri = next(i for i, r in enumerate(self.PK["internal"]["axes"][self.AXI[key]]["rows"]) if r["value"] == val)
        return self.E(self.AXV(key, val, field), f"{val} · {label}", f"pack.internal.axes.{self.AXI[key]}.rows.{ri}.{field}")

    def AXE(self, key, val, *fs):
        L = {"cy_st": f"{self.S26A} 판매율", "ly_sw_st": f"{self.SW} 판매율", "cy_n": f"{self.S26} 모델 수", "ny_n": f"{self.S27} RAW 모델 수"}
        return [self.AX(key, val, f, L[f]) for f in fs]

    def rows(self, key):
        return self.PK["internal"]["axes"][self.AXI[key]]["rows"] if key in self.AXI else []

    def combo(self, reg, name):
        for i, f in enumerate(self.O["combos"][reg]):
            if f["name"] == name:
                return i, f
        raise KeyError((reg, name))

    def CR(self, reg, name, field, label):
        i, f = self.combo(reg, name)
        return self.R(f"own.combos.{reg}.{i}.{field}", f"{RN_[reg]} · {name} · {label}")

    def SR(self, col, val, reg, field, label):
        return self.R(f"own.singles.{col}.{val}.{reg}.{field}", f"{self.O['singles'][col][val]['name']} · {RN_[reg]} · {label}")

    def SV(self, col, val, reg, field):
        return self.O["singles"][col][val][reg][field]

    def GM(self, ax, val, src):
        return self.GA[ax][val]["mkt"].get(src)

    def GE(self, ax, val, src, label):
        return self.E(self.GM(ax, val, src), label, f"gap.axes.{ax}.{val}.mkt.{src}")

    def G28(self, ax, val, label):
        return self.E(self.GA[ax][val]["mlb28"], label, f"gap.axes.{ax}.{val}.mlb28")

    def AEV(self, i, path, label):
        o = self.ADDS[i]
        for p in path.split("."):
            o = o[p]
        return self.E(o, label, f"gap.adds.{i}.{path}")

    def nm26(self, code):
        return f"{(self.CY.get(code) or {}).get('prdt_nm', '').strip()}({code})"

    def nm27(self, code):
        return f"{self.MM[code]['name']}({code})"

    @staticmethod
    def down(a, b):
        return "낮습니다" if a < b else ("높습니다" if a > b else "같습니다")

    # ── 품목과 상관없는 블록 ──
    def p1_intro(self, cols_txt):
        O, CNT, S26, S25, S27, SW, S26A = self.O, self.CNT, self.S26, self.S25, self.S27, self.SW, self.S26A
        sn, sw, sc, y = self.st_now, self.st_sw, self.st_cl, self.yoy
        ud = lambda v: "줄었" if v < 0 else "늘었"
        return dict(text=f"{S26A} {self.item_ko}({self.item}) 판매율은 전체 {f1(sn['ALL'])}%, 한국 {f1(sn['KOR'])}%, 중국 {f1(sn['CHN'])}%입니다. "
                         f"{SW} 판매율은 전체 {f1(sw['ALL'])}%, 한국 {f1(sw['KOR'])}%, 중국 {f1(sw['CHN'])}%였고, {S25} 마감 판매율은 전체 {f1(sc['ALL'])}%, 한국 {f1(sc['KOR'])}%, 중국 {f1(sc['CHN'])}%였습니다. "
                         f"{SW}와 비교하면 {S26} 판매량은 전체 {f1(abs(y['ALL']))}% {ud(y['ALL'])}고, 한국은 {f1(abs(y['KOR']))}% {ud(y['KOR'])}고, 중국은 {f1(abs(y['CHN']))}% {ud(y['CHN'])}습니다. "
                         f"{S26} 모델은 {O['n26']}개, {S25} 모델은 {O['n25']}개, {S27} RAW 모델은 {O['n27']}개이고, "
                         + (f"그중 {self.BORD}가 있는 모델은 {CNT['pre']}개입니다. " if self.HAS_PRE else f"{S27} RAW 모델에는 아직 {self.BORD}가 없습니다. ")
                         + f"라벨 판정에는 {cols_txt} {len(O['cols'])}개 칸을 썼고, 라이프스타일·핏 같은 칸은 팩의 칸별 판매율을 {SW}와 나란히 봤습니다.",
                    ev=self.now_ev + self.sw_ev + self.cl_ev + self.yoy_ev + [self.R("own.n26", f"{S26} 모델 수"), self.R("own.n25", f"{S25} 모델 수"), self.R("own.n27", f"{S27} RAW 모델 수"),
                                                                             self.E(len(O["cols"]), "라벨 판정 칸 수", "calc.own.cols")] + self.CE("pre"))

    def p1_method(self):
        S26, S25, S27, SW, B = self.S26, self.S25, self.S27, self.SW, self.BORD
        last = (f"{S27} 모델은 RAW 입력 단계라 {B}가 없는 모델이 많아, 이 모델들은 한국·중국 두 지역 판정을 모두 보고 물량은 정하지 않았습니다." if self.HAS_PRE else
                f"{S27} 모델은 RAW 입력 단계이고 아직 {B}가 없어, 모든 모델을 한국·중국 두 지역 판정으로 보고 물량은 정하지 않았습니다.")
        return dict(text=f"{S26}는 아직 판매 중이라 마감 판매율과 바로 비교하지 않습니다. 라벨값 하나는 {S26} 지금 판매율이 같은 지역 {S26} 평균과 5%p 이상 차이 나고, 해당 모델이 3개 이상이며, 입고량 1위 모델을 빼도 같은 쪽일 때만 높거나 낮다고 판단했습니다. "
                         f"{S25} 마감 판매율도 {S25} 평균과 비교해 같은 쪽이면 '확실', 반대쪽이면 '엇갈림', {S25} 모델이 모자라면 '{S26}만'으로 적었습니다. "
                         f"라이프스타일·핏처럼 팩에 {SW} 판매율이 있는 칸은 {S26} 지금 판매율을 {SW} 판매율과 직접 비교했습니다. " + last,
                    ev=[], nocheck=True)

    def axis_block(self, key, ko, tag=None, top=6, extra=""):
        """팩 축 하나: 26F 모델이 있는 값의 26F 판매율(25F 같은 주) + 27F RAW 모델 수 변화."""
        rs = [r for r in self.rows(key) if r["value"] not in ("TBA", None)]
        cur = sorted([r for r in rs if r.get("cy_n")], key=lambda r: -(r["cy_n"] or 0))[:top]
        if not cur:
            return None
        S26, S27, SW, S26A = self.S26, self.S27, self.SW, self.S26A
        part = lambda r: (f"{r['value']} 모델 {r['cy_n']}개가 {f1(r['cy_st'])}%" + (f"({SW} {f1(r['ly_sw_st'])}%)" if r.get("ly_sw_st") is not None else ""))
        ev = [x for r in cur for x in self.AXE(key, r["value"], *(["cy_n", "cy_st"] + (["ly_sw_st"] if r.get("ly_sw_st") is not None else [])))]
        txt = f"{ko}별 {S26A} 판매율은 " + ", ".join(part(r) for r in cur) + "입니다. "
        ch = sorted([r for r in rs if (r.get("ny_n") or 0) != (r.get("cy_n") or 0)], key=lambda r: -abs((r.get("ny_n") or 0) - (r.get("cy_n") or 0)))[:4]
        ups = [r for r in ch if (r.get("ny_n") or 0) > (r.get("cy_n") or 0)]
        dns = [r for r in ch if (r.get("ny_n") or 0) < (r.get("cy_n") or 0)]
        seg = []
        if ups:
            seg.append(", ".join(f"{r['value']}가 {S26} {r.get('cy_n') or 0}개에서 {r.get('ny_n') or 0}개로" for r in ups) + " 늘었")
        if dns:
            seg.append(", ".join(f"{r['value']}가 {r.get('cy_n') or 0}개에서 {r.get('ny_n') or 0}개로" for r in dns) + " 줄었")
        if seg:
            txt += f"{S27} RAW 모델 수는 " + "고, ".join(seg) + "습니다."
            ev += [x for r in ch for x in self.AXE(key, r["value"], "cy_n", "ny_n")]
        if extra:
            txt += " " + extra[0]
            ev += extra[1]
        return dict(tag=tag or f"{ko} · {SW} 대비", text=txt.strip(), ev=ev)

    def lifestyle_block(self):
        rs = [r for r in self.rows("lifestyle") if r["value"] not in ("TBA", None)]
        S26, SW = self.S26, self.SW
        up = [r["value"] for r in rs if r.get("cy_n") and r.get("ly_sw_st") is not None and r["cy_st"] > r["ly_sw_st"]]
        dn = [r["value"] for r in rs if r.get("cy_n") and r.get("ly_sw_st") is not None and r["cy_st"] < r["ly_sw_st"]]
        add = ""
        if up:
            add = f"{SW}보다 판매율이 높은 라이프스타일은 {'·'.join(up)}이고, " + (f"낮은 라이프스타일은 {'·'.join(dn)}입니다." if dn else "낮은 라이프스타일은 없습니다.")
        elif dn:
            add = f"모든 라이프스타일의 판매율이 {SW}보다 낮습니다."
        b = self.axis_block("lifestyle", "라이프스타일", tag=f"라이프스타일 · {SW} 대비")
        b["text"] = b["text"].replace("입니다. ", "입니다. " + add + " ", 1) if add else b["text"]
        return b, up, dn

    def single_sure(self, col, val, nm=None):
        """calc 단독 값(확실·엇갈림)을 한 블록으로."""
        x = self.O["singles"][col][val]
        nm = nm or f"{COLN.get(col, col)} {x['name']}"
        S26A, S25, S27 = self.S26A, self.S25, self.S27
        segs, ev = [], []
        for r in ("ALL", "KOR", "CHN"):
            y = x.get(r)
            if not y or y.get("verdict") not in ("확실", "엇갈림"):
                continue
            avg = self.O["avg"][r]
            lyavg = self.O["ly_avg"][r]
            same = y["verdict"] == "확실"
            segs.append(f"{RN_[r]} {nm} 모델 {y['n']}개의 판매율은 {S26A} {f1(y['st'])}%로 {RN_[r]} 평균 {f1(avg)}%보다 {'낮았고' if y['dir'] == '낮음' else '높았고'}, "
                        f"{S25} 마감 {f1(y['ly_st'])}%는 {S25} {RN_[r]} 평균 {f1(lyavg)}%보다 {('낮았습니다' if y['dir'] == '낮음' else '높았습니다') if same else ('높았습니다' if y['dir'] == '낮음' else '낮았습니다')}.")
            ev += [self.SR(col, val, r, "n", f"{self.S26} 모델 수"), self.SR(col, val, r, "st", f"{self.S26} 판매율"), self.SR(col, val, r, "ly_st", f"{S25} 마감 판매율"),
                   self.R(f"own.avg.{r}", f"{RN_[r]} {self.S26} 평균 판매율"), self.R(f"own.ly_avg.{r}", f"{RN_[r]} {S25} 마감 평균 판매율")]
        if not segs:
            return None
        segs.append(f"{S27} RAW에는 {nm} 모델이 {x['ny_n']}개 있습니다.")
        ev.append(self.R(f"own.singles.{col}.{val}.ny_n", f"{x['name']} · {S27} RAW 모델 수"))
        vs = {x[r]["verdict"] for r in ("ALL", "KOR", "CHN") if x.get(r) and x[r].get("verdict") in ("확실", "엇갈림")}
        d = next(x[r]["dir"] for r in ("ALL", "KOR", "CHN") if x.get(r) and x[r].get("verdict") in ("확실", "엇갈림"))
        tag = f"{nm} · " + ("두 해 " + d if vs == {"확실"} else f"{self.S26} {d} · {S25} 반대")
        return dict(tag=tag, text=" ".join(segs), ev=ev)

    def combo_blocks(self):
        out = []
        S26A, S25, S27 = self.S26A, self.S25, self.S27
        for reg in ("ALL", "KOR", "CHN"):
            for f in self.O["combos"][reg]:
                nm, avg = f["name"], self.O["avg"][reg]
                hl = "높" if f["dir"] == "높음" else "낮"
                t = f"{RN_[reg]} {nm} 조합 모델 {f['n']}개의 판매율은 {S26A} {f1(f['st'])}%로 {RN_[reg]} 평균 {f1(avg)}%보다 {hl}았습니다. "
                ev = [self.CR(reg, nm, "n", f"{self.S26} 모델 수"), self.CR(reg, nm, "st", f"{self.S26} 판매율"), self.R(f"own.avg.{reg}", f"{RN_[reg]} {self.S26} 평균 판매율")]
                if f["verdict"] == "확실":
                    t += f"{S25} 마감 판매율도 {f1(f['ly_st'])}%로 {S25} {RN_[reg]} 평균 {f1(self.O['ly_avg'][reg])}%보다 {hl}아 두 해 모두 같은 결과입니다. "
                    ev += [self.CR(reg, nm, "ly_st", f"{S25} 마감 판매율"), self.R(f"own.ly_avg.{reg}", f"{RN_[reg]} {S25} 마감 평균 판매율")]
                else:
                    t += f"{S25}에는 같은 조합 모델이 모자라 두 해 확인은 하지 못했습니다. "
                t += f"입고가 가장 많은 모델을 빼도 {f1(f['ex_top_st'])}%입니다. {S27} RAW에는 이 조합 모델이 " + (f"{f['ny_n']}개 있습니다." if f["ny_n"] else "없습니다.")
                ev += [self.CR(reg, nm, "ex_top_st", "입고 1위 뺀 판매율"), self.CR(reg, nm, "ny_n", f"{S27} RAW 모델 수")]
                out.append(dict(tag=f"{RN_[reg]} {f['dir']} · " + ("두 해 확인" if f["verdict"] == "확실" else f"{self.S26}만"), text=t.strip(), ev=ev, _f=f, _reg=reg))
        return out

    def effect_blocks(self, top=2):
        out = []
        cand = sorted([(reg, f) for reg in ("ALL", "KOR", "CHN") for f in self.O["combos"][reg] if f.get("effect") is not None and abs(f["effect"]) >= 5],
                      key=lambda t: -abs(t[1]["effect"]))
        seen = set()
        for reg, f in cand:
            if f["name"] in seen:
                continue
            seen.add(f["name"])
            i, _ = self.combo(reg, f["name"])
            ee = {"ref": f"calc.own.combos.{reg}.{i}.effect", "value": f["effect"], "label": f"{f['name']} · 조합 효과(%p, 음수이면 예상보다 낮음)", "abs": True}
            lo = f["effect"] < 0
            out.append(dict(tag="함께 쓰면 따로 볼 때보다 더 " + ("낮음" if lo else "높음"),
                            text=f"{RN_[reg]} {f['name']} 모델 {f['n']}개의 {self.S26} 판매율 {f1(f['st'])}%는 두 값을 따로 본 차이를 더해 예상한 {f1(f['expect'])}%보다 {f1(abs(f['effect']))}%p {'낮았' if lo else '높았'}습니다. "
                                 + ("두 라벨값이 함께 붙으면 따로 볼 때보다 판매율이 더 떨어졌다는 뜻입니다." if lo else "두 라벨값이 함께 붙으면 따로 볼 때보다 판매율이 더 올랐다는 뜻입니다."),
                            ev=[self.CR(reg, f["name"], "n", f"{self.S26} 모델 수"), self.CR(reg, f["name"], "st", f"{self.S26} 판매율"), self.CR(reg, f["name"], "expect", "단독 값으로 예상한 판매율"), ee]))
            if len(out) >= top:
                break
        return out

    def cells_note(self):
        CELLS = self.O["cells"]
        S26, S27 = self.S26, self.S27
        if not CELLS:
            return dict(text=f"라이프스타일 × 핏 칸 중 {S26} 모델이 판정 기준(모델 수)을 넘는 칸이 없어, 칸 단위 판정은 하지 않았습니다.", ev=[], nocheck=True)
        ks = sorted(CELLS, key=lambda k: -CELLS[k]["st"]["ALL"])
        ev, segs = [], []
        for k in ks[:3]:
            c = CELLS[k]
            segs.append(f"{k} 모델 {c['n']}개의 {S26} 판매율은 전체 {f1(c['st']['ALL'])}%(한국 {f1(c['st']['KOR'])}%, 중국 {f1(c['st']['CHN'])}%)이고 {S27} RAW에는 이 칸 모델이 {c['ny_n']}개 있습니다.")
            ev += [self.E(c["n"], f"{k} · {S26} 모델 수", f"calc.own.cells.{k}.n"), self.E(c["ny_n"], f"{k} · {S27} RAW 모델 수", f"calc.own.cells.{k}.ny_n")] + \
                  [self.E(c["st"][r], f"{k} · {RN_[r]} {S26} 판매율", f"calc.own.cells.{k}.st.{r}") for r in ("ALL", "KOR", "CHN")]
        pre = "라이프스타일 × 핏 칸 중 판정할 만큼 모델이 있는 칸은 " + (f"{len(ks)}개입니다. " if len(ks) > 1 else "하나뿐입니다. ")
        return dict(text=pre + " ".join(segs), ev=ev + [self.E(len(ks), "판정한 라이프스타일 × 핏 칸 수", "calc.own.cells")])

    def col_rank(self, colk):
        out = []
        S26, S25, S27 = self.S26, self.S25, self.S27
        for col, vals in self.O["singles"].items():
            nm = (lambda t, col=col: f"{colk.get(col, col)} 없음" if t == "없음" else t)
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
                ev += [{"ref": f"calc.own.singles.{col}.{v1}.{r}.st", "value": a1["st"], "label": f"{RN_[r]} · {nm(v1)} · {S26} 판매율"},
                       {"ref": f"calc.own.singles.{col}.{v1}.{r}.n", "value": a1["n"], "label": f"{RN_[r]} · {nm(v1)} · {S26} 모델 수"},
                       {"ref": f"calc.own.singles.{col}.{v9}.{r}.st", "value": a9["st"], "label": f"{RN_[r]} · {nm(v9)} · {S26} 판매율"},
                       {"ref": f"calc.own.singles.{col}.{v9}.{r}.n", "value": a9["n"], "label": f"{RN_[r]} · {nm(v9)} · {S26} 모델 수"}]
            if regs:
                out.append(dict(col=col, tag=colk.get(col, col), text=" ".join(regs), ev=ev))
        return out

    def p4(self):
        CNT, B, PLAN, S27, S26, CHK, mv = self.CNT, self.BORD, self.PLAN, self.S27, self.S26, self.CHK, self.mv
        if self.HAS_PRE:
            intro = (f"{S27} RAW 모델 {CNT['n27']}개를 모두 판정했습니다. {B}가 있는 모델 {CNT['pre']}개는 선발주한 지역의 판정을 보고, {B}가 없는 {CNT['nopre']}개는 한국·중국 두 지역 판정을 모두 봤습니다. ")
            ev = self.CE("n27", "pre", "nopre")
        else:
            intro = f"{S27} RAW 모델 {CNT['n27']}개를 모두 판정했습니다. {B}가 있는 모델이 없어 모든 모델을 한국·중국 두 지역 판정으로 봤습니다. "
            ev = self.CE("n27")
        intro += f"확대 후보는 {CNT['up']}개, 유지(판단 보류)는 {CNT['hold']}개, 근거 없음은 {CNT['nob']}개, 제외 후보는 {CNT['cut']}개입니다."
        ev += self.CE("up", "hold", "nob", "cut")
        if self.HAS_PRE:
            pre_pct = {r: (mv[r]["total27"] / self.ordq[r] * 100) if self.ordq[r] else 0 for r in ("KOR", "CHN")}
            qty = (f"{B}는 한국 {n0(mv['KOR']['total27'])}pcs, 중국 {n0(mv['CHN']['total27'])}pcs이고, {S26} 발주(한국 {n0(self.ordq['KOR'])}pcs, 중국 {n0(self.ordq['CHN'])}pcs)의 {f1(pre_pct['KOR'])}%, {f1(pre_pct['CHN'])}%입니다. "
                   + (f"제외 후보가 없어 옮길 물량이 없으므로 {PLAN} 물량은 {B}와 같습니다. " if not CNT["cut"] else "")
                   + f"{B}가 없는 모델의 물량은 {CHK} 판매율을 보고 본발주 때 정합니다. 시장 추가 모델의 시험 물량 상한은 PART 5에 따로 적었습니다.")
            qev = self.qty_ev + self.ord_ev + [self.E(round(pre_pct[r], 1), f"{RN_[r]} {B} ÷ {S26} 발주(%)", f"계산: plan.moves.{r}.total27 ÷ summary.{r}.cy.ord") for r in ("KOR", "CHN")]
        else:
            qty = (f"{S27} RAW 모델에는 아직 {B}가 없어 옮길 물량도, 늘릴 물량도 없습니다. {S26} 발주는 한국 {n0(self.ordq['KOR'])}pcs, 중국 {n0(self.ordq['CHN'])}pcs였습니다. "
                   f"{PLAN} 물량은 이 페이지에서 정하지 않고 {CHK} 판매율을 보고 본발주 때 정합니다. 시장 추가 모델의 시험 물량 상한은 PART 5에 따로 적었습니다.")
            qev = self.ord_ev
        return dict(intro=dict(text=intro, ev=ev), qty=dict(text=qty, ev=qev))

    def rec_groups(self, order=("Wellness", "Sportive", "Street", "Oldmoney", "Outdoor"), titles=None):
        titles = titles or {}
        B, PLAN, S26, SW, CHK = self.BORD, self.PLAN, self.S26, self.SW, self.CHK
        q = lambda ms, r: round(sum(m["ord_kor"] if r == "KOR" else m["ord_chn"] for m in ms))
        reason = lambda m: sorted({x.replace(" · ", " ") for r in ("KOR", "CHN") for k in ("high", "s_high") for x in (m[r].get(k) or [])})
        out = []
        for lsv in order:
            mm = [m for m in self.up_m if m["lifestyle"] == lsv]
            if not mm:
                continue
            rs = sorted({x for m in mm for x in reason(m)})
            lr = self.AXR("lifestyle", lsv) if lsv in [r["value"] for r in self.rows("lifestyle")] else None
            why = f"이 묶음은 {'·'.join(rs)} 결과로 확대 후보가 됐습니다. "
            wev = []
            cb = next((f for f in self.O["combos"]["ALL"] if f.get("dir") == "높음" and f.get("ly_st") is not None and any(f["name"] in x for x in rs)), None)
            if cb:   # 발표본 1쪽이 '두 해 모두 잘 팔린 조합' 근거(.st·.ly_st·.n)를 찾도록 조합 수치를 근거 앞에 둔다
                nm = cb["name"]
                why += f"전체 {nm} 조합 모델 {cb['n']}개의 판매율은 {self.S26A} {f1(cb['st'])}%, {self.S25} 마감 {f1(cb['ly_st'])}%로 두 해 모두 평균보다 높았습니다. "
                wev = [self.CR("ALL", nm, "st", f"{self.S26} 판매율"), self.CR("ALL", nm, "ly_st", f"{self.S25} 마감 판매율"), self.CR("ALL", nm, "n", f"{self.S26} 모델 수")]
            if lr and lr.get("cy_n"):
                why += f"{S26} {lsv} 모델 {lr['cy_n']}개의 판매율은 {f1(lr['cy_st'])}%" + (f"로 {SW} {f1(lr['ly_sw_st'])}%보다 {self.down(lr['cy_st'], lr['ly_sw_st'])}" if lr.get("ly_sw_st") is not None else "입니다")
                why += "." if not why.endswith(".") else ""
                wev += self.AXE("lifestyle", lsv, "cy_n", "cy_st", *(["ly_sw_st"] if lr.get("ly_sw_st") is not None else []))
            npre = sum(1 for m in mm if m["pre"])
            q27 = {r: q(mm, r) for r in ("KOR", "CHN")}
            qev = [self.E(len(mm), "이 묶음의 RAW 모델 수", "calc.models27 (센 수)"), self.E(npre, f"이 묶음 중 {B} 모델 수", "calc.models27 (센 수)"),
                   self.E(len(mm) - npre, f"이 묶음 중 {B}가 없는 모델 수", "calc.models27 (센 수)")] + [self.E(q27[r], f"{RN_[r]} {B} 합계(pcs)", "calc.models27 (합계)") for r in ("KOR", "CHN")]
            if npre:
                qt = (f"RAW 모델 {len(mm)}개 가운데 {npre}개에 {B}가 있고, 한국 {n0(q27['KOR'])}pcs, 중국 {n0(q27['CHN'])}pcs를 그대로 추천합니다. "
                      f"{B}가 없는 {len(mm) - npre}개는 {PLAN} 본발주 후보이고, {CHK} 판매율이 지역 평균보다 높으면 이 묶음부터 본발주에 넣습니다.")
            else:
                qt = f"RAW 모델 {len(mm)}개 모두 {B}가 없어 {PLAN} 본발주 우선 후보로 둡니다."
            ev26 = [s["part_cd"] for s in sorted(self.CYL, key=lambda s: -(s.get("sale") or 0)) if (s.get("labels") or {}).get("lifestyle") == lsv][:6]
            out.append(dict(title=titles.get(lsv, f"{lsv} {self.item_ko}"), region="한국 · 중국", why=dict(text=why.strip(), ev=wev), qty=dict(text=qt, ev=qev),
                            codes=[m["code"] for m in mm], ev26=ev26))
        return out

    def rec_intro(self):
        CNT, B, PLAN, S27, S26 = self.CNT, self.BORD, self.PLAN, self.S27, self.S26
        t = (f"{PLAN}에 추천하는 모델은 {S27} RAW 모델 {CNT['judged']}개에서 제외 후보 {CNT['cut']}개를 뺀 {CNT['rec']}개입니다. 확대 후보 {CNT['up']}개는 라이프스타일로 나눠 {S26} 판매 근거가 맞는 순서로 놓았습니다. "
             + (f"{B}가 있는 확대 후보는 {CNT['up_pre']}개뿐이라, 나머지 확대 후보는 {PLAN} 본발주 때 넣을지 정합니다." if self.HAS_PRE else f"아직 {B}가 없어, 확대 후보는 모두 {PLAN} 본발주 때 넣을지 정합니다."))
        return dict(text=t, ev=self.CE("judged", "cut", "rec", "up") + (self.CE("up_pre") if self.HAS_PRE else []))

    def cut_note(self):
        if self.CNT["cut"]:
            return dict(text=f"제외 후보는 {self.CNT['cut']}개입니다.", ev=self.CE("cut"))
        return dict(text=f"제외 후보는 없습니다. {self.S27} RAW 모델 가운데 판매율이 낮은 조합에만 해당하는 모델이 없어, " + (f"{self.BORD} 물량을 옮기지 않았습니다." if self.HAS_PRE else "뺄 모델이 없습니다."), ev=self.CE("cut"))

    # ── 컬러 ──
    def FR(self, r, fam, field, label):
        return self.R(f"color.region.{r}.fam.{fam}.{field}", f"{RN_[r]} · {fam} · {label}")

    def FV(self, r, fam, field):
        return self.C["color"]["region"][r]["fam"][fam][field]

    def MX(self, r, fam):
        for i, x in enumerate(self.C["color"]["mix27"][r]):
            if x["family"] == fam:
                return i, x
        raise KeyError(fam)

    def MR(self, r, fam, field, label):
        return self.R(f"color.mix27.{r}.{self.MX(r, fam)[0]}.{field}", f"{RN_[r]} · {fam} · {label}")

    def color_blocks(self):
        CO, S26, S25, B, PLAN = self.C["color"], self.S26, self.S25, self.BORD, self.PLAN
        out = []
        sure = {r: [(f, x) for f, x in CO["region"][r]["fam"].items() if x.get("verdict") == "확실"] for r in ("KOR", "CHN")}
        for r in ("KOR", "CHN"):
            for d in ("낮음", "높음"):
                fs = [f for f, x in sure[r] if x["dir"] == d]
                if not fs:
                    continue
                t = (f"{RN_[r]}에서 {'·'.join(fs)} 컬러 단위(스타일 × 컬러)의 {S26} 판매율은 " + ", ".join(f"{f} {f1(self.FV(r, f, 'st'))}%" for f in fs)
                     + f"로 {RN_[r]} 평균 {f1(CO['region'][r]['avg'])}%보다 {'낮았고' if d == '낮음' else '높았고'}, {S25} 상품 누적 판매율도 같은 쪽이었습니다. ")
                ev = [self.FR(r, f, "st", f"{S26} 판매율") for f in fs] + [self.R(f"color.region.{r}.avg", f"{RN_[r]} 컬러 단위 {S26} 평균 판매율")]
                t += f"{S26} {RN_[r]} 판매 비중은 " + ", ".join(f"{f} {f1(self.MX(r, f)[1]['sale_pct'])}%" for f in fs) + "였습니다."
                ev += [self.MR(r, f, "sale_pct", f"{S26} 판매 비중(%)") for f in fs]
                out.append(dict(tag=f"{'·'.join(fs)} · {RN_[r]} 두 해 {d}", text=t, ev=ev))
        bk = {r: self.MX(r, "black")[1] for r in ("KOR", "CHN")} if all(any(x["family"] == "black" for x in CO["mix27"][r]) for r in ("KOR", "CHN")) else None
        if bk:
            t = (f"{S26} 판매 비중은 black이 한국 {f1(bk['KOR']['sale_pct'])}%, 중국 {f1(bk['CHN']['sale_pct'])}%로 가장 컸고, black 컬러 단위 판매율은 한국 {f1(self.FV('KOR', 'black', 'st'))}%, 중국 {f1(self.FV('CHN', 'black', 'st'))}%였습니다. ")
            ev = [self.MR(r, "black", "sale_pct", f"{S26} 판매 비중(%)") for r in ("KOR", "CHN")] + [self.FR(r, "black", "st", f"{S26} 판매율") for r in ("KOR", "CHN")]
            t += (f"{B}에는 컬러 발주가 있어 컬러 비중을 {S26} 판매 비중과 비교할 수 있습니다." if self.HAS_PRE else f"{self.S27} RAW 모델에는 아직 {B}가 없어 {PLAN} 컬러 비중은 비교하지 못했고, 컬러는 본발주 때 정합니다.")
            out.append(dict(tag=f"black · {S26} 판매 비중", text=t, ev=ev))
        return out

    def market_color_block(self, voc_neg=None):
        MKC = self.C["color"]["market"]
        mu = MKC.get("musinsa") or {}
        ig = (MKC.get("insta") or {}).get("season") or {}
        rd = MKC.get("red") or {}
        top3 = lambda d: list((d or {}).get("dist", {}).items())[:3]
        segs, ev = [], []
        if mu.get("dist"):
            segs.append("무신사 랭킹 상품의 컬러 비중은 " + ", ".join(f"{k} {v}%" for k, v in top3(mu)))
            ev += [self.E(v, f"무신사 {k} 비중(%)", f"calc.color.market.musinsa.dist.{k}") for k, v in top3(mu)]
        if ig.get("dist"):
            segs.append("인스타 게시물은 " + ", ".join(f"{k} {v}%" for k, v in top3(ig)))
            ev += [self.E(v, f"인스타 {k} 비중(%)", f"calc.color.market.insta.season.dist.{k}") for k, v in top3(ig)]
        if rd.get("dist"):
            segs.append("RED 게시물은 " + ", ".join(f"{k} {v}%" for k, v in top3(rd)))
            ev += [self.E(v, f"RED {k} 비중(%)", f"calc.color.market.red.dist.{k}") for k, v in top3(rd)]
        if not segs:
            return None
        t = "이고, ".join(segs) + "였습니다."
        if voc_neg:
            t += " " + voc_neg[0]
            ev += voc_neg[1]
        return dict(tag="시장 컬러", text=t, ev=ev)

    # ── 시장 추가(gap adds) ──
    def adds_text(self, design_ko=None):
        design_ko = design_ko or {}
        segs, ev = [], [self.E(self.add_n, "시장 추가 모델 수 합계", "계산: gap adds n 합")]
        for i, a in enumerate(self.ADDS):
            dz = (a.get("spec") or {}).get("design")
            nm = f"{a['lifestyle']} × {a['fit']}" + (f" {design_ko.get(dz, disp(dz))}" if dz else "")
            k, c = self.tk(a, "KOR"), self.tk(a, "CHN")
            qs = []
            if k:
                qs.append(f"한국 {n0(k)}pcs")
                ev.append(self.AEV(i, "trial.KOR.total", f"{a['lifestyle']} 한국 시험 물량 상한(pcs)"))
            if c:
                qs.append(f"중국 {n0(c)}pcs")
                ev.append(self.AEV(i, "trial.CHN.total", f"{a['lifestyle']} 중국 시험 물량 상한(pcs)"))
            segs.append(f"{nm} {a['n']}개는 " + "·".join(qs))
            ev.append(self.AEV(i, "n", f"{a['lifestyle']} 시장 추가 모델 수"))
        return segs, ev

    def rules(self):
        S26, S25, S27, SW, B, PLAN, CHK = self.S26, self.S25, self.S27, self.SW, self.BORD, self.PLAN, self.CHK
        return [f"라벨값 하나: 해당 {S26} 모델이 3개 이상이고, {S26} 지금 판매율이 같은 지역 {S26} 평균과 5%p 이상 차이 나며, 입고량 1위 모델을 빼도 같은 쪽이어야 높거나 낮다고 봅니다.",
                f"두 해 확인: 같은 라벨값의 {S25} 마감 모델이 3개 이상이면 {S25} 마감 판매율을 {S25} 평균과 비교합니다. 같은 쪽이면 '확실', 반대쪽이면 '엇갈림'이고, 3개 미만이면 '{S26}만'입니다.",
                "조합: 칸 2·3개를 묶습니다. 같은 묶음의 칸끼리는 묶지 않고, 모델 60% 이상이 가진 값도 뺍니다. 해당 모델이 4개 이상이고, 입고량 1위 모델 비중이 70% 미만이며, 지역 평균과 6%p 이상 차이 나야 합니다.",
                f"{SW} 비교: 라이프스타일·핏 같은 칸은 팩에 있는 {SW} 판매율과 {S26} 지금 판매율을 직접 비교합니다(스타일 단위 {SW} 값은 없습니다).",
                f"{S27} 모델 판정: {B}가 있으면 선발주한 지역만, 없으면 한국·중국 두 지역을 봅니다. 모든 지역에서 판매율이 낮은 조합에만 해당하면 제외 후보, 높은 조합·라벨값에만 해당하면 확대 후보입니다.",
                f"{PLAN} 물량: 제외 후보의 {B}를 같은 지역 확대 후보에 선발주 비율대로 나누고 모델마다 50%까지만 늘립니다. {B}가 없는 모델의 물량은 정하지 않고 {CHK} 판매율로 본발주 때 정합니다."]

    def gaps_base(self):
        S26, S25, S27, SW, B, WK = self.S26, self.S25, self.S27, self.SW, self.BORD, self.WK
        mu = self.MK.get("musinsa") or {}
        g = [f"{S26}는 시즌 진행 중({WK} 기준)이라 판매율이 마감 때보다 낮고, {S25} 마감 판매율과 직접 비교할 수 없습니다. 스타일 단위 {SW} 판매율이 없어 라벨 판정은 {S25} 마감과 비교했습니다.",
             (f"{S27} 모델은 RAW 입력 단계이고, {B}가 있는 모델은 {self.CNT['pre']}개뿐입니다. 본발주 물량은 아직 없습니다." if self.HAS_PRE else
              f"{S27} 모델은 RAW 입력 단계이고 아직 {B}가 없습니다. 그래서 {self.PLAN} 컬러 구성과 물량은 이 페이지에서 비교하지 못했습니다.")]
        if mu.get("period"):
            g.append(f"무신사 랭킹은 {md(mu['period'][0])}~{md(mu['period'][1])}분이고, 인스타·RED 게시물은 {S26} 판매 시즌 창({md(self.iwin[0])}부터) 안의 게시물입니다.")
        g += [f"리드타임 주수({self.G['lead_weeks']}주)는 임시값이고, 시장 추가 시험 물량은 상한입니다.",
              f"컬러 분석의 {S25} 판매율은 {S25} 상품의 지금까지 누적 판매율이라, 라벨 분석의 {S25} 마감 판매율과 기준이 다릅니다.",
              "경쟁사 카탈로그는 시즌을 나누지 않은 1회 수집분입니다."]
        return g

    def weekly_d(self):
        ds = sorted((ROOT / "review" / "weekly").glob(f"*/{self.item}_weekly.json"))
        if not ds:
            return None
        p = ds[-1]
        for s in json.loads(p.read_text(encoding="utf-8")).get("D") or []:
            m = re.search(r"RAW (\d+) → (\d+)개 \(추가 (\d+) · 삭제 (\d+)\)", s)
            if m:
                a_, b_, ad_, de_ = map(int, m.groups())
                return dict(a=a_, b=b_, add=ad_, **{"del": de_}, dir=p.parent.name, wk=md(p.parent.name))
        return None

    def p5_tail(self):
        """p5 마지막 항목: 라벨 TBA·주간 D 신호·다시 계산."""
        WD = self.weekly_d()
        CNT, S27 = self.CNT, self.S27
        t = ""
        ev = self.CE("n27")
        if CNT["tba"]:
            t += f"{S27} RAW 모델 {CNT['n27']}개 중 {CNT['tba']}개는 라이프스타일 라벨이 아직 TBA라, 라이프스타일 판정과 시장 차이 계산에서 빠졌습니다. "
            ev += self.CE("tba")
        if WD:
            t += f"{WD['wk']} 주간 갱신에서 {S27} RAW 모델은 {WD['a']}개에서 {WD['b']}개로 {WD['add']}개 늘었고 빠진 모델은 {WD['del']}개입니다. "
            ev += [self.E(WD[k], f"주간 D 신호 {k}", f"review/weekly/{WD['dir']}/{self.item}_weekly.json D") for k in ("a", "b", "add", "del")]
        else:
            t += f"{S27} RAW 모델 {CNT['n27']}개는 지난 주간 갱신과 같습니다. "
        t += "주간 갱신에서 RAW 모델이 늘거나 라벨이 채워지거나 선발주가 들어오면 이 페이지의 판정을 다시 계산합니다."
        return dict(text=t, ev=ev)


LBL_RX = [r"Ra-Lv(\d)", r"(\d+)[Dd]\b", r"(\d+)g\b", r"(\d+)~\d+D", r"\d+~(\d+)D", r"C(\d{2,3})\b", r"(\d+) Length", r"(\d+)부\b", r"(\d+)oz\b"]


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
            b.setdefault("ev", []).append({"ref": "calc.own.cols (라벨값 이름)", "value": int(d), "label": f"라벨값 이름에 든 숫자 — {m.group(0)}"})


def finalize(X, out):
    """라벨값 숫자 근거를 붙이고, 숫자 검사(ne_build.check)를 돌린 뒤 analysis/new/<STEM>.json 으로 쓴다."""
    from ne_build import check
    errs = []
    blocks = [("headline", out["headline"])] + [("top", b) for b in out["top"]] + [("rec.intro", out["rec"]["intro"])] + \
             [(f"rec.g{i}", g[k]) for i, g in enumerate(out["rec"]["groups"]) for k in ("why", "qty")]
    blocks += [(f"p1.{k}", out["p1"][k]) for k in ("intro", "method", "cells_note")] + [(f"p1.{g}{i}", b) for g in ("singles", "combos", "effects") for i, b in enumerate(out["p1"][g])]
    blocks += [(f"p4.{k}", out["p4"][k]) for k in ("intro", "qty")] + [(f"color.{i}", b) for i, b in enumerate(out["color"])] + [(f"col_rank.{b['col']}", b) for b in out["col_rank"]]
    blocks += [(f"p5.{i}", b) for i, b in enumerate(out["p5"])] + [("cut_note", out["cut_note"])] + [(f"insight_so.{k}", b) for k, b in out["insight_so"].items()]
    for _, b in blocks:
        add_lbl(b)
    for i, x in enumerate(out["p2"]):
        add_lbl(x, ("saw",))
        blocks.append((f"p2.{i}", dict(text=x["saw"], ev=x["ev"])))
    for w, b in blocks:
        check(b, w, errs)
    for g in ("singles", "combos"):
        for b in out["p1"][g]:
            b.pop("_f", None)
            b.pop("_reg", None)
    if errs:
        print("숫자 검사 실패", len(errs))
        print("\n".join(map(str, errs[:40])))
        raise SystemExit(1)
    od = ROOT / "analysis/new"
    od.mkdir(parents=True, exist_ok=True)
    (od / f"{X.stem}.json").write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding="utf-8")
    print("ok", X.stem, X.CNT, "groups", [(g["title"], len(g["codes"])) for g in out["rec"]["groups"]], "claims", [(c["key"], c["grade"]) for c in out["p3"]])


def grade_claims(claims, p2):
    for cl in claims:
        vs = {c["src"]: c["verdict"].get(cl["key"], "자료 없음") for c in p2}
        same = sum(v == "같음" for v in vs.values())
        diff = sum(v == "다름" for v in vs.values())
        cl["sources"] = vs
        cl["same"], cl["diff"] = same, diff
        cl["grade"] = "확실" if same >= 2 and diff <= 1 else ("엇갈림" if diff > same else "조건부(자사 판매만)")
    return claims

"""12/22 새 판 용품(ACC) 원고 공용 생성기 — ne_write_UBC.py(UBC_28S)·ne_write_UBC_FW.py(UBC FW)가 부른다.
의류 원고 도구(ne_fw_lower.Ctx)의 숫자·근거 도구와 품목 무관 블록(라이프스타일·칸·조합·컬러·칸별 순위)은 그대로 쓰고,
용품에서 달라지는 부분만 여기서 쓴다.
  - 칸 = 라이프스타일 × 핏(볼캡 Fit 라벨 = 크라운 모양·깊이). 의류 핏·기장 축은 쓰지 않는다.
  - 판정 = acc_v2 칸·스타일 등급(지역 가운데값 대비 기간 판매율·재고 주수로 호조·보통·부진).
  - 물량 = 칸 계산식(기간 판매 예상 + 목표 재고 주수 × 시즌 말 4주 평균 판매 − 이어지는 품번 재고), 목표 재고 주수 = 리드타임(모자 12주).
    호조가 아닌 칸에 늘린 모델·이력 없는 칸 모델은 시험 상한(모델당 판매 ÷ 판매 주수 × 리드타임 주수).
  - 제안 3방향 = 호조 상품 새 컬러 · 시장엔 있는데 MLB에 없는 상품 · 호조 상품 업그레이드.
숫자는 review/new/<STEM>_calc.json · 팩 · research/ne/gap_<STEM>.json 에서만 가져온다(손으로 적은 숫자 없음).
"""
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from ne_fw_lower import Ctx, f1, n0, md, finalize, grade_claims, RN_

RG = {"KOR": "한국", "CHN": "중국", "SEA": "동남아 등"}


class Blk:
    """문장과 근거를 같이 만든다: b.p(값, 이름, 경로) 가 화면 글자를 돌려주고 근거에 값을 넣는다."""

    def __init__(self):
        self.ev = []

    def _a(self, v, label, ref, ab=False):
        e = {"ref": ref, "value": v, "label": label}
        if ab:
            e["abs"] = True
        self.ev.append(e)

    def p(self, v, label, ref):          # 소수 한 자리(%·주)
        self._a(v, label, ref)
        return f1(v)

    def q(self, v, label, ref):          # 천 단위(pcs)
        self._a(v, label, ref)
        return n0(v)

    def n(self, v, label, ref):          # 정수(개)
        self._a(v, label, ref)
        return str(int(v))

    def a(self, v, label, ref):          # 증감(부호 뺀 값, 소수 한 자리)
        self._a(v, label, ref, ab=True)
        return f1(abs(v))

    def out(self, text, **kw):
        return dict(text=text, ev=list(self.ev), **kw)


def josa(word, a, b):
    """받침에 따라 조사(이/가, 은/는, 을/를, 과/와). 영어 라벨은 마지막 글자 발음으로 본다(Fit·Cap = 받침)."""
    w = str(word).strip()
    last = w[-1:] if w else ""
    if "가" <= last <= "힣":
        return a if (ord(last) - 0xAC00) % 28 else b
    return a if re.search(r"(t|p|k|m|n|l|ng|D|S|W|N|Q|H)$", w) else b


def fix_josa(s):
    return (s.replace("Fit가 ", "Fit이 ").replace("Fit는 ", "Fit은 ").replace("Fit를 ", "Fit을 ").replace("Fit와 ", "Fit과 ")
             .replace("Cap가 ", "Cap이 ").replace("Cap는 ", "Cap은 ").replace("Cap를 ", "Cap을 "))


class Acc:
    """용품 한 페이지의 자료(의류 Ctx 위에 acc 자료를 얹음)."""

    def __init__(self, stem, item_ko):
        self.X = X = Ctx(stem, item_ko)
        self.SN = X.SN
        self.ko = item_ko
        self.fw = X.SN.fw
        if not self.fw:   # 28S: 26S 는 마감 시즌이라 '같은 주'가 아니라 '마감'으로 부른다
            X.SW = f"{X.S25} 마감"
            X.S26A = f"{X.S26} 마감"
        self.S26, self.S25, self.S27, self.PLAN = X.S26, X.S25, X.S27, X.PLAN
        self.BASE = f"{X.S27} RAW" if self.fw else f"{X.S27} 발주"
        self.ACC = X.PL["acc"]
        self.AL = self.ACC["alloc"]
        self.lead = self.ACC["lead_weeks"]
        self.M = X.M
        self.rows = self.AL["rows"]
        self.ri = {(r["region"], r["lifestyle"], r["cell"]): i for i, r in enumerate(self.rows)}

    # ── 근거 경로 ──
    def AR(self, b, reg, ls, cell, field, label, kind="p"):
        i = self.ri[(reg, ls, cell)]
        v = self.rows[i][field]
        return getattr(b, kind)(v, f"{RG[reg]} · {ls} × {cell} · {label}", f"calc.plan.acc.alloc.rows.{i}.{field}")

    def AT(self, b, key, reg, label, kind="q"):
        v = self.AL[key][reg]
        return getattr(b, kind)(v, f"{RG.get(reg, '전체')} · {label}", f"calc.plan.acc.alloc.{key}.{reg}")

    def med(self, b, reg, field, label):
        v = self.ACC["medians"][reg][field]
        return b.p(v, f"{RG[reg]} · {label}", f"calc.plan.acc.medians.{reg}.{field}")

    def sty(self, code):
        return self.X.CY.get(code) or {}

    def SY(self, b, code, field, label, kind="p"):
        v = self.sty(code).get(field)
        return getattr(b, kind)(v, f"{(self.sty(code).get('prdt_nm') or '').strip()} · {label}", f"pack.internal.styles.cy_all.{code}.{field}")

    # ── 묶음 ──
    def hojo_missing(self):
        """판매 시즌 호조 칸인데 다음 시즌 구성(m)이 0인 칸 — 지역별."""
        out = {}
        for r in self.rows:
            if r["m"] == 0 and r.get("n") and r.get("cls") == "호조":
                out.setdefault((r["lifestyle"], r["cell"]), []).append(r["region"])
        return out

    def missing_any(self):
        out = {}
        for r in self.rows:
            if r["m"] == 0 and r.get("n"):
                out.setdefault((r["lifestyle"], r["cell"]), []).append(r)
        return out

    def top_cell_style(self, ls, cell, n=1):
        ss = [s for s in self.X.CYL if (s.get("labels") or {}).get("lifestyle") == ls and (s.get("labels") or {}).get("FIT_INFO1") == cell]
        return sorted(ss, key=lambda s: -(s.get("sale") or 0))[:n]

    def method(self):
        X, b = self.X, Blk()
        S26 = self.S26
        t = (f"라이프스타일 × 핏(볼캡의 Fit 라벨, 크라운 모양과 깊이) 칸과 스타일마다 '{S26} 모델 주평균 기간 판매(기간 판매 ÷ 판매 주수)'와 '재고 주수(지금 재고 ÷ 최근 4주 평균 판매)'를 "
             f"지역 가운데값과 비교해 호조·보통·부진으로 나눴습니다. 주평균 기간 판매가 가운데값 이상이고 재고 주수가 가운데값 미만이면 호조, 둘 다 반대이면 부진, 나머지는 보통입니다. 리오더가 이어지는 용품은 입고 대비 판매율을 보조 지표로만 봅니다. "
             f"지역 가운데값은 한국 주평균 기간 판매 {self.med(b, 'KOR', 'wk_avg', '모델 주평균 기간 판매 가운데값(pcs)')}pcs·재고 주수 {self.med(b, 'KOR', 'woc', '재고 주수 가운데값(주)')}주, "
             f"중국 주평균 기간 판매 {self.med(b, 'CHN', 'wk_avg', '모델 주평균 기간 판매 가운데값(pcs)')}pcs·재고 주수 {self.med(b, 'CHN', 'woc', '재고 주수 가운데값(주)')}주입니다. "
             f"{self.BASE} 모델은 이어지는 품번이면 그 스타일 등급으로, 새 품번이면 같은 칸 등급으로 판정했습니다. 칸에 판매 시즌 모델이 1개뿐이면 부진 칸이어도 제외 후보로 보지 않았습니다.")
        if self.fw:
            pr = self.ACC.get("progress") or {}
            if pr.get("KOR"):
                t += (f" {S26}는 아직 판매 중이라, 칸 물량의 기간 판매는 전년 같은 주 진도(한국 {b.p(round(pr['KOR']['progress'] * 100, 1), '한국 · 전년 같은 주 진도(%)', 'calc.plan.acc.progress.KOR.progress')}%, "
                      f"중국 {b.p(round(pr['CHN']['progress'] * 100, 1), '중국 · 전년 같은 주 진도(%)', 'calc.plan.acc.progress.CHN.progress')}%)로 나눠 시즌 전체로 늘렸습니다.")
        return b.out(t)

    def qty_block(self):
        """물량 계산식과 지역 합계."""
        b = Blk()
        S26, PLAN = self.S26, self.PLAN
        t = (f"{PLAN} 물량은 라이프스타일 × 핏 칸마다 '{S26} 기간 판매 예상(호조 칸은 품절 손실을 더함) + 목표 재고 주수 × 시즌 말 4주 평균 판매 − {PLAN}에 이어지는 같은 품번의 지금 재고'로 계산했습니다. "
             f"목표 재고 주수는 모자 생산 리드타임과 같은 {b.n(self.lead, '목표 재고 주수 = 모자 리드타임(주)', 'calc.plan.acc.lead_weeks')}주입니다. "
             f"모델을 줄인 보통·부진 칸은 판매 상위 모델 몫만 남기고, 호조 칸은 모델 수가 줄어도 물량을 줄이지 않습니다. "
             f"호조가 아닌 칸에 늘린 모델과 판매 이력이 없는 칸의 모델은 시험 상한(같은 칸, 없으면 같은 라이프스타일 칸의 모델당 판매 ÷ 판매 주수 × 리드타임 주수)까지만 넣었습니다. "
             f"계산 결과는 한국 {self.AT(b, 'total', 'KOR', f'{PLAN} 물량(pcs)')}pcs, 중국 {self.AT(b, 'total', 'CHN', f'{PLAN} 물량(pcs)')}pcs, 동남아 등 {self.AT(b, 'total', 'SEA', f'{PLAN} 물량(pcs)')}pcs, "
             f"합계 {self.AT(b, 'total', 'total', f'{PLAN} 물량 합계(pcs)')}pcs입니다. "
             f"{S26} 시즌 전체 입고 {self.AT(b, 'stor_cy', 'total', f'{S26} 시즌 전체 입고(pcs)')}pcs보다 {self.AT(b, 'vs_stor_pct', 'total', f'{S26} 입고 대비(%)', 'a')}% "
             f"{'적습니다' if self.AL['vs_stor_pct']['total'] < 0 else '많습니다'}. 이 물량은 이니셜과 리오더를 합한 시즌 전체 공급이고, 이니셜만 따로 정한 값이 아닙니다.")
        return b.out(t)

    def init_compare(self):
        """옛 판(이니셜 기준)과의 비교 — 목표 재고 주수·이니셜 물량."""
        b = Blk()
        S26, PLAN = self.S26, self.PLAN
        ini = self.ACC.get("init") or {}
        t = (f"옛 판은 {PLAN} 이니셜만 '{S26} 판매 × 이니셜 ÷ 판매 비율 × 이니셜 대비 판매 속도'로 정했습니다. 같은 방법으로 계산한 이니셜 기준 값은 합계 "
             f"{self.AT(b, 'old_init_rule', 'total', '옛 이니셜 기준(pcs)')}pcs(한국 {self.AT(b, 'old_init_rule', 'KOR', '옛 이니셜 기준(pcs)')}pcs, 중국 {self.AT(b, 'old_init_rule', 'CHN', '옛 이니셜 기준(pcs)')}pcs)이고, "
             f"{S26} 실제 이니셜은 {self.AT(b, 'init_cy', 'total', f'{S26} 실제 이니셜(pcs)')}pcs였습니다.")
        if ini.get("KOR"):
            t += (f" {S26} 한국 공급의 {b.p(ini['KOR']['re_share'], f'한국 · {S26} 리오더 비중(%)', 'calc.plan.acc.init.KOR.re_share')}%가 리오더였고, "
                  f"한국 첫 8주 이니셜 대비 판매는 {b.p(ini['KOR']['sell']['w8'], f'한국 · {S26} 이니셜 대비 첫 8주 판매(%)', 'calc.plan.acc.init.KOR.sell.w8')}%였습니다.")
        t += (f" 새 판은 리오더까지 합한 시즌 전체 공급을 목표 재고 주수 {b.n(self.lead, '목표 재고 주수(주)', 'calc.plan.acc.lead_weeks')}주로 계산하므로, 이니셜 기준 값과 크기가 다릅니다. "
              f"본발주 때 이니셜은 이 시즌 전체 물량 안에서 {S26} 리오더 비중만큼 남겨 두고 정합니다.")
        return b.out(t)

    def rec_groups(self):
        """확대 후보를 칸(라이프스타일 × 핏)으로 묶는다. 이유 = 호조 지역의 칸 판매율·재고 주수와 지역 가운데값, 물량 = 칸 계산식."""
        X, out = self.X, []
        grp = {}
        for m in X.up_m:
            grp.setdefault((m["lifestyle"], m["fit"]), []).append(m)
        for (ls, cell), mm in grp.items():
            b, q = Blk(), Blk()
            segs, regs = [], []
            for r in ("KOR", "CHN"):
                if (r, ls, cell) not in self.ri or self.rows[self.ri[(r, ls, cell)]].get("cls") != "호조":
                    continue
                regs.append(RG[r])
                segs.append(f"{RG[r]}은 판매율 {self.AR(b, r, ls, cell, 'st', '기간 판매율(%)')}%·재고 주수 {self.AR(b, r, ls, cell, 'woc', '재고 주수(주)')}주"
                            f"(가운데값 {self.med(b, r, 'st', '기간 판매율 가운데값(%)')}%·{self.med(b, r, 'woc', '재고 주수 가운데값(주)')}주)")
            why = f"{self.S26} {ls} × {cell} 칸은 " + ", ".join(segs) + "로 호조였기 때문에, 이 칸의 " + f"{self.BASE} 모델 {b.n(len(mm), '묶음 모델 수', 'calc.models27 (센 수)')}개를 확대 후보로 둡니다."
            qs = [f"{RG[r]} {self.AR(q, r, ls, cell, 'vol', f'{self.PLAN} 칸 물량(pcs)', 'q')}pcs" for r in ("KOR", "CHN", "SEA") if (r, ls, cell) in self.ri]
            qt = f"칸 계산식 물량은 " + ", ".join(qs) + "입니다."
            ev26 = [s["part_cd"] for s in self.top_cell_style(ls, cell, 6)]
            out.append(dict(title=f"{ls} × {cell} {self.ko}", region="·".join(regs) or "한국 · 중국", why=b.out(why), qty=q.out(qt), codes=[m["code"] for m in mm], ev26=ev26))
        return out

    def trial_rows(self):
        return [(i, r) for i, r in enumerate(self.rows) if r.get("trial_k")]

    def trial_block(self):
        b = Blk()
        tr = self.trial_rows()
        if not tr:
            return b.out(f"시험 상한을 적용한 칸은 없습니다.")
        segs = []
        for i, r in tr[:6]:
            nm = f"{RG[r['region']]} {r['lifestyle']} × {r['cell']}"
            k = b.n(r["trial_k"], f"{nm} · 시험 모델 수", f"calc.plan.acc.alloc.rows.{i}.trial_k")
            c = b.q(r["trial_cap"], f"{nm} · 시험 상한(모델당 pcs)", f"calc.plan.acc.alloc.rows.{i}.trial_cap")
            segs.append(f"{nm} 시험 모델 {k}개 × 모델당 {c}pcs")
        t = ("호조가 아닌 칸에 늘린 모델과 판매 이력이 없는 칸의 모델은 시험 상한까지만 넣었습니다. " + ", ".join(segs) + "입니다. "
             f"판매 주수는 {b.n(tr[0][1]['trial_weeks'], '판매 주수(주)', f'calc.plan.acc.alloc.rows.{tr[0][0]}.trial_weeks')}주, 리드타임은 {b.n(self.lead, '리드타임(주)', 'calc.plan.acc.lead_weeks')}주입니다. 시즌 중 팔리면 리오더합니다.")
        return b.out(t)

    def signal_adds(self):
        return self.X.G.get("acc_signal") or []

    def rules(self):
        S26, PLAN = self.S26, self.PLAN
        return [
            f"등급: 라이프스타일 × 핏 칸과 스타일마다 {S26} 기간 판매율·재고 주수를 지역 가운데값과 비교합니다. 판매율 가운데값 이상이고 재고 주수 가운데값 이하이면 호조, 둘 다 반대이면 부진, 나머지는 보통입니다.",
            f"모델 판정: 이어지는 품번은 그 스타일 등급, 새 품번은 같은 칸 등급을 봅니다. 모든 판정 지역에서 부진이면 제외 후보, 호조와 부진이 섞이면 지역 재배정, 호조가 있으면 확대 후보, 나머지는 유지(판단 보류), 칸 이력이 없으면 근거 없음입니다.",
            f"물량: 칸 물량 = {S26} 기간 판매 예상(호조 칸은 품절 손실을 더함) + 목표 재고 주수 × 시즌 말 4주 평균 판매 − {PLAN}에 이어지는 같은 품번의 지금 재고. 목표 재고 주수는 리드타임(모자 12주·가방 14주·신발 16주)과 같습니다.",
            "모델 수가 바뀔 때: 보통·부진 칸에서 모델을 줄이면 판매 상위 모델 몫만 남기고, 호조 칸은 줄이지 않습니다. 호조 칸에 늘린 모델은 그 칸 모델당 물량을 더합니다.",
            "시험 상한: 호조가 아닌 칸에 늘린 모델과 판매 이력이 없는 칸의 모델은 같은 칸(없으면 같은 라이프스타일 칸, 그것도 없으면 지역 전체 칸) 모델당 판매 ÷ 판매 주수 × 리드타임 주수까지만 넣습니다.",
            "시장 추가: 시장 라벨(디자인·소재·컬러) 비중이 두 출처 이상에서 MLB보다 10%p 이상 크면 추가 후보, 한 출처에서만 크면 신호로 둡니다. 신호는 참고할 MLB 모델이 있을 때만 시험 상한을 계산합니다.",
            "제안 방향: 호조 상품에 새 컬러를 더하고, 시장에 있는데 MLB 구성에 없는 상품을 시험하고, 호조 상품을 업그레이드합니다. 어느 지역이든 발주된 스타일은 구성된 것으로 봅니다.",
        ]


CONST_RX = [(r"(\d+)위", "순위"), (r"방향 (\d)", "제안 방향 번호"), (r"최근 (\d+)주", "재고 주수 정의(최근 4주 평균)"), (r"시즌 말 (\d+)주", "시즌 말 4주 정의"),
            (r"모델이 (\d)개뿐", "판정 기준(칸 모델 1개)"), (r"방향 (\d)\(", "제안 방향 번호"), (r"(\d+)·\d+위", "순위"),
            (r"[≥<](\d+(?:\.\d+)?)(?:만|cm)", "라벨값 이름에 든 숫자"), (r"(\d+(?:\.\d+)?)~\d+(?:\.\d+)?(?:만|cm)", "라벨값 이름에 든 숫자"),
            (r"\d+(?:\.\d+)?~(\d+(?:\.\d+)?)(?:만|cm)", "라벨값 이름에 든 숫자"), (r"(\d+)패널", "디자인 이름"), (r"(\d+)%를 넘", "시장 신호 기준(10%)"), (r"(\d+)%p 이상", "시장 기준"),
            (r"(\d)개씩", "다시 넣는 모델 수(결정 대안)"), (r"(\d)방향", "제안 방향 수"), (r"상위 (\d+)개", "판매 순위 범위"), (r"아웃도어 경량 (\d)개로", "27S 발주 Outdoor 모델 수(상품명)"), (r"첫 (\d+)주", "소진율 기간 정의"), (r"(\d+)만 원대", "가격대 라벨"), (r"모델 (\d)개를 다시", "다시 넣는 모델 수(결정 대안)"), (r"(\d)개를 다시 넣", "다시 넣는 모델 수(결정 대안)")]


def const_ev(o):
    """순위·방향 번호·라벨 이름 속 숫자처럼 계산 결과가 아닌 숫자에 '정의' 근거를 붙인다(숫자 검사용, 값은 문장 그대로)."""
    if isinstance(o, dict):
        if isinstance(o.get("text"), str) and isinstance(o.get("ev"), list):
            t = o["text"] + " " + (o.get("saw") or "")
            for rx, lb in CONST_RX:
                for m in re.finditer(rx, t):
                    v = float(m.group(1))
                    o["ev"].append({"ref": "정의", "value": int(v) if v.is_integer() else v, "label": f"{lb} — {m.group(0)}"})
        for v in o.values():
            const_ev(v)
    elif isinstance(o, list):
        for x in o:
            const_ev(x)


def run(A, out):
    """공통 마무리: 조사 고침 · 28S '27S RAW' → '27S 발주' · 숫자 검사 · 저장."""
    import json
    s = json.dumps(out, ensure_ascii=False)
    s = fix_josa(s)
    if not A.fw:
        s = s.replace(f"{A.S27} RAW", f"{A.S27} 발주")
    s = s.replace("25S 같은 주", "25S 마감") if not A.fw else s
    out = json.loads(s)
    const_ev(out)
    for x in out["p2"]:   # 시장 블록은 saw 에 숫자가 있다
        if isinstance(x.get("ev"), list):
            t = x.get("saw") or ""
            for rx, lb in CONST_RX:
                for m in re.finditer(rx, t):
                    v = float(m.group(1))
                    x["ev"].append({"ref": "정의", "value": int(v) if v.is_integer() else v, "label": f"{lb} — {m.group(0)}"})
    finalize(A.X, out)

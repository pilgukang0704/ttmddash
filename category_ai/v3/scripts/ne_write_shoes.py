"""12/22 새 판 신발(SHOES) 원고 공용 생성기 — ne_write_CHK.py·RUN·SNK·LNR·SMS(28S)와 ne_write_SNK_FW.py·LNR_FW(FW)가 부른다.
용품 공용 틀 scripts/ne_write_acc.py(Blk·Acc)를 그대로 쓰고, 모자 전용 문장(핏 = 크라운 모양·깊이, 모자 리드타임)만 신발 문장으로 바꾼다.
  - 칸 = 라이프스타일 × 굽 높이(팩 meta.acc_group.order_axis, plan/acc_groups.json SHOES order_axis = FABRIC_BLEND). 의류 핏·기장 축과 볼캡 Fit은 쓰지 않는다.
  - 판정·물량은 ne_calc 의 용품 판정(acc_v2 호조·보통·부진)과 칸 계산식(목표 재고 주수 = 신발 리드타임 16주)을 그대로 쓴다.
  - 제안 3방향 = 호조 상품 새 컬러 · 시장엔 있는데 MLB에 없는 상품 · 호조 상품 업그레이드.
숫자는 review/new/<STEM>_calc.json · 팩 · research/ne/gap_<STEM>.json 에서만 가져온다(손으로 적은 숫자 없음). 문장은 자료 조건에 따라 고른다.
"""
import json
import os
import re
import sys
from collections import Counter, defaultdict

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from ne_write_acc import Acc, Blk, run, RG
from ne_fw_lower import f1, n0, md, grade_claims, disp

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
REGS = ("KOR", "CHN")
COLK = {"FABRIC_BLEND": "굽 높이", "NECK_TYPE": "볼륨", "SOLE": "밑창 소재", "SLOT2_NM": "갑피 소재", "TYPE": "모델 라인", "PRDT_WEIGHT": "무게감",
        "SHEER": "디자인 복잡도", "UPF": "로고 기법", "RA": "텍스처", "GU": "광택", "GRAPHIC": "그래픽", "PRICE_BAND": "가격대", "lifestyle": "라이프스타일"}
SRC_TXT = {"경쟁사": "경쟁사", "인스타": "인스타", "RED": "RED"}


def eul(w):   # 을/를
    w = str(w).strip()
    last = w[-1:]
    if "가" <= last <= "힣":
        return "을" if (ord(last) - 0xAC00) % 28 else "를"
    return "을" if re.search(r"(t|p|k|m|n|l|d|b|g)$", w, re.I) and not re.search(r"(le|re|ue|ee)$", w, re.I) else "를"


def ga(w):    # 이/가
    return "이" if eul(w) == "을" else "가"


def eun(w):   # 은/는
    return "은" if eul(w) == "을" else "는"


def wa(w):    # 과/와
    return "과" if eul(w) == "을" else "와"


class Shoe(Acc):
    """신발 한 페이지(용품 Acc 위에 칸 축 = 굽 높이)."""

    def __init__(self, stem, item_ko, mk_word=None):
        super().__init__(stem, item_ko)
        import scale as _SC
        X = self.X
        self.CAX = _SC.cell_axis(X.PK)
        ag = X.PK["meta"].get("acc_group") or {}
        self.CAXKO = (ag.get("order_axis") or {}).get("name") or COLK.get(self.CAX, self.CAX)
        self.NYS = {s["part_cd"]: s for s in X.PK["internal"]["styles"]["ny_all"]}
        self.mk = mk_word or item_ko
        self.BAS = self.BASE   # '27S 발주' / '27F RAW'
        self.LEADKO = "신발"
        # 12/22 용품 v2: 기간 판매·모델 주평균 기간 판매는 review/new/<STEM>_accp.json(ne_acc_period)에서 읽는다
        _ap = os.path.join(ROOT, "review/new", f"{stem}_accp.json")
        self.AP = json.load(open(_ap, encoding="utf-8")) if os.path.exists(_ap) else None

    # ── 12/22 용품 v2: accp 칸 값(모델 주평균 기간 판매 등) ──
    def acell(self, r, ls, cell):
        if not self.AP or r not in self.AP["regions"]:
            return None
        for o in self.AP["regions"][r]["cells"]:
            if o["lifestyle"] == ls and o["cell"] == cell:
                return o.get("cy") or None
        return None

    def AW(self, b, r, ls, cell, field, label, kind="p"):
        """accp 칸 값. 없으면 None(부르는 쪽이 옛 문장으로 돌아감)."""
        c = self.acell(r, ls, cell)
        if not c or c.get(field) is None:
            return None
        return getattr(b, kind)(c[field], f"{RG[r]} · {ls} × {cell} · {label}", f"accp.regions.{r}.cells[{ls}|{cell}].cy.{field}")

    def AMED(self, b, r, field, label):
        v = ((self.AP or {}).get("regions", {}).get(r) or {}).get("medians", {}).get(field)
        if v is None:
            return None
        return b.p(v, f"{RG[r]} · {label}", f"accp.regions.{r}.medians.{field}")

    def hot_seg(self, b, r, ls, cell, word):
        """칸 판정 근거 조각: 모델 주평균 기간 판매·재고 주수가 앞, 판매율은 괄호 보조."""
        w = self.AW(b, r, ls, cell, "wk_avg", "모델 주평균 기간 판매(pcs)")
        st = self.AR(b, r, ls, cell, "st", "기간 판매율(%, 보조)")
        woc = self.AR(b, r, ls, cell, "woc", "재고 주수(주)")
        if w is None:
            return f"{RG[r]} {ls} × {cell} 칸은 재고 주수 {woc}주로 {word}(판매율 {st}%, 보조)"
        return f"{RG[r]} {ls} × {cell} 칸은 모델 한 주당 기간 판매 {w}pcs·재고 주수 {woc}주로 {word}(판매율 {st}%, 보조)"

    # ── 칸 ──
    def cell_of(self, code):
        s = self.NYS.get(code) or {}
        return (s.get("labels") or {}).get(self.CAX) or "TBA"

    def ls_of(self, code):
        s = self.NYS.get(code) or {}
        return (s.get("labels") or {}).get("lifestyle") or "TBA"

    def top_cell_style(self, ls, cell, n=1):
        ss = [s for s in self.X.CYL if (s.get("labels") or {}).get("lifestyle") == ls and (s.get("labels") or {}).get(self.CAX) == cell]
        return sorted(ss, key=lambda s: -(s.get("sale") or 0))[:n]

    def method(self):
        b = Blk()
        S26, CK = self.S26, self.CAXKO
        t = (f"라이프스타일 × {CK} 칸과 스타일마다 '{S26} 모델 주평균 기간 판매(기간 판매 ÷ 판매 주수)'와 '재고 주수(지금 재고 ÷ 최근 4주 평균 판매)'를 "
             f"지역 가운데값과 비교해 호조·보통·부진으로 나눴습니다. 주평균 기간 판매가 가운데값 이상이고 재고 주수가 가운데값 미만이면 호조, 둘 다 반대이면 부진, 나머지는 보통입니다. 리오더가 이어지는 용품은 입고 대비 판매율을 보조 지표로만 봅니다. "
             f"지역 가운데값은 한국 주평균 기간 판매 {self.med(b, 'KOR', 'wk_avg', '모델 주평균 기간 판매 가운데값(pcs)')}pcs·재고 주수 {self.med(b, 'KOR', 'woc', '재고 주수 가운데값(주)')}주, "
             f"중국 주평균 기간 판매 {self.med(b, 'CHN', 'wk_avg', '모델 주평균 기간 판매 가운데값(pcs)')}pcs·재고 주수 {self.med(b, 'CHN', 'woc', '재고 주수 가운데값(주)')}주입니다. "
             f"{self.BAS} 모델은 이어지는 품번이면 그 스타일 등급으로, 새 품번이면 같은 칸 등급으로 판정했습니다. 칸에 판매 시즌 모델이 1개뿐이면 부진 칸이어도 제외 후보로 보지 않았습니다.")
        if self.fw:
            pr = self.ACC.get("progress") or {}
            if pr.get("KOR") and pr.get("CHN"):
                t += (f" {S26}는 아직 판매 중이라, 칸 물량의 기간 판매는 전년 같은 주 진도(한국 {b.p(round(pr['KOR']['progress'] * 100, 1), '한국 · 전년 같은 주 진도(%)', 'calc.plan.acc.progress.KOR.progress')}%, "
                      f"중국 {b.p(round(pr['CHN']['progress'] * 100, 1), '중국 · 전년 같은 주 진도(%)', 'calc.plan.acc.progress.CHN.progress')}%)로 나눠 시즌 전체로 늘렸습니다.")
        return b.out(t)

    def pool_sentence(self, b):
        """12/22 묶음 규칙 v3 계산식 두 단계(코디네이터 규칙 4)."""
        S26, BAS = self.S26, self.BAS
        pn = self.AL.get("pool_n") or 0
        RF = self.AL.get("region_F") or {}
        t = ("지역 물량은 품목 전체 판매 예상 + 목표 재고 − 이어지는 품번 재고에 호조 칸 품절 손실을 더한 값입니다. "
             "이 물량을 칸 계산값과 품목 모델당 평균 물량의 비중으로 모델에 나눴습니다. ")
        if pn:
            t += (f"라벨이 정해지지 않았거나 같은 칸 판매 이력이 없는 {BAS} 모델 {b.n(pn, '품목 모델당 평균 물량으로 나눈 모델 수', 'calc.plan.acc.alloc.pool_n')}개는 "
                  f"품목 모델당 평균 물량({S26} 품목 판매 모델당 수요)을 비중으로 썼습니다. ")
        neg = [RG[r] for r, g in RF.items() if g.get("t_nonpos")]
        if neg:
            t += f"{'·'.join(neg)}은 이어지는 재고로 수요를 채움이라 호조 칸 품절 손실만 넣었습니다. "
        return t

    def pool_block(self):
        b = Blk()
        RF = self.AL.get("region_F") or {}
        if not RF:
            return b.out("지역 물량 계산 자료가 없습니다.")
        S26 = self.S26
        segs = []
        for r in ("KOR", "CHN", "SEA"):
            g = RF.get(r)
            if not g:
                continue
            ref = f"calc.plan.acc.alloc.region_F.{r}"
            s = (f"{RG[r]}은 품목 전체 계산값 {b.q(g['T'], f'{RG[r]} · 품목 전체 계산값(pcs)', ref + '.T')}pcs"
                 + (f" + 호조 칸 품절 손실 {b.q(g['loss'], f'{RG[r]} · 호조 칸 품절 손실(pcs)', ref + '.loss')}pcs" if g.get("loss") else "")
                 + f" = 지역 물량 {b.q(g['F'], f'{RG[r]} · 지역 물량(pcs)', ref + '.F')}pcs")
            if g.get("k"):
                s += (f", 이 가운데 묶음 모델 {b.n(g['k'], f'{RG[r]} · 묶음 모델 수', ref + '.k')}개 몫은 "
                      f"{b.q(g['vol'], f'{RG[r]} · 묶음 모델 물량(pcs)', ref + '.vol')}pcs")
            if g.get("t_nonpos"):
                s += "(이어지는 재고로 수요를 채움)"
            segs.append(s)
        t = ("지역 물량은 품목 수요에 묶었습니다. " + "; ".join(segs) + "입니다. "
             f"묶음 모델의 비중은 품목 모델당 평균 물량({S26} 품목 판매 모델당 수요)입니다. 시장 추가 모델의 시험 물량은 이 지역 물량 밖에서 따로 더합니다.")
        return b.out(t)

    def qty_block(self):
        b = Blk()
        S26, PLAN, CK = self.S26, self.PLAN, self.CAXKO
        up = self.AL["vs_stor_pct"]["total"] >= 0
        t = (f"{PLAN} 물량은 라이프스타일 × {CK} 칸마다 '{S26} 기간 판매 예상(호조 칸은 품절 손실을 더함) + 목표 재고 주수 × 시즌 말 4주 평균 판매 − {PLAN}에 이어지는 같은 품번의 지금 재고'로 계산했습니다. "
             f"목표 재고 주수는 신발 생산 리드타임과 같은 {b.n(self.lead, '목표 재고 주수 = 신발 리드타임(주)', 'calc.plan.acc.lead_weeks')}주입니다. "
             f"모델을 줄인 보통·부진 칸은 판매 상위 모델 몫만 남기고, 호조 칸은 모델 수가 줄어도 물량을 줄이지 않습니다. "
             f"판정 칸에 늘린 모델은 호조 칸이면 그 칸 모델당 물량을, 그 밖의 칸이면 같은 라이프스타일 칸 모델당 물량의 가운데값을 더했습니다. "
             + self.pool_sentence(b) +
             f"계산 결과는 한국 {self.AT(b, 'total', 'KOR', f'{PLAN} 물량(pcs)')}pcs, 중국 {self.AT(b, 'total', 'CHN', f'{PLAN} 물량(pcs)')}pcs, 동남아 등 {self.AT(b, 'total', 'SEA', f'{PLAN} 물량(pcs)')}pcs, "
             f"합계 {self.AT(b, 'total', 'total', f'{PLAN} 물량 합계(pcs)')}pcs입니다. "
             f"{S26} 시즌 전체 입고 {self.AT(b, 'stor_cy', 'total', f'{S26} 시즌 전체 입고(pcs)')}pcs보다 {self.AT(b, 'vs_stor_pct', 'total', f'{S26} 입고 대비(%)', 'a')}% "
             f"{'많습니다' if up else '적습니다'}. 이 물량은 이니셜과 리오더를 합한 시즌 전체 공급이고, 이니셜만 따로 정한 값이 아닙니다.")
        return b.out(t)

    def rec_groups(self):
        X, out = self.X, []
        grp = {}
        for m in X.up_m:
            grp.setdefault((m["lifestyle"], self.cell_of(m["code"])), []).append(m)
        for (ls, cell), mm in grp.items():
            b, q = Blk(), Blk()
            segs, regs = [], []
            for r in REGS:
                if (r, ls, cell) not in self.ri or self.rows[self.ri[(r, ls, cell)]].get("cls") != "호조":
                    continue
                regs.append(RG[r])
                w = self.AW(b, r, ls, cell, "wk_avg", "모델 주평균 기간 판매(pcs)")
                wm = self.AMED(b, r, "wk_avg", "모델 주평균 기간 판매 가운데값(pcs)")
                st = self.AR(b, r, ls, cell, "st", "기간 판매율(%, 보조)")
                woc = self.AR(b, r, ls, cell, "woc", "재고 주수(주)")
                wocm = self.med(b, r, "woc", "재고 주수 가운데값(주)")
                if w is not None and wm is not None:
                    segs.append(f"{RG[r]}은 모델 한 주당 기간 판매 {w}pcs·재고 주수 {woc}주(가운데값 {wm}pcs·{wocm}주, 판매율 {st}%는 보조)")
                else:
                    segs.append(f"{RG[r]}은 재고 주수 {woc}주(가운데값 {wocm}주, 판매율 {st}%는 보조)")
            if segs:
                why = f"{self.S26} {ls} × {cell} 칸은 " + ", ".join(segs) + f"로 호조였기 때문에, 이 칸의 {self.BAS} 모델 {b.n(len(mm), '묶음 모델 수', 'calc.models27 (센 수)')}개를 확대 후보로 둡니다."
            else:
                why = f"이어지는 품번의 {self.S26} 스타일 등급이 호조였기 때문에, {ls} × {cell} 칸의 {self.BAS} 모델 {b.n(len(mm), '묶음 모델 수', 'calc.models27 (센 수)')}개를 확대 후보로 둡니다."
            qs = [f"{RG[r]} {self.AR(q, r, ls, cell, 'vol', f'{self.PLAN} 칸 물량(pcs)', 'q')}pcs" for r in ("KOR", "CHN", "SEA") if (r, ls, cell) in self.ri]
            qt = "칸 계산식 물량은 " + ", ".join(qs) + "입니다."
            ev26 = [s["part_cd"] for s in self.top_cell_style(ls, cell, 6)]
            out.append(dict(title=f"{ls} × {cell} {self.ko}", region="·".join(regs) or "한국 · 중국", why=b.out(why), qty=q.out(qt), codes=[m["code"] for m in mm], ev26=ev26))
        return out

    def rules(self):
        S26, PLAN, CK = self.S26, self.PLAN, self.CAXKO
        return [
            f"등급: 라이프스타일 × {CK} 칸과 스타일마다 {S26} 모델 주평균 기간 판매(기간 판매 ÷ 판매 주수)·재고 주수를 지역 가운데값과 비교합니다. 주평균 기간 판매가 가운데값 이상이고 재고 주수가 가운데값 미만이면 호조, 둘 다 반대이면 부진, 나머지는 보통입니다. 판매율은 보조 지표로만 적습니다.",
            "모델 판정: 이어지는 품번은 그 스타일 등급, 새 품번은 같은 칸 등급을 봅니다. 모든 판정 지역에서 부진이면 제외 후보, 호조와 부진이 섞이면 지역 재배정, 호조가 있으면 확대 후보, 나머지는 유지(판단 보류), 칸 이력이 없으면 근거 없음입니다.",
            f"물량: 칸 물량 = {S26} 기간 판매 예상(호조 칸은 품절 손실을 더함) + 목표 재고 주수 × 시즌 말 4주 평균 판매 − {PLAN}에 이어지는 같은 품번의 지금 재고. 목표 재고 주수는 리드타임(모자 12주·가방 14주·신발 16주)과 같습니다.",
            "모델 수가 바뀔 때: 보통·부진 칸에서 모델을 줄이면 판매 상위 모델 몫만 남기고, 호조 칸은 줄이지 않습니다. 호조 칸에 늘린 모델은 그 칸 모델당 물량을 더합니다.",
            "지역 물량: 지역마다 '품목 기간 판매 예상 + 리드타임 주수 × 품목 시즌 말 4주 평균 판매 − 이어지는 품번 재고'에 호조 칸 품절 손실을 더한 값입니다(앞의 값이 0 이하이면 이어지는 재고로 수요를 채움, 손실만). 이 물량을 칸 계산값과 품목 모델당 평균 물량(라벨이 정해지지 않았거나 같은 칸 판매 이력이 없는 기준 모델)의 비중으로 나누고, 칸 안에서는 기준 발주 수량 비중으로 나눕니다(RAW는 모델마다 같게).",
            "시험 상한: 시장 추가 모델에만 씁니다. 상한은 같은 칸(없으면 같은 라이프스타일 칸) 모델당 판매 ÷ 판매 주수 × 리드타임 주수입니다.",
            "시장 추가: 시장 라벨(디자인·소재·컬러) 비중이 두 출처 이상에서 MLB보다 10%p 이상 크면 추가 후보, 한 출처에서만 크면 신호로 둡니다. 신호는 참고할 MLB 모델이 있을 때만 시험 상한을 계산합니다.",
            "제안 방향: 호조 상품에 새 컬러를 더하고, 시장에 있는데 MLB 구성에 없는 상품을 시험하고, 호조 상품을 업그레이드합니다. 어느 지역이든 발주된 스타일은 구성된 것으로 봅니다.",
        ]


def _top(d, k=3, skip=("TBA", "other", "plain_woven")):
    return [(a, v) for a, v in (d or {}).items() if a not in skip and v][:k]


def build(stem, item_ko, mk_word=None, extra=None):
    """신발 한 페이지 원고를 만든다. extra = 품목 파일이 덧붙이는 문장·자료 빈칸(dict: gaps·note)."""
    extra = extra or {}
    A = Shoe(stem, item_ko, mk_word)
    X = A.X
    S26, S25, S27, PLAN, SW, S26A = X.S26, X.S25, X.S27, X.PLAN, X.SW, X.S26A
    BAS, CK, ko, fw = A.BAS, A.CAXKO, item_ko, A.fw
    CNT, MK, G, O = X.CNT, X.MK, X.G, X.O
    GA, LEAD, AL, rows = X.GA, A.lead, A.AL, A.rows
    SU = X.SUMM
    sn, scl, ssw = X.st_now, X.st_cl, X.st_sw
    nm = lambda s: (s.get("prdt_nm") or "").strip()
    TOP = sorted(X.CYL, key=lambda s: -(s.get("sale") or 0))
    IN27 = {m["code"] for m in X.M}
    nK = sum(1 for m in X.M if (m["ord_kor"] or 0) > 0)
    nC = sum(1 for m in X.M if (m["ord_chn"] or 0) > 0)
    tbaC = [m for m in X.M if A.cell_of(m["code"]) == "TBA"]
    tbaL = [m for m in X.M if A.ls_of(m["code"]) == "TBA"]
    ls26 = {(s.get("labels") or {}).get("lifestyle") for s in X.CYL}
    newls = sorted({A.ls_of(m["code"]) for m in X.M} - ls26 - {"TBA"})
    trial = A.trial_rows()   # 12/22 기준 모델은 시험 상한을 쓰지 않음(빈 목록) — 묶음 계산(pool)으로 대신
    PN = AL.get("pool_n") or 0
    CO = X.C["color"]["region"]

    def ST(b, s, field, label, kind="p"):
        return getattr(b, kind)(s.get(field), f"{nm(s)} · {label}", f"pack.internal.styles.cy_all.{s['part_cd']}.{field}")

    def SUM(b, r, path, label, kind="p"):
        o = SU[r]
        for k in path.split("."):
            o = o[k]
        return getattr(b, kind)(o, f"{RG.get(r, '전체')} · {label}", f"pack.internal.summary.{r}.{path}")

    def lsc(s):
        L = s.get("labels") or {}
        return f"{L.get('lifestyle') or 'TBA'} × {L.get(A.CAX) or 'TBA'}"

    hl = lambda a, b: "높았" if a > b else "낮았"

    # ── PART 1 자사 판매 ─────────────────────────────────────────────
    b = Blk()
    cyK, cyC = SU["KOR"]["cy"]["st"], SU["CHN"]["cy"]["st"]
    if not fw:
        lyK, lyC = SU["KOR"]["ly_close"]["st"], SU["CHN"]["ly_close"]["st"]
        t = (f"{S26} {ko} 마감 판매율은 전체 {SUM(b, 'TTL', 'cy.st', f'{S26} 마감 판매율(%)')}%, 한국 {SUM(b, 'KOR', 'cy.st', f'{S26} 마감 판매율(%)')}%, 중국 {SUM(b, 'CHN', 'cy.st', f'{S26} 마감 판매율(%)')}%입니다. ")
        if lyK is not None and lyC is not None:
            t += (f"{S25} 마감과 비교하면 한국은 {SUM(b, 'KOR', 'ly_close.st', f'{S25} 마감 판매율(%)')}%보다 {hl(cyK, lyK)}고, "
                  f"중국은 {SUM(b, 'CHN', 'ly_close.st', f'{S25} 마감 판매율(%)')}%보다 {hl(cyC, lyC)}습니다. ")
        t += (f"{S26} 모델은 {b.n(len(X.CYL), f'{S26} 모델 수', 'pack.internal.styles.cy_all (센 수)')}개였고, {S27} 발주는 {b.n(CNT['n27'], f'{S27} 발주 모델 수', 'calc.models27 (센 수)')}개 모델"
              f"(한국 발주 {b.n(nK, f'한국 {S27} 발주 모델 수', 'calc.models27 (센 수)')}개, 중국 발주 {b.n(nC, f'중국 {S27} 발주 모델 수', 'calc.models27 (센 수)')}개)에 "
              f"한국 {b.q(X.mv['KOR']['total27'], f'한국 {S27} 발주(pcs)', 'calc.plan.moves.KOR.total27')}pcs, 중국 {b.q(X.mv['CHN']['total27'], f'중국 {S27} 발주(pcs)', 'calc.plan.moves.CHN.total27')}pcs입니다. "
              f"{S27} 발주는 확정된 결과로 보고, {S26} 판매와 시장 신호로 {PLAN} 가이드를 정합니다.")
    else:
        swT, cyT = SU["TTL"]["ly_same_week"]["st"], SU["TTL"]["cy"]["st"]
        yK, yC = SU["KOR"]["sale_yoy_same_week_pct"], SU["CHN"]["sale_yoy_same_week_pct"]
        t = (f"{S26A} {ko} 판매율은 전체 {SUM(b, 'TTL', 'cy.st', f'{S26A} 판매율(%)')}%, 한국 {SUM(b, 'KOR', 'cy.st', f'{S26A} 판매율(%)')}%, 중국 {SUM(b, 'CHN', 'cy.st', f'{S26A} 판매율(%)')}%로, "
             f"{SW} 전체 {SUM(b, 'TTL', 'ly_same_week.st', f'{SW} 판매율(%)')}%보다 {hl(cyT, swT)}습니다. "
             f"{SW}와 비교하면 판매량은 한국이 {SUM(b, 'KOR', 'sale_yoy_same_week_pct', f'{SW} 대비 판매량 증감(%)', 'a')}% {'늘었고' if yK >= 0 else '줄었고'}, "
             f"중국이 {SUM(b, 'CHN', 'sale_yoy_same_week_pct', f'{SW} 대비 판매량 증감(%)', 'a')}% {'늘었습니다' if yC >= 0 else '줄었습니다'}. "
             f"{S26} 모델은 {b.n(len(X.CYL), f'{S26} 모델 수', 'pack.internal.styles.cy_all (센 수)')}개, {S27} RAW 모델은 {b.n(CNT['n27'], f'{S27} RAW 모델 수', 'calc.models27 (센 수)')}개입니다. ")
        if CNT["pre"]:
            t += f"{S27} 선발주가 있는 RAW 모델은 {b.n(CNT['pre'], f'{S27} 선발주가 있는 모델 수', 'calc.models27 (센 수)')}개입니다."
        else:
            t += f"{S27} RAW 모델은 아직 {S27} 선발주가 없습니다."
    p1_intro = b.out(t)
    p1_method = A.method()
    ls_b, up_ls, dn_ls = X.lifestyle_block()
    cax_b = X.axis_block(A.CAX, CK, tag=f"{CK} · {SW} 대비", top=5)
    # 칸 등급
    b = Blk()
    cnt = A.ACC["counts"]
    t = (f"{S26} 스타일 등급은 한국 호조 {b.n(cnt['KOR']['호조'], '한국 · 호조 스타일 수', 'calc.plan.acc.counts.KOR.호조')}개·보통 {b.n(cnt['KOR']['보통'], '한국 · 보통 스타일 수', 'calc.plan.acc.counts.KOR.보통')}개·부진 {b.n(cnt['KOR']['부진'], '한국 · 부진 스타일 수', 'calc.plan.acc.counts.KOR.부진')}개, "
         f"중국 호조 {b.n(cnt['CHN']['호조'], '중국 · 호조 스타일 수', 'calc.plan.acc.counts.CHN.호조')}개·보통 {b.n(cnt['CHN']['보통'], '중국 · 보통 스타일 수', 'calc.plan.acc.counts.CHN.보통')}개·부진 {b.n(cnt['CHN']['부진'], '중국 · 부진 스타일 수', 'calc.plan.acc.counts.CHN.부진')}개입니다. ")
    segs = []
    for r in REGS:
        hs = sorted([x for x in rows if x["region"] == r and x.get("n") and x.get("cls") == "호조"], key=lambda x: -(x.get("stor_cy") or 0))[:2]
        bs = sorted([x for x in rows if x["region"] == r and x.get("n") and x.get("cls") == "부진"], key=lambda x: -(x.get("stor_cy") or 0))[:1]
        for x in hs:
            segs.append(A.hot_seg(b, r, x["lifestyle"], x["cell"], "호조"))
        for x in bs:
            segs.append(A.hot_seg(b, r, x["lifestyle"], x["cell"], "부진"))
    if segs:
        t += "칸으로 보면 " + ", ".join(segs) + "입니다."
    cells_b = b.out(t.strip(), tag="칸 등급 · 호조·보통·부진")
    b = Blk()
    top4 = TOP[:4]
    cont = [s for s in top4 if s["part_cd"] in IN27]
    t = (f"{S26} 판매 상위 {b.n(len(top4), '판매 상위 모델 수(보여 준 수)', 'pack.internal.styles.cy_all (센 수)')}개는 "
         + ", ".join(f"{nm(s)}({s['part_cd']}, {lsc(s)}, {ST(b, s, 'sale', f'{S26} 판매(pcs)', 'q')}pcs)" for s in top4) + "입니다. ")
    if cont:
        t += f"이 가운데 {b.n(len(cont), f'상위 모델 중 {BAS}에 이어지는 수', 'calc.models27 (센 수)')}개가 같은 품번으로 {BAS}에 이어집니다."
    else:
        t += f"네 모델 모두 같은 품번으로는 {BAS}에 이어지지 않고, {BAS} 모델은 모두 새 품번입니다." if len(top4) == 4 else f"상위 모델은 같은 품번으로 {BAS}에 이어지지 않습니다."
    top_b = b.out(t, tag=f"{S26} 판매 상위 모델")
    singles = [x for x in (ls_b, cax_b, cells_b, top_b) if x]
    ns = 0
    for col, vals in O["singles"].items():
        for v, x in vals.items():
            if ns >= 3:
                break
            if any((x.get(r) or {}).get("verdict") == "확실" for r in ("ALL", "KOR", "CHN")):
                bl = X.single_sure(col, v, nm=f"{COLK.get(col, col)} {x['name']}")
                if bl:
                    singles.append(bl)
                    ns += 1
    combos = X.combo_blocks()
    # 단독 값으로 예상한 판매율이 0% 아래로 나오는 조합(표본이 적은 칸)은 읽는 사람에게 뜻이 없어 문장에서 뺀다(표에는 남음)
    _neg = {f["name"] for reg in ("ALL", "KOR", "CHN") for f in X.O["combos"][reg] if (f.get("expect") is not None and f["expect"] < 0)}
    effects = [e for e in X.effect_blocks() if not any(f" {nm_} 모델 " in e["text"] for nm_ in _neg)]
    # 판매가 있었는데 다음 시즌 모델이 없는 칸
    MISSA = A.missing_any()
    b = Blk()
    segs = []
    hojo_miss = []
    for (ls, cell), rr in MISSA.items():
        if ls in ("TBA", None) or cell in ("TBA", None):
            continue
        sty = A.top_cell_style(ls, cell, 1)
        if not sty:
            continue
        s = sty[0]
        hr = [RG[x["region"]] for x in rr if x.get("cls") == "호조" and x["region"] in REGS]
        if hr:
            hojo_miss.append((ls, cell, hr))
        segs.append(f"{ls} × {cell}({nm(s)} {ST(b, s, 'sale', f'{S26} 판매(pcs)', 'q')}pcs" + (f", {'·'.join(hr)} 호조" if hr else "") + ")")
    if segs:
        t = f"{S26}에 판매가 있었는데 {BAS}에 같은 칸 모델이 없는 칸은 " + ", ".join(segs[:5]) + "입니다. "
        if hojo_miss:
            t += f"이 가운데 호조였던 칸은 {PLAN} 제안 방향 3(호조 상품 업그레이드)의 후보로 PART 5에 계산했습니다."
        else:
            t += f"모두 {S26} 등급이 호조가 아니어서 {PLAN} 물량 계산에는 넣지 않았습니다."
    else:
        t = f"{S26}에 판매가 있었던 칸은 모두 {BAS}에도 같은 칸 모델이 있습니다."
    if tbaC:
        t += (f" {BAS} 모델 {b.n(CNT['n27'], f'{BAS} 모델 수', 'calc.models27 (센 수)')}개 중 {b.n(len(tbaC), f'{CK} 라벨이 TBA인 {BAS} 모델 수', 'pack.internal.styles.ny_all (센 수)')}개는 "
              f"{CK} 라벨이 아직 TBA라 {S26} 칸과 이어 보지 못했고, 물량은 품목 모델당 평균 물량으로 계산했습니다.")
    cells_note = b.out(t.strip())

    # ── PART 2 시장 ──────────────────────────────────────────────────
    tm, mu, ig, rd, br = MK.get("tmall") or {}, MK.get("musinsa") or {}, MK.get("insta") or {}, (MK.get("red") or {}).get("season") or {}, MK.get("brands") or {}
    has_d = "design" in GA
    GM = lambda ax, v, src: (GA.get(ax, {}).get(v) or {}).get("mkt", {}).get(src)
    GEV = lambda b, ax, v, src, lb: b.p(GM(ax, v, src), lb, f"gap.axes.{ax}.{v}.mkt.{src}")
    G28 = lambda b, ax, v, lb: b.p(GA[ax][v]["mlb28"], lb, f"gap.axes.{ax}.{v}.mlb28")

    def mtop(ax, src, k=2, skip=("TBA", "other", "plain_woven")):
        rs = [(v, r["mkt"].get(src) or 0) for v, r in GA.get(ax, {}).items() if v not in skip]
        return [x for x in sorted(rs, key=lambda x: -x[1]) if x[1] > 0][:k]

    def overall_top(ax):
        sc = Counter()
        for v, r in GA.get(ax, {}).items():
            if v in ("TBA", "other", "plain_woven"):
                continue
            ms = [r["mkt"].get(s) or 0 for s in ("경쟁사", "인스타", "RED")]
            sc[v] = sum(ms)
        return sc.most_common(1)[0][0] if sc else None

    TD = overall_top("design") if has_d else None
    TM = overall_top("mat")
    TC = overall_top("color")
    mlb_main_d = max(GA["design"].items(), key=lambda kv: kv[1]["mlb28"])[0] if has_d and any(r["mlb28"] for r in GA["design"].values()) else None

    def vd(ax, val, src):
        tp = mtop(ax, src, 1)
        if not tp:
            return "자료 없음"
        return "같음" if tp[0][0] == val else "다름"

    def verdict(src):
        o = {}
        if TD:
            o["디자인"] = vd("design", TD, src)
        if TM:
            o["소재"] = vd("mat", TM, src)
        if TC:
            o["컬러"] = vd("color", TC, src)
        return o

    p2 = []
    swC = SU["CHN"]["ly_close"]["st"] if not fw else SU["CHN"]["ly_same_week"]["st"]
    ref_lb = f"{S25} 마감" if not fw else SW
    if tm.get("n"):
        b = Blk()
        _ci = ((A.AP or {}).get("regions", {}).get("CHN") or {}).get("item") or {}
        _cs, _cg = (_ci.get("cy") or {}).get("sale"), _ci.get("growth")
        if _cs is not None:   # 12/22 용품 v2: 판매율 대신 중국 기간 판매·전년 같은 기간 증감
            _cmp = (f"MLB {S26} 중국 기간 판매는 {b.q(_cs, f'중국 · {S26} 기간 판매(pcs)', 'accp.regions.CHN.item.cy.sale')}pcs"
                    + (f"로 {S25} 같은 기간보다 {b.a(_cg, f'중국 · {S25} 같은 기간 대비 증감(%)', 'accp.regions.CHN.item.growth')}% {'많습니다' if _cg >= 0 else '적습니다'}." if _cg is not None else f"이고, {S25} 같은 기간 판매는 없습니다."))
        else:
            _cmp = None
        imgs = []
        for k, x in (tm.get("kw") or {}).items():
            for it in x.get("top") or []:
                if it.get("img") and it not in imgs:
                    imgs.append(it)
        imgs = sorted(imgs, key=lambda it: -(it.get("qty") or 0))[:3]
        p2.append(dict(src="티몰", title=f"티몰 {X.SN.acc_ko or ko} 신상 상위 상품의 판매 규모를 MLB 중국 판매와 나란히 봤습니다",
                       saw=f"丰潮 API로 {S26} 판매 기간({md(X.SN.tmall_win[0])}~{md(X.SN.tmall_win[1])}) 티몰 {A.mk} 신상 판매량 상위 상품 {b.n(tm['n'], '티몰 상품 수', 'calc.market.tmall.n')}개(MLB 제외)를 모았습니다. "
                           f"이 상품들의 판매량은 {b.q(tm['qty'], '티몰 판매량(pcs)', 'calc.market.tmall.qty')}pcs, 상품당 {b.q(tm['per_item'], '티몰 상품당 판매량(pcs)', 'calc.market.tmall.per_item')}pcs였습니다. "
                           f"티몰 상품명 키워드 분류(기모·그래픽·Slim 등)는 신발 라벨과 맞지 않아 신발 구성 비교에는 쓰지 않았습니다.",
                       compare=_cmp or (f"MLB {S26} 중국 판매율은 {f1(sn['CHN'])}%로 {ref_lb} {f1(swC)}%보다 {hl(sn['CHN'], swC)}습니다." if swC is not None else
                                f"MLB {S26} 중국 판매율은 {f1(sn['CHN'])}%이고, {ref_lb} 중국 판매율은 자료가 없습니다."),
                       use=f"{PLAN} 중국 구성은 티몰 상품명 대신 경쟁사·RED 라벨과 MLB 중국 칸 등급으로 정합니다.",
                       ev=list(b.ev) + [X.now_ev[2]] + ([X.cl_ev[2] if not fw else X.sw_ev[2]] if swC is not None else []), imgs=imgs, verdict={k: "자료 없음" for k in ("디자인", "소재", "컬러")}))
    if mu.get("n"):
        b = Blk()
        ds = sorted((mu.get("design") or {}).items(), key=lambda kv: -kv[1]["pct"])[:3]
        rv = sorted(mu.get("reviews") or [], key=lambda t: -t["mention_pct"])
        saw = (f"무신사 {A.mk} 랭킹 상품 {b.n(mu['n'], '무신사 랭킹 상품 수', 'calc.market.musinsa.n')}개({md(mu['period'][0])}~{md(mu['period'][1])})")
        if ds:
            saw += "의 디자인은 " + ", ".join(f"{k} {b.p(v['pct'], f'무신사 {k} 비중(%)', f'calc.market.musinsa.design.{k}.pct')}%" for k, v in ds) + "였습니다. "
        else:
            saw += "에는 디자인 라벨이 붙지 않았습니다. "
        if rv and mu.get("n_reviews"):
            low_t = min([x for x in rv if x.get("avg_grade") is not None] or rv, key=lambda t: t.get("avg_grade") or 9)
            saw += (f"후기 {b.q(mu['n_reviews'], '무신사 후기 수', 'calc.market.musinsa.n_reviews')}건 중 {rv[0]['theme']}를 말한 후기가 {b.p(rv[0]['mention_pct'], rv[0]['theme'] + ' 언급 비중(%)', 'calc.market.musinsa.reviews')}%로 가장 많았고, "
                    f"평점이 가장 낮은 주제는 {low_t['theme']}({b.p(low_t['avg_grade'], low_t['theme'] + ' 평균 평점', 'calc.market.musinsa.reviews')}점)이었습니다.")
        small = mu["n"] < 10
        cmp_ = (f"무신사 랭킹 상품이 {mu['n']}개뿐이라 비중은 신호로만 봅니다." if small else
                (f"MLB {BAS} 구성의 {mlb_main_d} 비중은 {f1(GA['design'][mlb_main_d]['mlb28'])}%입니다." if mlb_main_d else f"MLB {BAS} 구성은 디자인 라벨로 나누지 않았습니다."))
        evx = []
        if not small and mlb_main_d:
            evx.append({"ref": f"gap.axes.design.{mlb_main_d}.mlb28", "value": GA["design"][mlb_main_d]["mlb28"], "label": f"MLB {mlb_main_d} 비중(%)"})
        if small:
            evx.append({"ref": "calc.market.musinsa.n", "value": mu["n"], "label": "무신사 랭킹 상품 수"})
        use = (f"{PLAN} 상세 페이지에 후기에서 많이 말한 {rv[0]['theme']} 정보(사이즈 기준·발볼·착화감)를 적습니다." if rv else f"{PLAN} 구성은 경쟁사·인스타·RED 라벨을 함께 보고 정합니다.")
        p2.append(dict(src="무신사", title=(f"무신사 {A.mk} 랭킹은 {ds[0][0]}가 가장 많았고, 후기는 {rv[0]['theme']} 이야기가 가장 많았습니다" if ds and rv else f"무신사 {A.mk} 랭킹 상품과 후기를 봤습니다"),
                       saw=saw.strip(), compare=cmp_, use=use, ev=list(b.ev) + evx,
                       verdict=({k: "자료 없음" for k in ("디자인", "소재", "컬러")} | ({"디자인": ("같음" if ds[0][0] == TD else "다름")} if ds and TD and not small else {}))))
    # 경쟁사
    b = Blk()
    seg = []
    dtop = mtop("design", "경쟁사") if has_d else []
    mtp = mtop("mat", "경쟁사")
    ctp = mtop("color", "경쟁사", 1)
    if dtop:
        seg.append("디자인은 " + ", ".join(f"{v} {GEV(b, 'design', v, '경쟁사', f'경쟁사 {v} 비중(%)')}%" for v, _ in dtop))
    if mtp:
        seg.append("소재는 " + ", ".join(f"{disp(v)} {GEV(b, 'mat', v, '경쟁사', f'경쟁사 {disp(v)} 비중(%)')}%" for v, _ in mtp))
    if ctp:
        seg.append("컬러는 " + ", ".join(f"{v} {GEV(b, 'color', v, '경쟁사', f'경쟁사 {v} 비중(%)')}%" for v, _ in ctp))
    if br.get("n") and seg:
        cm = []
        if dtop:
            cm.append(f"MLB {BAS} 구성의 {dtop[0][0]} 비중은 {G28(b, 'design', dtop[0][0], f'MLB {dtop[0][0]} 비중(%)')}%")
        if mtp:
            cm.append(f"{disp(mtp[0][0])} 소재 비중은 {G28(b, 'mat', mtp[0][0], f'MLB {disp(mtp[0][0])} 비중(%)')}%")
        p2.append(dict(src="경쟁사", title=f"경쟁사 {A.mk}는 " + (f"{dtop[0][0]}·" if dtop else "") + f"{disp(mtp[0][0]) if mtp else ''} 소재가 가장 많았습니다".replace("· 소재", " 소재"),
                       saw=f"경쟁 브랜드 {b.n(br['n_brand'], '경쟁 브랜드 수', 'calc.market.brands.n_brand')}개의 {A.mk} 상품 {b.q(br['n'], '경쟁사 상품 수', 'calc.market.brands.n')}개에서 " + ", ".join(seg) + "였습니다.",
                       compare=(", ".join(cm) + "입니다. " if cm else "") + "경쟁사 카탈로그는 시즌을 나누지 않은 지금 판매 상품입니다.",
                       use=f"두 출처 이상에서 MLB보다 10%p 이상 많은 구성만 {PLAN} 시장 추가 후보로 두고, 한 출처만 넘는 값은 신호로 PART 5 결정에 올립니다.",
                       ev=list(b.ev), verdict=verdict("경쟁사")))
    # 인스타
    if ig.get("season_posts"):
        b = Blk()
        dd = list(((ig.get("design") or {}).get("dist") or {}).items())[:2]
        ct = mtop("color", "인스타", 2)
        saw = f"인스타 {S26} 기간({md(X.iwin[0])}부터) {A.mk} 착장 게시물 {b.n(ig['season_posts'], '인스타 시즌 게시물 수', 'calc.market.insta.season_posts')}건(계정 {b.n(ig['accounts'], '인스타 계정 수', 'calc.market.insta.accounts')}개)에서 "
        if dd:
            saw += "디자인 라벨은 " + ", ".join(f"{k} {b.p(v, f'인스타 {k} 비중(%)', f'calc.market.insta.design.dist.{k}')}%" for k, v in dd) + "였습니다. "
        if ct:
            saw += "컬러는 " + ", ".join(f"{v} {GEV(b, 'color', v, '인스타', f'인스타 {v} 비중(%)')}%" for v, _ in ct) + "였습니다."
        p2.append(dict(src="인스타", title=f"인스타 {A.mk} 착장 게시물은 " + (f"{dd[0][0]}가 가장 많았고, " if dd else "") + (f"컬러는 {ct[0][0]}가 가장 많았습니다" if ct else "컬러 라벨이 적었습니다"),
                       saw=saw.strip(), compare=f"인스타 게시물은 착장 사진이라 판매량이 아니라 노출 비중입니다. MLB {S26} 판매와 같은 시즌 창에서만 셌습니다.",
                       use=f"{PLAN} 컬러·디자인은 인스타와 다른 출처가 같은 쪽일 때만 늘립니다.", ev=list(b.ev), verdict=verdict("인스타")))
    # RED
    if rd.get("posts"):
        b = Blk()
        dd = list(((rd.get("design") or {}).get("dist") or {}).items())[:2]
        cc = list(((rd.get("color") or {}).get("dist") or {}).items())[:2]
        mm = [(k, v) for k, v in ((rd.get("mat") or {}).get("dist") or {}).items()][:1]
        saw = f"샤오홍슈(RED) {S26} 기간 {A.mk} 게시물 {b.n(rd['posts'], 'RED 게시물 수', 'calc.market.red.season.posts')}건(작성자 {b.n(rd['authors'], 'RED 작성자 수', 'calc.market.red.season.authors')}명, {md(rd['period'][0])}~{md(rd['period'][1])})에서 "
        parts = []
        if dd:
            parts.append("디자인은 " + ", ".join(f"{k} {b.p(v, f'RED {k} 비중(%)', f'calc.market.red.season.design.dist.{k}')}%" for k, v in dd))
        if cc:
            parts.append("컬러는 " + ", ".join(f"{k} {b.p(v, f'RED {k} 비중(%)', f'calc.market.red.season.color.dist.{k}')}%" for k, v in cc))
        if mm:
            parts.append("소재는 " + ", ".join(f"{disp(k)} {b.p(v, f'RED {disp(k)} 비중(%)', f'calc.market.red.season.mat.dist.{k}')}%" for k, v in mm))
        saw += ", ".join(parts) + "였습니다."
        few = rd["posts"] < 30
        p2.append(dict(src="RED", title=f"RED {A.mk} 게시물은 " + (f"{dd[0][0]}가 가장 많았고, " if dd else "") + (f"컬러는 {cc[0][0]}가 가장 많았습니다" if cc else "컬러 라벨이 적었습니다"),
                       saw=saw, compare=(f"RED 게시물은 {S26} 판매 기간 중 일부 달에만 모여 있어 수가 적습니다." if few else f"RED 게시물은 중국 착장 노출 비중이라, MLB 중국 판매와 나란히 봅니다."),
                       use=f"중국 {PLAN} 컬러는 MLB 중국 컬러 판매율과 RED 컬러가 같은 쪽일 때만 늘립니다.", ev=list(b.ev), verdict=verdict("RED")))
    cl = []
    if TD:
        mlbd = GA["design"][TD]["mlb28"]
        cl.append(dict(key="디자인", claim=f"시장 {A.mk}는 {TD} 디자인이 가장 많다",
                       own=(f"MLB {BAS} 구성에도 {TD} 모델이 있음" if mlbd else f"MLB {BAS} 구성에는 {TD} 모델이 없음"),
                       action=("두 출처 이상이면 시장 추가, 한 출처면 신호로 결정에 올림")))
    if TM:
        mlbm = GA["mat"][TM]["mlb28"]
        cl.append(dict(key="소재", claim=f"시장 {A.mk}는 {disp(TM)} 소재가 가장 많다", own=(f"MLB {BAS} 구성에도 {disp(TM)} 소재 모델이 있음" if mlbm else f"MLB {BAS} 구성에는 {disp(TM)} 소재 모델이 없음"),
                       action="두 출처 이상에서 MLB보다 10%p 이상 많을 때만 시장 추가로 둠"))
    if TC:
        cfam = {r: (CO[r]["fam"].get(TC) or {}) for r in REGS}
        hi = [RG[r] for r in REGS if cfam[r].get("st") is not None and cfam[r]["st"] > CO[r]["avg"]]
        cl.append(dict(key="컬러", claim=f"시장 {A.mk} 컬러는 {TC}가 가장 많다",
                       own=(f"MLB {S26} {TC} 컬러는 {'·'.join(hi)}에서 지역 평균보다 잘 팔림(판매율 기준)" if hi else f"MLB {S26} {TC} 컬러는 한국·중국 모두 지역 평균보다 잘 팔리지 않음(판매율 기준)"),
                       action=(f"{TC}는 잘 팔린 지역에서만 늘림" if hi else f"{TC}는 늘리지 않고 잘 팔린 컬러를 유지")))
    claims = grade_claims(cl, p2)

    # ── PART 4 구성 · 물량 · 컬러 ─────────────────────────────────────
    b = Blk()
    nob_c = Counter(f"{m['lifestyle'] or 'TBA'} × {A.cell_of(m['code'])}" for m in X.nob_m)
    t = (f"{BAS} 모델 {b.n(CNT['n27'], f'{BAS} 모델 수', 'calc.models27 (센 수)')}개를 모두 판정했습니다. 확대 후보는 {b.n(CNT['up'], '확대 후보 모델 수', 'calc.models27 (센 수)')}개, "
         f"유지(판단 보류)는 {b.n(CNT['hold'], '유지(판단 보류) 모델 수', 'calc.models27 (센 수)')}개, 근거 없음은 {b.n(CNT['nob'], '근거 없음 모델 수', 'calc.models27 (센 수)')}개, 제외 후보는 {b.n(CNT['cut'], '제외 후보 모델 수', 'calc.models27 (센 수)')}개입니다. ")
    if X.nob_m:
        t += f"근거 없음 모델은 {S26}에 같은 칸 모델이 없던 " + "·".join(k for k, _ in nob_c.most_common(4)) + " 칸 모델입니다."
        if tbaL:
            t += f" 이 가운데 {b.n(len(tbaL), '라이프스타일 라벨이 TBA인 모델 수', 'pack.internal.styles.ny_all (센 수)')}개는 라이프스타일 라벨부터 비어 있습니다."
        elif newls:
            t += f" {'·'.join(newls)}는 {S26}에 없던 라이프스타일 라벨이라 {S26} 칸과 이어 보지 못했습니다."
    p4 = dict(intro=b.out(t.strip()), qty=A.qty_block())
    rec_groups = A.rec_groups()
    b = Blk()
    t = f"{PLAN}에 추천하는 모델은 {BAS} 모델 {b.n(CNT['judged'], f'판정한 {BAS} 모델 수', 'calc.models27 (센 수)')}개에서 제외 후보 {b.n(CNT['cut'], '제외 후보 모델 수', 'calc.models27 (센 수)')}개를 뺀 {b.n(CNT['rec'], f'{PLAN} 추천 모델 수', 'calc.models27 (센 수)')}개입니다. "
    if rec_groups:
        t += f"확대 후보 {b.n(CNT['up'], '확대 후보 모델 수', 'calc.models27 (센 수)')}개는 " + "·".join(g["title"].replace(f" {ko}", "") for g in rec_groups) + " 칸 모델입니다."
    else:
        t += f"호조 칸에 든 {BAS} 모델이 없어 확대 후보는 없고, 판매 근거가 생기는 본발주 때 다시 판정합니다."
    rec_intro = b.out(t.strip())
    cut_note = X.cut_note()
    _CC = X.C["color"]   # black 컬러 판매율이 한 지역에만 있으면(RUN 한국 black 판매 없음) ne_fw_lower 의 black 문장 조건에서 그 지역 black을 잠시 뺀다
    _bk_saved = {r: list(_CC["mix27"].get(r) or []) for r in REGS}
    for r in REGS:
        if "black" not in _CC["region"][r]["fam"]:
            _CC["mix27"][r] = [x for x in _CC["mix27"].get(r) or [] if x.get("family") != "black"]
    color_blocks = X.color_blocks()
    for r in REGS:
        _CC["mix27"][r] = _bk_saved[r]
    _mc = X.market_color_block()
    if _mc:
        color_blocks.append(_mc)
    col_rank = X.col_rank(COLK)

    # ── 제안 3방향 · PART 5 결정 ─────────────────────────────────────
    sure = {r: sorted([(f, x) for f, x in CO[r]["fam"].items() if x.get("verdict") == "확실" and x.get("dir") == "높음"], key=lambda t: -t[1]["st"]) for r in REGS}
    hojo_rows = sorted([x for x in rows if x["region"] in REGS and x.get("n") and x.get("cls") == "호조"], key=lambda x: -(x.get("sale_cy") or 0))
    S1 = None
    for x in hojo_rows:
        ts = A.top_cell_style(x["lifestyle"], x["cell"], 1)
        if ts:
            S1, X1 = ts[0], x
            break
    b = Blk()
    if S1:
        hr = sorted({RG[x["region"]] for x in hojo_rows if (x["lifestyle"], x["cell"]) == (X1["lifestyle"], X1["cell"])})
        line = nm(S1).split()[0]
        same_line = [m for m in X.M if (m.get("name") or "").replace(" ", "").startswith(line.replace(" ", ""))]
        r1 = X1["region"]
        _w1 = A.AW(b, r1, X1["lifestyle"], X1["cell"], "wk_avg", "모델 주평균 기간 판매(pcs)")
        _s1 = A.AR(b, r1, X1["lifestyle"], X1["cell"], "st", "기간 판매율(%, 보조)")
        _lead1 = (f"{RG[r1]} 모델 한 주당 기간 판매 {_w1}pcs(판매율 {_s1}%, 보조)" if _w1 is not None else f"{RG[r1]} 재고 주수가 가운데값보다 짧아(판매율 {_s1}%, 보조)")
        t = (f"방향 1(호조 상품 새 컬러): {S26} {X1['lifestyle']} × {X1['cell']} 칸은 {_lead1}로 {'·'.join(hr)} 호조였고, "
             f"이 칸 판매 1위 {nm(S1)}({S1['part_cd']})는 {S26} 판매 {ST(b, S1, 'sale', f'{S26} 판매(pcs)', 'q')}pcs였습니다. ")
        D1 = dict(ls=X1["lifestyle"], cell=X1["cell"], reg=RG[r1], line=line, in27=bool(same_line))
        if same_line:
            t += f"{BAS}에는 같은 라인({line}) 모델이 {b.n(len(same_line), f'{BAS} 같은 라인 모델 수', 'calc.models27 (상품명 센 수)')}개 있어, {PLAN}에는 이 라인 모델에 새 컬러를 더합니다. "
        else:
            t += f"{BAS}에는 같은 라인({line}) 모델이 없어, {PLAN}에 이 라인을 다시 넣을 때 새 컬러로 넣습니다. "
    else:
        D1 = None
        t = f"방향 1(호조 상품 새 컬러): {S26}에 호조인 칸이 없어, 새 컬러는 지역 평균보다 잘 팔린 컬러 안에서만 더합니다. "
    cs = []
    for r in REGS:
        for f, x in sure[r][:2]:
            cs.append(f"{RG[r]} {f}(판매율 {b.p(x['st'], f'{RG[r]} · {f} 컬러 판매율(%)', f'calc.color.region.{r}.fam.{f}.st')}%)")
    if cs:
        t += f"컬러는 {S26}·{S25} 두 해 모두 지역 평균보다 잘 팔린 " + "·".join(cs) + "입니다."
    else:
        t += f"{S26}·{S25} 두 해 모두 지역 평균보다 잘 팔린 컬러는 없어, 컬러는 {S26} 컬러별 기간 판매를 보고 본발주 때 정합니다."
    d1 = b.out(t)
    # 방향 2 — 시장 추가·신호
    b = Blk()
    ADDS = X.ADDS
    sigs = A.signal_adds()
    ADD_INFO = []
    segs = []
    for i, a in enumerate(ADDS):
        spec = " · ".join(disp(v) for v in (a.get("spec") or {}).values())
        tr = a.get("trial") or {}
        q = []
        for r in REGS:
            if (tr.get(r) or {}).get("total"):
                q.append(f"{RG[r]} {b.q(tr[r]['total'], f'시장 추가 시험 상한 · {RG[r]}(pcs)', f'gap.adds.{i}.trial.{r}.total')}pcs")
        gg = sorted(enumerate(a.get("gaps") or []), key=lambda t_: -t_[1]["gap"])
        gtx = ""
        if gg:
            j, g0 = gg[0]
            gv = disp(g0["value"]) if g0["axis"] == "mat" else g0["value"]
            gtx = (f", 경쟁사 같은 라이프스타일 상품의 {gv} 비중 {b.p(g0['mkt'], f'경쟁사 {gv} 비중(%)', f'gap.adds.{i}.gaps.{j}.mkt')}%"
                   f"·MLB {b.p(g0['mlb28'], f'MLB {gv} 비중(%)', f'gap.adds.{i}.gaps.{j}.mlb28')}%")
            ADD_INFO.append(dict(ls=a["lifestyle"], cell=a["fit"], spec=spec, val=gv))
        segs.append(f"{a['lifestyle']} × {a['fit']} {spec} 모델 {b.n(a['n'], '시장 추가 모델 수', f'gap.adds.{i}.n')}개(" + (("시험 상한 " + ", ".join(q)) if q else "시험 상한 없음") + gtx + ")")
    if segs:
        t = f"방향 2(시장에 있는데 MLB에 없는 상품): 두 출처 이상에서 시장 비중이 MLB {BAS}보다 10%p 이상 큰 구성은 " + ", ".join(segs) + "입니다. "
    else:
        t = f"방향 2(시장에 있는데 MLB에 없는 상품): 두 출처 이상에서 시장 비중이 MLB {BAS}보다 10%p 이상 큰 구성은 없습니다. "
    sg = []
    for i, s in enumerate(sigs):
        v = disp(s["value"]) if s["axis"] == "mat" else s["value"]
        sr_ = s["src"]
        x = f"{v}({sr_} {b.p(s['mkt'], f'{sr_} {v} 비중(%)', f'gap.acc_signal.{i}.mkt')}%)"
        if s.get("ref") and (s.get("trial") or {}).get("KOR", {}).get("total") is not None:
            x += f", 참고 모델 {s['ref']['name']}({s['ref']['part']}) 기준 시험 상한 한국 {b.q(s['trial']['KOR']['total'], f'{v} 시험 상한 · 한국(pcs)', f'gap.acc_signal.{i}.trial.KOR.total')}pcs"
            if (s["trial"].get("CHN") or {}).get("total") is not None:
                x += f"·중국 {b.q(s['trial']['CHN']['total'], f'{v} 시험 상한 · 중국(pcs)', f'gap.acc_signal.{i}.trial.CHN.total')}pcs"
        sg.append(x)
    if sg:
        t += "한 출처에서만 10%를 넘은 신호는 " + "; ".join(sg[:4]) + "입니다. 참고할 MLB 모델이 없는 신호는 물량 없이 후보로만 둡니다."
    d2 = b.out(t.strip())
    # 방향 3 — 호조 상품 업그레이드
    b = Blk()
    PROP = A.ACC.get("prop") or []
    pi = {(p["region"], p["lifestyle"], p["cell"]): i for i, p in enumerate(PROP)}
    seg = []
    for ls, cell, hr in hojo_miss:
        for r in REGS:
            if (r, ls, cell) in pi and RG[r] in hr:
                i = pi[(r, ls, cell)]
                seg.append(f"{RG[r]} {ls} × {cell} {b.q(PROP[i]['vol'], f'{RG[r]} · {ls} × {cell} · 모델 1개 다시 넣을 때 칸 물량(pcs)', f'calc.plan.acc.prop.{i}.vol')}pcs")
    if seg:
        t = (f"방향 3(호조 상품 업그레이드): {S26} 호조 칸인데 {BAS}에 같은 칸 모델이 없는 칸이 {b.n(len(hojo_miss), '호조인데 기준 구성에 없는 칸 수', 'calc.plan.acc.alloc.rows (센 수)')}개입니다. "
             f"이 칸의 {S26} 호조 모델에 갑피 소재·밑창을 바꾼 업그레이드 모델을 1개씩 다시 넣으면, 같은 계산식으로 칸 물량은 " + ", ".join(seg) + "입니다.")
    elif X.up_m:
        t = (f"방향 3(호조 상품 업그레이드): 확대 후보 {b.n(len(X.up_m), '확대 후보 모델 수', 'calc.models27 (센 수)')}개는 {S26} 호조 칸 모델입니다. "
             f"이 모델에는 {PLAN} 본발주 때 {S27} 기간 판매를 보고 갑피 소재·밑창을 바꾼 업그레이드 컬러웨이를 더할지 정합니다.")
    else:
        t = (f"방향 3(호조 상품 업그레이드): {BAS}에 호조 칸 모델이 없어 업그레이드할 대상이 아직 없습니다. "
             f"{S26} 호조 칸 모델의 다음 버전은 {BAS} 라벨이 채워진 뒤 본발주 때 정합니다.")
    d3 = b.out(t)
    # 지역 물량
    b = Blk()
    vK, vC = AL["vs_stor_pct"]["KOR"], AL["vs_stor_pct"]["CHN"]
    carryK = sum((x.get("carry_stock") or 0) for x in rows if x["region"] == "KOR")
    def _rv(b, reg, more, less, none):   # 12/22 신발: 26S 입고가 없으면(입고 대비 값 없음) 비교를 빼고 '입고 없음'으로
        _rn = {"KOR": "한국", "CHN": "중국"}[reg]
        _q = A.AT(b, 'total', reg, f'{PLAN} 물량(pcs)')
        _v = AL["vs_stor_pct"][reg]
        if _v is None:
            return f"{_q}pcs{none}({S26} {_rn} 입고 없음)"
        return f"{_q}pcs로 {S26} {_rn} 입고보다 {A.AT(b, 'vs_stor_pct', reg, f'{S26} 입고 대비(%)', 'a')}% {more if _v >= 0 else less}"
    t = (f"{PLAN} 물량 계산 결과는 한국 {_rv(b, 'KOR', '많고', '적고', '이고')}, "
         f"중국 {_rv(b, 'CHN', '많습니다', '적습니다', '입니다')}. ")
    vK, vC = (vK if vK is not None else 0), (vC if vC is not None else 0)
    why = []
    if not fw:
        why.append(f"{S27} 발주 모델이 한국 {b.n(nK, f'한국 {S27} 발주 모델 수', 'calc.models27 (센 수)')}개·중국 {b.n(nC, f'중국 {S27} 발주 모델 수', 'calc.models27 (센 수)')}개로 {S26} 판매 모델 {b.n(len(X.CYL), f'{S26} 모델 수', 'pack.internal.styles.cy_all (센 수)')}개보다 적어 보통·부진 칸에는 판매 상위 모델 몫만 남았")
    if PN:
        why.append(f"라벨 판정 근거가 없는 {BAS} 모델 {b.n(PN, '품목 모델당 평균 물량으로 계산한 모델 수', 'calc.plan.acc.alloc.pool_n')}개는 품목 모델당 평균 물량으로 계산했")
    if carryK:
        why.append(f"한국은 {PLAN}에 이어지는 같은 품번의 지금 재고 {b.q(carryK, '한국 · 이어지는 품번 재고 합계(pcs)', 'calc.plan.acc.alloc.rows (carry_stock 합)')}pcs를 뺐")
    if why and (vK < 0 or vC < 0):
        t += "물량이 줄어든 까닭은 " + "고, ".join(why) + "기 때문입니다."
    elif why:
        t += "칸별로 보면 " + "고, ".join(why) + "습니다."
    reg_b = b.out(t.strip())

    # ── 맨 위 결론 · 헤드라인 ─────────────────────────────────────────
    hcells = sorted({(x["lifestyle"], x["cell"]) for x in hojo_rows})
    hc_txt = "·".join(f"{a} × {c}" for a, c in hcells[:2])
    b = Blk()
    if X.up_m:
        reason = f"{S26} {hc_txt} 칸이 호조였고 {BAS} 확대 후보 {b.n(CNT['up'], '확대 후보 모델 수', 'calc.models27 (센 수)')}개가 이 칸에 있기"
    elif tbaL:
        reason = f"{BAS} 모델 {b.n(CNT['n27'], f'{BAS} 모델 수', 'calc.models27 (센 수)')}개의 라이프스타일 라벨이 아직 비어 있어 {S26} 칸 등급과 이어 볼 수 없기"
    elif tbaC:
        reason = f"{BAS} 모델 {b.n(len(tbaC), f'{CK} 라벨이 TBA인 {BAS} 모델 수', 'pack.internal.styles.ny_all (센 수)')}개는 {CK} 라벨이 비어 있고 나머지도 {S26}에 같은 칸 모델이 적기"
    else:
        reason = f"{BAS} 모델 대부분이 {S26}에 같은 칸 판매 이력이 없는 새 칸 모델이기"
    act = (f"{PLAN}는 {BAS} {b.n(CNT['n27'], f'{BAS} 모델 수', 'calc.models27 (센 수)')}개를 모두 유지하고 호조 칸 모델을 먼저 늘립니다" if X.up_m else
           f"{PLAN}는 {BAS} {b.n(CNT['n27'], f'{BAS} 모델 수', 'calc.models27 (센 수)')}개를 유지하고 물량은 품목 모델당 평균 물량으로 계산하며, 라벨이 채워지면 칸 등급으로 다시 판정합니다")
    top_new = [b.out(f"{reason} 때문에, {act}. 물량은 칸 계산식으로 합계 {A.AT(b, 'total', 'total', f'{PLAN} 물량 합계(pcs)')}pcs입니다.")]
    if PN:
        b = Blk()
        top_new.append(b.out(f"{BAS} 모델 {b.n(PN, '품목 모델당 평균 물량으로 계산한 모델 수', 'calc.plan.acc.alloc.pool_n')}개는 {S26} 같은 칸 판매 이력이 없거나 {CK} 라벨이 비어 있지만 이미 구성이 정해진 모델이기 때문에, "
                             f"시험 상한 대신 품목 모델당 평균 물량(리드타임 {b.n(LEAD, '리드타임(주)', 'calc.plan.acc.lead_weeks')}주 기준)으로 계산합니다."))
    if cs:
        b = Blk()
        c2 = []
        for r in REGS:
            for f, x in sure[r][:1]:
                c2.append(f"{f}({RG[r]} 판매율 {b.p(x['st'], f'{RG[r]} · {f} 컬러 판매율(%)', f'calc.color.region.{r}.fam.{f}.st')}%)")
        top_new.append(b.out(f"{'·'.join(c2)} 컬러가 {S26}·{S25} 두 해 모두 지역 평균보다 잘 팔렸기 때문에, {PLAN} 새 컬러는 이 컬러로 더합니다."))
    b = Blk()
    rs_ = []
    if not fw and CNT["n27"] < len(X.CYL):
        rs_.append(f"{S27} 발주 모델이 {b.n(CNT['n27'], f'{S27} 발주 모델 수', 'calc.models27 (센 수)')}개로 {S26} 판매 모델 {b.n(len(X.CYL), f'{S26} 모델 수', 'pack.internal.styles.cy_all (센 수)')}개보다 적고")
    if PN:
        rs_.append("라벨 판정 근거가 없는 모델은 품목 모델당 평균 물량으로 계산하기")
    elif not rs_:
        rs_.append(f"{S26} 칸 판매와 목표 재고 주수로 계산하기")
    rtxt = " ".join(rs_)
    if not rtxt.endswith("기"):
        rtxt = rtxt[:-1] + "기" if rtxt.endswith("고") else rtxt
    _cv = _rv(b, 'CHN', '많게', '적게', '로')
    top_new.append(b.out(f"{rtxt} 때문에, {PLAN} 물량은 한국 {_rv(b, 'KOR', '많고', '적고', '이고')}, "
                         f"중국 {_cv} 계산됐습니다." if AL["vs_stor_pct"]["CHN"] is not None else
                         f"{rtxt} 때문에, {PLAN} 물량은 한국 {_rv(b, 'KOR', '많고', '적고', '이고')}, 중국 {A.AT(b, 'total', 'CHN', f'{PLAN} 물량(pcs)')}pcs로 계산됐습니다({S26} 중국 입고 없음)."))
    b = Blk()
    if ADDS:
        top_new.append(b.out(f"두 출처 이상에서 MLB보다 많은 시장 구성이 {b.n(len(ADDS), '시장 추가 묶음 수', 'gap.adds (센 수)')}묶음 있기 때문에, {PLAN}에 시장 추가 모델 {b.n(X.add_n, '시장 추가 모델 수', 'gap.adds (n 합)')}개를 시험 상한 안에서 넣을지 결정에 올립니다."))
    elif sigs:
        top_new.append(b.out(f"시장 구성 차이가 한 출처에서만 10%를 넘었기 때문에, {PLAN} 시장 추가 모델은 두지 않고 신호({', '.join((disp(s['value']) if s['axis'] == 'mat' else s['value']) for s in sigs[:3])})만 결정에 올립니다."))
    else:
        top_new.append(b.out(f"경쟁사·인스타·RED에서 MLB보다 10%p 이상 많은 구성이 없기 때문에, {PLAN} 시장 추가 모델은 두지 않습니다."))
    b = Blk()
    b.ev = list(top_new[0]["ev"])   # 첫 줄 근거(이유·결론 숫자)를 헤드라인에도
    head_lines = [
        f"{reason} 때문에, {act}.",
        (f"· 구성 — 확대 후보 {b.n(CNT['up'], '확대 후보 모델 수', 'calc.models27 (센 수)')}개를 먼저 늘리고, 라벨 판정 근거가 없는 모델은 품목 모델당 평균 물량으로 계산합니다." if X.up_m else
         f"· 구성 — {BAS} 모델은 모두 근거 없음이거나 판단 보류라, 라벨이 채워진 뒤 본발주 때 다시 판정합니다."),
        f"· 물량 — 칸 계산식(목표 재고 주수 {b.n(LEAD, '목표 재고 주수(주)', 'calc.plan.acc.lead_weeks')}주)으로 합계 {A.AT(b, 'total', 'total', f'{PLAN} 물량 합계(pcs)')}pcs이고, {S26} 시즌 전체 입고보다 {A.AT(b, 'vs_stor_pct', 'total', f'{S26} 입고 대비(%)', 'a')}% {'많습니다' if AL['vs_stor_pct']['total'] >= 0 else '적습니다'}.",
        (f"· 시장 — 두 출처 이상 확인된 시장 추가 {b.n(len(ADDS), '시장 추가 묶음 수', 'gap.adds (센 수)')}묶음은 시험 상한 안에서만 넣습니다." if ADDS else
         "· 시장 — 두 출처 기준을 넘은 시장 추가 구성은 없고, 한 출처 신호만 결정에 올립니다." if sigs else "· 시장 — 시장 추가 구성은 없습니다."),
    ]
    headline = b.out("\n".join(head_lines))

    gaps = []
    if not fw:
        gaps.append(f"{S27} 판매는 2월 이후에 시작해, {S27} 발주 모델의 판매 결과는 아직 없습니다. {PLAN} 가이드는 {S26} 판매와 {S27} 발주 구성으로만 정했습니다.")
    else:
        gaps.append(f"{S26}는 시즌 진행 중({X.WK} 기준)이라 기간 판매는 전주까지 판매이고, {S25} 같은 기간과 비교했습니다. 칸 물량의 기간 판매는 전년 같은 주 진도로 나눠 시즌 전체로 늘린 값입니다.")
    if tbaL:
        gaps.append(f"{BAS} 모델 {len(tbaL)}개는 라이프스타일·{CK}·갑피 소재 라벨이 모두 TBA입니다. 라벨이 채워지기 전까지 모델 판정은 근거 없음이고, 물량은 품목 모델당 평균 물량으로 계산합니다.")
    elif tbaC:
        gaps.append(f"{BAS} 모델 {len(tbaC)}개는 {CK} 라벨이 TBA라 칸 등급을 찾지 못했고, 물량은 품목 모델당 평균 물량으로 계산했습니다.")
    if newls:
        gaps.append(f"{BAS}의 {'·'.join(newls)} 라이프스타일은 {S26}에 없던 라벨이라, {S26} 칸 등급과 이어 보지 못했습니다(라벨 이름이 바뀐 것인지 확인 필요).")
    gaps.append("티몰 상품명 키워드 분류는 신발 라벨과 맞지 않아 신발 구성 비교에 쓰지 않았습니다. 경쟁사 카탈로그는 시즌을 나누지 않은 1회 수집분입니다.")
    if mu.get("n") is not None and mu.get("n", 0) < 10:
        gaps.append(f"무신사 랭킹에 잡힌 {A.mk} 상품이 적어(10개 미만) 무신사 비중은 신호로만 봤습니다.")
    if not has_d:
        gaps.append(G["axes"].get("design", {}).get("note") or "시장 디자인 라벨에 이 품목 구분이 없어 디자인은 시장과 비교하지 않았습니다.")
    gaps += extra.get("gaps") or []

    decisions_extra = [
        dict(question=f"호조 상품({nm(S1) if S1 else '호조 칸 모델'})에 새 컬러를 더할까?", options=["두 해 모두 잘 팔린 컬러로 더합니다", f"{BAS} 컬러 그대로 둡니다"],
             recommend="두 해 모두 잘 팔린 컬러로 더합니다" if cs else f"{BAS} 컬러 그대로 둡니다", why=d1["text"]),
        dict(question="시장에 있는데 MLB에 없는 구성을 시험할까?", options=["시험 상한 안에서 넣습니다", "후보로만 둡니다"],
             recommend="시험 상한 안에서 넣습니다" if ADDS else "후보로만 둡니다", why=d2["text"]),
        dict(question="호조 상품 업그레이드 모델을 더할까?", options=[f"{S27} 기간 판매를 보고 정합니다" if not fw else "본발주 때 정합니다", "지금 더합니다"],
             recommend=f"{S27} 기간 판매를 보고 정합니다" if not fw else "본발주 때 정합니다", why=d3["text"]),
    ]
    out = dict(stem=stem, title=(f"{stem} {PLAN} — {S26} 판매와 {S27} 발주(결과)로 본 {PLAN} 가이드" if not fw else f"{stem} {PLAN} — {S26} 판매({SW} 비교)와 {S27} RAW로 본 {PLAN} 방향"),
               as_of=X.SN.sales_week, top1_label="구성", top=top_new, rec=dict(intro=rec_intro, groups=rec_groups), headline=headline, color=color_blocks, col_rank=col_rank,
               p1=dict(intro=p1_intro, method=p1_method, singles=singles, combos=combos, effects=effects, cells_note=cells_note),
               p2=p2, p3=claims, p4=p4, p5=[d1, d2, d3, reg_b, A.pool_block(), A.init_compare(), X.p5_tail()], gaps=gaps, rules=A.rules(), counts=CNT,
               decisions_extra=decisions_extra, cut_note=cut_note, insight_so={k: (Blk().out(v) if isinstance(v, str) else v) for k, v in (extra.get("insight_so") or {}).items()}, fw_fix=extra.get("fw_fix") or [])
    if callable(extra.get("hook")):
        extra["hook"](A, out)
    run(A, out)
    # ── 핵심 인사이트 문장 틀(review/new/spec_<STEM>.json) — 숫자는 override 분석의 원고 문장(acc_notes)에서 rx로 찾는다 ──
    E = re.escape
    items = []
    if D1:
        items.append({"t": f"{S26} {D1['ls']} × {D1['cell']} 칸은 {D1['reg']} 모델 한 주당 기간 판매가 {{s}}pcs로 지역 가운데값보다 많고 재고 주수가 짧은 호조였습니다. "
                           + (f"그래서 {PLAN}에는 이 칸 판매 1위인 {D1['line']} 라인에 " if D1["in27"] else f"그래서 {PLAN}에 이 칸 판매 1위인 {D1['line']} 라인을 다시 넣을 때 ")
                           + (("두 해 모두 잘 팔린 컬러를 새로 더합니다." if cs else "새 컬러를 더하고, 컬러는 본발주 때 컬러별 기간 판매를 보고 정합니다.") if D1["in27"] else
                              ("두 해 모두 잘 팔린 컬러로 넣습니다." if cs else "새 컬러로 넣고, 컬러는 본발주 때 컬러별 기간 판매를 보고 정합니다.")),
                      "v": {"s": ["rx", f"방향 1\\(호조 상품 새 컬러\\): {S26} {E(D1['ls'])} × {E(D1['cell'])} 칸은 {D1['reg']} 모델 한 주당 기간 판매 ([\\d.]+)pcs", 1]}, "need": [], "check": []})
    allT = CNT["nob"] == CNT["n27"] and CNT["tba"] == CNT["n27"]   # FW: RAW 라벨이 모두 비어 모든 모델이 시험 상한
    if PN and allT:
        items.append({"t": f"{BAS} 모델은 모두 라이프스타일과 {CK} 라벨이 비어 있어 {S26} 칸과 이어 볼 수 없습니다. 그래서 모든 모델을 품목 모델당 평균 물량으로 계산하고, 라벨이 채워지면 칸 등급으로 다시 판정합니다.",
                      "v": {}, "need": [], "check": []})
    elif PN:
        items.append({"t": f"{BAS} 모델 일부는 {S26}에 같은 칸 판매 이력이 없거나 {CK} 라벨이 비어 있습니다. 그래서 이 모델들은 품목 모델당 평균 물량으로 계산하고, {BAS} 발주 수량 비중으로 나눕니다.",
                      "v": {}, "need": [], "check": []})
    for ai in ADD_INFO[:2]:
        items.append({"t": f"경쟁사 같은 라이프스타일 상품의 {ai['val']} 비중은 {{m}}%로 MLB {{w}}%보다 높았고, 다른 시장 출처에서도 MLB보다 많았습니다. "
                           f"그래서 {PLAN} {ai['ls']} 라이프스타일에는 {ai['spec']} 모델을 시험 상한 안에서 추가해 테스트해 봅니다.",
                      "v": {"m": ["rx", f"{E(ai['ls'])} × {E(ai['cell'])} {E(ai['spec'])} 모델 \\d+개\\([^)]*?경쟁사 같은 라이프스타일 상품의 {E(ai['val'])} 비중 ([\\d.]+)%", 1],
                            "w": ["rx", f"{E(ai['ls'])} × {E(ai['cell'])} {E(ai['spec'])} 모델 \\d+개\\([^)]*?경쟁사 같은 라이프스타일 상품의 {E(ai['val'])} 비중 [\\d.]+%·MLB ([\\d.]+)%", 1]},
                      "need": [], "check": []})
    if not ADD_INFO and sigs:
        s0 = sigs[0]
        v0 = disp(s0["value"]) if s0["axis"] == "mat" else s0["value"]
        items.append({"t": f"{v0}{eun(v0)} {s0['src']} 한 출처에서만 시장 비중이 {{p}}%였습니다. 그래서 {PLAN}에는 시장 추가로 넣지 않고 신호로만 결정에 올립니다.",
                      "v": {"p": ["rx", f"{E(v0)}\\({E(s0['src'])} ([\\d.]+)%\\)", 1]}, "need": [], "check": []})
    hm = [f"{a} × {c}" for a, c, _ in hojo_miss if not (D1 and (a, c) == (D1["ls"], D1["cell"]))]
    if hm and len(items) < 4:
        items.append({"t": f"{S26}에 호조였던 {'·'.join(hm[:2])} 칸은 {BAS}에 같은 칸 모델이 없습니다. 그래서 {PLAN}에는 이 칸에 업그레이드 모델을 다시 넣을지 결정에 올립니다.",
                      "v": {}, "need": [], "check": []})
    cls_ = [f"{PLAN} {ko}{eun(ko)} {BAS} 모델을 모두 유지하고"]
    if X.up_m:
        cls_.append(f" {'·'.join(sorted({g['title'].replace(' ' + ko, '') for g in rec_groups}))} 칸 모델을 먼저 늘리며")
    if PN and allT:
        cls_ = [f"{PLAN} {ko}{eun(ko)} {BAS} 모델 라벨이 모두 비어 있어 모든 모델을 품목 모델당 평균 물량으로 계산하고"]
    elif PN:
        cls_.append(" 라벨 판정 근거가 없는 모델은 품목 모델당 평균 물량으로 계산하고")
    if ADD_INFO:
        lss = "·".join(dict.fromkeys(ai["ls"] for ai in ADD_INFO))
        cls_.append(f", {lss} 라이프스타일에는 시장에 많은 {ADD_INFO[0]['spec']} 구성을 추가해 테스트해 봅니다.")
    elif hojo_miss:
        cls_.append(f", {S26}에 호조였던 {'·'.join(f'{a} × {c}' for a, c, _ in hojo_miss[:2])} 칸은 업그레이드 모델로 다시 넣을지 정합니다.")
    else:
        cls_.append(", 물량은 칸 계산식으로 정합니다.")
    main = "".join(cls_).replace("유지하고,", "유지하고").replace("넣고,", "넣고,")
    spec = {"main": main, "items": items[:4]}
    (open(os.path.join(ROOT, "review/new", f"spec_{stem}.json"), "w", encoding="utf-8")).write(json.dumps(spec, ensure_ascii=False, indent=1))
    return A, out

"""12/22 새 판 용품 가방(CRB·HOB·TOB·POU·BGX) 원고 공용 틀 — 품목 파일 ne_write_<IT>.py(28S)·ne_write_<IT>_FW.py(FW)가 부른다.
공용 생성기 scripts/ne_write_acc.py(Blk·Acc)를 그대로 쓰고, 가방에서 달라지는 것만 바꾼다.
  - 칸 = 라이프스타일 × 크기(가방 PREP 크기 칸, 팩 meta.acc_group.order_axis). 파우치(POU)는 크기 칸이 없어 라이프스타일 칸만 쓴다.
  - 목표 재고 주수 = 가방 리드타임 14주(_SN.lead_weeks). 파우치는 기타 ACC라 리드타임이 정해지지 않아 기타 ACC 기본값으로 가정했다고 화면에 밝힌다.
  - 모자 전용 문장(Fit·크라운·볼캡)은 쓰지 않는다. Acc 의 method·qty_block·rules·rec_groups·trial_block 을 가방 문장으로 덮어쓴다.
  - 시장: 티몰은 의류 키워드 대신 가방 상품명 키워드(소재·장식)로 이 파일에서 센다(research/ne/tmall_<IT>_<S>_products.json).
문장은 자료에 따라 갈라 쓰고, 숫자는 Blk 로만 넣는다(근거 ev 자동). 손으로 적은 숫자 없음.
"""
import json
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from ne_write_acc import Acc, Blk, run, RG, josa
from ne_fw_lower import f1, n0, md, grade_claims, ROOT

DISP = lambda v: " ".join(w[:1].upper() + w[1:] for w in str(v).replace("_", " ").split())


def kj(word, a, b):
    """조사: 한글은 받침, 영어는 끝소리(Bag·Medium·Small = 받침 있음)."""
    w = str(word or "").strip()
    if re.search(r"(g|ck|t|p|k|m|n|l|ll|Bag|Shell)$", w):
        return a
    return josa(w, a, b)


JFIX = [("Medium가 ", "Medium이 "), ("Small가 ", "Small이 "), ("Bag가 ", "Bag이 "), ("Bag는 ", "Bag은 "), ("Bag를 ", "Bag을 "), ("Bag와 ", "Bag과 "),
        ("백는 ", "백은 "), ("백를 ", "백을 "), ("백가 ", "백이 "), ("백와 ", "백과 "), ("Medium는 ", "Medium은 "), ("Small는 ", "Small은 ")]


def cname(ls, cell):
    return f"{ls} × {cell}" if cell not in (None, "TBA", "_LIFESTYLE_ONLY_") else ls


class Bag(Acc):
    def __init__(self, stem, item_ko):
        super().__init__(stem, item_ko)
        import scale as _SC
        self.CAX = _SC.cell_axis(self.X.PK)
        self.CK = ((self.X.PK.get("meta") or {}).get("acc_group") or {}).get("order_axis", {}).get("name") or "크기"
        self.has_cell = any(r["cell"] not in (None, "TBA") for r in self.rows)
        self.CELLW = f"라이프스타일 × {self.CK}" if self.has_cell else "라이프스타일"
        self.GRP = {"BAG": "가방", "HEADWEAR": "모자", "SHOES": "신발"}.get(self.X.SN.acc_group)
        self.lead_note = "" if self.GRP else f" 기타 용품 리드타임은 아직 정해지지 않아 기타 ACC 기본값 {self.lead}주로 가정했습니다."
        self.IN27 = {m["code"] for m in self.M}
        # 12/22 용품 v2: 기간 판매·모델 주평균(review/new/<STEM>_accp.json, ne_acc_period) — 판정 문장은 판매율 대신 이 값으로
        _af = ROOT / "review/new" / f"{stem}_accp.json"
        self.AP = json.loads(_af.read_text(encoding="utf-8")) if _af.exists() else None

    def APC(self, b, reg, ls, cell, field, label, kind="p"):
        """accp 칸 값(모델 한 주당 기간 판매 wk_avg 등). 칸이 없으면 None."""
        if not self.AP:
            return None
        for o in self.AP["regions"].get(reg, {}).get("cells") or []:
            if o["lifestyle"] == ls and o["cell"] == cell and o.get("cy"):
                v = o["cy"].get(field)
                if v is None:
                    return None
                return getattr(b, kind)(v, f"{RG[reg]} · {cname(ls, cell)} · {label}", f"accp.regions.{reg}.cells[{ls}|{cell}].cy.{field}")
        return None

    def APM(self, b, reg, field, label, kind="p"):
        """accp 지역 가운데값(medians.wk_avg·woc)."""
        v = ((self.AP or {}).get("regions", {}).get(reg, {}).get("medians") or {}).get(field)
        return getattr(b, kind)(v, f"{RG[reg]} · {label}", f"accp.regions.{reg}.medians.{field}") if v is not None else None

    def API(self, b, reg, path, label, kind="q"):
        """accp 품목 값(item.cy.sale·item.growth 등)."""
        o = ((self.AP or {}).get("regions", {}).get(reg) or {}).get("item")
        for k in path.split("."):
            o = (o or {}).get(k)
        return getattr(b, kind)(o, f"{RG[reg]} · {label}", f"accp.regions.{reg}.item.{path}") if o is not None else None

    def APS(self, b, code, reg, field, label, kind="q"):
        """accp 스타일 값(styles[품번].regions.<지역>.sale·wk_avg)."""
        for s in (self.AP or {}).get("styles") or []:
            if s["part_cd"] == code:
                v = (s["regions"].get(reg) or {}).get(field)
                return getattr(b, kind)(v, f"{RG[reg]} · {s['prdt_nm']} · {label}", f"accp.styles[{code}].regions.{reg}.{field}") if v is not None else None
        return None

    def cell_txt(self, b, r, ls, cell):
        """칸 판정 근거: 모델 한 주당 기간 판매·재고 주수(판매율은 괄호 보조)."""
        wk = self.APC(b, r, ls, cell, "wk_avg", "모델 한 주당 기간 판매(pcs)")
        woc = self.AR(b, r, ls, cell, "woc", "재고 주수(주)")
        st = self.AR(b, r, ls, cell, "st", "판매율(보조, %)")
        return (f"모델 한 주당 기간 판매 {wk}pcs·재고 주수 {woc}주" if wk else f"재고 주수 {woc}주") + f"(판매율 {st}%, 보조)"

    # ── 근거 경로(칸 이름에서 TBA 숨김) ──
    def AR(self, b, reg, ls, cell, field, label, kind="p"):
        i = self.ri[(reg, ls, cell)]
        v = self.rows[i][field]
        return getattr(b, kind)(v, f"{RG[reg]} · {cname(ls, cell)} · {label}", f"calc.plan.acc.alloc.rows.{i}.{field}")

    def top_cell_style(self, ls, cell, n=1):
        ss = [s for s in self.X.CYL if (s.get("labels") or {}).get("lifestyle") == ls
              and (not self.has_cell or (s.get("labels") or {}).get(self.CAX) == cell)]
        return sorted(ss, key=lambda s: -(s.get("sale") or 0))[:n]

    def method(self):
        b = Blk()
        S26 = self.S26
        cw = f"{self.CELLW} 칸" + (f"({self.ko}의 {self.CK} 칸)" if self.has_cell else "")
        t = (f"{cw}과 스타일마다 '{S26} 모델 주평균 기간 판매(기간 판매 ÷ 판매 주수)'와 '재고 주수(지금 재고 ÷ 최근 4주 평균 판매)'를 "
             f"지역 가운데값과 비교해 호조·보통·부진으로 나눴습니다. 주평균 기간 판매가 가운데값 이상이고 재고 주수가 가운데값 미만이면 호조, 둘 다 반대이면 부진, 나머지는 보통입니다. 리오더가 이어지는 용품은 입고 대비 판매율을 보조 지표로만 봅니다. "
             f"지역 가운데값은 한국 주평균 기간 판매 {self.med(b, 'KOR', 'wk_avg', '모델 주평균 기간 판매 가운데값(pcs)')}pcs·재고 주수 {self.med(b, 'KOR', 'woc', '재고 주수 가운데값(주)')}주, "
             f"중국 주평균 기간 판매 {self.med(b, 'CHN', 'wk_avg', '모델 주평균 기간 판매 가운데값(pcs)')}pcs·재고 주수 {self.med(b, 'CHN', 'woc', '재고 주수 가운데값(주)')}주입니다. "
             f"{self.BASE} 모델은 이어지는 품번이면 그 스타일 등급으로, 새 품번이면 같은 칸 등급으로 판정했습니다. 칸에 판매 시즌 모델이 1개뿐이면 부진 칸이어도 제외 후보로 보지 않았습니다.")
        if self.fw:
            pr = self.ACC.get("progress") or {}
            if (pr.get("KOR") or {}).get("progress") and (pr.get("CHN") or {}).get("progress"):
                t += (f" {S26}는 아직 판매 중이라, 칸 물량의 기간 판매는 전년 같은 주 진도(한국 {b.p(round(pr['KOR']['progress'] * 100, 1), '한국 · 전년 같은 주 진도(%)', 'calc.plan.acc.progress.KOR.progress')}%, "
                      f"중국 {b.p(round(pr['CHN']['progress'] * 100, 1), '중국 · 전년 같은 주 진도(%)', 'calc.plan.acc.progress.CHN.progress')}%)로 나눠 시즌 전체로 늘렸습니다.")
        return b.out(t)

    def qty_block(self):
        b = Blk()
        S26, PLAN = self.S26, self.PLAN
        lw = (f"{self.GRP} 생산 리드타임과 같은 {b.n(self.lead, f'목표 재고 주수 = {self.GRP} 리드타임(주)', 'calc.plan.acc.lead_weeks')}주입니다."
              if self.GRP else f"{b.n(self.lead, '목표 재고 주수 = 가정한 리드타임(주)', 'calc.plan.acc.lead_weeks')}주입니다.{self.lead_note}")
        AL = self.AL
        t = (f"{PLAN} 물량은 {self.CELLW} 칸마다 '{S26} 기간 판매 예상(호조 칸은 품절 손실을 더함) + 목표 재고 주수 × 시즌 말 4주 평균 판매 − {PLAN}에 이어지는 같은 품번의 지금 재고'로 계산했습니다. "
             f"목표 재고 주수는 {lw} "
             f"모델을 줄인 보통·부진 칸은 판매 상위 모델 몫만 남기고, 호조 칸은 모델 수가 줄어도 물량을 줄이지 않습니다. "
             + self.pool_sentence(b) +
             f"계산 결과는 한국 {self.AT(b, 'total', 'KOR', f'{PLAN} 물량(pcs)')}pcs, 중국 {self.AT(b, 'total', 'CHN', f'{PLAN} 물량(pcs)')}pcs, 동남아 등 {self.AT(b, 'total', 'SEA', f'{PLAN} 물량(pcs)')}pcs, "
             f"합계 {self.AT(b, 'total', 'total', f'{PLAN} 물량 합계(pcs)')}pcs입니다. "
             + ((f"{S26} 시즌 전체 입고 {self.AT(b, 'stor_cy', 'total', f'{S26} 시즌 전체 입고(pcs)')}pcs보다 {self.AT(b, 'vs_stor_pct', 'total', f'{S26} 입고 대비(%)', 'a')}% "
                 f"{'적습니다' if AL['vs_stor_pct']['total'] < 0 else '많습니다'}. ") if AL['vs_stor_pct'].get('total') is not None
                else f"{S26}에는 시즌 입고 없이 이월 재고로만 팔아 입고와 비교할 수 없습니다. ") +
             f"이 물량은 이니셜과 리오더를 합한 시즌 전체 공급이고, 이니셜만 따로 정한 값이 아닙니다.")
        return b.out(t)

    def rec_groups(self):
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
                wk = self.APC(b, r, ls, cell, "wk_avg", "모델 한 주당 기간 판매(pcs)")
                segs.append(f"{RG[r]}은 " + (f"모델 한 주당 기간 판매 {wk}pcs·" if wk else "") + f"재고 주수 {self.AR(b, r, ls, cell, 'woc', '재고 주수(주)')}주"
                            f"(가운데값 " + (f"{self.med(b, r, 'wk_avg', '모델 주평균 기간 판매 가운데값(pcs)')}pcs·" if wk else "") + f"{self.med(b, r, 'woc', '재고 주수 가운데값(주)')}주)")
            if segs:
                why = f"{self.S26} {cname(ls, cell)} 칸은 " + ", ".join(segs) + f"로 호조였기 때문에, 이 칸의 {self.BASE} 모델 {b.n(len(mm), '묶음 모델 수', 'calc.models27 (센 수)')}개를 확대 후보로 둡니다."
            else:
                why = f"{self.S26} {cname(ls, cell)} 칸의 같은 품번이 호조였기 때문에, 이 칸의 {self.BASE} 모델 {b.n(len(mm), '묶음 모델 수', 'calc.models27 (센 수)')}개를 확대 후보로 둡니다."
            qs = [f"{RG[r]} {self.AR(q, r, ls, cell, 'vol', f'{self.PLAN} 칸 물량(pcs)', 'q')}pcs" for r in ("KOR", "CHN", "SEA") if (r, ls, cell) in self.ri]
            qt = "칸 계산식 물량은 " + ", ".join(qs) + "입니다."
            ev26 = [s["part_cd"] for s in self.top_cell_style(ls, cell, 6)]
            out.append(dict(title=f"{cname(ls, cell)} {self.ko}", region="·".join(regs) or "한국 · 중국", why=b.out(why), qty=q.out(qt), codes=[m["code"] for m in mm], ev26=ev26))
        return out

    def pool_sentence(self, b):
        """12/22 묶음 규칙 v3(신발 원고 pool_sentence와 같은 뜻)."""
        pn = self.AL.get("pool_n") or 0
        RF = self.AL.get("region_F") or {}
        t = ("지역 물량은 품목 전체 판매 예상 + 목표 재고 − 이어지는 품번 재고에 호조 칸 품절 손실을 더한 값입니다. "
             "이 물량을 칸 계산값과 품목 모델당 평균 물량의 비중으로 모델에 나눴습니다. ")
        if pn:
            t += (f"같은 칸 판매 이력이 없는 {self.BASE} 모델 {b.n(pn, '품목 모델당 평균 물량으로 나눈 모델 수', 'calc.plan.acc.alloc.pool_n')}개는 "
                  f"품목 모델당 평균 물량({self.S26} 품목 판매 모델당 수요)을 비중으로 썼습니다. ")
        neg = [RG[r] for r, g in RF.items() if g.get("t_nonpos")]
        if neg:
            t += f"{'·'.join(neg)}은 이어지는 재고로 수요를 채워 호조 칸 품절 손실만 넣었습니다. "
        return t + "시장 추가 모델의 시험 물량은 이 지역 물량 밖에서 따로 더합니다. "

    def pool_block(self):
        b = Blk()
        RF = self.AL.get("region_F") or {}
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
                s += (f", 이 가운데 판매 이력이 없는 칸의 모델 {b.n(g['k'], f'{RG[r]} · 묶음 모델 수', ref + '.k')}개 몫은 "
                      f"{b.q(g['vol'], f'{RG[r]} · 묶음 모델 물량(pcs)', ref + '.vol')}pcs")
            if g.get("t_nonpos"):
                s += "(이어지는 재고로 수요를 채움)"
            segs.append(s)
        if not segs:
            return b.out("지역 물량 계산 자료가 없습니다.")
        return b.out("지역 물량은 품목 수요에 묶었습니다. " + "; ".join(segs) + "입니다. "
                     f"판매 이력이 없는 칸의 모델은 품목 모델당 평균 물량({self.S26} 품목 판매 모델당 수요)을 비중으로 나눴습니다. 시장 추가 모델의 시험 물량은 이 지역 물량 밖에서 따로 더합니다.")

    def trial_block(self):
        if self.AL.get("region_F"):
            return self.pool_block()
        b = Blk()
        tr = [(i, r) for i, r in self.trial_rows() if r["region"] in ("KOR", "CHN")]
        pl = [(i, r) for i, r in enumerate(self.rows) if r.get("pool_k") and r["region"] in ("KOR", "CHN")]
        if not tr and pl:
            segs = []
            for r_ in ("KOR", "CHN"):
                xs = [(i, r) for i, r in pl if r["region"] == r_]
                if not xs:
                    continue
                k = sum(r["pool_k"] for _, r in xs)
                v = sum(r.get("vol") or 0 for _, r in xs)
                segs.append(f"{RG[r_]}은 모델 {b.n(k, f'{RG[r_]} · 묶음 계산 모델 수', 'calc.plan.acc.alloc.rows (pool_k 합)')}개에 {b.q(v, f'{RG[r_]} · 묶음 물량(pcs)', 'calc.plan.acc.alloc.rows (pool 칸 vol 합)')}pcs")
            t = (f"판정 근거가 없는 {self.BASE} 모델은 품목 전체 칸 하나로 묶어 계산했고, " + ", ".join(segs) + "입니다. 묶음 물량은 기준 발주 수량 비중으로 모델마다 나눴습니다.")
            if any((r.get("vol") or 0) == 0 for _, r in pl):
                t += " 판정한 칸 물량이 품목 전체 계산값을 다 쓰면 묶음 물량이 0이 되므로, 이 모델들의 물량은 본발주 전에 다시 정해야 합니다."
            return b.out(t)
        if not tr:
            return b.out("한국·중국에서 시험 상한을 적용한 칸은 없습니다.")
        segs = []
        for i, r in tr[:6]:
            nm = f"{RG[r['region']]} {cname(r['lifestyle'], r['cell'])}"
            k = b.n(r["trial_k"], f"{nm} · 시험 모델 수", f"calc.plan.acc.alloc.rows.{i}.trial_k")
            c = b.q(r["trial_cap"], f"{nm} · 시험 상한(모델당 pcs)", f"calc.plan.acc.alloc.rows.{i}.trial_cap")
            segs.append(f"{nm} 시험 모델 {k}개 × 모델당 {c}pcs")
        t = ("호조가 아닌 칸에 늘린 모델과 판매 이력이 없는 칸의 모델은 시험 상한까지만 넣었습니다. " + ", ".join(segs) + "입니다. "
             f"판매 주수는 {b.n(tr[0][1]['trial_weeks'], '판매 주수(주)', f'calc.plan.acc.alloc.rows.{tr[0][0]}.trial_weeks')}주, 리드타임은 {b.n(self.lead, '리드타임(주)', 'calc.plan.acc.lead_weeks')}주입니다. 시즌 중 팔리면 리오더합니다.")
        return b.out(t)

    def rules(self):
        S26, PLAN = self.S26, self.PLAN
        lw = f"목표 재고 주수는 {self.GRP} 리드타임 {self.lead}주와 같습니다(모자 12주·가방 14주·신발 16주)." if self.GRP else f"목표 재고 주수는 리드타임과 같고, 기타 용품 리드타임이 정해지지 않아 {self.lead}주로 가정했습니다."
        return [
            f"등급: {self.CELLW} 칸과 스타일마다 {S26} 모델 주평균 기간 판매·재고 주수를 지역 가운데값과 비교합니다. 주평균 기간 판매가 가운데값 이상이고 재고 주수가 가운데값 미만이면 호조, 둘 다 반대이면 부진, 나머지는 보통입니다. 판매율은 보조로만 봅니다.",
            "모델 판정: 이어지는 품번은 그 스타일 등급, 새 품번은 같은 칸 등급을 봅니다. 모든 판정 지역에서 부진이면 제외 후보, 호조와 부진이 섞이면 지역 재배정, 호조가 있으면 확대 후보, 나머지는 유지(판단 보류), 칸 이력이 없으면 근거 없음입니다.",
            f"물량: 칸 물량 = {S26} 기간 판매 예상(호조 칸은 품절 손실을 더함) + 목표 재고 주수 × 시즌 말 4주 평균 판매 − {PLAN}에 이어지는 같은 품번의 지금 재고. {lw}",
            "모델 수가 바뀔 때: 보통·부진 칸에서 모델을 줄이면 판매 상위 모델 몫만 남기고, 호조 칸은 줄이지 않습니다. 호조 칸에 늘린 모델은 그 칸 모델당 물량을 더합니다.",
            "지역 물량(묶음 규칙): 지역마다 '품목 기간 판매 예상 + 목표 재고 주수 × 품목 시즌 말 4주 평균 판매 − 이어지는 품번 재고 + 호조 칸 품절 손실'로 합계를 정하고, 칸 계산값과 품목 모델당 평균 물량(판매 이력이 없는 칸의 모델)의 비중으로 모델에 나눕니다.",
            "시험 상한: 시장 추가 모델에만 쓰고, 참고 모델 판매 ÷ 판매 주수 × 리드타임 주수까지만 넣습니다. 이 물량은 지역 물량 밖에서 따로 더합니다.",
            "시장 추가: 시장 라벨(디자인·소재·컬러) 비중이 두 출처 이상에서 MLB보다 10%p 이상 크면 추가 후보, 한 출처에서만 크면 신호로 둡니다. 신호는 참고할 MLB 모델이 있을 때만 시험 상한을 계산합니다.",
            "제안 방향: 호조 상품에 새 컬러를 더하고, 시장에 있는데 MLB 구성에 없는 상품을 시험하고, 호조 상품을 업그레이드합니다. 어느 지역이든 발주된 스타일은 구성된 것으로 봅니다.",
        ]


# 티몰 가방 상품명 키워드(소재·장식) — 의류 키워드(기모·Slim 등)는 가방에 맞지 않아 이 표로 센다
KWB = {"나일론(尼龙)": "尼龙", "가죽(真皮·牛皮·PU)": "真皮|牛皮|羊皮|皮革|PU|Pu|pu", "캔버스(帆布)": "帆布", "데님(牛仔)": "牛仔", "스웨이드(麂皮·翻毛)": "麂皮|翻毛|绒面",
       "체인(链条)": "链条", "프린트·모노그램(印花·老花)": "印花|老花|满印", "퀼팅(菱格)": "菱格|绗缝"}


def tmall_bag(it, season):
    f = ROOT / "research/ne" / f"tmall_{it}_{season}_products.json"
    if not f.exists():
        return None
    rows = [r for r in json.loads(f.read_text(encoding="utf-8"))["body"]["data"] if "MLB" not in str(r.get("brand")).upper()]
    if not rows:
        return None
    tot = sum(r["sale_qty"] for r in rows)
    per = tot / len(rows)
    kw = {}
    for k, rx in KWB.items():
        m = [r for r in rows if re.search(rx, r.get("product_name") or "")]
        q = sum(r["sale_qty"] for r in m)
        kw[k] = dict(n=len(m), qty_pct=round(q * 100 / tot, 1) if tot else 0, n_pct=round(len(m) * 100 / len(rows), 1), per_vs_all=round((q / len(m)) / per * 100) if m and per else None,
                     top=[dict(name=r["product_name"], brand=r["brand"], qty=r["sale_qty"], img=r.get("main_img_url"), id=r["prdt_id"]) for r in sorted(m, key=lambda r: -r["sale_qty"])[:3]])
    top = [dict(name=r["product_name"], brand=r["brand"], qty=r["sale_qty"], img=r.get("main_img_url"), id=r["prdt_id"]) for r in sorted(rows, key=lambda r: -r["sale_qty"])[:3]]
    return dict(n=len(rows), qty=tot, kw=kw, top=top, ref=f"research/ne/{f.name} 상품명 키워드(계산, MLB 제외)")


def build(stem, item_ko, it, extra=None):
    """가방 한 페이지 원고를 자료에서 만든다. extra = 품목 파일의 덧붙임(gaps·insight_so·fw_fix·cells_extra)."""
    extra = extra or {}
    A = Bag(stem, item_ko)
    X = A.X
    S26, S25, S27, PLAN, SW, S26A = X.S26, X.S25, X.S27, X.PLAN, X.SW, X.S26A
    BASE, CNT, MK, G, O = A.BASE, X.CNT, X.MK, X.G, X.O
    GA = X.GA
    LEAD = A.lead
    CYD = X.CY
    nm = lambda s: (s.get("prdt_nm") or "").strip()
    TOP = sorted(X.CYL, key=lambda s: -(s.get("sale") or 0))
    IN27 = A.IN27
    sn, scl, ssw, yoy = X.st_now, X.st_cl, X.st_sw, X.yoy
    rows, ri = A.rows, A.ri
    lab = lambda s, k: (s.get("labels") or {}).get(k)
    cell_of = lambda s: lab(s, A.CAX) if A.has_cell else "TBA"
    up = lambda a, b_: a is not None and b_ is not None and a > b_

    def ST(b, s, field, label, kind="p"):
        return getattr(b, kind)(s.get(field), f"{nm(s)} · {label}", f"pack.internal.styles.cy_all.{s['part_cd']}.{field}")

    def SUM(b, r, path, label):
        o = X.SUMM[r]
        for k in path.split("."):
            o = (o or {}).get(k)
        return b.p(o, f"{RG.get(r, '전체')} · {label}", f"pack.internal.summary.{r}.{path}")

    def sv(r, path):
        o = X.SUMM.get(r) or {}
        for k in path.split("."):
            o = (o or {}).get(k)
        return o

    KC = ("KOR", "CHN")
    hojo = [(i, r) for i, r in enumerate(rows) if r["region"] in KC and r.get("cls") == "호조"]
    bujin = [(i, r) for i, r in enumerate(rows) if r["region"] in KC and r.get("cls") == "부진"]
    HM = {}   # 호조인데 기준 구성에 모델이 없는 칸(한국·중국)
    for i, r in hojo:
        if r["m"] == 0 and r.get("n"):
            HM.setdefault((r["lifestyle"], r["cell"]), []).append(r["region"])
    PROP = A.ACC.get("prop") or []
    pi = {(p["region"], p["lifestyle"], p["cell"]): i for i, p in enumerate(PROP)}
    nK = sum(1 for m in X.M if (m.get("ord_kor") or 0) > 0)
    nC = sum(1 for m in X.M if (m.get("ord_chn") or 0) > 0)
    UPM, NOB = X.up_m, X.nob_m
    ls27 = sorted({m["lifestyle"] for m in X.M if m["lifestyle"] not in (None, "TBA")})
    ls26 = sorted({lab(s, "lifestyle") for s in X.CYL if lab(s, "lifestyle") not in (None, "TBA")})
    gone_ls = [x for x in ls26 if x not in ls27]
    new_ls = [x for x in ls27 if x not in ls26]

    # ── PART 1 자사 판매 ─────────────────────────────────────────
    b = Blk()
    def SALE_TXT(b):   # 12/22 용품 v2: 기간 판매 vs 전년 같은 기간이 주어, 판매율은 괄호 보조
        seg = []
        for r in KC:
            sl = A.API(b, r, "cy.sale", f"{S26} 기간 판매(pcs)")
            if sl is None:
                continue
            g_ = ((A.AP["regions"][r]["item"]) or {}).get("growth")
            st_ = SUM(b, r, "cy.st", f"{S26} 판매율(보조, %)")
            seg.append(f"{S26} {RG[r]} 기간 판매는 {sl}pcs" + (f"로 {S25} 같은 기간보다 {A.API(b, r, 'growth', f'{S25} 같은 기간 대비 증감(%)', 'a')}% {'많습니다' if g_ >= 0 else '적습니다'}" if g_ is not None else f"이고 {S25} 같은 기간 판매는 없습니다") + f"(판매율 {st_}%, 보조). ")
        return "".join(seg)
    if not A.fw:
        t = SALE_TXT(b)
        t += (f"{S26} 모델은 {b.n(len(X.CYL), f'{S26} 모델 수', 'pack.internal.styles.cy_all (센 수)')}개였고, {S27} 발주는 {b.n(CNT['n27'], f'{S27} 발주 모델 수', 'calc.models27 (센 수)')}개 모델"
              f"(한국 발주 {b.n(nK, f'한국 {S27} 발주 모델 수', 'calc.models27 (센 수)')}개, 중국 발주 {b.n(nC, f'중국 {S27} 발주 모델 수', 'calc.models27 (센 수)')}개)에 "
              f"한국 {b.q(X.mv['KOR']['total27'], f'한국 {S27} 발주(pcs)', 'calc.plan.moves.KOR.total27')}pcs, 중국 {b.q(X.mv['CHN']['total27'], f'중국 {S27} 발주(pcs)', 'calc.plan.moves.CHN.total27')}pcs입니다. "
              f"{S27} 발주는 확정된 결과로 보고, {S26} 판매와 시장 신호로 {PLAN} 가이드를 정합니다.")
    else:
        t = SALE_TXT(b)
        t += (f"{S26} 모델은 {b.n(len(X.CYL), f'{S26} 모델 수', 'pack.internal.styles.cy_all (센 수)')}개, {S27} RAW 모델은 {b.n(CNT['n27'], f'{S27} RAW 모델 수', 'calc.models27 (센 수)')}개이고, "
              + ("아직 {0} 선발주가 있는 모델은 없습니다.".format(S27) if not X.HAS_PRE else f"{S27} 선발주가 있는 모델은 {b.n(CNT['pre'], f'{S27} 선발주 모델 수', 'calc.models27 (센 수)')}개입니다."))
    p1_intro = b.out(t)
    p1_method = A.method()
    ls_b, up_ls, dn_ls = X.lifestyle_block()
    size_b = X.axis_block(A.CAX, A.CK, tag=f"{A.CK} · {SW} 대비", top=5) if (A.has_cell and A.CAX in X.AXI) else None
    # 칸 등급
    b = Blk()
    cnt = A.ACC["counts"]
    t = (f"{S26} 스타일을 지역 가운데값과 비교한 등급은 한국 호조 {b.n(cnt['KOR']['호조'], '한국 · 호조 스타일 수', 'calc.plan.acc.counts.KOR.호조')}개·보통 {b.n(cnt['KOR']['보통'], '한국 · 보통 스타일 수', 'calc.plan.acc.counts.KOR.보통')}개·부진 {b.n(cnt['KOR']['부진'], '한국 · 부진 스타일 수', 'calc.plan.acc.counts.KOR.부진')}개, "
         f"중국 호조 {b.n(cnt['CHN']['호조'], '중국 · 호조 스타일 수', 'calc.plan.acc.counts.CHN.호조')}개·보통 {b.n(cnt['CHN']['보통'], '중국 · 보통 스타일 수', 'calc.plan.acc.counts.CHN.보통')}개·부진 {b.n(cnt['CHN']['부진'], '중국 · 부진 스타일 수', 'calc.plan.acc.counts.CHN.부진')}개입니다. ")
    hs = sorted(hojo, key=lambda t_: -(t_[1].get("sale_cy") or 0))[:3]
    if hs:
        t += "칸으로 보면 " + ", ".join(f"{RG[r['region']]} {cname(r['lifestyle'], r['cell'])} 칸이 {A.cell_txt(b, r['region'], r['lifestyle'], r['cell'])}" for i, r in hs) + "로 호조였습니다. "
    bs = sorted(bujin, key=lambda t_: -(t_[1].get("woc") or 0))[:2]
    if bs:
        t += ", ".join(f"{RG[r['region']]} {cname(r['lifestyle'], r['cell'])} 칸은 {A.cell_txt(b, r['region'], r['lifestyle'], r['cell'])}" for i, r in bs) + "로 부진이었습니다."
    cells_b = b.out(t.strip(), tag="칸 등급 · 호조·보통·부진")
    # 판매 상위 모델
    b = Blk()
    top3 = TOP[:3]
    cont = [s for s in top3 if s["part_cd"] in IN27]
    t = (f"{S26} 판매 상위 {b.n(len(top3), '상위 모델 수', '정의')}개는 " + ", ".join(f"{nm(s)}({cname(lab(s, 'lifestyle'), cell_of(s))}, {ST(b, s, 'sale', f'{S26} 판매(pcs)', 'q')}pcs)" for s in top3) + "입니다. ")
    if len(cont) == len(top3):
        t += f"세 모델 모두 {BASE}에 같은 품번으로 이어집니다." if len(top3) == 3 else f"모두 {BASE}에 같은 품번으로 이어집니다."
    elif not cont:
        t += f"이 모델들은 {BASE}에 같은 품번으로 이어지지 않습니다."
    else:
        t += ", ".join(nm(s) for s in cont) + f"만 {BASE}에 같은 품번으로 이어집니다."
    s1 = top3[0] if top3 else None
    if s1 and s1.get("kor_st") is not None and s1.get("chn_st") is not None:
        _wk = [f"{RG[r]} {A.APS(b, s1['part_cd'], r, 'wk_avg', '모델 주평균 기간 판매(pcs)', 'p')}pcs" for r in KC if A.APS(Blk(), s1['part_cd'], r, 'wk_avg', '') is not None]
        t += (f" 판매 1위 {nm(s1)}의 모델 한 주당 기간 판매는 " + "·".join(_wk) + f"입니다(판매율 한국 {ST(b, s1, 'kor_st', '한국 판매율(보조, %)')}%·중국 {ST(b, s1, 'chn_st', '중국 판매율(보조, %)')}%, 보조)." if _wk else "")
    top_b = b.out(t, tag=f"{S26} 판매 상위 모델")
    singles = [x for x in (ls_b, size_b, cells_b, top_b) if x]
    cand = ((X.PK.get("meta") or {}).get("acc_group") or {}).get("order_axis", {}).get("candidates") or []
    COLK = {c["key"]: (c["name"].split("(")[0] if "/" in c["name"] else c["name"]) for c in cand}
    COLK.update({"PRICE_BAND": "가격대", "lifestyle": "라이프스타일"})
    for col, d in O["singles"].items():
        for v, x in d.items():
            vs = {(x.get(r) or {}).get("verdict") for r in ("ALL", "KOR", "CHN")}
            if vs & {"확실", "엇갈림"}:
                sb = X.single_sure(col, v, nm=f"{COLK.get(col, col)} {x['name']}")
                if sb:
                    singles.append(sb)
    combos = X.combo_blocks()
    effects = X.effect_blocks()
    # 칸 메모
    b = Blk()
    if HM:
        segs = []
        for (ls, cell), regs in HM.items():
            ts = A.top_cell_style(ls, cell, 1)
            segs.append(f"{cname(ls, cell)}({'·'.join(RG[r] for r in regs)}" + (f", 판매 1위 {nm(ts[0])} {ST(b, ts[0], 'sale', f'{S26} 판매(pcs)', 'q')}pcs" if ts else "") + ")")
        t = (f"{S26}에 호조였는데 {BASE}에 모델이 없는 칸은 " + ", ".join(segs) + f"입니다. 이 칸은 {PLAN} 칸 계산식에서 물량이 잡히지 않으므로, 다시 넣을지는 PART 5 제안 방향 3에서 정합니다.")
    elif hojo:
        t = f"{S26}에 호조였던 칸은 모두 {BASE}에 모델이 있습니다."
    else:
        t = f"{S26}에는 한국·중국 모두 호조 칸이 없었습니다. 칸에 모델이 1개뿐이거나 모델 한 주당 기간 판매가 가운데값보다 적었기 때문입니다."
    if gone_ls:
        t += f" {S26} 라이프스타일 중 {'·'.join(gone_ls)}{kj(gone_ls[-1], '은', '는')} {BASE}에 모델이 없고"
        t += (f", {BASE}에는 {S26}에 없던 {'·'.join(new_ls)} 모델이 들어왔습니다." if new_ls else " 새로 들어온 라이프스타일은 없습니다.")
    elif new_ls:
        t += f" {BASE}에는 {S26}에 없던 {'·'.join(new_ls)} 라이프스타일 모델이 들어왔습니다."
    cells_note = b.out(t)

    # ── PART 2 시장 ──────────────────────────────────────────────
    GM = lambda ax, v, src: ((GA.get(ax) or {}).get(v) or {}).get("mkt", {}).get(src)
    GEV = lambda b_, ax, v, src, lb: b_.p(GM(ax, v, src), lb, f"gap.axes.{ax}.{v}.mkt.{src}")
    G28 = lambda b_, ax, v, lb: b_.p(GA[ax][v]["mlb28"], lb, f"gap.axes.{ax}.{v}.mlb28")

    def top_of(ax, src, n=2):
        rs = [(v, (r.get("mkt") or {}).get(src)) for v, r in (GA.get(ax) or {}).items()]
        rs = [(v, x) for v, x in rs if x]
        return sorted(rs, key=lambda t_: -t_[1])[:n]

    D_TOP = (top_of("design", "경쟁사", 1) or top_of("design", "인스타", 1) or [(None, None)])[0][0]
    M_TOP = (top_of("mat", "경쟁사", 1) or [(None, None)])[0][0] if "mat" in GA else None
    has_col = "color" in GA
    COL_TOP = {src: (top_of("color", src, 1) or [(None, None)])[0][0] for src in ("경쟁사", "인스타", "RED")} if has_col else {}
    mlb_col_ok = has_col and any((r.get("mlb28") or 0) > 0 for r in GA["color"].values())

    def verdict(src_top_design, src_top_mat, src_top_col):
        v = {}
        v["design"] = "자료 없음" if src_top_design is None else ("같음" if src_top_design == D_TOP else "다름")
        if M_TOP:
            v["mat"] = "자료 없음" if src_top_mat is None else ("같음" if src_top_mat == M_TOP else "다름")
        v["black"] = "자료 없음" if src_top_col is None else ("같음" if src_top_col == "black" else "다름")
        return v

    p2 = []
    TB = tmall_bag(it, S26)
    if TB:
        b = Blk()
        ks = sorted([(k, x) for k, x in TB["kw"].items() if x["n"] >= 3], key=lambda t_: -t_[1]["n_pct"])[:3]
        saw = (f"丰潮 API로 {S26} 판매 기간({md(X.SN.tmall_win[0])}~{md(X.SN.tmall_win[1])}) 티몰 {item_ko} 신상 판매량 상위 {b.n(TB['n'], '티몰 상품 수', TB['ref'])}개(MLB 제외)를 상품명 키워드로 나눴습니다. ")
        if ks:
            saw += "상품 수 비중은 " + ", ".join(f"{k} {b.p(x['n_pct'], f'티몰 {k} · 상품 수 비중(%)', TB['ref'])}%" for k, x in ks) + "였고, "
            saw += ("상품당 판매량은 전체 평균을 " + b.n(100, "상품당 판매량 기준값(전체 평균)", "정의") + "으로 놓으면 "
                    + ", ".join(f"{k.split('(')[0]} {b.n(x['per_vs_all'], f'티몰 {k} · 상품당 판매량(전체 평균 100)', TB['ref'])}" for k, x in ks if x["per_vs_all"] is not None) + "이었습니다.")
            k0, x0 = ks[0]
            hi = [k.split("(")[0] for k, x in ks if (x["per_vs_all"] or 0) > 100]
            imgs = x0["top"][:3]
            title = f"티몰 {item_ko}{kj(item_ko, '은', '는')} 상품명에 {k0.split('(')[0]}{kj(k0.split('(')[0], '이', '가')} 들어간 상품이 가장 많았습니다"
        else:
            saw += "소재·장식 키워드가 3개 이상 붙은 상품이 없어, 판매량 상위 상품만 사진으로 봅니다."
            hi, imgs, title = [], TB["top"], f"티몰 {item_ko} 판매량 상위 상품"
        _ci = (A.AP or {}).get("regions", {}).get("CHN", {}).get("item") or {}
        _cs, _cg = (_ci.get("cy") or {}).get("sale"), _ci.get("growth")
        cmp_ = ((f"MLB {S26} 중국 기간 판매는 {n0(_cs)}pcs" + (f"로 {S25} 같은 기간보다 {f1(abs(_cg))}% {'많습니다' if _cg >= 0 else '적습니다'}" if _cg is not None else "입니다")
                 + f"(판매율 {f1(sn['CHN'])}%, 보조).") if _cs is not None else f"MLB {S26} 중국 판매율(보조)은 {f1(sn['CHN'])}%입니다.")
        use = (f"상품당 판매량이 평균보다 많은 키워드({'·'.join(hi)})는 {PLAN} 중국 구성의 소재·장식 후보로 PART 5에서 확인합니다." if hi
               else f"티몰 키워드는 {PLAN} 구성 근거로 쓰지 않고, 판매량 상위 상품 사진만 참고합니다.")
        evx = list(b.ev) + [X.now_ev[2], (X.cl_ev[2] if not A.fw else X.sw_ev[2])]
        p2.append(dict(src="티몰", title=title, saw=saw, compare=cmp_, use=use, ev=evx, imgs=imgs, verdict=verdict(None, None, None)))
    mu = MK.get("musinsa") or {}
    if mu.get("n"):
        b = Blk()
        _keep = extra.get("mu_keep")
        _dz = {k: v for k, v in (mu.get("design") or {}).items() if k != "미분류" and v.get("pct") and (not _keep or re.search(_keep, k))}
        if _keep:   # 파우치 랭킹에 섞인 다른 품목(노트북 슬리브·패킹 큐브)은 자료 단계에서 빼고 남은 상품으로 비중을 다시 나눈다
            _nn = sum(v.get("n") or 0 for v in _dz.values()) or 1
            _dz = {k: dict(v, pct=round((v.get("n") or 0) * 100 / _nn, 1)) for k, v in _dz.items()}
        ds = sorted([(k, v["pct"]) for k, v in _dz.items()], key=lambda t_: -t_[1])[:3]
        rv = sorted(mu.get("reviews") or [], key=lambda t_: -(t_.get("mention_pct") or 0))
        low_t = min(mu.get("reviews") or [{}], key=lambda t_: t_.get("avg_grade") or 9)
        saw = f"무신사 {item_ko} 랭킹 상품 {b.n(mu['n'], '무신사 랭킹 상품 수', 'calc.market.musinsa.n')}개({md(mu['period'][0])}~{md(mu['period'][1])})의 디자인은 " + ", ".join(
            f"{k} {b.p(v, f'무신사 {k} 비중(%)', f'calc.market.musinsa.design.{k}.pct')}%" for k, v in ds) + "였습니다. "
        if rv:
            saw += (f"후기 {b.q(mu['n_reviews'], '무신사 후기 수', 'calc.market.musinsa.n_reviews')}건 중 " + ", ".join(f"{t_['theme']}{kj(t_['theme'], '을', '를')} 말한 후기가 {b.p(t_['mention_pct'], t_['theme'] + ' 언급 비중(%)', 'calc.market.musinsa.reviews')}%" for t_ in rv[:2])
                    + f"였고, 평점이 가장 낮은 주제는 {low_t['theme']}({b.p(low_t['avg_grade'], low_t['theme'] + ' 평균 평점', 'calc.market.musinsa.reviews')}점)이었습니다.")
        d0 = ds[0][0] if ds else None
        cmp_ = (f"무신사 1위 디자인 {d0}의 MLB {BASE} 비중은 {G28(b, 'design', d0, f'MLB {BASE} {d0} 비중(%)')}%입니다." if d0 in (GA.get("design") or {})
                else f"무신사 1위 디자인 {d0}{kj(d0, '은', '는')} MLB 디자인 분류에 없는 값이라 직접 비교하지 않았습니다." if d0 else "무신사 디자인 라벨이 없습니다.")
        use = (f"후기에서 가장 많이 말한 {rv[0]['theme']}은 {PLAN} 상세 페이지에 크기 치수로 먼저 적고, 평점이 가장 낮은 {low_t['theme']} 후기는 본발주 전 샘플 점검 항목에 넣습니다." if rv else f"{PLAN} 구성 근거로는 쓰지 않습니다.")
        p2.append(dict(src="무신사", title=f"무신사 {item_ko} 랭킹은 {d0}{kj(d0 or '', '이', '가')} 가장 많았습니다" if d0 else f"무신사 {item_ko} 랭킹", saw=saw, compare=cmp_, use=use,
                       ev=list(b.ev), verdict=verdict(d0, None, None)))
    br = MK.get("brands") or {}
    if br.get("n") and GA.get("design"):
        b = Blk()
        dd = top_of("design", "경쟁사", 2)
        mm = top_of("mat", "경쟁사", 2) if "mat" in GA else []
        saw = (f"경쟁 브랜드 {b.n(br['n_brand'], '경쟁 브랜드 수', 'calc.market.brands.n_brand')}개의 {item_ko} 상품 {b.n(br['n'], '경쟁사 상품 수', 'calc.market.brands.n')}개에서 디자인은 "
               + ", ".join(f"{v} {GEV(b, 'design', v, '경쟁사', f'경쟁사 {v} 비중(%)')}%" for v, _ in dd) + "였습니다. ")
        if mm:
            saw += "소재는 " + ", ".join(f"{DISP(v)} {GEV(b, 'mat', v, '경쟁사', f'경쟁사 {DISP(v)} 비중(%)')}%" for v, _ in mm) + "였습니다. "
        if COL_TOP.get("경쟁사"):
            saw += f"컬러는 {COL_TOP['경쟁사']} {GEV(b, 'color', COL_TOP['경쟁사'], '경쟁사', '경쟁사 ' + COL_TOP['경쟁사'] + ' 비중(%)')}%가 가장 많았습니다."
        cmp_ = f"MLB {BASE}의 디자인은 " + ", ".join(f"{v} {G28(b, 'design', v, f'MLB {BASE} {v} 비중(%)')}%" for v, _ in dd) + "입니다. "
        if mm:
            cmp_ += "소재는 " + ", ".join(f"{DISP(v)} {G28(b, 'mat', v, f'MLB {BASE} {DISP(v)} 비중(%)')}%" for v, _ in mm) + "입니다. "
        cmp_ += "경쟁사 카탈로그는 시즌을 나누지 않은 지금 판매 상품입니다."
        sig = [s for s in (G.get("acc_signal") or []) if s.get("src") == "경쟁사"]
        use = ("경쟁사 한 출처에서만 MLB보다 많은 값(" + "·".join(DISP(s["value"]) for s in sig[:3]) + ")은 신호로 두고 PART 5 결정에서 봅니다." if sig
               else f"경쟁사 비교에서 한 출처 신호는 없습니다.")
        p2.append(dict(src="경쟁사", title=f"경쟁사 {item_ko}{kj(item_ko, '은', '는')} {dd[0][0]}{kj(dd[0][0], '이', '가')} 가장 많았습니다" if dd else f"경쟁사 {item_ko}", saw=saw, compare=cmp_, use=use, ev=list(b.ev),
                       verdict=verdict(dd[0][0] if dd else None, mm[0][0] if mm else None, COL_TOP.get("경쟁사"))))
    ig = MK.get("insta") or {}
    if ig.get("season_posts"):
        b = Blk()
        dd = top_of("design", "인스타", 2)
        cc = top_of("color", "인스타", 2) if has_col else []
        saw = (f"인스타 {S26} 기간({md(X.iwin[0])}부터) {item_ko} 게시물 {b.n(ig['season_posts'], '인스타 시즌 게시물 수', 'calc.market.insta.season_posts')}건(계정 {b.n(ig['accounts'], '인스타 계정 수', 'calc.market.insta.accounts')}개)에서 디자인은 "
               + ", ".join(f"{v} {GEV(b, 'design', v, '인스타', f'인스타 {v} 비중(%)')}%" for v, _ in dd) + "였습니다. ")
        if cc:
            saw += "컬러는 " + ", ".join(f"{v} {GEV(b, 'color', v, '인스타', f'인스타 {v} 비중(%)')}%" for v, _ in cc) + "였습니다."
        d0 = dd[0][0] if dd else None
        cmp_ = (f"인스타 1위 디자인 {d0}의 MLB {BASE} 비중은 {G28(b, 'design', d0, f'MLB {BASE} {d0} 비중(%)')}%입니다." if d0 else "인스타 디자인 라벨이 없습니다.")
        use = (f"{PLAN} 기본 모양은 {BASE} 구성을 유지하고, 인스타 1위 디자인은 PART 5 시장 추가·신호와 함께 봅니다.")
        p2.append(dict(src="인스타", title=f"인스타 {item_ko} 게시물은 {d0}{kj(d0 or '', '이', '가')} 가장 많았습니다" if d0 else f"인스타 {item_ko} 게시물", saw=saw, compare=cmp_, use=use, ev=list(b.ev),
                       verdict=verdict(d0, (top_of("mat", "인스타", 1) or [(None, None)])[0][0] if "mat" in GA else None, COL_TOP.get("인스타"))))
    rd = (MK.get("red") or {}).get("season") or {}
    if rd.get("posts"):
        b = Blk()
        ddist = sorted(((rd.get("design") or {}).get("dist") or {}).items(), key=lambda t_: -t_[1])[:2]
        cdist = sorted(((rd.get("color") or {}).get("dist") or {}).items(), key=lambda t_: -t_[1])[:2]
        mdist = sorted(((rd.get("mat") or {}).get("dist") or {}).items(), key=lambda t_: -t_[1])[:1]
        saw = (f"샤오홍슈(RED) {S26} 기간 {item_ko} 게시물 {b.n(rd['posts'], 'RED 게시물 수', 'calc.market.red.season.posts')}건(작성자 {b.n(rd['authors'], 'RED 작성자 수', 'calc.market.red.season.authors')}명, {md(rd['period'][0])}~{md(rd['period'][1])})에서 ")
        parts_ = []
        if ddist:
            parts_.append("디자인은 " + ", ".join(f"{k} {b.p(v, f'RED {k} 비중(%)', f'calc.market.red.season.design.dist.{k}')}%" for k, v in ddist))
        if cdist:
            parts_.append("컬러는 " + ", ".join(f"{k} {b.p(v, f'RED {k} 비중(%)', f'calc.market.red.season.color.dist.{k}')}%" for k, v in cdist))
        if mdist:
            parts_.append("소재는 " + ", ".join(f"{DISP(k)} {b.p(v, f'RED {DISP(k)} 비중(%)', f'calc.market.red.season.mat.dist.{k}')}%" for k, v in mdist))
        saw += ", ".join(parts_) + "였습니다."
        d0 = ddist[0][0] if ddist else None
        cmp_ = (f"RED 1위 디자인 {d0}의 MLB {BASE} 비중은 {G28(b, 'design', d0, f'MLB {BASE} {d0} 비중(%)')}%입니다." if d0 in (GA.get("design") or {}) else "RED 디자인은 MLB 분류와 직접 비교하지 않았습니다.")
        if rd["posts"] < 30:
            cmp_ += " RED 게시물 수가 적어 참고로만 봅니다."
        use = f"중국 {PLAN} 구성은 RED 1위 디자인과 컬러를 본발주 때 다시 확인합니다."
        p2.append(dict(src="RED", title=f"RED {item_ko} 게시물은 {d0}{kj(d0 or '', '이', '가')} 가장 많았습니다" if d0 else f"RED {item_ko} 게시물", saw=saw, compare=cmp_, use=use, ev=list(b.ev),
                       verdict=verdict(d0, mdist[0][0] if mdist else None, cdist[0][0] if cdist else None)))

    def mshare(ax, v):
        return ((GA.get(ax) or {}).get(v) or {}).get("mlb28")
    claims_in = []
    if D_TOP:
        ds_ = mshare("design", D_TOP)
        claims_in.append(dict(key="design", claim=f"시장 {item_ko}{kj(item_ko, '은', '는')} {D_TOP}{kj(D_TOP, '이', '가')} 가장 많다", own=f"MLB {BASE}의 {D_TOP} 비중 {f1(ds_ or 0)}%",
                              action=(f"{D_TOP}{kj(D_TOP, '은', '는')} {BASE} 기본 구성에 있어 유지" if (ds_ or 0) >= 10 else "시장 추가·신호로 PART 5 결정에 올림")))
    if M_TOP:
        ms_ = mshare("mat", M_TOP)
        claims_in.append(dict(key="mat", claim=f"시장 {item_ko} 소재는 {DISP(M_TOP)}{kj(DISP(M_TOP), '이', '가')} 가장 많다", own=f"MLB {BASE}의 {DISP(M_TOP)} 비중 {f1(ms_ or 0)}%",
                              action=(f"{DISP(M_TOP)} 소재는 {BASE}에 있어 유지" if (ms_ or 0) >= 10 else "신호로 두고 참고 모델이 있으면 시험 상한을 계산")))
    if has_col:
        claims_in.append(dict(key="black", claim=f"시장 {item_ko} 컬러는 black이 가장 많다",
                              own=(f"MLB {BASE} black 비중 {f1(mshare('color', 'black') or 0)}%" if mlb_col_ok else f"{BASE} 컬러 발주가 아직 없음"),
                              action="black 비중은 본발주 때 컬러별 기간 판매와 함께 확인"))
    claims = grade_claims(claims_in, p2)

    # ── PART 4 구성 · 물량 · 컬러 ─────────────────────────────────
    b = Blk()
    t = (f"{BASE} 모델 {b.n(CNT['n27'], f'{BASE} 모델 수', 'calc.models27 (센 수)')}개를 모두 판정했습니다. 확대 후보는 {b.n(CNT['up'], '확대 후보 모델 수', 'calc.models27 (센 수)')}개, "
         f"유지(판단 보류)는 {b.n(CNT['hold'], '유지(판단 보류) 모델 수', 'calc.models27 (센 수)')}개, 근거 없음은 {b.n(CNT['nob'], '근거 없음 모델 수', 'calc.models27 (센 수)')}개, "
         f"지역 재배정은 {b.n(CNT['shift'], '지역 재배정 모델 수', 'calc.models27 (센 수)')}개, 제외 후보는 {b.n(CNT['cut'], '제외 후보 모델 수', 'calc.models27 (센 수)')}개입니다. ")
    if NOB:
        nc = sorted({cname(m["lifestyle"], m["fit"]) for m in NOB})
        t += f"근거 없음 모델은 {S26}에 같은 칸 모델이 없던 " + "·".join(nc) + " 모델입니다."
    p4 = dict(intro=b.out(t.strip()), qty=A.qty_block())
    rec_groups = A.rec_groups()
    b = Blk()
    t = f"{PLAN}에 추천하는 모델은 {BASE} 모델 {b.n(CNT['judged'], f'판정한 {BASE} 모델 수', 'calc.models27 (센 수)')}개" + ("에서 제외 후보를 뺀 모델입니다. " if CNT["cut"] else " 전부입니다. 제외 후보가 없습니다. ")
    if UPM:
        t += f"확대 후보 {b.n(CNT['up'], '확대 후보 모델 수', 'calc.models27 (센 수)')}개는 " + "·".join(sorted({cname(m['lifestyle'], m['fit']) for m in UPM})) + " 칸 모델입니다."
    else:
        t += "호조 칸에 든 모델이 없어 확대 후보는 없습니다."
    if HM:
        t += f" 호조 칸인데 {BASE}에 없는 칸은 PART 5에서 다시 넣을지 정합니다."
    rec_intro = b.out(t.strip())
    cut_note = X.cut_note()
    color_blocks = X.color_blocks()
    _mc = X.market_color_block()
    if _mc:
        color_blocks.append(_mc)
    col_rank = X.col_rank(COLK)

    # ── 제안 3방향 · PART 5 ─────────────────────────────────────
    CO = X.C["color"]["region"]
    sure_hi = {r: [(f, x) for f, x in CO[r]["fam"].items() if x.get("verdict") == "확실" and x.get("dir") == "높음"] for r in KC}
    # 방향 1: 호조 상품 새 컬러
    b = Blk()
    best = None
    for s in TOP:
        k_ = (lab(s, "lifestyle"), cell_of(s))
        if any((r, *k_) in ri and rows[ri[(r, *k_)]].get("cls") == "호조" for r in KC):
            best = s
            break
    if best:
        k_ = (lab(best, "lifestyle"), cell_of(best))
        hreg = [r for r in KC if (r, *k_) in ri and rows[ri[(r, *k_)]].get("cls") == "호조"]
        _bs = [f"{RG[r]} {A.APS(b, best['part_cd'], r, 'sale', f'{S26} 기간 판매(pcs)')}pcs" for r in KC if A.APS(Blk(), best['part_cd'], r, 'sale', '') is not None]
        t = (f"방향 1(호조 상품 새 컬러): {cname(*k_)} 칸은 {'·'.join(RG[r] for r in hreg)}에서 호조였고, 이 칸 판매 1위 {nm(best)}({best['part_cd']}){kj(nm(best), '은', '는')} {S26} 기간 판매 "
             + ("·".join(_bs) if _bs else f"{ST(b, best, 'sale', f'{S26} 판매(pcs)', 'q')}pcs") + f"였습니다(판매율 {ST(b, best, 'st', f'{S26} 판매율(보조, %)')}%, 보조). ")
        t += (f"이 모델은 {BASE}에 같은 품번으로 이어지므로 {PLAN}에는 새 컬러를 더합니다. " if best["part_cd"] in IN27
              else f"이 모델은 {BASE}에 같은 품번으로 이어지지 않으므로 {PLAN}에 이어서 구성할지와 새 컬러를 함께 정합니다. ")
    else:
        t = f"방향 1(호조 상품 새 컬러): {S26}에 호조 칸 모델이 없어 새 컬러를 더할 기준 모델이 없습니다. "
    sh = [(r, f, x) for r in KC for f, x in sure_hi[r]]
    if sh:
        t += "컬러는 " + S26 + "·" + S25 + " 모두 지역 평균보다 잘 팔린(판매율 기준) " + ", ".join(f"{RG[r]} {f}(판매율 {b.p(x['st'], f'{RG[r]} · {f} 컬러 판매율(보조, %)', f'calc.color.region.{r}.fam.{f}.st')}%, 보조)" for r, f, x in sh) + "입니다."
    else:
        t += f"다만 {S26}·{S25} 두 해 모두 지역 평균보다 잘 팔린 컬러(판매율 기준)가 없어, 새 컬러는 지금 정하지 않고 본발주 때 {S26} 컬러별 기간 판매로 고릅니다."
    d1 = b.out(t)
    # 방향 2: 시장에 있는데 MLB에 없는 상품
    b = Blk()
    ADDS = X.ADDS
    NSZ = G.get("adds_nosize") or []   # 12/22 두 출처 확인됐지만 참고 모델이 없어 시험 물량을 못 정한 구성(후보)
    sigs = G.get("acc_signal") or []
    if ADDS:
        segs = []
        for i, a in enumerate(ADDS):
            spec = a.get("spec") or {}
            nm_ = cname(a["lifestyle"], a.get("fit")) + " " + " ".join(DISP(spec[k]) for k in ("design", "mat") if spec.get(k))
            g0 = max(a["gaps"], key=lambda g_: g_["gap"])
            src_ = ["경쟁사"] + [c for c in (g0.get("confirm") or []) if c != "경쟁사"]
            qs = []
            for r in KC:
                if (a.get("trial") or {}).get(r, {}).get("total"):
                    qs.append(f"{RG[r]} {b.q(a['trial'][r]['total'], f'{nm_} 시험 상한 · {RG[r]}(pcs)', f'gap.adds.{i}.trial.{r}.total')}pcs")
            _ml = (f"MLB {BASE}에는 {a['lifestyle']} 모델이 없음" if not g0.get("n_models") else f"MLB {a['lifestyle']} 모델 중 {b.p(g0['mlb28'], f'{nm_} MLB 비중(%)', f'gap.adds.{i}.gaps')}%")
            segs.append(f"{nm_.strip()} {b.n(a['n'], f'{nm_} 시장 추가 모델 수', f'gap.adds.{i}.n')}개({a['lifestyle']} 시장 상품 중 {DISP(g0['value'])} {b.p(g0['mkt'], f'{nm_} 시장 비중(%)', f'gap.adds.{i}.gaps')}% · {_ml}, "
                        + "·".join(dict.fromkeys(src_)) + " 확인" + (", 시험 상한 " + "·".join(qs) if qs else "") + ")")
        t = "방향 2(시장에 있는데 MLB에 없는 상품): 두 출처 이상에서 시장 비중이 MLB보다 10%p 넘게 큰 구성은 " + ", ".join(segs) + "입니다. 이 모델은 시험 상한 안에서 추가해 테스트해 봅니다. "
    elif NSZ:
        t = "방향 2(시장에 있는데 MLB에 없는 상품): 두 출처 이상에서 MLB보다 10%p 넘게 많은 시장 구성은 있지만, 모두 시험 물량을 계산할 MLB 참고 모델이 없습니다. "
    else:
        t = "방향 2(시장에 있는데 MLB에 없는 상품): 두 출처 이상에서 MLB보다 10%p 넘게 많은 시장 구성은 없습니다. "
    if NSZ:
        segs = []
        for i, a in enumerate(NSZ[:3]):
            g0 = max(a["gaps"], key=lambda g_: g_["gap"])
            src_ = ["경쟁사"] + [c for c in (g0.get("confirm") or []) if c != "경쟁사"]
            nv_ = f"{a['lifestyle']} {DISP(g0['value'])}"
            segs.append(f"{nv_}(시장 {b.p(g0['mkt'], f'{nv_} 시장 비중(%)', f'gap.adds_nosize.{i}.gaps')}% · MLB {b.p(g0['mlb28'], f'{nv_} MLB 비중(%)', f'gap.adds_nosize.{i}.gaps')}%, " + "·".join(dict.fromkeys(src_)) + " 확인)")
        t += ("이 밖에 " if ADDS else "") + "참고 모델이 없는 구성 " + ", ".join(segs) + "은 시험 물량을 정할 수 없어 물량 없이 후보로만 둡니다. "
    sr = sorted([s for s in sigs if s.get("ref") and (s.get("trial") or {}).get("KOR")], key=lambda s: (s.get("mlb28") or 0) > 0)
    sn_ = [s for s in sigs if not s.get("ref")]
    if sr:
        s = sr[0]
        k_ = sigs.index(s)
        sv_, ss_ = DISP(s["value"]), s["src"]
        t += (f"한 출처 신호 중 {sv_}{kj(sv_, '은', '는')} MLB {BASE} 비중 {b.p(s.get('mlb28') or 0, f'MLB {sv_} 비중(%)', f'gap.acc_signal.{k_}.mlb28')}%인데 {ss_} 비중이 {b.p(s['mkt'], f'{sv_} {ss_} 비중(%)', f'gap.acc_signal.{k_}.mkt')}%이고, "
              f"MLB {S26} {s['ref']['name']}({s['ref']['part']}) 판매로 계산한 시험 상한은 한국 {b.q(s['trial']['KOR']['total'], '신호 시험 상한 · 한국(pcs)', f'gap.acc_signal.{k_}.trial.KOR.total')}pcs, "
              f"중국 {b.q(s['trial']['CHN']['total'], '신호 시험 상한 · 중국(pcs)', f'gap.acc_signal.{k_}.trial.CHN.total')}pcs입니다. ")
    if sn_:
        t += "참고할 MLB 모델이 없는 신호(" + "·".join(DISP(s["value"]) for s in sn_[:3]) + ")는 물량 없이 후보로만 둡니다."
    d2 = b.out(t.strip())
    # 방향 3: 호조 상품 업그레이드
    b = Blk()
    if HM:
        seg = []
        for (ls, cell), regs in HM.items():
            for r in regs:
                if (r, ls, cell) in pi:
                    p_ = PROP[pi[(r, ls, cell)]]
                    seg.append(f"{RG[r]} {cname(ls, cell)} {b.q(p_['vol'], f'{RG[r]} · {cname(ls, cell)} · 모델 1개 다시 넣을 때 칸 계산값(pcs)', f'calc.plan.acc.prop.{pi[(r, ls, cell)]}.vol')}pcs")
        t = (f"방향 3(호조 상품 업그레이드): {S26} 호조 칸인데 {BASE}에 모델이 없는 칸이 {b.n(len(HM), '호조인데 기준 구성에 없는 칸 수', 'calc.plan.acc.alloc.rows (센 수)')}개입니다. "
             f"이 칸의 {S26} 판매 상위 모델에서 소재·장식을 바꾼 업그레이드 모델을 칸마다 1개씩 다시 넣어도 지역 물량 합계는 그대로이고, 이 칸은 칸 계산값 " + (", ".join(seg) if seg else "") + "의 비중만큼 지역 물량을 나눠 받습니다.")
    elif UPM:
        g0 = UPM[0]
        t = (f"방향 3(호조 상품 업그레이드): 호조 칸 모델은 모두 {BASE}에 있습니다. 확대 후보 {b.n(len(UPM), '확대 후보 모델 수', 'calc.models27 (센 수)')}개 가운데 "
             f"{g0['name']}({g0['code']}) 같은 호조 칸 모델의 소재·장식을 바꾼 업그레이드안은 {S27 if not A.fw else S26} 기간 판매를 보고 더할지 정합니다.")
    else:
        t = f"방향 3(호조 상품 업그레이드): 호조 칸이 {BASE}에 이어진 모델이 없어 업그레이드할 기준 모델이 없습니다."
    d3 = b.out(t)
    # 지역 물량
    b = Blk()
    AL = A.AL
    _vs = AL["vs_stor_pct"]

    def _rs(r, end):   # 12/22: 26 시즌 입고가 0이면(중국 이월 재고만 판매) 입고 대비를 쓰지 않는다
        v = _vs.get(r)
        if v is None:
            return f"{RG[r]} {A.AT(b, 'total', r, f'{PLAN} 물량(pcs)')}pcs" + (f"({S26} {RG[r]} 시즌 입고 없음, 이월 재고로만 판매)" ) + ("입니다. " if end else ", ")
        return (f"{RG[r]} {A.AT(b, 'total', r, f'{PLAN} 물량(pcs)')}pcs로 {S26} {RG[r]} 입고보다 {A.AT(b, 'vs_stor_pct', r, f'{S26} 입고 대비(%)', 'a')}% "
                + (("적습니다. " if v < 0 else "많습니다. ") if end else ("적고, " if v < 0 else "많고, ")))
    t = f"{PLAN} 물량 계산 결과는 " + _rs("KOR", False) + _rs("CHN", True)
    if (_vs.get("KOR") or 0) < 0 or (_vs.get("CHN") or 0) < 0:
        t += (f"지역 물량은 {S26}에 팔린 만큼의 판매 예상에 목표 재고만 더한 값이라, {S26} 기간 판매가 입고에 못 미칠수록(판매율 한국 {SUM(b, 'KOR', 'cy.st', f'{S26} 판매율(보조, %)')}%·중국 {SUM(b, 'CHN', 'cy.st', f'{S26} 판매율(보조, %)')}%, 보조) {S26} 입고보다 적게 나옵니다. ")
    carry = {r: sum((x.get("carry_stock") or 0) for x in rows if x["region"] == r) for r in KC}
    if any(carry.values()):
        t += "이어지는 같은 품번의 지금 재고는 " + ", ".join(f"{RG[r]} {b.q(carry[r], f'{RG[r]} · 이어지는 품번 재고 합계(pcs)', 'calc.plan.acc.alloc.rows (carry_stock 합)')}pcs" for r in KC if carry[r]) + "를 뺐습니다. "
    reg_b = b.out(t.strip())

    # ── 맨 위 결론 · 헤드라인 ─────────────────────────────────────
    hs1 = sorted(hojo, key=lambda t_: -(t_[1].get("sale_cy") or 0))
    top_new = []
    b = Blk()
    if HM:
        hm_txt = "·".join(cname(*k) for k in HM)
        reason = f"{S26} 호조 칸 {hm_txt}에 {BASE} 모델이 없기 때문에"
        concl = f"{PLAN}는 {BASE} 모델 {b.n(CNT['n27'], f'{BASE} 모델 수', 'calc.models27 (센 수)')}개를 유지하고, 빠진 호조 칸에 모델을 다시 넣는 안을 결정에 올립니다"
    elif UPM:
        r0 = next((r for i, r in hs1 if (r['lifestyle'], r['cell']) in {(m['lifestyle'], m['fit']) for m in UPM}), hs1[0][1] if hs1 else None)
        reason = (f"{S26} {cname(r0['lifestyle'], r0['cell'])} 칸이 {RG[r0['region']]}에서 {A.cell_txt(b, r0['region'], r0['lifestyle'], r0['cell'])}로 호조였고 {BASE}에 이 칸 모델이 있기 때문에"
                  if r0 else f"{S26} 호조 칸 모델이 {BASE}에 이어지기 때문에")
        concl = f"{PLAN}는 {BASE} 모델 {b.n(CNT['n27'], f'{BASE} 모델 수', 'calc.models27 (센 수)')}개를 유지하고 확대 후보 {b.n(CNT['up'], '확대 후보 모델 수', 'calc.models27 (센 수)')}개를 먼저 늘립니다"
    elif not hojo:
        reason = (f"{S26}에 호조 칸이 없었고 {BASE} 모델 {b.n(CNT['n27'], f'{BASE} 모델 수', 'calc.models27 (센 수)')}개 중 {b.n(CNT['nob'], '근거 없음 모델 수', 'calc.models27 (센 수)')}개가 판매 이력이 없는 칸의 모델이기 때문에")
        concl = f"{PLAN}는 {BASE} 모델을 유지하되 판매 이력이 없는 칸의 모델은 품목 모델당 평균 물량 비중으로 지역 물량을 나눠 받습니다"
    else:
        reason = f"{BASE} 모델이 {S26} 호조 칸에 들지 않고 모든 지역에서 부진인 모델도 없기 때문에"
        concl = f"{PLAN}는 {BASE} 모델 {b.n(CNT['n27'], f'{BASE} 모델 수', 'calc.models27 (센 수)')}개를 유지하고 칸 계산식 물량 안에서 판매를 봅니다"
    top_new.append(b.out(f"{reason}, {concl}. 물량은 품목 계산식(목표 재고 주수 {b.n(LEAD, '목표 재고 주수(주)', 'calc.plan.acc.lead_weeks')}주)으로 합계 {A.AT(b, 'total', 'total', f'{PLAN} 물량 합계(pcs)')}pcs입니다."))
    T1 = None   # 구성
    if UPM:
        b = Blk()
        g = {}
        for m in UPM:
            g.setdefault((m["lifestyle"], m["fit"]), []).append(m)
        (ls, cell), mm = max(g.items(), key=lambda kv: len(kv[1]))
        hr = [r for r in KC if (r, ls, cell) in ri and rows[ri[(r, ls, cell)]].get("cls") == "호조"]
        if hr:
            r = hr[0]
            T1 = (b.out(f"{RG[r]} {cname(ls, cell)} 칸이 {A.cell_txt(b, r, ls, cell)}로 호조였기 때문에, "
                                 f"{PLAN} 구성은 이 칸의 {BASE} 모델 {b.n(len(mm), '묶음 모델 수', 'calc.models27 (센 수)')}개를 확대 후보로 먼저 늘립니다."))
    trk = [(i, r) for i, r in A.trial_rows() if r["region"] in KC]
    if trk and T1 is None:
        b = Blk()
        i, r = max(trk, key=lambda t_: t_[1]["trial_k"])
        why_ = "판매 이력이 없는 칸" if not r.get("n") else f"등급이 {r.get('cls')}인 칸"
        rg_ = RG[r["region"]]
        T1 = (b.out(f"{RG[r['region']]} {cname(r['lifestyle'], r['cell'])}{kj(cname(r['lifestyle'], r['cell']), '은', '는')} {S26} {why_}인데 {BASE} 모델이 {b.n(r['m'], f'{rg_} 칸 {BASE} 모델 수', f'calc.plan.acc.alloc.rows.{i}.m')}개 들어왔기 때문에, "
                             f"이 칸 모델은 시험 상한(모델당 {b.q(r['trial_cap'], '시험 상한(모델당 pcs)', f'calc.plan.acc.alloc.rows.{i}.trial_cap')}pcs)까지만 넣고 팔리면 리오더합니다."))
    pl = [(i, r) for i, r in enumerate(rows) if r.get("pool_k") and r["region"] in KC]
    if T1 is None and pl:
        b = Blk()
        i, r = max(pl, key=lambda t_: t_[1]["pool_k"])
        T1 = b.out(f"{RG[r['region']]} {cname(r['lifestyle'], r['cell'])}{kj(cname(r['lifestyle'], r['cell']), '은', '는')} {S26}에 판매가 없던 칸인데 {BASE} 모델이 "
                   f"{b.n(r['pool_k'], '칸 모델 수', f'calc.plan.acc.alloc.rows.{i}.pool_k')}개 들어왔기 때문에, 이 칸 모델은 지역 물량(품목 전체 계산값)을 품목 모델당 평균 물량 비중으로 나눠 받습니다.")
    if T1 is None:
        b = Blk()
        hc = sorted({cname(m["lifestyle"], m["fit"]) for m in X.hold_m})
        nxt = S27 if not A.fw else S26
        T1 = b.out(f"{BASE} 모델 {b.n(len(X.hold_m), '유지(판단 보류) 모델 수', 'calc.models27 (센 수)')}개가 든 {'·'.join(hc)} 칸이 {S26}에 호조가 아니었고 모든 지역에서 부진인 칸도 아니었기 때문에, "
                   f"{PLAN} 구성은 이 모델을 유지(판단 보류)하고 {nxt} 기간 판매를 본 뒤 리오더합니다.") if X.hold_m else \
            b.out(f"{BASE} 모델에 확대·제외 판정이 없기 때문에, {PLAN} 구성은 {BASE} 모델을 그대로 이어 갑니다.")
    top_new.append(T1)
    if sh:
        b = Blk()
        top_new.append(b.out(", ".join(f"{RG[r]} {f}" for r, f, x in sh) + f" 컬러가 {S26}·{S25} 모두 지역 평균보다 잘 팔렸기(판매율 기준) 때문에, {PLAN} 새 컬러는 "
                             + ", ".join(f"{f}({RG[r]} 판매율 {b.p(x['st'], f'{RG[r]} · {f} 컬러 판매율(보조, %)', f'calc.color.region.{r}.fam.{f}.st')}%, 보조)" for r, f, x in sh) + "로 더합니다."))
    else:
        top_new.append(Blk().out(f"{S26}·{S25} 두 해 모두 지역 평균보다 잘 팔린 컬러(판매율 기준)가 없기 때문에, {PLAN} 새 컬러는 지금 정하지 않고 본발주 때 {S26} 컬러별 기간 판매로 고릅니다."))
    b = Blk()
    _vt = AL["vs_stor_pct"].get("total")
    _lo = _vt is not None and _vt < 0
    top_new.append(b.out((f"{S26} 기간 판매가 시즌 입고에 못 미쳤고(판매율 한국 {SUM(b, 'KOR', 'cy.st', f'{S26} 판매율(보조, %)')}%·중국 {SUM(b, 'CHN', 'cy.st', f'{S26} 판매율(보조, %)')}%, 보조) 지역 물량을 품목 판매 예상과 "
                          if _lo else "지역 물량을 품목 판매 예상과 ")
                         + f"목표 재고 주수 {b.n(LEAD, '목표 재고 주수(주)', 'calc.plan.acc.lead_weeks')}주({A.GRP or '기타 용품'} 리드타임)로 계산했기 때문에, "
                         f"{PLAN} 물량은 한국 {A.AT(b, 'total', 'KOR', f'{PLAN} 물량(pcs)')}pcs, 중국 {A.AT(b, 'total', 'CHN', f'{PLAN} 물량(pcs)')}pcs" + ((f"로 {S26} 시즌 전체 입고보다 {A.AT(b, 'vs_stor_pct', 'total', f'{S26} 입고 대비(%)', 'a')}% "
                         f"{'적습니다' if _lo else '많습니다'}.") if _vt is not None else f"입니다({S26} 시즌 입고 없음, 이월 재고로만 판매).") + (" 빠진 호조 칸에 모델을 다시 넣어도 지역 물량 합계는 그대로입니다." if HM else "")))
    b = Blk()
    if ADDS:
        a = ADDS[0]
        spec = a.get("spec") or {}
        g0 = max(a["gaps"], key=lambda g_: g_["gap"])
        _ml = (f"MLB {BASE}에는 {a['lifestyle']} 모델이 없기" if not g0.get("n_models") else f"MLB {a['lifestyle']} 모델 중에는 {b.p(g0['mlb28'], 'MLB 비중(%)', 'gap.adds.0.gaps')}%이기")
        top_new.append(b.out(f"{a['lifestyle']} 시장 상품 중 {DISP(g0['value'])} 비중은 {b.p(g0['mkt'], '시장 비중(%)', 'gap.adds.0.gaps')}%인데 {_ml} 때문에, "
                             f"{PLAN}에 {cname(a['lifestyle'], a.get('fit'))} {DISP(spec.get('design') or spec.get('mat') or g0['value'])} 모델 {b.n(a['n'], '시장 추가 모델 수', 'gap.adds.0.n')}개를 시험 상한 안에서 추가해 테스트해 봅니다."))
    elif sr:
        s = sr[0]
        top_new.append(b.out(f"{s['src']} 한 출처에서만 {DISP(s['value'])} 비중이 MLB보다 컸기 때문에, {DISP(s['value'])}{kj(DISP(s['value']), '은', '는')} 시장 추가가 아니라 신호로 두고 시험 상한 안에서 넣을지 PART 5에서 정합니다."))
    elif NSZ:
        a = NSZ[0]
        g0 = max(a["gaps"], key=lambda g_: g_["gap"])
        top_new.append(b.out(f"{a['lifestyle']} 시장 상품 중 {DISP(g0['value'])} 비중은 {b.p(g0['mkt'], '시장 비중(%)', 'gap.adds_nosize.0.gaps')}%로 MLB {b.p(g0['mlb28'], 'MLB 비중(%)', 'gap.adds_nosize.0.gaps')}%보다 높지만 시험 물량을 계산할 MLB 참고 모델이 없기 때문에, "
                             f"{PLAN}에는 시장 추가 모델을 넣지 않고 이 구성을 후보로만 둡니다."))
    else:
        top_new.append(b.out(f"두 출처 이상에서 MLB보다 {b.n(10, '시장 추가 기준(%p)', '정의')}%p 넘게 많은 시장 구성이 없기 때문에, {PLAN}에 시장 추가 모델은 넣지 않습니다."))
    head_lines = [top_new[0]["text"].split(". 물량은")[0] + ".",
                  (f"· 구성 — 확대 후보 {CNT['up']}개를 먼저 늘리고" if UPM else f"· 구성 — {BASE} 모델을 모두 유지하고") + (", 빠진 호조 칸은 다시 넣을지 PART 5에서 정합니다." if HM else ", 시험 칸은 시험 상한까지만 넣습니다."),
                  f"· 물량 — 품목 계산식(목표 재고 주수 {LEAD}주)으로 합계 {n0(AL['total']['total'])}pcs입니다.",
                  ("· 시장 — 두 출처 이상 확인된 구성은 시험 상한 안에서 추가해 테스트해 봅니다." if ADDS else ("· 시장 — 두 출처 이상 확인된 구성은 참고할 MLB 모델이 없어 물량 없이 후보로 둡니다." if NSZ else "· 시장 — 두 출처 이상 확인된 추가 구성은 없고, 한 출처 신호는 PART 5 결정으로 올립니다."))]
    b = Blk()
    b.ev = list(top_new[0]["ev"]) + [{"ref": "calc.models27 (센 수)", "value": CNT["up"], "label": "확대 후보 모델 수"},
                                    {"ref": "calc.plan.acc.lead_weeks", "value": LEAD, "label": "목표 재고 주수(주)"},
                                    {"ref": "calc.plan.acc.alloc.total.total", "value": AL["total"]["total"], "label": f"{PLAN} 물량 합계(pcs)"}]
    headline = b.out("\n".join(head_lines))

    p5 = [d1, d2, d3, reg_b, A.trial_block(), A.init_compare(), X.p5_tail()]
    gaps = list(extra.get("gaps_pre") or [])
    if not A.fw:
        gaps.append(f"{S27} 판매는 2월 이후에 시작해, {S27} 발주 모델의 판매 결과는 아직 없습니다. {PLAN} 가이드는 {S26} 판매와 {S27} 발주 구성으로만 정했습니다.")
    else:
        gaps.append(f"{S26}는 시즌 진행 중({X.WK} 기준)이라 기간 판매가 시즌 마감 때보다 적습니다. 칸 물량의 기간 판매는 전년 같은 주 진도로 나눠 시즌 전체로 늘린 값입니다.")
        if not X.HAS_PRE:
            gaps.append(f"{S27} RAW 모델에는 아직 선발주가 없어 {PLAN} 컬러 비중은 비교하지 못했습니다.")
    gaps.append(f"{BASE} 모델 대부분이 새 품번이라 같은 칸 등급으로 판정했습니다. 판매 시즌에 없던 칸의 모델은 근거 없음이고, 품목 모델당 평균 물량 비중으로 지역 물량을 나눠 받습니다.")
    if not A.GRP:
        gaps.append(f"기타 용품 리드타임이 정해지지 않아 목표 재고 주수를 {LEAD}주로 가정했습니다. 리드타임이 정해지면 물량을 다시 계산합니다.")
    gaps.append("시장 디자인·소재 비교는 경쟁사·인스타·RED 라벨이고, MLB 디자인은 형태 칸과 상품명, MLB 소재는 상품 기획 자료의 소재 칸으로 맞췄습니다.")
    gaps.append("경쟁사 카탈로그는 시즌을 나누지 않은 1회 수집분입니다.")
    if "Premium" in gone_ls and "Oldmoney" in new_ls:
        gaps.append(f"{S26} Premium 칸이 {BASE}에 없고 {BASE}에 Oldmoney 모델이 새로 들어왔습니다. 라벨 이름이 Premium에서 Oldmoney로 바뀐 것인지는 확인 필요입니다. 바뀐 것이라면 빠진 Premium 호조 칸은 Oldmoney 칸으로 이어진 것으로 다시 판정합니다.")
    gaps += list(extra.get("gaps") or [])

    decisions_extra = [
        dict(question=f"호조 상품에 새 컬러를 더할까?", options=["본발주 때 컬러별 기간 판매로 새 컬러를 고릅니다", f"{BASE} 컬러 그대로 둡니다"] if not sh else ["두 해 모두 높았던 컬러를 더합니다", f"{BASE} 컬러 그대로 둡니다"],
             recommend=("본발주 때 컬러별 기간 판매로 새 컬러를 고릅니다" if not sh else "두 해 모두 높았던 컬러를 더합니다"), why=d1["text"]),
        dict(question="시장에 있는데 MLB에 없는 상품을 시험할까?", options=["시험 상한 안에서 넣습니다", "후보로만 둡니다"],
             recommend=("시험 상한 안에서 넣습니다" if (ADDS or sr) else "후보로만 둡니다"), why=d2["text"]),
        dict(question=(f"호조인데 {BASE}에 없는 칸에 업그레이드 모델을 다시 넣을까?" if HM else "호조 상품 업그레이드 모델을 더할까?"),
             options=(["칸마다 1개씩 다시 넣습니다", "넣지 않습니다"] if HM else [f"{S27 if not A.fw else S26} 기간 판매를 보고 정합니다", "지금 더합니다"]),
             recommend=("칸마다 1개씩 다시 넣습니다" if HM else f"{S27 if not A.fw else S26} 기간 판매를 보고 정합니다"), why=d3["text"]),
    ]
    out = dict(stem=stem, title=(f"{stem} {PLAN} — {S26} 판매와 {S27} 발주(결과)로 본 {PLAN} 가이드" if not A.fw else f"{stem} {PLAN} — {S26} 판매({SW} 비교)와 {S27} RAW로 본 {PLAN} 방향"),
               as_of=X.SN.sales_week, top1_label="구성",
               top=top_new, rec=dict(intro=rec_intro, groups=rec_groups), headline=headline, color=color_blocks, col_rank=col_rank,
               p1=dict(intro=p1_intro, method=p1_method, singles=singles, combos=combos, effects=effects, cells_note=cells_note),
               p2=p2, p3=claims, p4=p4, p5=p5, gaps=gaps, rules=A.rules(), counts=CNT,
               decisions_extra=decisions_extra, cut_note=cut_note, insight_so={k: Blk().out(v) for k, v in (extra.get("insight_so") or {}).items()}, fw_fix=extra.get("fw_fix", []))
    # 라벨값 이름에 든 숫자(10~14만·Above 3cm 등)는 계산값이 아니라 이름이므로 정의 근거를 붙인다
    LBLN = sorted({str(v) for s in X.CYL + (X.PK["internal"]["styles"].get("ny_all") or []) for v in (s.get("labels") or {}).values()
                   if isinstance(v, str) and re.search(r"\d", v)} | {f"{RG[r]} {cname(x['lifestyle'], x['cell'])}" for x in rows for r in KC if re.search(r"\d", x["cell"] or "")}, key=len, reverse=True)

    def lbl_ev(o):
        if isinstance(o, dict):
            if isinstance(o.get("text"), str) and isinstance(o.get("ev"), list):
                tt = o["text"] + " " + (o.get("saw") or "")
                for L in LBLN:
                    if L in tt:
                        for d_ in re.findall(r"\d+(?:\.\d+)?", L):
                            v = float(d_)
                            o["ev"].append({"ref": "정의", "value": int(v) if v.is_integer() else v, "label": f"라벨값 이름에 든 숫자 — {L}"})
            for v in o.values():
                lbl_ev(v)
        elif isinstance(o, list):
            for x in o:
                lbl_ev(x)
    lbl_ev(out)
    for x in out["p2"]:
        tt = x.get("saw") or ""
        for L in LBLN:
            if L in tt:
                for d_ in re.findall(r"\d+(?:\.\d+)?", L):
                    v = float(d_)
                    x["ev"].append({"ref": "정의", "value": int(v) if v.is_integer() else v, "label": f"라벨값 이름에 든 숫자 — {L}"})
    _s = json.dumps(out, ensure_ascii=False)
    for a_, b_ in JFIX:
        _s = _s.replace(a_, b_)
    out = json.loads(_s)
    run(A, out)
    return A, out

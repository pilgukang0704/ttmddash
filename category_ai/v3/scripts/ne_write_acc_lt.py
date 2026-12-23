"""12/22 새 판 용품 원고 — 리드타임 미정 품목(양말 SOX · 기타 ACC ETC)용 얇은 틀.
공용 틀 scripts/ne_write_acc.py 의 Acc 를 그대로 쓰고, 모자 전용 문장(볼캡 Fit·크라운·모자 리드타임)이 나오는 곳만 바꾼다.
  - 칸 = 라이프스타일 × <cell_ko>(양말 = 길이, 기타 ACC = 소품 종류). 의류 핏·기장 축, 모자 Fit 설명은 쓰지 않는다.
  - 목표 재고 주수: 양말·기타 ACC 리드타임은 사용자 미정이다. 계산은 같은 부서 기본값(plan/acc_groups.json v2_params.target_woc.ETC_ACC)을 쓰고,
    화면에는 '리드타임 미정, n주로 가정'을 밝힌다(값은 calc.plan.acc.lead_weeks 에서 읽음, 손으로 적지 않음).
scripts/ne_write_SOX.py · ne_write_SOX_FW.py · ne_write_ETC.py · ne_write_ETC_FW.py 만 부른다.
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from ne_write_acc import Acc, Blk, run, RG, josa, CONST_RX  # noqa: F401

# 상품명 속 숫자(3족세트·2족세트 등)는 계산 결과가 아니라 이름이라 '정의' 근거를 붙인다(이 틀을 쓰는 품목에서만)
CONST_RX.extend([(r"(\d)족", "상품명 속 켤레 수"), (r"(\d)Pack", "라벨값 이름 속 팩 수")])


class AccLT(Acc):
    def __init__(self, stem, item_ko, cell_ko, cell_what):
        super().__init__(stem, item_ko)
        self.stem = stem
        self.cell_ko = cell_ko          # 화면 칸 이름(길이 · 소품 종류)
        self.cell_what = cell_what      # 칸 설명(양말 길이 Low·Mid·Crew 등)
        # 칸 축이 비어 있는 품목(기타 ACC: 소품 세부 칸 FIT_INFO1이 모두 TBA)은 라이프스타일만 칸으로 쓴다
        self.cell_txt = f"라이프스타일 × {cell_ko}({cell_what})" if cell_ko else f"라이프스타일({cell_what})"
        self.cell_short = f"라이프스타일 × {cell_ko}" if cell_ko else "라이프스타일"

    # 12/22 용품 v2: 기간 판매 계산(review/new/<STEM>_accp.json) 값을 근거와 함께 읽는다.
    #   경로 예 "regions.KOR.cells[Daily|Crew].cy.wk_avg", "styles[3ASOCH16N].regions.CHN.woc", "regions.KOR.lifestyles[Daily].growth"
    def accp_get(self, path):
        import json as _json
        import re as _re
        from pathlib import Path as _P
        if not hasattr(self, "_accp"):
            self._accp = _json.loads((_P(__file__).resolve().parents[1] / "review/new" / f"{self.stem}_accp.json").read_text(encoding="utf-8"))
        o = self._accp
        for seg in path.split("."):
            m = _re.fullmatch(r"(\w+)\[(.+)\]", seg)
            if m:
                key, sel = m.group(1), m.group(2).split("|")
                f = {"cells": lambda x: (x.get("lifestyle"), x.get("cell")) == (sel[0], sel[1]),
                     "lifestyles": lambda x: x.get("lifestyle") == sel[0],
                     "styles": lambda x: x.get("part_cd") == sel[0]}[key]
                xs = [x for x in o[key] if f(x)]
                if len(xs) != 1:
                    raise SystemExit(f"{self.stem}: accp '{path}' {seg} 일치 {len(xs)}개")
                o = xs[0]
            else:
                o = o[seg]
        if o is None:
            raise SystemExit(f"{self.stem}: accp '{path}' 값 없음")
        return o

    def AP(self, b, path, label, kind="p"):
        return getattr(b, kind)(self.accp_get(path), label, f"accp.{path}")

    def lead_txt(self, b):
        """리드타임 미정 문장(숫자 근거 포함)."""
        return f"리드타임 미정, {b.n(self.lead, f'{self.ko} 리드타임 가정(주, 미정 · 기타 ACC 기본값)', 'calc.plan.acc.lead_weeks')}주로 가정"

    def method(self):
        b = Blk()
        S26 = self.S26
        t = (f"{self.cell_txt} 칸과 스타일마다 '{S26} 모델 주평균 기간 판매(기간 판매 ÷ 판매 주수)'와 '재고 주수(지금 재고 ÷ 최근 4주 평균 판매)'를 "
             f"지역 가운데값과 비교해 호조·보통·부진으로 나눴습니다. 주평균 기간 판매가 가운데값 이상이고 재고 주수가 가운데값 미만이면 호조, 둘 다 반대이면 부진, 나머지는 보통입니다. 리오더가 이어지는 용품은 입고 대비 판매율을 보조 지표로만 봅니다. "
             f"지역 가운데값은 한국 주평균 기간 판매 {self.med(b, 'KOR', 'wk_avg', '모델 주평균 기간 판매 가운데값(pcs)')}pcs·재고 주수 {self.med(b, 'KOR', 'woc', '재고 주수 가운데값(주)')}주"
             + (f", 중국 주평균 기간 판매 {self.med(b, 'CHN', 'wk_avg', '모델 주평균 기간 판매 가운데값(pcs)')}pcs·재고 주수 {self.med(b, 'CHN', 'woc', '재고 주수 가운데값(주)')}주입니다. "
                if (self.ACC["medians"].get("CHN") or {}).get("wk_avg") is not None else f"입니다. 중국은 {S26} 입고가 없어 등급을 매기지 않았습니다. ") +
             f"{self.BASE} 모델은 이어지는 품번이면 그 스타일 등급으로, 새 품번이면 같은 칸 등급으로 판정했습니다. 칸에 판매 시즌 모델이 1개뿐이면 부진 칸이어도 제외 후보로 보지 않았습니다.")
        if self.fw:
            pr = self.ACC.get("progress") or {}
            if pr.get("KOR") and pr.get("CHN"):
                t += (f" {S26}는 아직 판매 중이라, 칸 물량의 기간 판매는 전년 같은 주 진도(한국 {b.p(round(pr['KOR']['progress'] * 100, 1), '한국 · 전년 같은 주 진도(%)', 'calc.plan.acc.progress.KOR.progress')}%, "
                      f"중국 {b.p(round(pr['CHN']['progress'] * 100, 1), '중국 · 전년 같은 주 진도(%)', 'calc.plan.acc.progress.CHN.progress')}%)로 나눠 시즌 전체로 늘렸습니다.")
        return b.out(t)

    def qty_block(self):
        b = Blk()
        S26, PLAN = self.S26, self.PLAN
        AL = self.AL
        t = (f"{PLAN} 물량은 {self.cell_short} 칸마다 '{S26} 기간 판매 예상(호조 칸은 품절 손실을 더함) + 목표 재고 주수 × 시즌 말 4주 평균 판매 − {PLAN}에 이어지는 같은 품번의 지금 재고'로 계산했습니다. "
             f"목표 재고 주수는 생산 리드타임과 같게 둡니다. {self.ko} 리드타임은 아직 정하지 않아({self.lead_txt(b)}), 기타 ACC 기본값으로 계산했습니다. "
             f"모델을 줄인 보통·부진 칸은 판매 상위 모델 몫만 남기고, 호조 칸은 모델 수가 줄어도 물량을 줄이지 않습니다. "
             + (f"지역 합계는 {self.ko} 전체 계산값에 호조 칸 품절 손실을 더한 값이고, 이 합계를 판정 칸 계산값과 판매 이력 없는 기준 모델의 모델당 평균 물량({S26} 판매 모델 수로 나눈 값) 비중으로 나눴습니다. 시장 추가 시험 물량은 이 합계 밖에서 따로 더합니다. "
                if any((v or {}).get("k") for v in (AL.get("pool") or {}).values()) else f"호조가 아닌 칸에 늘린 모델과 판매 이력이 없는 칸의 모델은 시험 상한(같은 칸, 없으면 같은 라이프스타일 칸의 모델당 판매 ÷ 판매 주수 × 리드타임 주수)까지만 넣었습니다. ") +
             f"계산 결과는 한국 {self.AT(b, 'total', 'KOR', f'{PLAN} 물량(pcs)')}pcs, 중국 {self.AT(b, 'total', 'CHN', f'{PLAN} 물량(pcs)')}pcs, 동남아 등 {self.AT(b, 'total', 'SEA', f'{PLAN} 물량(pcs)')}pcs, "
             f"합계 {self.AT(b, 'total', 'total', f'{PLAN} 물량 합계(pcs)')}pcs입니다. ")
        if AL["stor_cy"]["total"]:
            t += (f"{S26} 시즌 전체 입고 {self.AT(b, 'stor_cy', 'total', f'{S26} 시즌 전체 입고(pcs)')}pcs와 비교한 증감은 {'−' if AL['vs_stor_pct']['total'] < 0 else '+'}{self.AT(b, 'vs_stor_pct', 'total', f'{S26} 입고 대비(%)', 'a')}%입니다. ")
        t += "이 물량은 이니셜과 리오더를 합한 시즌 전체 공급이고, 이니셜만 따로 정한 값이 아닙니다. 리드타임이 정해지면 목표 재고 주수를 바꿔 다시 계산합니다."
        return b.out(t)

    def init_compare(self):
        b = Blk()
        S26, PLAN = self.S26, self.PLAN
        ini = self.ACC.get("init") or {}
        AL = self.AL
        t = ""
        if (AL.get("old_init_rule") or {}).get("total"):
            t = (f"옛 판은 {PLAN} 이니셜만 '{S26} 판매 × 이니셜 ÷ 판매 비율 × 이니셜 대비 판매 속도'로 정했습니다. 같은 방법으로 계산한 이니셜 기준 값은 합계 "
                 f"{self.AT(b, 'old_init_rule', 'total', '옛 이니셜 기준(pcs)')}pcs(한국 {self.AT(b, 'old_init_rule', 'KOR', '옛 이니셜 기준(pcs)')}pcs, 중국 {self.AT(b, 'old_init_rule', 'CHN', '옛 이니셜 기준(pcs)')}pcs)이고, "
                 f"{S26} 실제 이니셜은 {self.AT(b, 'init_cy', 'total', f'{S26} 실제 이니셜(pcs)')}pcs였습니다.")
        if (ini.get("KOR") or {}).get("sell"):
            t += (f" {S26} 한국 공급의 {b.p(ini['KOR']['re_share'], f'한국 · {S26} 리오더 비중(%)', 'calc.plan.acc.init.KOR.re_share')}%가 리오더였고, "
                  f"한국 첫 8주 이니셜 대비 판매는 {b.p(ini['KOR']['sell']['w8'], f'한국 · {S26} 이니셜 대비 첫 8주 판매(%)', 'calc.plan.acc.init.KOR.sell.w8')}%였습니다.")
        t += (f" 새 판은 리오더까지 합한 시즌 전체 공급을 목표 재고 주수({self.lead_txt(b)})로 계산하므로, 이니셜 기준 값과 크기가 다릅니다. "
              f"본발주 때 이니셜은 이 시즌 전체 물량 안에서 {S26} 리오더 비중만큼 남겨 두고 정합니다.")
        return b.out(t.strip())

    def rec_groups(self):
        """공용 묶음에서 빈 칸 이름(× TBA)과 0pcs 지역을 뺀다(라이프스타일만 칸인 기타 ACC)."""
        import re as _re
        out = super().rec_groups()
        for g in out:
            if not self.cell_ko:
                g["title"] = g["title"].replace(" × TBA", "")
                g["why"]["text"] = g["why"]["text"].replace(" × TBA", "")
            g["qty"]["text"] = _re.sub(r"(?:, )?(?:한국|중국|동남아 등|동남아) 0pcs", "", g["qty"]["text"]).replace("물량은 , ", "물량은 ")
        return out

    def top_cell_style(self, ls, cell, n=1):
        import scale as _SC
        ax = _SC.cell_axis(self.X.PK)
        ss = [s for s in self.X.CYL if (s.get("labels") or {}).get("lifestyle") == ls and (s.get("labels") or {}).get(ax) == cell]
        return sorted(ss, key=lambda s: -(s.get("sale") or 0))[:n]

    def rules(self):
        S26, PLAN = self.S26, self.PLAN
        b = Blk()
        lt = self.lead_txt(b)
        return [
            f"등급: {self.cell_short} 칸과 스타일마다 {S26} 모델 주평균 기간 판매(기간 판매 ÷ 판매 주수)와 재고 주수를 지역 가운데값과 비교합니다. 주평균 기간 판매가 가운데값 이상이고 재고 주수가 가운데값 미만이면 호조, 둘 다 반대이면 부진, 나머지는 보통입니다. 판매율(입고 대비)은 보조 지표로만 적습니다.",
            f"모델 판정: 이어지는 품번은 그 스타일 등급, 새 품번은 같은 칸 등급을 봅니다. 모든 판정 지역에서 부진이면 제외 후보, 호조와 부진이 섞이면 지역 재배정, 호조가 있으면 확대 후보, 나머지는 유지(판단 보류), 칸 이력이 없으면 근거 없음입니다.",
            f"물량: 칸 물량 = {S26} 기간 판매 예상(호조 칸은 품절 손실을 더함) + 목표 재고 주수 × 시즌 말 4주 평균 판매 − {PLAN}에 이어지는 같은 품번의 지금 재고. 목표 재고 주수는 리드타임과 같게 두며, {self.ko}는 {lt}했습니다.",
            "모델 수가 바뀔 때: 보통·부진 칸에서 모델을 줄이면 판매 상위 모델 몫만 남기고, 호조 칸은 줄이지 않습니다. 호조 칸에 늘린 모델은 그 칸 모델당 물량을 더합니다.",
            (f"지역 합계: {self.ko} 전체 계산값(품목 기간 판매 예상 + 리드타임 주수 × 시즌 말 4주 평균 판매 − 이어지는 품번 재고) + 호조 칸 품절 손실입니다. 이 합계를 판정 칸 계산값과 판매 이력 없는 기준 모델의 모델당 평균 물량 비중으로 나누고, 묶음 안에서는 기준 발주 수량 비중으로 나눕니다. 시험 상한(참고 모델 판매 ÷ 판매 주수 × 리드타임 주수)은 시장 추가 모델에만 쓰고 합계 밖에서 더합니다."
             if any((v or {}).get("k") for v in (self.AL.get("pool") or {}).values()) else "시험 상한: 호조가 아닌 칸에 늘린 모델과 판매 이력이 없는 칸의 모델은 같은 칸(없으면 같은 라이프스타일 칸, 그것도 없으면 지역 전체 칸) 모델당 판매 ÷ 판매 주수 × 리드타임 주수까지만 넣습니다."),
            "시장 추가: 시장 라벨(디자인·컬러) 비중이 두 출처 이상에서 MLB보다 10%p 이상 크면 추가 후보, 한 출처에서만 크면 신호로 둡니다. 신호는 참고할 MLB 모델이 있을 때만 시험 상한을 계산합니다.",
            "제안 방향: 호조 상품에 새 컬러를 더하고, 시장에 있는데 MLB 구성에 없는 상품을 시험하고, 호조 상품을 업그레이드합니다. 어느 지역이든 발주된 스타일은 구성된 것으로 봅니다.",
        ]

    def trial_block(self):   # 12/22 묶음 규칙 v2: 근거 없는 기준 모델은 묶음 물량, 시험 상한 칸이 없으면 묶음 계산을 보여 준다
        if not any((v or {}).get("k") for v in (self.AL.get("pool") or {}).values()) or self.trial_rows():
            return super().trial_block()
        b = Blk()
        PL = self.AL["pool"]
        segs = []
        for r in ("KOR", "CHN"):
            p = PL.get(r) or {}
            if p.get("vol"):
                segs.append(f"{RG[r]}은 {b.n(p['k'], f'{RG[r]} · 묶음 모델 수', f'calc.plan.acc.alloc.pool.{r}.k')}개에 {b.q(p['vol'], f'{RG[r]} · 판매 이력 없는 모델 몫(pcs)', f'calc.plan.acc.alloc.pool.{r}.vol')}pcs")
        if not segs:
            return b.out("판매 이력이 없는 칸의 기준 모델은 묶음 물량이 없습니다.")
        return b.out(f"판매 이력이 없는 칸의 기준 모델은 {self.ko} 지역 합계 안에서 모델당 평균 물량 비중으로 나눈 몫을 넣었습니다. " + ", ".join(segs) + "입니다. 시즌 중 팔리면 리오더합니다.")

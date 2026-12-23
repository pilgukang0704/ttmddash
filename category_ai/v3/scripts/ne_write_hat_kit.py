"""12/22 모자(SBC·HAT·BNE) 새 판 원고 공용 보조 — ne_write_SBC.py·ne_write_HAT.py·ne_write_SBC_FW.py·ne_write_BNE_FW.py 가 같이 쓴다.
공용 틀 scripts/ne_write_acc.py(Blk·Acc)는 고치지 않고, 모자 원고에서 반복되는 것만 둔다.
  - 확대 후보 묶음: 물량이 0인 지역은 '0pcs'로 쓰지 않고 이유를 붙인다(ne_write_acc.rec_groups 는 0pcs 지역도 적음).
  - 컬러: ne_color 판정에서 '확실'이면서 지역 평균보다 높은 계열만 새 컬러 후보로 쓴다.
  - 조사: Panel·Hat 처럼 받침 있는 영어 라벨 뒤 조사를 고친다.
숫자는 calc · 팩 · gap 에서만 읽는다(손으로 적은 숫자 없음).
"""
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from ne_write_acc import Blk, RG

FIXES = [("Panel가 ", "Panel이 "), ("Panel는 ", "Panel은 "), ("Panel를 ", "Panel을 "), ("Panel와 ", "Panel과 "),
         ("Hat가 ", "Hat이 "), ("Hat는 ", "Hat은 "), ("Hat를 ", "Hat을 "), ("Hat와 ", "Hat과 "),
         ("Cap가 ", "Cap이 "), ("Cap와 ", "Cap과 ")]


LBL_NUM = [(r"(\d+\.\d+)cm", "라벨값 이름에 든 숫자"), (r"(\d) Panel", "라벨값 이름에 든 숫자"), (r"(\d)패널", "라벨값 이름에 든 숫자"), (r"(\d)L ", "상품명에 든 숫자")]


def _lbl_ev(o):
    import re
    if isinstance(o, dict):
        if isinstance(o.get("text"), str) and isinstance(o.get("ev"), list):
            t = o["text"] + " " + (o.get("saw") or "")
            for rx, lb in LBL_NUM:
                for m in re.finditer(rx, t):
                    o["ev"].append({"ref": "정의", "value": float(m.group(1)) if "." in m.group(1) else int(m.group(1)), "label": f"{lb} — {m.group(0).strip()}"})
        for v in o.values():
            _lbl_ev(v)
    elif isinstance(o, list):
        for x in o:
            _lbl_ev(x)


def _unsnake(o, key=None):
    """화면 글자에 밑줄 이름(snake_case)이 보이지 않게, 시장 소재 라벨값의 밑줄을 띄어쓰기로(근거 ref·라벨 키는 그대로)."""
    import re
    if isinstance(o, dict):
        return {k: (v if k in ("ref", "verdict", "key", "sources") else _unsnake(v, k)) for k, v in o.items()}
    if isinstance(o, list):
        return [_unsnake(x, key) for x in o]
    if isinstance(o, str):
        return re.sub(r"\b([a-z]+)_([a-z]+)\b", r"\1 \2", o)
    return o


def fix_more(out):
    s = json.dumps(out, ensure_ascii=False)
    for a, b in FIXES:
        s = s.replace(a, b)
    import re
    s = re.sub(r"(볼캡|햇|캡)\(([0-9A-Z]+)\)(가|는|를|와) ", lambda m: f"{m.group(1)}({m.group(2)}){dict(가='이', 는='은', 를='을', 와='과')[m.group(3)]} ", s)
    out = _unsnake(json.loads(s))
    _lbl_ev(out)
    for x in out.get("p2") or []:
        if isinstance(x.get("ev"), list) and x.get("saw"):
            _lbl_ev({"text": "", "saw": x["saw"], "ev": x["ev"]})
    return out


def nm(s):
    return (s.get("prdt_nm") or s.get("name") or "").strip()


def ST(b, s, field, label, kind="p"):
    return getattr(b, kind)(s.get(field), f"{nm(s)} · {label}", f"pack.internal.styles.cy_all.{s['part_cd']}.{field}")


def SUM(X, b, r, path, label):
    o = X.SUMM[r]
    for k in path.split("."):
        o = o[k]
    return b.p(o, f"{RG.get(r, '전체')} · {label}", f"pack.internal.summary.{r}.{path}")


def colors(X):
    """지역별 컬러 계열: good = 두 해 모두 지역 평균보다 높음(확실·높음), bad = 두 해 모두 낮음(확실·낮음), only = 판매 시즌만 높음."""
    out = {}
    for r in ("KOR", "CHN"):
        fam = X.C["color"]["region"][r]["fam"]
        out[r] = dict(
            good=[(f, v) for f, v in fam.items() if v.get("verdict") == "확실" and v.get("dir") == "높음"],
            bad=[(f, v) for f, v in fam.items() if v.get("verdict") == "확실" and v.get("dir") == "낮음"],
            only=[(f, v) for f, v in fam.items() if str(v.get("verdict", "")).endswith("만") and v.get("dir") == "높음" and (v.get("n") or 0) >= 2])
    return out


def CF(b, r, f, v, S26):
    return b.p(v["st"], f"{RG[r]} · {f} 컬러 {S26} 판매율(%)", f"calc.color.region.{r}.fam.{f}.st")


def rec_groups(A):
    """확대 후보를 칸으로 묶는다(ne_write_acc.rec_groups 와 같은 이유·물량, 물량 0 지역은 '발주가 없음'으로)."""
    X, out, grp = A.X, [], {}
    for m in X.up_m:
        grp.setdefault((m["lifestyle"], m["fit"]), []).append(m)
    for (ls, cell), mm in grp.items():
        b, q = Blk(), Blk()
        segs, regs = [], []
        for r in ("KOR", "CHN"):
            if (r, ls, cell) not in A.ri or A.rows[A.ri[(r, ls, cell)]].get("cls") != "호조":
                continue
            regs.append(RG[r])
            segs.append(f"{RG[r]}은 판매율 {A.AR(b, r, ls, cell, 'st', '기간 판매율(%)')}%·재고 주수 {A.AR(b, r, ls, cell, 'woc', '재고 주수(주)')}주"
                        f"(가운데값 {A.med(b, r, 'st', '기간 판매율 가운데값(%)')}%·{A.med(b, r, 'woc', '재고 주수 가운데값(주)')}주)")
        why = (f"{A.S26} {ls} × {cell} 칸은 " + ", ".join(segs) + f"로 호조였기 때문에, 이 칸의 {A.BASE} 모델 {b.n(len(mm), '묶음 모델 수', 'calc.models27 (센 수)')}개를 확대 후보로 둡니다.")
        qs, zero = [], []
        for r in ("KOR", "CHN", "SEA"):
            if (r, ls, cell) not in A.ri:
                continue
            if A.rows[A.ri[(r, ls, cell)]]["vol"]:
                qs.append(f"{RG[r]} {A.AR(q, r, ls, cell, 'vol', f'{A.PLAN} 칸 물량(pcs)', 'q')}pcs")
            else:
                zero.append(RG[r])
        qt = "칸 계산식 물량은 " + ", ".join(qs) + "입니다." if qs else "칸 계산식 물량은 아직 없습니다."
        if zero:
            qt += f" {'·'.join(zero)}은 {A.BASE}에 이 칸 발주가 없어 물량을 계산하지 않았습니다."
        ss = [s for s in X.CYL if (s.get("labels") or {}).get("lifestyle") == ls and (s.get("labels") or {}).get("FIT_INFO1") == cell]
        ev26 = [s["part_cd"] for s in sorted(ss, key=lambda s: -(s.get("sale") or 0))[:6]]
        out.append(dict(title=f"{ls} × {cell} {A.ko}", region="·".join(regs) or "한국 · 중국", why=b.out(why), qty=q.out(qt), codes=[m["code"] for m in mm], ev26=ev26))
    return out


def prop_sum(A, b, reg, label):
    """호조인데 다음 시즌 구성에 없는 칸에 모델 1개를 다시 넣을 때 칸 물량 합(지역)."""
    v = sum(p["vol"] for p in (A.ACC.get("prop") or []) if p["region"] == reg)
    return v, b.q(v, f"{RG[reg]} · {label}", "calc.plan.acc.prop (지역 vol 합)")


def PR(A, b, reg, ls, cell, label):
    P = A.ACC.get("prop") or []
    i = next(i for i, p in enumerate(P) if (p["region"], p["lifestyle"], p["cell"]) == (reg, ls, cell))
    return b.q(P[i]["vol"], f"{RG[reg]} · {ls} × {cell} · {label}", f"calc.plan.acc.prop.{i}.vol")


def has_prop(A, reg, ls, cell):
    return any((p["region"], p["lifestyle"], p["cell"]) == (reg, ls, cell) for p in (A.ACC.get("prop") or []))


# ── 12/22 물량 규칙 변경(코디네이터): 판단 근거 없는 기준 모델 = 품목 전체 칸 묶음, 시험 상한은 시장 추가 모델만 ──
POOL_SENT = ("판매 이력이 없는 칸(라벨 판정 근거 없음)의 기준 모델은 품목 모델당 평균 물량('품목 기간 판매 예상 + 목표 재고 주수 × 품목 시즌 말 4주 평균 판매 − 이어지는 같은 품번 재고'를 "
             "판매 시즌에 팔린 품목 모델 수로 나눈 값)에 그 모델 수를 곱해 계산하고, 기준 발주 수량 비중으로 나눴습니다. 시험 상한은 시장 추가 모델에만 씁니다. ")
_OLD_TRIAL = "호조가 아닌 칸에 늘린 모델과 판매 이력이 없는 칸의 모델은 시험 상한(같은 칸, 없으면 같은 라이프스타일 칸의 모델당 판매 ÷ 판매 주수 × 리드타임 주수)까지만 넣었습니다. "


def pool(A):
    return (A.AL.get("pool") or {})


def qty_pool(A):
    o = A.qty_block()
    if pool(A) and is_v3(A):
        o["text"] = o["text"].replace(_OLD_TRIAL, POOL_SENT_V3.replace("{PLAN}", A.PLAN))
    elif pool(A):
        o["text"] = o["text"].replace(_OLD_TRIAL, POOL_SENT)
    return o


def pool_block(A, item_ko):
    if is_v3(A):
        return pool_block_v3(A, item_ko)
    """지역별 품목 모델당 평균 물량 × 판매 이력 없는 칸 모델 수."""
    b = Blk()
    P = pool(A)
    if not P:
        return b.out("판매 이력이 없는 칸의 기준 모델은 없습니다.")
    segs = []
    for r in ("KOR", "CHN", "SEA"):
        if r not in P:
            continue
        p, ref = P[r], f"calc.plan.acc.alloc.pool.{r}"
        segs.append(f"{RG[r]}은 {item_ko} 전체 계산값 {b.q(p['item_total'], f'{RG[r]} · 품목 전체 계산값(pcs)', ref + '.item_total')}pcs를 판매 시즌에 팔린 모델 "
                    f"{b.n(p['n_sold'], f'{RG[r]} · 판매 시즌 판매 모델 수', ref + '.n_sold')}개로 나눠 모델당 {b.q(p['per_model'], f'{RG[r]} · 품목 모델당 평균 물량(pcs)', ref + '.per_model')}pcs이고, "
                    f"판매 이력 없는 칸 모델 {b.n(p['k'], f'{RG[r]} · 판매 이력 없는 칸 모델 수', ref + '.k')}개에 {b.q(p['vol'], f'{RG[r]} · 묶음 물량(pcs)', ref + '.vol')}pcs를 둡니다")
    return b.out(POOL_SENT + ". ".join(segs) + ".")


def pool_rules(A):
    rs = A.rules()
    out = []
    for x in rs:
        if x.startswith("시험 상한:") and is_v3(A):
            x = ("지역 물량: 지역 합계는 품목 전체 계산값('품목 기간 판매 예상 + 리드타임 주수 × 품목 시즌 말 4주 평균 판매 − 이어지는 품번 재고')에 호조 칸 품절 손실을 더한 값이고, "
                 "이 합계를 판정 칸 계산값과 판매 이력 없는 칸 모델의 품목 모델당 평균 물량 비중으로 나눕니다. 시험 상한(가장 가까운 MLB 모델 판매 ÷ 판매 주수 × 리드타임 주수)은 시장 추가 모델에만 쓰고 합계 밖에서 더합니다.")
        elif x.startswith("시험 상한:"):
            x = ("판단 근거 없는 기준 모델: 판매 이력이 없는 칸의 기준 모델은 품목 모델당 평균 물량('품목 기간 판매 예상 + 리드타임 주수 × 품목 시즌 말 4주 평균 판매 − 이어지는 품번 재고' ÷ 판매 시즌 판매 모델 수)에 모델 수를 곱하고, "
                 "기준 발주 수량 비중으로 나눕니다. 시험 상한(가장 가까운 MLB 모델 판매 ÷ 판매 주수 × 리드타임 주수)은 시장 추가 모델에만 씁니다.")
        out.append(x)
    return out


def pool_moves(A):
    """묶음 규칙 v1(판정 칸 물량을 뺀 나머지)이면 True — 다시 넣는 물량이 묶음에서 옮겨 간다. v2(모델당 평균 × 묶음 모델 수)면 False — 다시 넣는 물량은 합계에 더해진다."""
    return "판정 칸 물량" in (A.AL.get("pool_rule") or "")


def readd_text(A, b, from_what):
    if is_v3(A):
        return readd_v3(A, b)
    """방향 1 호조 칸 다시 넣기가 합계에 주는 영향 한 문장."""
    P_ = pool(A)
    parts = ", ".join(f"{RG[r]} {prop_sum(A, b, r, '다시 넣는 호조 칸 물량 합(pcs)')[1]}pcs" for r in ("KOR", "CHN", "SEA") if prop_sum(A, Blk(), r, "")[0])
    if pool_moves(A) and all(prop_sum(A, Blk(), r, "")[0] <= (P_.get(r) or {}).get("vol", 0) for r in ("KOR", "CHN", "SEA")):
        return (f"방향 1의 호조 칸 다시 넣기({parts})를 하면 그만큼이 {from_what}에서 판매가 확인된 호조 칸으로 옮겨 가고, "
                f"합계 {A.AT(b, 'total', 'total', '물량 합계(pcs)')}pcs는 그대로입니다.")
    tot = A.AL["total"]["total"] + sum(prop_sum(A, Blk(), r, "")[0] for r in ("KOR", "CHN", "SEA"))
    return (f"방향 1의 호조 칸 다시 넣기({parts})를 더하면 합계는 "
            f"{b.q(tot, '물량 합계(다시 넣기 포함, pcs)', 'calc.plan.acc.alloc.total.total + calc.plan.acc.prop (vol 합)')}pcs입니다.")


# ── 12/22 묶음 규칙 v3: 지역 합계 F = 품목 전체 계산값 T + 호조 칸 품절 손실, F를 칸 계산값·품목 모델당 평균(판매 이력 없는 칸 모델) 비중으로 나눔 ──
def is_v3(A):
    return "v3" in (A.AL.get("pool_rule") or "")


POOL_SENT_V3 = ("{PLAN} 지역 물량은 품목 전체 계산값('품목 기간 판매 예상 + 목표 재고 주수 × 품목 시즌 말 4주 평균 판매 − 이어지는 같은 품번 재고')에 호조 칸 품절 손실을 더한 값입니다. "
                "이 지역 물량을 판정 칸의 칸 계산값과, 판매 이력이 없는 칸 모델의 품목 모델당 평균 물량 비중으로 나눴습니다. 시장 추가 시험 물량은 이 합계 밖에서 따로 더합니다. ")


def pool_block_v3(A, item_ko):
    b = Blk()
    P = pool(A)
    segs = []
    for r in ("KOR", "CHN", "SEA"):
        if r not in P:
            continue
        p, ref = P[r], f"calc.plan.acc.alloc.pool.{r}"
        t = (f"{RG[r]}은 {item_ko} 전체 계산값 {b.q(p['T'], f'{RG[r]} · 품목 전체 계산값 T(pcs)', ref + '.T')}pcs"
             + (f"에 호조 칸 품절 손실 {b.q(p['loss'], f'{RG[r]} · 호조 칸 품절 손실(pcs)', ref + '.loss')}pcs를 더해 {b.q(p['F'], f'{RG[r]} · 지역 물량 F(pcs)', ref + '.F')}pcs" if p.get("loss") else "")
             + f"이고, 판매 이력이 없는 칸 모델 {b.n(p['k'], f'{RG[r]} · 판매 이력 없는 칸 모델 수', ref + '.k')}개가 그 가운데 {b.q(p['vol'], f'{RG[r]} · 판매 이력 없는 칸 모델 몫(pcs)', ref + '.vol')}pcs를 받습니다")
        segs.append(t)
    return b.out(POOL_SENT_V3.replace("{PLAN}", A.PLAN) + ". ".join(segs) + ".")


def readd_v3(A, b):
    parts = ", ".join(f"{RG[r]} {prop_sum(A, b, r, '다시 넣는 호조 칸 계산값 합(pcs)')[1]}pcs" for r in ("KOR", "CHN", "SEA") if prop_sum(A, Blk(), r, "")[0])
    return (f"방향 1의 호조 칸 다시 넣기(칸 계산값 {parts})를 하면 지역 합계는 그대로이고, 이 칸들이 계산값 비중만큼 합계 안에서 몫을 받아 "
            f"판매 이력이 없는 칸 모델 몫이 줄어듭니다.")


# ── 12/22 용품 v2: 기간 판매 계산값(review/new/<STEM>_accp.json)을 원고 문장에 쓰는 도구 ──
_ACCP = {}


def accp(stem):
    if stem not in _ACCP:
        from pathlib import Path
        f = Path(__file__).resolve().parents[1] / "review/new" / f"{stem}_accp.json"
        _ACCP[stem] = json.loads(f.read_text(encoding="utf-8"))
    return _ACCP[stem]


def accp_get(stem, path):
    """경로 예: regions.KOR.item.cy.sale · regions.KOR.cells[Street|S Fit].cy.wk_avg · styles[3ACPB096N].regions.KOR.sale"""
    import re
    o = accp(stem)
    for seg in path.split("."):
        m = re.fullmatch(r"(\w+)\[(.+)\]", seg)
        if m:
            key, sel = m.group(1), m.group(2).split("|")
            f = {"cells": lambda x: x.get("lifestyle") == sel[0] and x.get("cell") == sel[1],
                 "lifestyles": lambda x: x.get("lifestyle") == sel[0],
                 "styles": lambda x: x.get("part_cd") == sel[0]}[key]
            xs = [x for x in o[key] if f(x)]
            if len(xs) != 1:
                return None
            o = xs[0]
        else:
            o = (o or {}).get(seg) if isinstance(o, dict) else None
        if o is None:
            return None
    return o


def AP(b, stem, path, label, kind="q"):
    """accp 값을 문장 글자로 돌려주고 근거(ref = accp.<경로>)를 넣는다. kind: q(pcs)·p(소수 1자리)·a(증감 절댓값)·n(정수)."""
    v = accp_get(stem, path)
    if v is None:
        raise SystemExit(f"{stem}: accp '{path}' 값 없음")
    return getattr(b, kind)(v, label, f"accp.{path}")


def ud(stem, path, up="많", dn="적"):
    v = accp_get(stem, path)
    return up if (v or 0) >= 0 else dn

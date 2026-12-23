"""12/22 용품 새 판 v2 — 용품 기간 판매 계산(사용자 12/22: 용품은 리오더를 계속하므로 판매율은 보조, S/S 3~8월·F/W 9~2월 기간 판매로,
FW 는 전주까지 실적을 전년 같은 기간과 비교). 기획서 agent/NE_ACC_V2_PLAN.md.

  python -X utf8 scripts/ne_acc_period.py <STEM>      → review/new/<STEM>_accp.json (화면·원고가 읽는 용품 판매 진단 자료)
  ne_calc.py 는 apply(v2, A) 로 판정 규칙만 바꿔 쓴다(acc_v2_attach 는 옛 화면도 써서 그대로 둔다).

정의(모두 스타일 × 지역 주간 원자료 cache/acc_v2_<품목>_<시즌>.json, DB_SCS_W·GB_SCS_W 에서 계산):
  기간 판매        = 창 시작 직전 주 ~ 끝 주(마감 시즌 = 창 끝, 진행 중 = 전주) 판매. 동남아 등은 자료가 1주 늦어 한 주 앞 기준.
  전년 같은 기간    = 전년 창 시작 직전 주 + (올해 끝 주 − 올해 시작 직전 주). 마감 시즌이면 전년 창 끝.
  판매 주수        = 창 안에서 처음 입고·판매가 생긴 주부터 끝 주까지 주 수(늦게 나온 모델이 불리하지 않게).
  주평균 판매      = 기간 판매 ÷ 판매 주수.
  재고 주수        = 끝 주 재고 ÷ 최근 4주 평균 판매(기존 용품 규칙과 같음).
  판매율(보조)     = 기간 판매 ÷ (창 시작 재고 + 기간 입고). 판정에는 쓰지 않는다.
  판정(새 규칙)     호조 = 주평균 판매 ≥ 같은 품목·지역 스타일 가운데값 그리고 재고 주수 < 가운데값
                    부진 = 주평균 판매 < 가운데값 그리고 재고 주수 > 가운데값 · 그 밖 보통
                    칸·라이프스타일 = 그 칸 판매 ÷ 그 칸 모델들의 판매 주수 합(모델 한 주당 판매)을 같은 가운데값과 비교.
"""
import datetime as dt
import json
import math
import os
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
sys.path.insert(0, str(HERE))
import acc_v2_attach as V2  # noqa: E402

REGS = V2.REGS
W = dt.timedelta(weeks=1)
RULE = dict(
    period="기간 판매 = 판매 창(S/S 3/1~8/31, F/W 9/1~다음 해 2월 말) 시작 직전 주부터 끝 주(진행 중이면 전주)까지 판매. 동남아 등은 자료가 1주 늦어 한 주 앞 기준",
    ly_same="전년 같은 기간 = 전년 창 시작부터 올해와 같은 주 수만큼(마감 시즌은 전년 창 끝까지)",
    wk_avg="주평균 판매 = 기간 판매 ÷ 판매 주수(창 안에서 처음 입고·판매가 생긴 주부터 끝 주까지)",
    woc="재고 주수 = 끝 주 재고 ÷ 최근 4주 평균 판매",
    init_ratio="이니셜 대비 판매 = 기간 판매 ÷ 이니셜 발주. 용품은 리오더를 계속하므로 100%를 넘을 수 있다",
    st="판매율(보조) = 기간 판매 ÷ (창 시작 재고 + 기간 입고). 판정에는 쓰지 않는다",
    cls="호조 = 주평균 판매 ≥ 같은 품목·지역 스타일 가운데값 그리고 재고 주수 < 가운데값 · 부진 = 주평균 판매 < 가운데값 그리고 재고 주수 > 가운데값 · 그 밖 보통. "
        "칸·라이프스타일은 칸 판매 ÷ 칸 모델들의 판매 주수 합(모델 한 주당 판매)을 같은 가운데값과 비교",
)


def _r(v, d=1):
    return V2._r(v, d)


def _pack(stem):
    base = Path(os.environ["NE_PACKS"]) if os.environ.get("NE_PACKS") else ROOT / "new/r79/override/packs"
    if not (base / f"{stem}.json").exists():
        base = ROOT / "packs"
    return json.loads((base / f"{stem}.json").read_text(encoding="utf-8"))


def _cache(v2):
    p = ROOT / v2["source_cache"]
    return json.loads(p.read_text(encoding="utf-8"))


def _weeks_active(S, part, reg, pre, end):
    """창 안에서 처음 입고·판매가 생긴 주부터 끝 주까지 주 수(최소 1). 창 시작 재고(이월)가 있으면 창 처음부터."""
    opn = S.v(part, reg, "stor", pre) - S.v(part, reg, "sale", pre)
    if opn > 0:
        return max(1, (end - pre).days // 7)
    t = pre + W
    while t <= end:
        if S.v(part, reg, "stor", t) > S.v(part, reg, "stor", pre) or S.v(part, reg, "sale", t) > S.v(part, reg, "sale", pre):
            return max(1, (end - t).days // 7 + 1)
        t += W
    return max(1, (end - pre).days // 7)


def _cls(wk, woc, med_wk, med_woc):
    if wk is None or med_wk is None or med_woc is None:
        return "보통"
    if wk >= med_wk and woc < med_woc:
        return "호조"
    if wk < med_wk and woc > med_woc:
        return "부진"
    return "보통"


def _sum(ms):
    a = V2.agg(ms)
    wks = sum(m.get("weeks") or 0 for m in ms)
    a["weeks"] = wks
    a["wk_avg"] = _r(a["sale"] / wks, 1) if wks else None        # 모델 한 주당 판매
    return a


def compute(stem, pack=None):
    pack = pack or _pack(stem)
    v2 = pack["internal"]["scale"]["category"]["acc_v2"]
    C = _cache(v2)
    S = V2.Series(C)
    M = C["meta"]
    closed = bool(M["closed"])
    SES = M.get("sesn") or {}
    st_ = pack["internal"]["styles"]
    CAX = v2["cell_axis"]
    life = lambda s: (s.get("labels") or {}).get("lifestyle") or "TBA"
    cy, ly = st_.get("cy_all") or [], st_.get("ly_all") or []
    lab = {s["part_cd"]: (life(s), (s.get("labels") or {}).get(CAX) or "TBA") for g in (cy, st_.get("ny_all") or []) for s in g}
    lab_ly = {s["part_cd"]: (life(s), (s.get("labels") or {}).get(CAX) or "TBA") for s in ly}
    name = {s["part_cd"]: (s.get("prdt_nm") or "").strip() for g in (cy, ly) for s in g}

    out = dict(stem=stem, season=M["sales"], ly=M["ly"], closed=closed, asof=M["asof"], cell_axis=CAX, rule=RULE, regions={})
    styles = {}
    for r in REGS:
        cpre, cend = V2.window_dates(M, "cy", r)
        lpre, lend_close = V2.window_dates(M, "ly", r)
        lend = lend_close if closed else lpre + (cend - cpre)
        # 올해 스타일
        ms = []
        for s in cy:
            p = s["part_cd"]
            m = V2.style_metrics(S, p, r, cpre, cend, own=V2.own_of(SES.get(p), M["sales"]))
            if not V2.active(m):
                continue
            m["weeks"] = _weeks_active(S, p, r, cpre, cend)
            m["wk_avg"] = _r((m["sale"] or 0) / m["weeks"], 1)
            ms.append((p, m))
        # 전년 같은 기간 스타일
        lms = []
        for s in ly:
            p = s["part_cd"]
            m = V2.style_metrics(S, p, r, lpre, lend, own=V2.own_of(SES.get(p), M["ly"]))
            if not V2.active(m):
                continue
            m["weeks"] = _weeks_active(S, p, r, lpre, lend)
            m["wk_avg"] = _r((m["sale"] or 0) / m["weeks"], 1)
            lms.append((p, m))
        med_wk = V2._med([m["wk_avg"] for _, m in ms if m["wk_avg"] is not None])
        med_woc = V2._med([V2.woc_key(m) for _, m in ms])
        for p, m in ms:
            m["class"] = _cls(m["wk_avg"], V2.woc_key(m), med_wk, med_woc)
            styles.setdefault(p, dict(part_cd=p, prdt_nm=name.get(p), lifestyle=lab.get(p, ("TBA", "TBA"))[0], cell=lab.get(p, ("TBA", "TBA"))[1], regions={}))["regions"][r] = m
        tot, ltot = (_sum([m for _, m in ms]) if ms else None), (_sum([m for _, m in lms]) if lms else None)

        def grp(rows, keyf):
            g = {}
            for p, m in rows:
                g.setdefault(keyf(p), []).append(m)
            return g
        lifes = grp(ms, lambda p: lab.get(p, ("TBA", "TBA"))[0])
        llifes = grp(lms, lambda p: lab_ly.get(p, ("TBA", "TBA"))[0])
        cells = grp(ms, lambda p: lab.get(p, ("TBA", "TBA")))
        lcells = grp(lms, lambda p: lab_ly.get(p, ("TBA", "TBA")))

        def rows_of(G, LG, keys):
            res = []
            for k in sorted(set(G) | set(LG), key=lambda k: -sum(m["sale"] or 0 for m in G.get(k, []))):
                a = _sum(G[k]) if G.get(k) else None
                b = _sum(LG[k]) if LG.get(k) else None
                if a:
                    a["class"] = _cls(a["wk_avg"], math.inf if a["no_recent_sale"] else (a["woc"] or 0.0), med_wk, med_woc)
                    a["styles"] = {c: [p for p, m in ms if (lab.get(p, ("TBA", "TBA"))[0] if len(keys) == 1 else lab.get(p, ("TBA", "TBA"))) == k and m["class"] == c] for c in V2.CLS}
                o = dict(zip(keys, k if isinstance(k, tuple) else (k,)))
                o.update(cy=a, ly_same=b, growth=_r(((a or {}).get("sale", 0) / b["sale"] - 1) * 100) if b and b.get("sale") else None,
                         share=_r((a or {}).get("sale", 0) / tot["sale"] * 100) if tot and tot.get("sale") else None)
                res.append(o)
            return res
        # 주별 흐름(품목, 창 시작부터 끝 주까지): 올해·전년 같은 주차
        weekly = []
        t, lt, i = cpre + W, lpre + W, 1
        while t <= cend:
            a = sum(S.v(p, r, "sale", t) - S.v(p, r, "sale", t - W) for p, _ in ms)
            b = sum(S.v(s["part_cd"], r, "sale", lt) - S.v(s["part_cd"], r, "sale", lt - W) for s in ly)
            weekly.append(dict(n=i, week=t.isoformat(), cy=_r(a, 0), ly_week=lt.isoformat(), ly=_r(b, 0)))
            t, lt, i = t + W, lt + W, i + 1
        last4 = sum(x["cy"] for x in weekly[-4:])
        last4_ly = sum(x["ly"] for x in weekly[-4:])
        out["regions"][r] = dict(
            window=dict(cy=[(cpre + dt.timedelta(days=1)).isoformat(), cend.isoformat()], ly_same=[(lpre + dt.timedelta(days=1)).isoformat(), lend.isoformat()],
                        weeks=(cend - cpre).days // 7),
            medians=dict(wk_avg=_r(med_wk, 1), woc=_r(med_woc) if med_woc not in (None, math.inf) else None, woc_inf=med_woc == math.inf, n=len(ms)),
            item=dict(cy=tot, ly_same=ltot, growth=_r((tot["sale"] / ltot["sale"] - 1) * 100) if tot and ltot and ltot["sale"] else None,
                      models_cy=len(ms), models_ly=len(lms),
                      last4=_r(last4, 0), last4_ly=_r(last4_ly, 0), last4_growth=_r((last4 / last4_ly - 1) * 100) if last4_ly else None),
            lifestyles=rows_of(lifes, llifes, ("lifestyle",)),
            cells=rows_of(cells, lcells, ("lifestyle", "cell")),
            weekly=weekly,
            counts={c: sum(1 for _, m in ms if m["class"] == c) for c in V2.CLS},
        )
    out["styles"] = sorted(styles.values(), key=lambda s: -sum((s["regions"].get(r) or {}).get("sale") or 0 for r in REGS))
    # 판정이 바뀐 스타일(옛 규칙 = 판매율 기준 → 새 규칙 = 주평균 판매 기준)
    old = {x["part_cd"]: x for x in v2["styles"]}
    ch = []
    for s in out["styles"]:
        for r, m in s["regions"].items():
            o = ((old.get(s["part_cd"]) or {}).get("regions") or {}).get(r) or {}
            if o.get("class") and o.get("class") != m["class"]:
                ch.append(dict(part_cd=s["part_cd"], prdt_nm=s["prdt_nm"], region=r, old=o.get("class"), new=m["class"], wk_avg=m["wk_avg"], st=m["st"], woc=m["woc"]))
    out["class_changes"] = ch
    return out


def apply(v2, A):
    """ne_calc 가 부른다: acc_v2 의 스타일·칸·라이프스타일 분류를 새 규칙(주평균 기간 판매 + 재고 주수)으로 바꾼다. 물량 계산식은 그대로."""
    for x in v2["styles"]:
        a = next((s for s in A["styles"] if s["part_cd"] == x["part_cd"]), None)
        for r, m in (x.get("regions") or {}).items():
            n = ((a or {}).get("regions") or {}).get(r)
            if n and m.get("active"):
                m.update(class_old=m.get("class"), **{"class": n["class"], "wk_avg": n["wk_avg"], "weeks": n["weeks"]})
    for key, rows_key in (("cells", "cells"), ("lifestyles", "lifestyles")):
        for o in v2[key]:
            for r, g in (o.get("regions") or {}).items():
                R = A["regions"].get(r) or {}
                hit = next((c for c in R.get(rows_key, []) if c.get("lifestyle") == o.get("lifestyle") and (key == "lifestyles" or c.get("cell") == o.get("cell"))), None)
                if hit and hit.get("cy"):
                    g.update(class_old=g.get("class"), **{"class": hit["cy"]["class"], "wk_avg": hit["cy"]["wk_avg"], "styles": hit["cy"]["styles"]})
    for r in REGS:
        R = A["regions"].get(r) or {}
        if r in v2["medians"]:
            v2["medians"][r]["wk_avg"] = (R.get("medians") or {}).get("wk_avg")
    v2["counts"] = {r: dict((A["regions"].get(r) or {}).get("counts") or {}) for r in REGS}
    v2["rule"]["cls_old"] = v2["rule"].get("cls")
    v2["rule"]["cls"] = RULE["cls"]
    return v2


def main():
    stem = sys.argv[1]
    A = compute(stem)
    p = ROOT / "review/new" / f"{stem}_accp.json"
    p.write_text(json.dumps(A, ensure_ascii=False, indent=1), encoding="utf-8")
    for r in ("KOR", "CHN"):
        R = A["regions"][r]
        it = R["item"]
        print(f"{stem} {r} 기간 {R['window']['cy']} 판매 {it['cy']['sale'] if it['cy'] else None} · 전년 같은 기간 {R['window']['ly_same']} "
              f"{it['ly_same']['sale'] if it['ly_same'] else None} ({it['growth']}%) · 주평균 가운데값 {R['medians']['wk_avg']} · 판정 {R['counts']}")
    print("판정 바뀐 스타일", len(A["class_changes"]))


if __name__ == "__main__":
    main()

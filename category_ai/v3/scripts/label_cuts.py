"""라벨 안 나눠 보기 — 라벨값 중심 분석용 표 (규칙서 3-M).

판매 시즌(cy_all) 스타일로, 판매 비중이 큰 라벨값마다
  · 그 값 판매 안에서 다른 축 값이 차지하는 비중(share_in)과 판매율(st)
  · 그 값의 대표 모델 3개(값 안 비중·아이템 전체 비중·판매율)
을 만든다. 예) 아이템 가디건(판매 74.2%) 안에서 넥 타입 Zip Up 이 몇 %인가.

pack["internal"]["label_cuts"][축][값] = {n, sale_pct, st, inner: {축2: [rows]}, models: [...]}
근거 경로 예: internal.label_cuts.ITEM_KIND.가디건.inner.NECK_TYPE.Zip Up.share_in

실행(이미 만든 pack 에 덧붙이기): python -X utf8 v3/scripts/label_cuts.py SWT TR DJ
build_pack.py 도 pack 을 만들 때 이 함수를 부른다.
"""
import json
import sys
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
MIN_SALE_PCT = 8.0      # 이 이상 판매 비중인 값만 나눠 본다
MIN_N = 2               # 스타일 2개 이상
SKIP_AXES = {"PRICE_BAND", "SLOT2_NM"}
TBA = "TBA"


def _pct(a, b):
    return round(a / b * 100, 1) if b else None


def _row(s):
    r = dict(s.get("labels") or {})
    r.update(part_cd=s["part_cd"], tag_price=s.get("tag_price"))
    return r


def label_cuts(item, pack, axes_fns):
    """axes_fns = build_pack.axes_for(item) 결과 [(key, name, fn)]."""
    styles = [s for s in pack["internal"]["styles"]["cy_all"] if (s.get("stor") or 0) > 0]
    if not styles:
        return {}
    tba = {a["key"]: a.get("tba_ny_pct") or 0 for a in pack["internal"]["axes"]}
    axis_rows = {a["key"]: {r["value"]: r for r in a["rows"]} for a in pack["internal"]["axes"]}
    fns = [(k, n, f) for k, n, f in axes_fns if k not in SKIP_AXES]
    # 12/18: 파생 축(FB_BAND·FINISHING_G 등)은 원본 칸이 styles.labels 에 없어 다시 계산하면 TBA 가 된다 → 저장된 라벨값을 먼저 쓴다
    val = {s["part_cd"]: {k: ((s.get("labels") or {}).get(k) if k in (s.get("labels") or {}) else f(_row(s), item)) for k, _, f in fns} for s in styles}
    # 축 값이 pack 표(axes)와 같은 비중인지 확인 — 다르면 그 축은 쓰지 않는다
    T = sum(s["sale"] or 0 for s in styles)
    ok_axes = []
    for k, n, _ in fns:
        agg = defaultdict(float)
        for s in styles:
            agg[val[s["part_cd"]][k]] += s["sale"] or 0
        rows = axis_rows.get(k) or {}
        if rows and all(abs(_pct(v, T) - (rows.get(x) or {}).get("cy_sale_pct", -99)) <= 0.15 for x, v in agg.items()):
            ok_axes.append((k, n))
    names = dict(ok_axes)
    out = {}
    for k, _ in ok_axes:
        groups = defaultdict(list)
        for s in styles:
            groups[val[s["part_cd"]][k]].append(s)
        for v, ss in groups.items():
            if v == TBA:
                continue
            sale = sum(x["sale"] or 0 for x in ss)
            stor = sum(x["stor"] or 0 for x in ss)
            if len(ss) < MIN_N or _pct(sale, T) < MIN_SALE_PCT:
                continue
            inner = {}
            for k2, _ in ok_axes:
                if k2 == k or tba.get(k2, 0) >= 50:
                    continue
                g2 = defaultdict(list)
                for x in ss:
                    g2[val[x["part_cd"]][k2]].append(x)
                if len(g2) < 2:
                    continue
                rows = []
                for v2, xs in g2.items():
                    sl = sum(x["sale"] or 0 for x in xs)
                    st = sum(x["stor"] or 0 for x in xs)
                    rows.append(dict(value=v2, n=len(xs), share_in=_pct(sl, sale), st=_pct(sl, st)))
                inner[k2] = sorted(rows, key=lambda r: -(r["share_in"] or 0))
            top = sorted(ss, key=lambda x: -(x["sale"] or 0))[:3]
            models = [dict(part_cd=x["part_cd"], prdt_nm=x["prdt_nm"], share_in=_pct(x["sale"] or 0, sale),
                           share_item=_pct(x["sale"] or 0, T), st=x.get("st")) for x in top]
            out.setdefault(k, {"name": names[k]})[v] = dict(n=len(ss), sale_pct=_pct(sale, T), st=_pct(sale, stor),
                                                           inner=inner, models=models)
    return out


def md_section(pack):
    cuts = pack["internal"].get("label_cuts") or {}
    if not cuts:
        return ""
    o = ["## 2-1. 라벨 안 나눠 보기 (판매 비중 8% 이상 라벨값 — 그 값 판매 안에서 다른 라벨 비중, 판매율, 대표 모델)",
         "- 근거 경로: `internal.label_cuts.<축>.<값>.inner.<축2>.<값2>.share_in` · 대표 모델은 `internal.label_cuts.<축>.<값>.models.<품번>.share_in`",
         "- 문장은 라벨값을 주어로 쓰고, 모델은 '대표 모델 이름(품번)'으로 예시만 든다(규칙서 3-M)."]
    for k, d in cuts.items():
        for v, c in d.items():
            if v == "name":
                continue
            o.append(f"\n### {d['name']} = {v} — 판매 {c['sale_pct']}% · 판매율 {c['st']}% · {c['n']}개 스타일")
            for k2, rows in c["inner"].items():
                cell = " / ".join(f"{r['value']} {r['share_in']}%(판매율 {r['st']}%, {r['n']}개)" for r in rows[:5])
                o.append(f"- {cuts.get(k2, {}).get('name') or k2}: {cell}")
            o.append("- 대표 모델: " + " / ".join(f"{m['prdt_nm']}({m['part_cd']}) 값 안 {m['share_in']}% · 전체 {m['share_item']}% · 판매율 {m['st']}%"
                                             for m in c["models"]))
    return "\n".join(o) + "\n"


def augment(item):
    sys.path.insert(0, str(Path(__file__).parent))
    import build_pack as BP  # noqa: E402
    jf, mf = ROOT / f"packs/{item}.json", ROOT / f"packs/{item}.md"
    pack = json.loads(jf.read_text(encoding="utf-8"))
    pack["internal"]["label_cuts"] = label_cuts(item, pack, BP.axes_for(item))
    jf.write_text(json.dumps(pack, ensure_ascii=False, default=str, indent=1), encoding="utf-8")
    md = mf.read_text(encoding="utf-8")
    sec = md_section(pack)
    head = "## 2-1. 라벨 안 나눠 보기"
    if head in md:
        a = md.index(head)
        b = md.find("\n## ", a + 5)
        md = md[:a] + sec + (md[b + 1:] if b > 0 else "")
    else:
        b = md.find("\n## 3. ")
        md = md[:b + 1] + sec + "\n" + md[b + 1:] if b > 0 else md + "\n" + sec
    mf.write_text(md, encoding="utf-8")
    c = pack["internal"]["label_cuts"]
    print(f"[{item}] 라벨 안 나눠 보기: 축 {len(c)}개 · 값 {sum(len(d) - 1 for d in c.values())}개")


if __name__ == "__main__":
    for it in sys.argv[1:] or ["SWT"]:
        augment(it)

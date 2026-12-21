"""12/17 중국 시장 자료(RED 게시물 · 티몰 판매 순위·라벨 비중)를 페이지별로 요약한다.

FNF.ORG_MLB_AX 의 V_XHS_TREND_ITEM(RED), V_TMALL_RANKING_LABEL, V_TMALL_LABEL_SHARE 를 읽어
plan/cn_market.json 에 페이지(stem)별로 쓴다. build_site.py 가 이 파일을 읽어
① PART 03 '시장 vs 우리' 비교표에 RED·티몰 막대를, ② PART 03 접힘 칸 '중국 시장 — RED · 티몰'을 그린다.

기간은 각 페이지의 판매 시즌 창(pack meta.seasons.windows.instagram)과 자료가 있는 기간이 겹치는 부분만 쓴다.
RED 는 2026-08-03, 티몰 월간은 2026-07-01 부터 쌓여서 S/S 페이지는 일부 달만 겹친다 → 화면에 실제 기간을 적는다.
RED 사진은 내보내지 않는다(market_signals.py 규칙: 검수한 사진만 공개). 티몰은 판매 상위 상품 사진을 쓴다.

  python scripts/cn_market.py --pull   # Snowflake 에서 다시 받기(review/market_source/cn_latest.json)
  python scripts/cn_market.py          # 캐시로 plan/cn_market.json 만들기
"""
from __future__ import annotations

import argparse
import collections
import datetime as dt
import json
import sys
from contextlib import closing
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
import labels as L  # noqa: E402

CACHE = ROOT / "review" / "market_source" / "cn_latest.json"
OUT = ROOT / "plan" / "cn_market.json"
DB = "FNF.ORG_MLB_AX."
LINKS = {
    "red": "https://static-dashff.fnf.co.kr/mlb_ax/rednote_dashboard/site/index.html",
    "tmall": "https://static-dashff.fnf.co.kr/mlb_ax/tmall_rank/index.html",
}
AXES = {"FIT_CD": "핏", "LEN_CD": "기장", "LFSTL_CD": "라이프스타일", "FABRIC_GRP_CD": "소재군", "SCENE_CD": "착용 상황"}
UNKNOWN = {"미상", "UNKNOWN", "OTHER", "그 외", "기타", "N/A", "TBA", ""}

QUERIES = {
    # market_signals.py 와 같은 조건(디자인 신뢰도 0.70 이상, 착용 사진, 보류 게시물 제외)
    "red": f"""select item_code code, published_date day_kst, post_id pid, sha2(username,256) creator,
        design_type_key term, design_type_label label, fit, garment_length length_label
        from {DB}V_XHS_TREND_ITEM
        where is_design_trend_eligible and not coalesce(is_not_visible,false)
        and design_confidence>=0.70 and design_type_key is not null and design_type_label is not null
        and ((upper(parent_kind)='APPAREL' and presentation_context='worn')
          or (upper(parent_kind)='ACC' and presentation_context in ('worn','held','carried')))
        and username is not null""",
    "tmall": f"""select item_code code, item_name, start_date start_at, end_date end_at, rank pos, prdt_id sku,
        product_name name, brand, sale_amt amt, sale_qty qty, avg_price, main_img_url photo, product_url url,
        is_mlb, fit_cd fit, len_cd length_label, lfstl_cd life, item_sale_amt item_amt, item_sale_qty item_qty
        from {DB}V_TMALL_RANKING_LABEL
        where period_type='monthly' and end_date<=sale_max_date and not endswith(item_code,':ALL')""",
    "labels": f"""select item_code code, start_date start_at, end_date end_at, label_key axis, label_value label,
        sale_amt amt, product_count n
        from {DB}V_TMALL_LABEL_SHARE
        where period_type='monthly' and end_date<=sale_max_date and not endswith(item_code,':ALL')
        and label_key in ('FIT_CD','LEN_CD','LFSTL_CD','FABRIC_GRP_CD','SCENE_CD')""",
}


def pull():
    sys.path.insert(0, str(ROOT.parents[1] / "hub"))
    import sf
    import snowflake.connector
    rows = {}
    with closing(sf.connect()) as db, closing(db.cursor(snowflake.connector.DictCursor)) as cur:
        for name, sql in QUERIES.items():
            cur.execute(sql)
            rows[name] = [{k.lower(): (v.isoformat() if isinstance(v, (dt.date, dt.datetime)) else
                                       v if isinstance(v, (str, int, bool, type(None))) else float(v)) for k, v in r.items()} for r in cur]
            print(name, len(rows[name]), flush=True)
    CACHE.write_text(json.dumps(dict(pulled=dt.datetime.now(dt.timezone(dt.timedelta(hours=9))).isoformat(timespec="seconds"),
                                     rows=rows), ensure_ascii=False), encoding="utf-8")


def key(v):
    return (v or "").replace(" ", "").upper()


def route(stem, acc):
    code = stem.split("_")[0]
    return [key(s) for s in acc.get(stem, "KC · KP" if code == "SWT" else code).split(" · ")]


def pct(a, b):
    return round(a * 100 / b, 1) if b else None


def red_part(rows, start, end):
    rows = [r for r in rows if start <= r["day_kst"] <= end]
    if not rows:
        return None
    posts = {r["pid"] for r in rows}
    term_posts, names = collections.defaultdict(set), {}
    for r in rows:
        term_posts[r["term"]].add(r["pid"])
        names[r["term"]] = r["label"]
    terms = sorted(term_posts, key=lambda t: (-len(term_posts[t]), t))[:6]

    def dist(fn, field):
        # 착장 아이템(사진 속 옷 한 벌)마다 한 표 → 비중 합 100%
        c = collections.Counter(fn(r.get(field)) for r in rows)
        c.pop(L.TBA, None)
        n = sum(c.values())
        return dict(n=n, dist={b: pct(v, n) for b, v in c.most_common()}) if n else None
    days = sorted(r["day_kst"] for r in rows)
    return dict(period=[days[0], days[-1]], posts=len(posts), authors=len({r["creator"] for r in rows}),
                terms=[dict(label=names[t], n=len(term_posts[t]), pct=pct(len(term_posts[t]), len(posts))) for t in terms],
                fit=dist(L.fit_ext, "fit"), len=dist(L.len_ext, "length_label"))


def tmall_part(rows, labs, start, end):
    rows = [r for r in rows if start <= r["start_at"] and r["end_at"] <= end]
    if not rows:
        return None
    months = sorted({r["start_at"][:7] for r in rows})
    # 달마다 카테고리 전체 판매(item_amt·item_qty)는 같은 값이 순위 행마다 붙어 있다 → 달별 한 번만 더한다
    tot = {}
    for r in rows:
        tot[r["start_at"]] = (r["item_amt"] or 0, r["item_qty"] or 0)
    item_amt, item_qty = sum(a for a, _ in tot.values()), sum(q for _, q in tot.values())
    agg = {}
    for r in rows:
        g = agg.setdefault(r["sku"], dict(sku=r["sku"], brand=r["brand"], name=r["name"], photo=r["photo"], url=r["url"],
                                          mlb=bool(r["is_mlb"]), fit=r["fit"], len=r["length_label"], life=r["life"],
                                          qty=0, amt=0.0, months=0, best=99))
        g["qty"] += r["qty"] or 0
        g["amt"] += r["amt"] or 0
        g["months"] += 1
        g["best"] = min(g["best"], r["pos"])
    top = sorted(agg.values(), key=lambda g: (-g["amt"], g["sku"]))   # 티몰 순위 기준 = 판매액
    for g in top:
        g["price"] = round(g["amt"] / g["qty"]) if g["qty"] else None
        g["amt"] = round(g["amt"])
    brands = collections.Counter()
    for g in agg.values():
        brands[g["brand"]] += g["qty"]
    mlb = [g for g in top if g["mlb"]]
    labs = [r for r in labs if start <= r["start_at"] and r["end_at"] <= end]
    axes = []
    for ax, name in AXES.items():
        amt = collections.Counter()
        for r in labs:
            if r["axis"] == ax:
                amt[(r["label"] or "").strip()] += r["amt"] or 0
        total = sum(amt.values())
        known = {k: v for k, v in amt.items() if k.upper() not in UNKNOWN}
        kn = sum(known.values())
        if not kn or kn / total < 0.5:   # 라벨이 판매액 절반도 안 덮으면 비중을 말하지 않는다
            continue
        axes.append(dict(axis=name, coverage=pct(kn, total),
                         dist=[dict(label=k, pct=pct(v, kn)) for k, v in sorted(known.items(), key=lambda x: -x[1])[:5]]))
    return dict(period=[min(r["start_at"] for r in rows), max(r["end_at"] for r in rows)], months=months,
                item_qty=round(item_qty), item_amt=round(item_amt), top=top[:10],
                brands=[dict(brand=b, qty=q) for b, q in brands.most_common(5)],
                mlb=dict(n=len(mlb), qty=sum(g["qty"] for g in mlb), best=min((g["best"] for g in mlb), default=None)),
                axes=axes, _fit_amt=fit_buckets(labs))


def fit_buckets(labs):
    """'시장 vs 우리' 핏 칸(슬림·레귤러·여유) — 티몰 FIT_CD 는 사내 RAW 와 같은 값이라 fit_raw 로 나눈다(판매액 비중)."""
    c, known = collections.Counter(), 0
    for r in labs:
        if r["axis"] == "FIT_CD" and (r["label"] or "").strip().upper() not in UNKNOWN:
            known += r["amt"] or 0
            b = L.fit_raw(r["label"])
            if b != L.TBA:
                c[b] += r["amt"] or 0
    n = sum(c.values())
    # 팬츠·스커트는 WIDE·STRAIGHT 같은 하의 핏이라 세 칸에 안 들어간다 → 칸에 들어간 판매액이 절반 미만이면 비교하지 않는다
    return {b: pct(v, n) for b, v in c.items()} if n and n >= known * 0.5 else None


def build(raw, acc):
    red = collections.defaultdict(list)
    for r in raw["red"]:
        red[key(r["code"].split(":")[-1])].append(r)
    tm, lb = collections.defaultdict(list), collections.defaultdict(list)
    for r in raw["tmall"]:
        tm[key(r["code"].split(":")[-1])].append(r)
    for r in raw["labels"]:
        lb[key(r["code"].split(":")[-1])].append(r)
    out = {}
    stems = [f.stem for f in sorted((ROOT / "analysis").glob("*.json")) if (ROOT / "packs" / f.name).exists()
             and f.stem not in ("HD_A", "HD_B", "TR_codex") and not f.stem.startswith(("GRP_", "_"))]
    for st in stems:
        seas = json.loads((ROOT / "packs" / f"{st}.json").read_text(encoding="utf-8"))["meta"]["seasons"]
        start, end = seas["windows"]["instagram"]
        codes = route(st, acc)
        t_codes = list(dict.fromkeys("BALLCAP" if c in ("STRUCTUREDBALLCAP", "UNSTRUCTUREDBALLCAP") else c for c in codes))
        r = red_part([x for c in codes for x in red.get(c, [])], start, end)
        t = None
        for c in t_codes:   # 코드가 둘 이상이면(SWT=KC·KP) 첫 코드만 순위를 보이고, 나머지는 note
            t = tmall_part(tm.get(c, []), lb.get(c, []), start, end)
            if t:
                t["code"] = c
                t["joint_cap"] = c == "BALLCAP" and len(codes) == 1 and codes[0] != "BALLCAP"
                break
        out[st] = dict(sales=seas["sales"], plan=seas["plan"], window=[start, end], red=r, tmall=t)
    return out


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--pull", action="store_true")
    a = ap.parse_args()
    if a.pull or not CACHE.exists():
        pull()
    raw = json.loads(CACHE.read_text(encoding="utf-8"))
    import build_site
    res = build(raw["rows"], build_site.ACC_TYPE1)
    OUT.write_text(json.dumps(dict(pulled=raw["pulled"], links=LINKS, stems=res), ensure_ascii=False, indent=1), encoding="utf-8")
    print("pages", len(res), "red", sum(bool(v["red"]) for v in res.values()), "tmall", sum(bool(v["tmall"]) for v in res.values()))
    for st, v in res.items():
        if not v["red"] or not v["tmall"]:
            print("  missing", st, "red" if not v["red"] else "", "tmall" if not v["tmall"] else "")


if __name__ == "__main__":
    main()

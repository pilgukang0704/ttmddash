"""12/18 RED(샤오훙수) 착장 게시물 요약을 팩(pack["red"])에 넣는다 — 화면 PART 01 시장 상황의 'RED' 칸(인스타 다음)용.

자료: FNF.ORG_MLB_AX.V_XHS_TREND_ITEM. 조건은 cn_market.py · market_signals.py 와 같다
(디자인 판정 대상, 보류 게시물 제외, 디자인 신뢰도 0.70 이상, 의류는 착용 사진).
기간: season = 팩의 판매 시즌 창(meta.seasons.windows.instagram)과 RED 자료가 겹치는 기간,
      latest = 시즌 창이 끝난 다음날부터 자료 마지막 날까지(최신 흐름. 계절이 달라 긴팔 비중 등은 참고만).
사진: 검수한 사진만 쓴다 — plan/market_media.json 의 source='red' 항목(id = ITEM_ID, photo = MEDIA_URL 이 일치할 때만).

  python scripts/red_trend.py TS_28S                 # 팩에 red 블록을 쓴다
  python scripts/red_trend.py TS_28S --candidates    # 검수 후보 사진 목록만 찍는다(팩은 그대로)
"""
from __future__ import annotations

import collections
import json
import statistics
import sys
from contextlib import closing
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
import labels as L  # noqa: E402

DB = "FNF.ORG_MLB_AX."
SQL = f"""select item_id iid, post_id pid, sha2(username,256) creator, account_name acct, published_date::string day,
    design_type_label design, fit, garment_length len, sleeve_length sleeve, neckline neck, pattern, color, material mat,
    media_url photo, permalink url, coalesce(post_engagement_total,0) eng, design_confidence conf
  from {DB}V_XHS_TREND_ITEM
  where item_code in ({{codes}}) and is_design_trend_eligible and not coalesce(is_not_visible,false)
    and design_confidence>=0.70 and design_type_key is not null and design_type_label is not null
    and ((upper(parent_kind)='APPAREL' and presentation_context='worn') or upper(parent_kind)='ACC') and username is not null"""
# 12/21 FW·용품 RED 확대: 용품(ACC)은 착용(worn) 외에 든(carried)·쥔(held) 사진도 상품이 보이므로 넣는다. 의류는 착장(worn)만.
FIELDS = (("design", None), ("fit", L.fit_ext), ("len", L.len_ext), ("sleeve", None), ("neck", None), ("pattern", None), ("color", None), ("mat", None))


def pct(a, b):
    return round(a * 100 / b, 1) if b else None


def pull(code):
    sys.path.insert(0, str(ROOT.parents[1] / "hub"))
    import sf
    import snowflake.connector
    with closing(sf.connect()) as db, closing(db.cursor(snowflake.connector.DictCursor)) as cur:
        cs = code if isinstance(code, (list, tuple)) else [code]
        cur.execute(SQL.replace("{codes}", ",".join(["%s"] * len(cs))), tuple(cs))
        return [{k.lower(): v for k, v in r.items()} for r in cur]


def posts_of(rows):
    P = {}
    for r in rows:
        p = P.setdefault(r["pid"], dict(pid=r["pid"], day=r["day"], creator=r["creator"], eng=float(r["eng"] or 0), items=[], **{k: set() for k, _ in FIELDS}))
        p["items"].append(r)
        for k, fn in FIELDS:
            v = r.get(k)
            if v:
                v = fn(v) if fn else str(v).strip()
                if v and v != L.TBA:
                    p[k].add(v)
    return list(P.values())


def summary(ps):
    if not ps:
        return None
    out = dict(period=[min(p["day"] for p in ps), max(p["day"] for p in ps)], posts=len(ps), authors=len({p["creator"] for p in ps}))
    for k, _ in FIELDS:
        c = collections.Counter(v for p in ps for v in p[k])
        n = sum(1 for p in ps if p[k])
        out[k] = dict(labeled_posts=n, dist={a: pct(b, n) for a, b in c.most_common(8)}) if n else None
    eng = collections.defaultdict(list)
    for p in ps:
        for v in p["design"]:
            eng[v].append(p["eng"])
    out["eng_median"] = {k: round(statistics.median(v)) for k, v in eng.items() if len(v) >= 5}
    return out


def main():
    a = sys.argv[1:]
    stem = a[0]
    code = stem.split("_")[0]
    pf = (__import__("pathlib").Path(__import__("os").environ["NE_PACKS"]) if __import__("os").environ.get("NE_PACKS") else ROOT / "packs") / f"{stem}.json"
    pack = json.loads(pf.read_text(encoding="utf-8"))
    w0, w1 = pack["meta"]["seasons"]["windows"]["instagram"]
    # 12/21 SWT RED 0건: RED 표는 스웨터를 KP(풀오버)·KC(가디건)로 담는다. 페이지 코드가 아니라 시장 표 코드 목록(build_pack.item_in)으로 찾는다.
    import build_pack as BP
    codes = BP.item_in(code)[1]
    rows = pull(codes)
    ps = posts_of(rows)
    season = [p for p in ps if w0 <= p["day"] <= w1]
    latest = [p for p in ps if p["day"] > w1]
    if "--candidates" in a:
        for nm, grp in (("season", season), ("latest", latest)):
            print("##", nm)
            for p in sorted(grp, key=lambda p: -p["eng"])[:25]:
                it = max(p["items"], key=lambda r: r["conf"] or 0)
                print(f"{p['eng']:>7.0f} {p['day']} {it['iid']} | {sorted(p['design'])} {sorted(p['fit'])} {sorted(p['len'])} | {it['photo']}")
        return
    media = json.loads((ROOT / "plan" / "market_media.json").read_text(encoding="utf-8")).get(stem, [])
    by_iid = {r["iid"]: r for r in rows}
    pid_eng = {p["pid"]: p["eng"] for p in ps}
    images = []
    for m in media:
        if m.get("source") != "red":
            continue
        r = by_iid.get(m["id"])
        if not r or r["photo"] != m["photo"]:
            print("  검수 사진 불일치(빠짐):", m["id"])
            continue
        images.append(dict(id="red:" + r["iid"], img=r["photo"], url=r["url"], date=r["day"], design=r["design"], eng=pid_eng.get(r["pid"]),
                           label=f"RED · {r['acct'] or '게시물'} · {r['day']}"))
    mi = pack.setdefault("market_items", {})
    for k in [k for k in mi if k.startswith("red:")]:
        del mi[k]
    for im in images:   # 화면 상품 카드(PART 01 시장 상황 RED 칸)용 — 검수한 사진만
        mi[im["id"]] = dict(src="RED", name=im["design"], brand=im["label"].split(" · ")[1], img=im["img"], url=im["url"], date=im["date"])
    pack["red"] = dict(source=DB + "V_XHS_TREND_ITEM", item_code="+".join(codes), window=[w0, w1],
                       season=summary(season), latest=summary(latest),
                       monthly={m: n for m, n in sorted(collections.Counter(p["day"][:7] for p in ps).items())},
                       images=images)
    pf.write_text(json.dumps(pack, ensure_ascii=False, indent=1), encoding="utf-8")
    s, l_ = pack["red"]["season"], pack["red"]["latest"]
    print(stem, "season", s and s["posts"], s and s["period"], "latest", l_ and l_["posts"], l_ and l_["period"], "images", len(images))


if __name__ == "__main__":
    main()

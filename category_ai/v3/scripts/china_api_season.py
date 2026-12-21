"""丰潮 API 티몰 경쟁사 카드 — 12/9 F/W 16p(china_api_attach.py) 밖의 페이지로 넓힌다(12/10 사용자: API 로 쓸 수 있는 건 API, 못 쓰는 건 과거 HTML).

대상: china_weekly.comp_meta 가 없는 카테고리 페이지(S/S 의류 · 용품 · HTML 표가 없는 F/W 의류 DK·DR·DV·PD).
도구: 경쟁사 판매 큐브(get_cn_mkt_sales) — 상품 TOP 화면 도구는 2026-08-10 창부터라 S/S 판매 기간이 없다. 큐브는 2024-11-01 부터.
  · 기간: S 판매 시즌 = 그 시즌 판매 창(3/1~8/31, 용품은 meta.acc.window_cy) 합계 · F 판매 시즌 = 최신 4주 창 + 최신 1주(F/W 16p 와 같은 창).
  · 범위: 의류 = 아이템코드(item_cd) · 용품 = TYPE1(type_cd, 볼캡은 crown_cd STRUCTURED/UNSTRUCTURED) · 신상만(is_new = 上架가 기간 끝 시즌 시작 뒤).
  · 경쟁 브랜드: 그 아이템이 중국팀 HTML 카테고리 표에 있으면 HTML 브랜드, 없으면 같은 범위 판매량 상위 3 브랜드(MLB 제외).
  · 카드: 브랜드마다 판매량 순 상품 → 같은 모델로 검증된 ID(research/china_model_map.json) 합산 → 모델 순위 TOP 5.
  · 자료가 없는 범위(API 에 TYPE1 없음 · 0건)는 손대지 않는다(과거 HTML 카드가 있으면 그대로 = 과거 HTML).
분석이 인용한 옛 HTML 카드는 지우지 않고 '중국팀 HTML 리포트' 기간 표시를 붙여 남긴다. 근거 ref 의 위치 번호(comp_top5.<b>.products.<i>)는
  같은 상품의 market_items.cn:<ID> 로 옮긴다(값은 그대로 — 문장 숫자와 같다).

사용: python -X utf8 scripts/china_api_season.py --all | ST …   [--report]
"""
import argparse, json, re, sys
from datetime import date, timedelta
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))
import china_api as CA
from china_api_attach import key_for, cited_ids, old_comp, old_prod, REF_RE, md, FX_CY

BACKUP = ROOT / "plan/backup_1210_cnapi"
SKIP = {"TR_codex", "HD_A", "HD_B"}
TYPE = {"BUCKET BAG+BACKPACK": (["BUCKET BAG", "BACKPACK"], None), "BEANIE": (["BEANIE"], None), "CHUNKY": (["CHUNKY"], None),
        "CROSS BAG": (["CROSS BAG"], None), "ETC ACC+KEYRING": (["ETC"], None), "HAT": (["HAT"], None), "HOBO BAG": (["HOBO BAG"], None),
        "LINER": (["LINER"], None), "RUNNER": (["RUNNER"], None), "SNEAKERS": (["SNEAKERS"], None), "SUMMER SHOES": (["SUMMER SHOES"], None),
        "TOTE BAG": (["TOTE BAG"], None), "Structured BallCap": (["BALLCAP"], "STRUCTURED"), "UnstructuredBallCap": (["BALLCAP"], "UNSTRUCTURED")}
N_BRAND = 3
ITEM_API = {"SWT": dict(item_cd=["KC", "KP"]),   # 스웻 = 中 아이템코드 KC(크루)·KP(후드) — F/W 16p 의 KC&KP 와 같다
            # 12/10: API(MLB 체계)에 DR·DS 코드가 없다 — 'DR' 은 서버가 Dress(OP)로 읽어 원피스가 왔다. 셔츠·스커트 코드 + 상품명 牛仔(데님)로 좁힌다
            "DR": dict(item_cd=["WS"], product_name={"contains": "牛仔"}, _txt="아이템 WS(셔츠) · 상품명 牛仔(데님)"),
            "DS": dict(item_cd=["SK"], product_name={"contains": "牛仔"}, _txt="아이템 SK(스커트) · 상품명 牛仔(데님)")}
NO_API = {"RS": "API 의 RS 는 반팔 티셔츠(우리 RS = 반팔 맨투맨)라 범위가 다름"}


def norm(s):
    return re.sub(r"[^a-z0-9一-鿿]", "", str(s or "").lower())


def bmatch(want, got):
    g = norm(got)
    return any(p and (p == g or p in g or g in p) for p in (norm(x) for x in str(want).split("/")))


def spec(st, pack, comp_html):
    m = pack.get("meta") or {}
    se = (m.get("seasons") or {})
    sales = se.get("sales") or ""
    acc = m.get("acc")
    f = {"is_new": "Y"}
    if acc:
        t = TYPE.get(acc["category"])
        if not t:
            return None, f"API 에 이 TYPE1({acc['category']}) 이 없음"
        f["type_cd"] = t[0]
        if t[1]:
            f["crown_cd"] = t[1]
        scope_txt = "TYPE1 " + " · ".join(t[0]) + (f" · {t[1]}" if t[1] else "")
        key = None
    else:
        item = m.get("item") or st.split("_")[0]
        if item in NO_API:
            return None, NO_API[item]
        ia = dict(ITEM_API.get(item) or {"item_cd": [item]})
        scope_txt = ia.pop("_txt", None) or ("아이템 " + " · ".join(ia["item_cd"]))
        f.update(ia)
        key = key_for(item, comp_html)
    if sales.endswith("S"):
        if acc:
            s, e = acc["window_cy"]
        else:
            y = 2000 + int(sales[:2])
            s, e = f"{y}-03-01", f"{y}-08-31"
        kind = "S"
    else:
        s = e = None
        kind = "F"
    return dict(filters=f, scope=scope_txt, key=key, kind=kind, start=s, end=e, sales=sales), ""


def collect(st, sp, W, rawdir, by_id, comp_html):
    if sp["kind"] == "F":
        s, e = W["start"], W["end"]
        ws = (date.fromisoformat(e) - timedelta(days=6)).isoformat()
    else:
        s, e, ws = sp["start"], sp["end"], None
    tag = re.sub(r"\W", "_", st)
    status = []
    if sp["key"]:
        brands = [b["brand"] for b in comp_html[sp["key"]]["brands"]]
        brule = f"경쟁 브랜드 = 중국팀 HTML 카테고리 표({sp['key']})가 고른 브랜드"
    else:
        p = dict(start_date=s, end_date=e, group_by="brand", metrics="sale_qty", order_by="sale_qty", order="desc", page_size=10, filters=json.dumps(sp["filters"], ensure_ascii=False))
        rec, _ = CA.get_raw(rawdir, f"brands_{tag}.json", False, lambda: (*CA.fc("/metrics/cn/mkt/sales", f"{st} 티몰 경쟁 브랜드 판매 순위({sp['scope']})", **p), p))
        rows = (rec.get("body") or {}).get("data") or []
        if rec.get("http") != 200:
            return None, f"API 오류 HTTP {rec.get('http')}"
        brands = [r["brand"] for r in rows if r.get("brand") and "MLB" not in str(r["brand"]).upper() and r["brand"] != "미상"][:N_BRAND]
        brule = f"경쟁 브랜드 = 같은 기간 · 같은 범위(신상) 수집 점포 판매량 상위 {N_BRAND} 브랜드(MLB 제외)"
    if not brands:
        return None, "검색 결과 0건(브랜드 없음)"
    f = dict(sp["filters"], brand=brands)
    p = dict(start_date=s, end_date=e, group_by="prdt_id", metrics="sale_qty,sale_amt,discount_rate", order_by="sale_qty", order="desc", page_size=1000,
             filters=json.dumps(f, ensure_ascii=False))
    rec, _ = CA.get_raw(rawdir, f"prdt_{tag}.json", False, lambda: (*CA.fc("/metrics/cn/mkt/sales", f"{st} 경쟁 브랜드 상품별 판매({sp['scope']})", **p), p))
    if rec.get("http") != 200:
        return None, f"API 오류 HTTP {rec.get('http')} {str(rec.get('body'))[:120]}"
    body = rec.get("body") or {}
    rows = body.get("data") or []
    dv = (((body.get("meta") or {}).get("data_ver") or {}).get("tables") or {}).get("dw_comp_prdt_sale")
    out, all_ids = [], set()
    for b in brands:
        rr = {r["prdt_id"]: r for r in rows if bmatch(b, r.get("brand"))}
        models, used = [], set()
        for pid, r in sorted(rr.items(), key=lambda kv: -(kv[1].get("sale_qty") or 0)):
            if pid in used:
                continue
            mm = by_id.get(pid)
            ids = [i for i in mm["ids"] if i in rr] if mm else [pid]
            used |= set(ids)
            qb = {i: rr[i]["sale_qty"] for i in ids}
            models.append(dict(rep_id=pid, ids=ids, qty=sum(qb.values()), qty_by_id=qb, model_id=mm["model_id"] if mm else None,
                               map_status="verified" if mm else "single", name=r.get("product_name"), brand=r.get("brand"), img=r.get("main_img_url"),
                               url=f"https://detail.tmall.com/item.htm?id={pid}", price_cny=r.get("list_price"), price_src=r.get("list_price_src"),
                               dc=r.get("discount_rate")))
        models.sort(key=lambda x: -x["qty"])
        top = models[:5]
        for i, x in enumerate(top):
            x["rank"] = i + 1
            all_ids |= set(x["ids"])
        out.append(dict(brand=b, n_links=len(rr), units=sum(r["sale_qty"] for r in rr.values()), models=top))
        if not rr:
            status.append(f"{b}: 이 범위 상품 0건")
    if not any(b["models"] for b in out):
        return None, "검색 결과 0건(상품 없음)"
    w1 = {}
    if ws and all_ids:
        p1 = dict(start_date=ws, end_date=e, group_by="prdt_id", metrics="sale_qty", page_size=1000, filters=json.dumps({"prdt_id": sorted(all_ids)}))
        r1, _ = CA.get_raw(rawdir, f"w1_{tag}.json", False, lambda: (*CA.fc("/metrics/cn/mkt/sales", f"{st} 경쟁사 카드 상품 최신 1주 판매", **p1), p1))
        w1 = {r["prdt_id"]: r["sale_qty"] for r in ((r1.get("body") or {}).get("data") or [])}
    for b in out:
        for x in b["models"]:
            x["qty_1w"] = sum(w1.get(i, 0) for i in x["ids"]) if ws else None
    return dict(brands=out, start=s, end=e, week_start=ws, week_end=e if ws else None, brand_rule=brule, status=status, data_ver=dv), ""


def remap_refs(st, idmap, first_api=True):
    """근거 ref 의 옛 위치 번호 → market_items.cn:<ID>.<칸>(값 그대로)."""
    F = {"price_cny": "price_cny", "qty": "qty", "tags": "labels.tags", "name": "name"}
    n = 0
    for p in (ROOT / f"analysis/{st}.json", ROOT / f"analysis/layout/{st}.json", ROOT / f"plan/r55/{st}.json", ROOT / f"plan/r56/{st}.json"):
        if not p.exists():
            continue
        s = p.read_text(encoding="utf-8")
        def rp(mo):
            nonlocal n
            b, i, fld = mo.groups()
            cid = idmap.get((b, i))
            if not cid or fld not in F:
                return mo.group(0)
            n += 1
            return f"market_items.{cid}.{F[fld]}"
        s2 = REF_RE.sub(rp, s)
        # 12/18: 처음 API 로 바꿀 때만 옛 HTML 브랜드 ref 를 comp_top5_html 로 옮긴다(매주 돌면 API comp_top5 를 일부러 가리킨 ref 까지 옮겨 값 불일치가 생김)
        if first_api and "--migrate-html" in sys.argv:   # 팩은 매주 새로 만들어져 first_api 가 늘 참 → 12/10 전환 때 한 번 했으므로 이제는 --migrate-html 로만
            s2 = re.sub(r"china_weekly([./])comp_top5([./])(?!.*?products)([^\"]+?[./](?:units|brand|total))\"", lambda mo: f"china_weekly{mo.group(1)}comp_top5_html{mo.group(2)}{mo.group(3)}\"", s2)
        if s2 != s:
            bk = BACKUP / "src" / f"{p.parent.name}__{p.name}"
            bk.parent.mkdir(parents=True, exist_ok=True)
            if not bk.exists():
                bk.write_text(s, encoding="utf-8")
            p.write_text(s2, encoding="utf-8")
    return n


def attach(st, res, sp, html_meta):
    pp = ROOT / f"packs/{st}.json"
    pack = json.loads(pp.read_text(encoding="utf-8"))
    BACKUP.mkdir(parents=True, exist_ok=True)
    bk = BACKUP / f"{st}_china.json"
    if not bk.exists():
        bk.write_text(json.dumps(dict(china_weekly=pack.get("china_weekly"), market_items={i: v for i, v in (pack.get("market_items") or {}).items() if i.startswith("cn:")}),
                                 ensure_ascii=False), encoding="utf-8")
    old = json.loads(bk.read_text(encoding="utf-8"))
    ocw = old.get("china_weekly") or {}
    oitems = old.get("market_items") or {}
    if res["week_start"]:
        ql = f"최근 4주({md(res['start'])}~{md(res['end'])})"
        q1 = f"최신 1주({md(res['week_start'])}~{md(res['week_end'])})"
    else:
        ql = f"{sp['sales']} 판매 기간({md(res['start'])}~{md(res['end'])}) 합계"
        q1 = None
    mi = pack.setdefault("market_items", {})
    new_items, ct = {}, []
    for b in res["brands"]:
        prods = []
        for x in b["models"]:
            iid = "cn:" + x["rep_id"]
            prods.append(dict(id=iid, rank=x["rank"], name=x["name"], price_cny=x["price_cny"], qty=x["qty"], qty_1w=x["qty_1w"], tags=[], ids=x["ids"],
                              qty_by_id=x["qty_by_id"], map_status=x["map_status"], model_id=x["model_id"]))
            new_items[iid] = dict(id=iid, src="중국 티몰", name=x["name"], brand=x["brand"], img=x["img"], img_api=x["img"], url=x["url"],
                                  price=round(x["price_cny"] * FX_CY) if x.get("price_cny") else None, price_cny=x["price_cny"], price_src=x.get("price_src"),
                                  qty=x["qty"], qty_label=ql, qty_1w=x["qty_1w"], qty_1w_label=q1, ids=x["ids"], qty_by_id=x["qty_by_id"], api=True,
                                  rank_note=f"{str(b['brand']).split('/')[0]} {x['rank']}위", labels={"tags": []})
        ct.append(dict(brand=b["brand"], units=b["units"], n_links=b["n_links"], products=prods))
    # 분석이 인용한 옛 HTML 카드 — 지우지 않고 출처·기간 표시(과거 HTML)
    oc = ocw.get("comp_top5") or []
    per = ocw.get("period") or {}
    m0 = per.get("m0") if isinstance(per, dict) else None
    rng = f"({md(m0)}~{md((date.fromisoformat(m0) + timedelta(days=27)).isoformat())})" if m0 else ""
    hl = f"중국팀 {ocw.get('week') or ''} 리포트 최근 4주{rng}".replace("  ", " ")
    cites = [i for i in cited_ids(st) if "cn:" + i not in new_items]
    kept = 0
    for i in cites:
        v = oitems.get("cn:" + i) or mi.get("cn:" + i)
        if v:
            new_items["cn:" + i] = dict(v, qty_label=hl, api=False, rank_note="분석 인용(과거 HTML)")
            kept += 1
    idmap = {}
    for bi, br in enumerate(oc):
        for pi, pr in enumerate(br.get("products") or []):
            if str(pr.get("id", "")).startswith("cn:"):
                idmap[(str(bi), str(pi))] = pr["id"]
                idmap[(str(br.get("brand")), str(pi))] = pr["id"]
    for i in [i for i in mi if i.startswith("cn:")]:
        del mi[i]
    mi.update(new_items)
    cw = pack.setdefault("china_weekly", {})
    first_api = "comp_top5_html" not in cw
    if oc and first_api:
        cw["comp_top5_html"] = oc
        cw["comp_html_meta"] = dict(source=ocw.get("source"), week=ocw.get("week"), period=ocw.get("period"),
                                    note="중국팀 주간 HTML 의 경쟁 브랜드 상위 5(과거 출처 · 분석 인용 유지)")
    cw["comp_top5"] = ct
    rank_rule = ("4주: 경쟁사 판매 큐브 · 신상만 · 판매량 순 → 같은 모델 검증 ID 합산 → 모델 TOP 5" if res["week_start"]
                 else f"{sp['sales']} 판매 기간 합계: 경쟁사 판매 큐브 · 신상만(上架가 시즌 시작 뒤) · 판매량 순 → 같은 모델 검증 ID 합산 → 모델 TOP 5")
    cw["comp_meta"] = dict(source="丰潮 API(fengchao-ask)", tool="get_cn_mkt_sales", scope=sp["scope"], window=f"{res['start']}~{res['end']}",
                           start=res["start"], end=res["end"], week_start=res["week_start"], week_end=res["week_end"], qty_label=ql, qty_1w_label=q1,
                           rank_rule=rank_rule, week_rule="최신 1주: 카드 상품 ID 만(조건 없음)" if q1 else None, brand_rule=res["brand_rule"],
                           units_rule="브랜드 수량 = 같은 범위(신상) 그 브랜드 상품 판매량 합", data_ver=res["data_ver"], status=res["status"],
                           html=html_meta, cited_html_kept=kept)
    pp.write_text(json.dumps(pack, ensure_ascii=False, default=str, indent=1), encoding="utf-8")
    nref = remap_refs(st, idmap, first_api)
    return f"{st}: API 적용 — {sp['scope']} · {ql} · 브랜드 {[str(b['brand']).split('/')[0] for b in res['brands']]} · 카드 {sum(len(b['products']) for b in ct)} · 과거 HTML 인용 유지 {kept} · ref 옮김 {nref}"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("st", nargs="*")
    ap.add_argument("--all", action="store_true")
    ap.add_argument("--report", action="store_true")
    ap.add_argument("--migrate-html", action="store_true", help="옛 HTML 브랜드 ref 를 comp_top5_html 로 옮김(처음 API 전환 때만)")
    a = ap.parse_args()
    latest = json.loads((CA.CACHE / "latest.json").read_text(encoding="utf-8"))
    doc = json.loads((ROOT / latest["path"]).read_text(encoding="utf-8"))
    comp_html, hmeta = doc["comp"], doc["_meta"]["html"]
    W = dict(start=doc["_meta"]["start"], end=doc["_meta"]["end"], window=doc["_meta"]["window"])
    _, by_id = CA.load_map()
    rawdir = CA.CACHE / "season" / "raw"
    rawdir.mkdir(parents=True, exist_ok=True)
    sts = a.st
    if a.all or a.report:
        sts = []
        for p in sorted((ROOT / "packs").glob("*.json")):
            if p.stem in SKIP or p.stem.startswith("GRP_") or not (ROOT / f"analysis/{p.stem}.json").exists():
                continue
            pk = json.loads(p.read_text(encoding="utf-8"))
            if ((pk.get("china_weekly") or {}).get("comp_meta") or {}).get("source") and not (pk.get("china_weekly") or {}).get("comp_meta", {}).get("tool"):
                continue   # 12/9 F/W 16p(상품 TOP 화면 도구) — 그대로
            sts.append(p.stem)
    for st in sts:
        pack = json.loads((ROOT / f"packs/{st}.json").read_text(encoding="utf-8"))
        sp, why = spec(st, pack, comp_html)
        if not sp:
            print(f"{st}: 과거 HTML 유지 — {why}")
            continue
        if a.report:
            print(f"{st}: 대상 — {sp['scope']} · {sp['kind']} · 브랜드 {'HTML ' + sp['key'] if sp['key'] else 'API 상위 3'}")
            continue
        res, why = collect(st, sp, W, rawdir, by_id, comp_html)
        if not res:
            print(f"{st}: 과거 HTML 유지 — {why}")
            continue
        print(attach(st, res, sp, hmeta))


if __name__ == "__main__":
    main()

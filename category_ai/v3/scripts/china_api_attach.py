"""丰潮 API 티몰 경쟁사 카드(scripts/china_api.py 결과)를 pack 에 붙인다 — 12/9 agent/CHINA_COMPETITOR_API_DIRECTIVE.md.

바꾸는 곳(그 밖의 pack 값은 그대로):
  pack.china_weekly.comp_top5   중국팀 HTML 의 경쟁 브랜드 상위 5 → API 모델 순위(최근 4주) + 최신 1주. 같은 모델 합산 ID·ID별 수량 포함.
  pack.china_weekly.comp_meta   출처 · 4주 창 · 최신 1주 · 순위 규칙 · 브랜드 선정 · 같은 창 HTML 대조 · 상태
  pack.market_items["cn:<ID>"]  새 카드 + 분석이 인용한 옛 카드(같은 4주 창·최신 1주로 API 개별 조회해 수량을 바꾼다)
    qty = 최근 4주 판매량, qty_label = '최근 4주(시작~끝)', qty_1w · qty_1w_label = 최신 1주, ids · qty_by_id = 합산 상세
  HTML 이 만든 태그(90:10 GOOSE 등)는 같은 상품 ID 가 HTML 에 있을 때만 옮긴다.
pack.china_weekly 의 HTML 몫(브랜드 순위·카테고리 시장·인사이트·VOC)은 그대로 둔다(중국팀 해석·FW NEW 지표는 HTML 이 출처).

적용 범위: 의류 F/W 페이지(비 ACC · _28S 아님) 중 그 아이템이 HTML 카테고리 키(DJ · MT&HD 등)에 들어 있는 것. TR_codex 는 건드리지 않는다.
  S/S(_28S)·용품·HTML 경쟁 브랜드 기준이 없는 아이템은 건너뛰고 이유를 출력한다(--report 로 전체 표).

사용:
  python -X utf8 scripts/china_api_attach.py DJ WJ
  python -X utf8 scripts/china_api_attach.py --all
  python -X utf8 scripts/china_api_attach.py --report          # 페이지별 적용 가능 여부만
"""
import argparse, hashlib, json, re, subprocess, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))
import china_api as CA

FX_CY = 210                      # build_pack FX_BY_YEAR[26] 과 같은 값(CNY→KRW)
BACKUP = ROOT / "plan/backup_1209_cnapi"
SKIP = {"TR_codex"}
CN_KEY = {"SWT": "KC&KP"}


def md(d):
    return f"{int(d[5:7])}/{int(d[8:10])}"


def key_for(item, comp):
    if CN_KEY.get(item) in comp:
        return CN_KEY[item]
    return next((k for k in comp if item in k.split("&")), None)


def scope(st, pack, comp):
    m = pack.get("meta") or {}
    if st in SKIP:
        return None, "건드리지 않음(TR_codex)"
    if st.startswith("GRP_") or m.get("acc"):
        return None, "용품 — HTML·API 경쟁 브랜드 카드 기준 없음(ACC 는 브랜드 순위 표만)"
    if st.endswith("_28S"):
        return None, "S/S — 상품 TOP 화면 창이 2026-08-10 부터라 S/S 판매 기간 창 없음"
    k = key_for(m.get("item") or st, comp)
    if not k:
        return None, "HTML 카테고리 표 없음 — 경쟁 브랜드 기준 없음(매핑 없음)"
    if not comp[k]["brands"] or not any(b["models"] for b in comp[k]["brands"]):
        return None, f"{k}: API 결과 0건 — {comp[k]['status']}"
    return k, ""


def cited_ids(st):
    p = ROOT / f"analysis/{st}.json"
    s = p.read_text(encoding="utf-8") if p.exists() else ""
    for q in (ROOT / f"plan/r55/{st}.json", ROOT / f"plan/r56/{st}.json"):
        if q.exists():
            s += q.read_text(encoding="utf-8")
    lp = ROOT / f"analysis/layout/{st}.json"
    if lp.exists():
        s += lp.read_text(encoding="utf-8")
    ids = set(re.findall(r"cn:(\d+)", s))
    ids |= set(old_ref_ids(st, s))
    for i, v in old_items(st).items():          # 분석이 옛 카드 사진 주소로만 인용한 상품
        if v.get("img") and v["img"] in s:
            ids.add(i[3:])
    return sorted(ids)


REF_RE = re.compile(r"china_weekly[./]comp_top5[./](.+?)[./]products[./](\d+)[./](\w+)")


def old_items(st):
    bk = BACKUP / f"{st}_china.json"
    if bk.exists():
        return json.loads(bk.read_text(encoding="utf-8")).get("market_items") or {}
    pk = json.loads((ROOT / f"packs/{st}.json").read_text(encoding="utf-8"))
    return {} if (pk.get("china_weekly") or {}).get("comp_meta") else {i: v for i, v in (pk.get("market_items") or {}).items() if i.startswith("cn:")}


def old_comp(st):
    """붙이기 전 HTML comp_top5(백업 우선)."""
    bk = BACKUP / f"{st}_china.json"
    if bk.exists():
        return (json.loads(bk.read_text(encoding="utf-8")).get("china_weekly") or {}).get("comp_top5") or []
    pk = json.loads((ROOT / f"packs/{st}.json").read_text(encoding="utf-8"))
    cw = pk.get("china_weekly") or {}
    return [] if cw.get("comp_meta") else (cw.get("comp_top5") or [])


def old_prod(oc, b, i):
    br = oc[int(b)] if b.isdigit() and int(b) < len(oc) else next((x for x in oc if x.get("brand") == b), None)         or next((x for x in oc if str(x.get("brand", "")).lower().startswith(b.lower())), None)
    if not br or int(i) >= len(br.get("products") or []):
        return None
    return br["products"][int(i)]


def old_ref_ids(st, text):
    """분석 근거 ref 가 가리키던 옛 HTML 카드의 상품 ID — 위치 번호로 가리켜 이름만 봐서는 안 보인다."""
    oc = old_comp(st)
    out = []
    for b, i, _ in REF_RE.findall(text):
        pr = old_prod(oc, b, i)
        if pr and str(pr.get("id", "")).startswith("cn:"):
            out.append(pr["id"][3:])
    return out


def lookup(ids, meta, rawdir, tag):
    """인용 상품 개별 조회 — 같은 4주 창·최신 1주, 큐브(조건 없음 · 상품 ID)."""
    out = {}
    for lab, s, e in (("4w", meta["start"], meta["end"]), ("1w", meta["week_start"], meta["week_end"])):
        params = dict(start_date=s, end_date=e, group_by="prdt_id", metrics="sale_qty,sale_amt", page_size=1000, filters=json.dumps({"prdt_id": ids}))
        rec, _ = CA.get_raw(rawdir, f"cited_{tag}_{lab}_{hashlib.sha1(','.join(ids).encode()).hexdigest()[:8]}.json", False, lambda: (*CA.fc("/metrics/cn/mkt/sales", f"{tag} 분석 인용 티몰 상품 판매({lab})", **params), params))
        for r in ((rec.get("body") or {}).get("data") or []):
            out.setdefault(r["prdt_id"], {})[lab] = r
    return out


def attach(st, comp_doc, html):
    pp = ROOT / f"packs/{st}.json"
    pack = json.loads(pp.read_text(encoding="utf-8"))
    comp, meta = comp_doc["comp"], comp_doc["_meta"]
    k, why = scope(st, pack, comp)
    if not k:
        return f"{st}: 건너뜀 — {why}"
    BACKUP.mkdir(parents=True, exist_ok=True)
    bk = BACKUP / f"{st}_china.json"
    if not bk.exists():
        bk.write_text(json.dumps(dict(china_weekly=pack.get("china_weekly"), market_items={i: v for i, v in (pack.get("market_items") or {}).items() if i.startswith("cn:")}),
                                 ensure_ascii=False), encoding="utf-8")
    cw = pack.setdefault("china_weekly", {})
    q4 = f"최근 4주({md(meta['start'])}~{md(meta['end'])})"
    q1 = f"최신 1주({md(meta['week_start'])}~{md(meta['week_end'])})"
    htags = {}
    for b in (html.get("COMP_TOP5_DATA") or {}).get(k) or []:
        for p in b.get("products") or []:
            mm = re.search(r"id=(\d+)", p.get("link") or "")
            if mm:
                htags[mm.group(1)] = p.get("tags") or []
    mi = pack.setdefault("market_items", {})
    olds = old_items(st)
    new_items, ct = {}, []
    for b in comp[k]["brands"]:
        prods = []
        for x in b["models"]:
            iid = "cn:" + x["rep_id"]
            tags = htags.get(x["rep_id"]) or next((htags[i] for i in x["ids"] if i in htags), [])
            prods.append(dict(id=iid, rank=x["rank"], name=x["name"], price_cny=x["price_cny"], qty=x["qty_4w"], qty_1w=x["qty_1w"], tags=tags,
                              ids=x["ids"], qty_by_id=x["qty_by_id"], qty_1w_by_id=x["qty_1w_by_id"], map_status=x["map_status"], model_id=x["model_id"]))
            oi = olds.get(iid) or {}
            new_items[iid] = dict(id=iid, src="중국 티몰", name=x["name"], brand=x["brand"], img=oi.get("img") or x["img"], img_api=x["img"], url=x["url"],
                                  price=round(x["price_cny"] * FX_CY) if x.get("price_cny") else None, price_cny=x["price_cny"], price_src=x.get("price_src"),
                                  qty=x["qty_4w"], qty_label=q4, qty_1w=x["qty_1w"], qty_1w_label=q1, ids=x["ids"], qty_by_id=x["qty_by_id"],
                                  qty_1w_by_id=x["qty_1w_by_id"], api=True, rank_note=f"{b['brand'].split('/')[0]} {x['rank']}위",
                                  labels={"tags": tags})
        ct.append(dict(brand=b["brand"], units=b["units_listed"], n_links=b["n_links"], products=prods))
    # 분석이 인용한 옛 카드 — 같은 창으로 다시 조회
    cites = [i for i in cited_ids(st) if "cn:" + i not in new_items]
    if cites:
        lk = lookup(cites, meta, CA.CACHE / meta["window"] / "raw", st)
        for i in cites:
            old = mi.get("cn:" + i) or {}
            r4, r1 = (lk.get(i) or {}).get("4w"), (lk.get(i) or {}).get("1w")
            d = dict(old, id="cn:" + i, src="중국 티몰", api=True, qty=r4["sale_qty"] if r4 else 0, qty_label=q4, qty_1w=r1["sale_qty"] if r1 else 0, qty_1w_label=q1,
                     ids=[i], qty_by_id={i: r4["sale_qty"] if r4 else 0}, rank_note="분석 인용(상위 5 밖)")
            if r4:
                d.update(name=old.get("name") or r4.get("product_name"), brand=old.get("brand") or r4.get("brand"), img=old.get("img") or r4.get("main_img_url"),
                         url=f"https://detail.tmall.com/item.htm?id={i}")
                if r4.get("list_price"):
                    d.update(price_cny=r4["list_price"], price=round(r4["list_price"] * FX_CY), price_src=r4.get("list_price_src"))
            new_items["cn:" + i] = d
    for i in [i for i in mi if i.startswith("cn:")]:
        del mi[i]
    mi.update(new_items)
    hc = []
    hcp = CA.CACHE / meta["window"] / "html_compare.json"
    if hcp.exists():
        hc = json.loads(hcp.read_text(encoding="utf-8")).get(k) or []
    if "comp_top5_html" not in cw:                     # 중국팀 HTML 원본(비교 출처) — 브랜드 합계 등 HTML 정의 값
        bkd = json.loads(bk.read_text(encoding="utf-8")).get("china_weekly") or {}
        cw["comp_top5_html"] = bkd.get("comp_top5") or []
        cw["comp_html_meta"] = dict(source=bkd.get("source"), week=bkd.get("week"), period=bkd.get("period"),
                                    note="중국팀 주간 HTML 의 경쟁 브랜드 상위 5(비교 출처). 수량은 리포트 4주 창 값, 브랜드 합계는 리포트 정의")
    cw["comp_top5"] = ct
    cw["comp_meta"] = dict(source=meta["source"], key=k, window=meta["window"], start=meta["start"], end=meta["end"], week_start=meta["week_start"], week_end=meta["week_end"],
                           qty_label=q4, qty_1w_label=q1, rank_rule=meta["rank_rule"], week_rule=meta["week_rule"], brand_rule=meta["brand_rule"],
                           units_rule="브랜드 수량 = 화면 조건 상품 TOP 목록(브랜드 × 아이템 최대 30링크) 합 — HTML 브랜드 합계와 정의가 다를 수 있음",
                           collected_at=meta["collected_at"], data_ver=meta["data_ver"], sale_max_date=meta.get("sale_max_date"), html=meta["html"],
                           html_compare=hc, status=comp[k]["status"], cited_lookup=cites, report_week=meta["html"].get("week"),
                           market_api={it: v for it, v in (comp[k].get("market") or {}).items()})
    pp.write_text(json.dumps(pack, ensure_ascii=False, default=str, indent=1), encoding="utf-8")
    same = sum(1 for r in hc if r.get("rank") != "합계" and r.get("same_id") and r.get("same_qty"))
    tot = sum(1 for r in hc if r.get("rank") != "합계")
    return f"{st}: 적용 — {k} · 브랜드 {len(ct)} · 카드 {sum(len(b['products']) for b in ct)} · 인용 재조회 {len(cites)} · HTML 같은 ID·수량 {same}/{tot}"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("st", nargs="*")
    ap.add_argument("--all", action="store_true")
    ap.add_argument("--report", action="store_true")
    a = ap.parse_args()
    latest = json.loads((CA.CACHE / "latest.json").read_text(encoding="utf-8"))
    doc = json.loads((ROOT / latest["path"]).read_text(encoding="utf-8"))
    hf = CA.HTML_DIR / (doc["_meta"]["html"]["file"] or "")
    html = json.loads(hf.read_text(encoding="utf-8")) if hf.is_file() else {}
    sts = sorted(p.stem for p in (ROOT / "packs").glob("*.json")) if (a.all or a.report) else a.st
    for st in sts:
        if a.report:
            pack = json.loads((ROOT / f"packs/{st}.json").read_text(encoding="utf-8"))
            k, why = scope(st, pack, doc["comp"])
            print(f"{st}\t{'API 적용 가능 · ' + k if k else why}")
        else:
            print(attach(st, doc, html))


if __name__ == "__main__":
    main()

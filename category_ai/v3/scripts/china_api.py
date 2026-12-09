"""티몰 경쟁사 상품 — 丰潮 API 기본 출처(12/9 agent/CHINA_COMPETITOR_API_DIRECTIVE.md).

수요일 중국 주간 HTML 의 COMP_TOP5_DATA(카테고리 × 경쟁 브랜드 상위 5 상품)를 丰潮 API 로 다시 만든다.
  · 4주 순위: 상품 TOP 화면 도구(get_cn_mkt_products) — 화면 조건 신상만 · 정가 대비 판매가 70% 이상(new_only=1 · dc_min=0.7),
    브랜드 × 아이템마다 상위 N(기본 100) 링크를 받아 같은 모델로 검증된 ID(research/china_model_map.json · verified)를 한 번씩 더한 뒤
    모델 기준으로 순위를 다시 매겨 TOP 5 를 자른다. 합산된 ID 는 다른 카드에 다시 넣지 않는다.
  · 최신 1주: 경쟁사 판매 큐브(get_cn_mkt_sales) — 4주 TOP 카드의 상품 ID 로만 거른 같은 상품의 마지막 주 판매(조건 없음 · 상품 ID 기준).
  · 브랜드 묶음: 그 카테고리의 경쟁 브랜드는 중국팀 HTML 이 고른 브랜드(같은 4주 창의 HTML, 없으면 가장 최근 HTML)를 쓴다.
  · 아이템 묶음 키(MT&HD 등)는 아이템마다 따로 받아 합친다(API 가 여러 아이템을 한 번에 받지 않음).

보관: cache/china_api/<창>/raw/*.json(API 응답 원본 · 수집 시각 · 인자), comp.json(정규화), html_compare.json(같은 창 HTML 대조).
  같은 창을 다시 돌리면 raw 를 다시 쓴다(호출 없음). --refresh 면 다시 받고, 판매 표 판(data_ver)이 바뀌었으면 옛 raw 를 raw_rev/<판>/ 로 옮기고 차이를 남긴다.
인증: ~/.fengchao-ask.sh 도우미만 쓴다(토큰을 이 스크립트·로그·캐시에 남기지 않는다). 호출은 차례로 보낸다(동시 호출 금지).

사용:
  python -X utf8 scripts/china_api.py                       # 최신 창 · HTML 키 전부
  python -X utf8 scripts/china_api.py --keys DJ,WJ          # 일부 키
  python -X utf8 scripts/china_api.py --window 20261102-20261129 --html cache/china_html/W49.json
  python -X utf8 scripts/china_api.py --refresh             # 같은 창 다시 받기(수정판 확인)
"""
import argparse, json, re, shutil, subprocess, sys, time
from datetime import date, datetime, timedelta
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CACHE = ROOT / "cache/china_api"
HTML_DIR = ROOT / "cache/china_html"
MODEL_MAP = ROOT / "research/china_model_map.json"
HELPER = (Path.home() / ".fengchao-ask.sh").as_posix()
BASH = next((b for b in ("C:/Program Files/Git/bin/bash.exe", shutil.which("bash")) if b and Path(b).exists()), "bash")
SCREEN = dict(new_only=1, dc_min=0.7, by="qty")
TOPN = 100
CONV = "tmd-category-cn-api"


def fc(path, question, **params):
    """丰潮 도우미 호출 → (본문 dict, HTTP 코드). 2xx 가 아니어도 본문을 돌려준다."""
    args = [BASH, HELPER, "get", path, question, CONV] + [f"{k}={v}" for k, v in params.items() if v is not None]
    r = subprocess.run(args, capture_output=True, text=True, encoding="utf-8", timeout=180)
    code = (re.findall(r"HTTP (\d+)", r.stderr or "") or ["0"])[-1]
    try:
        body = json.loads(r.stdout)
    except Exception:
        body = {"error": "not_json", "head": (r.stdout or "")[:300]}
    return body, int(code)


def html_file(window_start):
    """같은 4주 창(meta.m0 = 창 시작)의 HTML 추출본, 없으면 가장 최근 것."""
    best, latest = None, None
    for p in sorted(HTML_DIR.glob("W*.json")):
        d = json.loads(p.read_text(encoding="utf-8"))
        m = (d.get("_meta") or {}).get("meta") or {}
        latest = (p, d) if not latest or m.get("m0", "") >= ((latest[1].get("_meta") or {}).get("meta") or {}).get("m0", "") else latest
        if m.get("m0") == window_start:
            best = (p, d)
    return best or latest


def load_map():
    m = json.loads(MODEL_MAP.read_text(encoding="utf-8")) if MODEL_MAP.exists() else {"models": []}
    by_id = {}
    for x in m["models"]:
        if x.get("status") == "verified":
            for i in x["ids"]:
                by_id[i] = x
    return m["models"], by_id


def brand_key(name):
    """HTML 브랜드 이름(FILA/斐乐) → API 인자로 넘길 이름. 서버가 표기를 맞춘다(brand_matched)."""
    return name


def get_raw(rawdir, fname, refresh, call):
    p = rawdir / fname
    if p.exists() and not refresh:
        return json.loads(p.read_text(encoding="utf-8")), False
    body, code, params = call()
    rec = dict(fetched_at=datetime.now().isoformat(timespec="seconds"), http=code, params=params, body=body)
    old = json.loads(p.read_text(encoding="utf-8")) if p.exists() else None
    if old:
        ov = (((old.get("body") or {}).get("meta") or {}).get("data_ver") or {}).get("tables", {}).get("dw_comp_prdt_sale")
        nv = (((body or {}).get("meta") or {}).get("data_ver") or {}).get("tables", {}).get("dw_comp_prdt_sale")
        if ov and nv and ov != nv:
            keep = rawdir.parent / "raw_rev" / re.sub(r"\W", "_", ov)[:40]
            keep.mkdir(parents=True, exist_ok=True)
            (keep / fname).write_text(json.dumps(old, ensure_ascii=False), encoding="utf-8")
            rec["revised_from"] = ov
    p.write_text(json.dumps(rec, ensure_ascii=False), encoding="utf-8")
    time.sleep(0.3)
    return rec, True


def collect_key(key, brands, window, w_start, w_end, wk_start, rawdir, refresh, by_id, log):
    items = key.split("&")
    out_brands, status = [], []
    all_ids = set()
    per_brand = []
    market = {}
    limits = []
    for b in brands:
        rows = {}
        for it in items:
            params = dict(window=window, item=it, brand=brand_key(b), n=TOPN, **SCREEN)
            fname = f"top_{re.sub(r'[^A-Za-z0-9]+', '_', key)}_{it}_{re.sub(r'[^A-Za-z0-9]+', '_', b.split('/')[0])}.json"
            rec, called = get_raw(rawdir, fname, refresh, lambda: (*fc("/metrics/cn/mkt/products", f"{b} {it} 티몰 판매 TOP(화면 조건)", **params), params))
            body = rec.get("body") or {}
            if rec.get("http") != 200 or not isinstance(body.get("data"), dict):
                status.append(f"{b}/{it}: API 오류 HTTP {rec.get('http')} {str(body)[:120]}")
                continue
            d = body["data"]
            market[it] = d.get("market")
            limits.append(d.get("limit") or TOPN)
            meta = body.get("meta") or {}
            for w in meta.get("warnings") or []:
                if w not in ("truncated",):
                    status.append(f"{b}/{it}: 경고 {w}")
            for r in d.get("top") or []:
                rows[r["prdt_id"]] = dict(r, _item=it)
            log.append(dict(key=key, brand=b, item=it, called=called, rows=len(d.get("top") or []), brand_matched=(meta.get("criteria") or {}).get("brand_matched"),
                            data_ver=(meta.get("data_ver") or {}).get("tables", {}).get("dw_comp_prdt_sale")))
        per_brand.append((b, rows))
        all_ids |= set(rows)
    # 같은 모델로 검증된 ID 중 TOP 목록 밖에 있는 것 — 큐브로 같은 창 4주 수량(조건 없음)을 받는다
    extra = sorted({i for m in by_id.values() for i in m["ids"] if any(x in all_ids for x in m["ids"])} - all_ids)
    ex4 = {}
    if extra:
        params = dict(start_date=w_start, end_date=w_end, group_by="prdt_id", metrics="sale_qty,sale_amt", page_size=1000, filters=json.dumps({"prdt_id": extra}))
        rec, _ = get_raw(rawdir, f"cube4w_{re.sub(r'[^A-Za-z0-9]+', '_', key)}.json", refresh, lambda: (*fc("/metrics/cn/mkt/sales", f"{key} 같은 모델 링크 4주 판매", **params), params))
        ex4 = {r["prdt_id"]: r for r in ((rec.get("body") or {}).get("data") or [])}
    # 모델 기준 집계 → TOP 5
    cards_ids = set()
    for b, rows in per_brand:
        models, used = [], set()
        for pid, r in sorted(rows.items(), key=lambda kv: -kv[1]["qty"]):
            if pid in used:
                continue
            m = by_id.get(pid)
            ids = [pid] if not m else [i for i in m["ids"]]
            qty_by = {}
            for i in ids:
                if i in rows:
                    qty_by[i] = rows[i]["qty"]
                elif i in ex4:
                    qty_by[i] = ex4[i]["sale_qty"]
            used |= set(ids)
            rep = m["rep_id"] if m and m["rep_id"] in rows else pid
            rr = rows.get(rep, r)
            models.append(dict(rep_id=rep, ids=ids, qty_4w=sum(qty_by.values()), qty_by_id=qty_by, model_id=m["model_id"] if m else None,
                               map_status="verified" if m else "single", name=rr["prdt_nm"], brand=rr["brand"], shop=rr.get("shop"),
                               img=rr.get("main_img_url"), url=f"https://detail.tmall.com/item.htm?id={rep}", price_cny=rr.get("ref_price"),
                               price_src=rr.get("ref_price_src"), tag_price=rr.get("tag_price"), dc=rr.get("dc"), list_dt=rr.get("list_dt"),
                               seller_season=rr.get("seller_season"), item_cd=rr.get("_item"),
                               extra_src={i: "큐브 4주(조건 없음)" for i in qty_by if i not in rows} or None))
        models.sort(key=lambda x: -x["qty_4w"])
        top = models[:5]
        for i, x in enumerate(top):
            x["rank"] = i + 1
            cards_ids |= set(x["ids"])
        out_brands.append(dict(brand=b, api_brand=(top[0]["brand"] if top else None), n_links=len(rows), truncated=len(rows) >= (min(limits) if limits else TOPN) * len(items),
                               units_listed=sum(r["qty"] for r in rows.values()), models=top))
        if not rows:
            status.append(f"{b}: 검색 결과 0건")
    # 최신 1주 — 카드 ID 만, 큐브(조건 없음)
    w1 = {}
    if cards_ids:
        params = dict(start_date=wk_start, end_date=w_end, group_by="prdt_id", metrics="sale_qty,sale_amt", page_size=1000, filters=json.dumps({"prdt_id": sorted(cards_ids)}))
        rec, _ = get_raw(rawdir, f"cube1w_{re.sub(r'[^A-Za-z0-9]+', '_', key)}.json", refresh, lambda: (*fc("/metrics/cn/mkt/sales", f"{key} 경쟁사 카드 상품 최신 1주 판매", **params), params))
        if rec.get("http") == 200:
            w1 = {r["prdt_id"]: r["sale_qty"] for r in ((rec.get("body") or {}).get("data") or [])}
        else:
            status.append(f"최신 1주 API 오류 HTTP {rec.get('http')}")
    for bb in out_brands:
        for x in bb["models"]:
            x["qty_1w_by_id"] = {i: w1.get(i, 0) for i in x["ids"]}
            x["qty_1w"] = sum(x["qty_1w_by_id"].values())
    return dict(key=key, items=items, brands=out_brands, market=market, status=status)


def compare_html(comp, html):
    """같은 창 HTML 카드와 대조: 브랜드별 순위·수량·ID."""
    out = {}
    H = html.get("COMP_TOP5_DATA") or {}
    for key, c in comp.items():
        rows = []
        hb = {b["name"]: b for b in H.get(key) or []}
        for b in c["brands"]:
            h = hb.get(b["brand"])
            hp = [dict(id=(re.search(r"id=(\d+)", p.get("link") or "") or [None, None])[1], qty=p.get("qty"), price=p.get("ref")) for p in (h or {}).get("products") or []]
            for i in range(max(len(hp), len(b["models"]))):
                a = b["models"][i] if i < len(b["models"]) else None
                hh = hp[i] if i < len(hp) else None
                same_id = bool(a and hh and hh["id"] in a["ids"])
                rows.append(dict(brand=b["brand"], rank=i + 1, api_id=a and a["rep_id"], api_ids=a and a["ids"], api_qty=a and a["qty_4w"],
                                 html_id=hh and hh["id"], html_qty=hh and hh["qty"], same_id=same_id,
                                 same_qty=bool(a and hh and a["qty_4w"] == hh["qty"]), diff=(a["qty_4w"] - hh["qty"]) if (a and hh and same_id) else None))
            rows.append(dict(brand=b["brand"], rank="합계", api_qty=b["units_listed"], html_qty=(h or {}).get("total"), note="API = 화면 조건 TOP 목록 합 · HTML = 리포트 브랜드 합계(정의 다를 수 있음)"))
        out[key] = rows
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--window")
    ap.add_argument("--keys")
    ap.add_argument("--html")
    ap.add_argument("--refresh", action="store_true")
    a = ap.parse_args()
    wins, code = fc("/metrics/cn/mkt/windows", "티몰 경쟁사 조회 가능 기간", brd="M")
    if code != 200:
        sys.exit(f"FAIL 조회 가능 기간을 받지 못함 HTTP {code}: {str(wins)[:200]} — 로그인이 없으면 터미널에서 cnc login")
    W = wins["data"]
    window = a.window or W["latest"]
    wrow = next((w for w in W["windows"] if w["window"] == window), None)
    if not wrow:
        sys.exit(f"FAIL 기간 {window} 은 아직 공개 전이거나 없음 — 받을 수 있는 최신 기간 {W.get('latest')} · 기존 출력은 그대로 둠")
    w_start, w_end = wrow["start"], wrow["end"]
    wk_start = (date.fromisoformat(w_end) - timedelta(days=6)).isoformat()
    if a.html:
        hp = Path(a.html)
        html = json.loads(hp.read_text(encoding="utf-8"))
    else:
        hp, html = html_file(w_start) or (None, {})
    hm = (html.get("_meta") or {}).get("meta") or {}
    same_window = hm.get("m0") == w_start
    H = html.get("COMP_TOP5_DATA") or {}
    keys = a.keys.split(",") if a.keys else list(H)
    _, by_id = load_map()
    d = CACHE / window
    rawdir = d / "raw"
    rawdir.mkdir(parents=True, exist_ok=True)
    log, comp = [], {}
    for key in keys:
        brands = [b["name"] for b in H.get(key) or []]
        if not brands:
            comp[key] = dict(key=key, items=key.split("&"), brands=[], market={}, status=["경쟁 브랜드 기준 없음(HTML 에 이 카테고리 표 없음) — 매핑 없음"])
            continue
        comp[key] = collect_key(key, brands, window, w_start, w_end, wk_start, rawdir, a.refresh, by_id, log)
        print(f"{key}: " + " · ".join(f"{b['brand'].split('/')[0]} {len(b['models'])}개({b['n_links']}링크)" for b in comp[key]["brands"])
              + (f"  ! {comp[key]['status']}" if comp[key]["status"] else ""))
    vers = sorted({x["data_ver"] for x in log if x.get("data_ver")})
    meta = dict(source="丰潮 API(fengchao-ask)", window=window, start=w_start, end=w_end, week_start=wk_start, week_end=w_end,
                window_updated_at=(W.get("current") or {}).get("updated_at") if W.get("latest") == window else None,
                collected_at=datetime.now().isoformat(timespec="seconds"), data_ver=vers, sale_max_date=(wins.get("meta") or {}).get("data_ver", {}).get("sale_max_date"),
                rank_rule="4주: 상품 TOP 화면 조건(신상만 · 정가 대비 판매가 70% 이상 · 판매량 순) 링크를 같은 모델 검증 ID 로 합산한 뒤 모델 순위 · TOP 5",
                week_rule="최신 1주: 경쟁사 판매 큐브, 4주 카드의 상품 ID 만(조건 없음)",
                brand_rule=f"경쟁 브랜드 = 중국팀 HTML({hp.name if hp else '없음'}) 이 고른 브랜드" + ("" if same_window else " — 창이 다른 HTML(가장 최근)"),
                html=dict(file=hp.name if hp else None, week=(html.get("_meta") or {}).get("week"), m0=hm.get("m0"), w0=hm.get("w0"), same_window=same_window),
                model_map=str(MODEL_MAP.relative_to(ROOT)))
    out = dict(_meta=meta, comp=comp, calls=log)
    (d / "comp.json").write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding="utf-8")
    if same_window and html:
        (d / "html_compare.json").write_text(json.dumps(compare_html(comp, html), ensure_ascii=False, indent=1), encoding="utf-8")
    (CACHE / "latest.json").write_text(json.dumps(dict(window=window, path=str((d / "comp.json").relative_to(ROOT)), collected_at=meta["collected_at"]), ensure_ascii=False), encoding="utf-8")
    print(f"저장: {d / 'comp.json'} · 창 {w_start}~{w_end} · 최신 1주 {wk_start}~{w_end} · 판 {vers} · HTML {meta['html']}")


if __name__ == "__main__":
    main()

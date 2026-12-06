"""분석가용 요약서 — packs/<STEM>.json(15~22만 자 md) 대신 읽는 16,000자 이내 요약 → packs/<STEM>_brief.md

사용: python -X utf8 scripts/pack_brief.py TS_28S [WP HD ...]

규칙
- 숫자는 모두 pack 에서 그대로 옮긴다. 표 머리 줄의 `경로 틀`(백틱)에 필드 이름을 이어 붙이면 evidence 의 ref 가 된다
  (validate_analysis.resolve 가 읽는 경로). 줄 안의 `이름 값` 은 그 필드 이름·값이다.
- 'x1.24' 처럼 x 가 붙은 값은 코드가 계산한 배수(칸 판매율 ÷ 지역 평균) — pack 경로가 없으므로 derived 에 식으로 적는다.
- 만든 뒤 모든 (경로, 값)을 validate_analysis.resolve/match_value 로 다시 확인한다(어긋나면 줄을 빼고 알린다).
"""
import importlib.util
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
LIMIT = 16000

_sp = importlib.util.spec_from_file_location("validate_analysis_mod", ROOT / "scripts" / "validate_analysis.py")
_va = importlib.util.module_from_spec(_sp)
_sp.loader.exec_module(_va)


def g(o, *ks, d=None):
    for k in ks:
        if isinstance(o, dict):
            o = o.get(k)
        elif isinstance(o, list) and isinstance(k, int) and 0 <= k < len(o):
            o = o[k]
        else:
            return d
        if o is None:
            return d
    return o


def num(v):
    if isinstance(v, float):
        return str(int(v)) if v.is_integer() else (f"{v:.4f}".rstrip("0").rstrip("."))
    return str(v)


class Brief:
    def __init__(self, pack):
        self.pack = pack
        self.checks = []   # (path, value)
        self.bad = []

    def kv(self, base, key, v=None, label=None):
        """'이름 값' 한 칸 — base+key 를 확인 목록에 넣는다."""
        if v is None:
            ok, v = _va.resolve(self.pack, base + key)
            if not ok:
                return ""
        if v is None:
            return ""
        self.checks.append((base + key, v))
        return f"{label or key} {num(v)}"

    def line(self, base, keys, sep=" · "):
        return sep.join(x for x in (self.kv(base, k) for k in keys) if x)

    def verify(self):
        for path, v in self.checks:
            ok, act = _va.resolve(self.pack, path)
            if not ok or (isinstance(v, (int, float)) and not _va.match_value(str(v), act)):
                self.bad.append((path, v, ok))
        return self.bad


def sq(t, n):
    """줄바꿈·겹공백을 없애고 n자로 자른다."""
    return re.sub(r"\s+", " ", str(t))[:n]


def idx_of(st, avg):
    return round(st / avg, 2) if st is not None and avg else None


def bshare(B, b_):
    base = "market.musinsa.brands." + str(b_["brand"]) + "."
    return str(b_["brand"]) + " " + B.kv(base, "share_pct", label="").strip()


def build(pack, stem, o):
    B = Brief(pack)
    meta, itn, se = pack["meta"], pack["internal"], g(pack, "meta", "seasons", d={})
    sc = itn.get("scale") or {}
    cat = sc.get("category") or {}
    closed = bool(cat.get("closed"))
    S, L, PL, BASE = se.get("sales"), se.get("ly"), se.get("plan"), se.get("base_label") or se.get("plan")
    out = []
    w = out.append

    # ── 0. 머리
    w(f"# {stem} 요약서 ({meta.get('item_name', '')})\n")
    w("> 읽는 법: **경로 틀**(백틱)의 `<…>` 자리에 줄 앞 표시를 넣고 끝에 필드 이름을 붙이면 evidence ref 가 됩니다. 예: `internal.axes.WEAVE/Jacquard/` + `cy_st` = `internal.axes.WEAVE/Jacquard/cy_st`. "
      "`x1.24`는 코드가 계산한 배수(칸 판매율 ÷ 그 지역 평균) — 경로가 없으니 derived 에 식으로. 이 요약서에 없는 값은 `packs/" + stem + ".json` 을 검색(통째로 읽지 않음).\n")

    # ── 1. 시즌·창·한계
    wd = se.get("windows") or {}
    w("## 1. 시즌·기간·한계")
    w(f"- 판매 `meta.seasons.sales` {S} ({'마감' if closed else '진행 중'}, 기준주 `meta.sales_week` {meta.get('sales_week')}) · 전년 `meta.seasons.ly` {L} (마감 `meta.seasons.ly_close` {se.get('ly_close')}) · 기획 `meta.seasons.plan` {PL} · 기준 구성 `meta.seasons.base_label` {BASE} {se.get('base_kind', 'RAW')} ({'RAW 있음' if se.get('plan_has_raw', True) else '기획 RAW 없음 — 기준 구성에서 출발'}, `meta.seasons.base_n` {se.get('base_n')}개)")
    w(f"- 비교 기준 `internal.scale.category.compare`: 모델 = {g(cat, 'compare', 'models')} · 물량 = {g(cat, 'compare', 'volume')}" + (f" · {g(cat, 'compare', 'note')}" if g(cat, "compare", "note") else ""))
    w(f"- 시장 자료 기간: 무신사 `meta.seasons.windows.musinsa` {wd.get('musinsa')} · 인스타 `meta.seasons.windows.instagram` {wd.get('instagram')} · 환율 `meta.fx.cy` {g(meta, 'fx', 'cy')}")
    for i, t in enumerate((meta.get("limits") or [])[: o["limits"]]):
        w(f"- 한계 `meta.limits.{i}`: {sq(t, o['limit_chars'])}")

    # ── 2. 요약
    w("\n## 2. 판매 요약 (지역별)")
    w("경로 틀 `internal.summary.<지역>.<필드>` · 입고 stor · 판매 sale · 판매율 st(%)")
    for r in ("TTL", "KOR", "CHN"):
        b = f"internal.summary.{r}."
        parts = [B.kv(b, "cy.styles", label="모델"), B.kv(b, "cy.stor", label="입고"), B.kv(b, "cy.sale", label="판매"), B.kv(b, "cy.st", label=f"{S}판매율"),
                 B.kv(b, "ly_same_week.st", label=f"{L}같은주판매율"), B.kv(b, "ly_close.st", label=f"{L}마감판매율"), B.kv(b, "sale_yoy_same_week_pct", label="판매량전년비%")]
        w(f"- {r}: " + " · ".join(x for x in parts if x))
    a_ = itn.get("avg") or {}
    w("- 평균 판매율: " + " · ".join(x for x in (B.kv("internal.avg.", k) for k in ("cy_st_avg", "ly_cl_st_avg", "kor_st_avg", "chn_st_avg")) if x))

    # ── 3. 규모
    w("\n## 3. 규모 계산 (internal.scale) — 최종 물량은 코드가 낸다")
    w("**물량·권장 모델은 `python -X utf8 scripts/scale.py --alloc " + stem + "` 가 plan_top.cells 로 계산한다(3-W 판매 극대화 배분). 숫자를 손으로 만들지 않는다.** 칸 배수 ≥1 = 잘 팔린 칸(출발 물량 × 배수로 늘림), <1 = 평균 아래(출발 × 배수), 모델을 늘리면 늘린 모델 × 라이프스타일 모델당 평균을 더한다.")
    bc = "internal.scale.category."
    w(f"- 카테고리 `{bc}<필드>`: " + " · ".join(x for x in (B.kv(bc, k) for k in ("styles_cy", "styles_base", "sku_cy", "sku_base", "stor_cy", "sale_cy", "st_cy", "est_close_st", "target_st", "ly_close_st", "vol_base", "progress_pct")) if x))
    rg = {}
    for r in ("KOR", "CHN"):
        b = f"{bc}regions.{r}."
        rg[r] = (g(cat, "regions", r, "st_cy") if closed else g(cat, "regions", r, "est_close_st")) or g(cat, "regions", r, "st_cy")
        w(f"- {r} `{bc}regions.{r}.<필드>`: " + " · ".join(x for x in (B.kv(b, k) for k in ("stor_cy", "st_cy", "est_close_st", "target_st", "vol_base", "models_base", "styles_cy", "vol_g0")) if x) + f" (지역 평균 판매율 = {'st_cy' if closed else 'est_close_st'})")
    w(f"- 동남아 등 `{bc}etc.vol_base` {num(g(cat, 'etc', 'vol_base'))} (한국+중국 증감률을 그대로 적용). 시장 성장(참고, 물량에 곱하지 않음): " + " · ".join(f"{r} `{bc}growth.{r}.pct` {num(g(cat, 'growth', r, 'pct'))}" for r in ("KOR", "CHN")))
    h = g(sc, "hits", d={})
    for ses, lb in (("cy", S), ("ly", f"{L}마감")):
        t = g(h, ses, "TTL")
        if t:
            w(f"- 적중률 {lb} `internal.scale.hits.{ses}.TTL.<필드>`: " + " · ".join(x for x in (B.kv(f"internal.scale.hits.{ses}.TTL.", k) for k in ("hit_rate", "hit_stor_share", "hit_sale_share", "avg_st")) if x))

    lifes = sc.get("lifestyles") or []
    if lifes:
        w(f"\n**라이프스타일** 경로 틀 `internal.scale.lifestyles/<값>/<필드>` (지역: `…/regions.KOR.<필드>`)")
        for x in lifes:
            b = f"internal.scale.lifestyles/{x['value']}/"
            seg = [B.kv(b, "styles_cy"), B.kv(b, "styles_base"), B.kv(b, "st_cy"), B.kv(b, "ly_close_st"), B.kv(b, "vol_base_share")]
            for r in ("KOR", "CHN"):
                rr = g(x, "regions", r, d={})
                av = rg.get(r)
                st = rr.get("st_cy") if closed else (rr.get("est_close_st") if rr.get("est_close_st") is not None else rr.get("st_cy"))
                ix = idx_of(st, av)
                seg.append(f"{r}[" + " ".join(y for y in (B.kv(b, f"regions.{r}.st_cy", label="st_cy"), f"x{ix}" if ix is not None else "", B.kv(b, f"regions.{r}.stor_cy", label="stor_cy"), B.kv(b, f"regions.{r}.vol_base", label="vol_base"), B.kv(b, f"regions.{r}.models_base", label="models_base")) if y) + "]")
            w(f"- {x['value']}: " + " · ".join(s for s in seg if s))

    rows = list((g(cat, "cells", "rows") or []))
    if rows:
        w(f"\n**칸(라이프스타일 × 핏)** 경로 틀 `{bc}cells.rows.<번호>.<필드>` · 지역은 `{bc}cells.rows.<번호>.reg.KOR.<st|stor|ord|n_base>` · stor = {S} 입고 · ord = {BASE} 발주 · nb = {BASE} 모델")
        order = sorted(range(len(rows)), key=lambda i: -((rows[i].get("stor_cy") or 0) + (rows[i].get("ord_base") or 0)))
        order = [i for i in order if rows[i].get("n_cy") or rows[i].get("n_base")][: o["cells"]]
        for i in order:
            r = rows[i]
            b = f"{bc}cells.rows.{i}."
            seg = [f"{i}. {r['lifestyle']}×{r['fit']}", B.kv(b, "n_cy") + ("(표본 작음)" if (r.get("n_cy") or 0) < 3 else ""), B.kv(b, "n_base"), B.kv(b, "st_cy") + (" 잘팔림" if r.get("hit") else "")]
            for rgn in ("KOR", "CHN"):
                q = g(r, "reg", rgn, d={})
                st = q.get("st")
                ix = idx_of(st, rg.get(rgn))
                s2 = [B.kv(b, f"reg.{rgn}.st", label="st") if st is not None else "", f"x{ix}" if ix is not None else "", B.kv(b, f"reg.{rgn}.stor", label="stor") if q.get("stor") else "",
                      B.kv(b, f"reg.{rgn}.ord", label="ord") if q.get("ord") else "", B.kv(b, f"reg.{rgn}.n_base", label="nb") if q.get("n_base") else ""]
                s2 = [y for y in s2 if y]
                seg.append(f"{rgn}[" + " ".join(s2) + "]" if s2 else f"{rgn}[없음]")
            w("- " + " · ".join(s for s in seg if s))

    # ── 4. 라벨 축
    axes = [a for a in itn.get("axes") or [] if a.get("usable") is not False]
    skipped = [a["key"] for a in axes if (a.get("tba_ny_pct") or 0) >= 50 or (a.get("tba_cy_pct") or 0) >= 50]
    axes = [a for a in axes if a["key"] not in skipped]
    axes.sort(key=lambda a: -(a.get("eta2_cy") or 0))
    w(f"\n## 4. 라벨 축 — 판매율이 가장 갈리는 상위 {min(o['axes'], len(axes))}개 (값은 규모 큰 순 최대 {o['axis_vals']}개)")
    w("경로 틀 `internal.axes.<축키>/<값>/<필드>` · 축 단위 `internal.axes.<축키>/tba_ny_pct`. cy_idx = 판매율÷평균 · ly_cl_idx = 전년 마감 기준 · cy_sale_pct = 판매 시즌 판매 비중 · ny_style_pct = 기준 구성 모델 비중 · ny_n = 기준 구성 모델 수"
      + (f". 미입력 50% 이상이라 뺀 축: {', '.join(skipped)}" if skipped else ""))
    for a in axes[: o["axes"]]:
        b = f"internal.axes.{a['key']}/"
        w(f"- **{a['name']} `{a['key']}`** {B.kv(b, 'eta2_cy')} · {B.kv(b, 'tba_ny_pct')}")
        vals = [r for r in a["rows"] if r.get("value") != "TBA" and (r.get("cy_n") or r.get("ny_n"))]
        vals.sort(key=lambda r: -max(r.get("cy_style_pct") or 0, r.get("ny_style_pct") or 0))
        for r in vals[: o["axis_vals"]]:
            bb = f"{b}{r['value']}/"
            w(f"  - {r['value']}: " + " ".join(x for x in (B.kv(bb, "cy_st"), B.kv(bb, "cy_idx"), B.kv(bb, "ly_cl_idx"), B.kv(bb, "cy_sale_pct"), B.kv(bb, "ny_style_pct"), B.kv(bb, "ny_n")) if x))

    # ── 5. 스타일
    stl = itn.get("styles") or {}
    cy_by = {s["part_cd"]: s for s in stl.get("cy_all") or []}
    w(f"\n## 5. 스타일 — 판매율 상·하위 {o['styles']}, 판매량 상위 {o['styles']} (경로 틀 `internal.styles.cy_all/<품번>/<필드>`)")
    seen = set()
    for title, key in (("판매율 상위", "top_st"), ("판매율 하위", "bottom_st"), ("판매량 상위", "best_qty")):
        w(f"- {title}")
        for s in (stl.get(key) or [])[: o["styles"]]:
            pc = s["part_cd"]
            lb = s.get("labels") or {}
            b = f"internal.styles.cy_all/{pc}/"
            if pc in seen:
                w(f"  - {pc} (위와 같음)")
                continue
            seen.add(pc)
            lab = "·".join(str(lb.get(k)) for k in ("lifestyle", "FIT_INFO1", "TYPE", "GRAPHIC") if lb.get(k) and lb.get(k) != "TBA")
            w(f"  - {pc} {lab} · " + " ".join(x for x in (B.kv(b, "tag_price"), B.kv(b, "st"), B.kv(b, "kor_st"), B.kv(b, "chn_st"), B.kv(b, "sale") if key == "best_qty" else "") if x))

    # ── 6. 시장·SNS·중국
    nk = (pack.get("naver_kwd") or {}).get("top") or []
    if nk:
        w(f"\n## 6. 시장 자료")
        w(f"- 네이버 검색량(키워드별, 합치지 않음) 경로 틀 `naver_kwd.top.<번호>.yoy` (최근 4주는 `r4_yoy`) · 전년 같은 주 대비 %: " + " · ".join(f"{i}.{k['kwd']} {B.kv(f'naver_kwd.top.{i}.', 'yoy', label='yoy')}" for i, k in enumerate(nk[: o["naver"]])))
    mu = g(pack, "market", "musinsa", d={})
    if mu.get("top_goods"):
        w(f"- 무신사 상위 {min(10, len(mu['top_goods']))} (기간 `market.musinsa.period` {mu.get('period')}) 경로 틀 `market.musinsa.top_goods.<번호>.<필드>`:")
        for i, x in enumerate(mu["top_goods"][:10]):
            b = f"market.musinsa.top_goods.{i}."
            vl = g(x, "vlm", d={})
            w(f"  - {i}. {x.get('brand')} {sq(x.get('name'), o['name_chars'])} · " + " ".join(y for y in (B.kv(b, "price"), B.kv(b, "best_rank"), B.kv(b, "weeks")) if y)
              + (f" · {vl.get('fit')}" if vl.get("fit") not in (None, "TBA") else ""))
        w("- 무신사 브랜드 점유(%) 경로 틀 `market.musinsa.brands.<브랜드>.share_pct`: " + " · ".join(bshare(B, b_) for b_ in (mu.get("brands") or [])[:o["brands"]]))
    cp = g(pack, "market", "competitors", d={})
    bl = cp.get("by_lifestyle") or {}
    if bl:
        w(f"- 경쟁사 카탈로그(라이프스타일별 상위 값 %) 경로 틀 `market.competitors.by_lifestyle.<라이프스타일>.<fit|len|design>.dist.<값>` · 상품 수 `…<라이프스타일>.products`")
        for ls, x in sorted(bl.items(), key=lambda kv: -(kv[1].get("products") or 0))[: o["comp"]]:
            seg = []
            for dim in ("fit", "len", "design"):
                dd = g(x, dim, "dist", d={})
                top = sorted(dd.items(), key=lambda kv: -kv[1])[:2]
                seg.append(f"{dim} " + "/".join(f"{k} {B.kv(f'market.competitors.by_lifestyle.{ls}.{dim}.dist.', k, v)[len(k) + 1:]}" for k, v in top if "." not in k))
            w(f"  - {ls} ({B.kv(f'market.competitors.by_lifestyle.{ls}.', 'products')}): " + " · ".join(seg))
    sn = pack.get("sns") or {}
    if sn.get("season"):
        w(f"- 인스타 {S} 시즌 게시물 `sns.season_posts` {sn.get('season_posts')} (경로 틀 `sns.season.<fit|len|design|pattern|color>.dist.<값>` 비중 %, 반응 중앙값 `sns.eng_median_season.<차원>.<값>`):")
        for dim in ("fit", "len", "design", "pattern", "color"):
            dd = g(sn, "season", dim, "dist", d={})
            top = sorted(dd.items(), key=lambda kv: -kv[1])[:3]
            if not top:
                continue
            seg = []
            for k, v in top:
                if "." in k or "/" in k:
                    continue
                e = g(sn, "eng_median_season", dim, k)
                seg.append(f"{k} {B.kv(f'sns.season.{dim}.dist.', k, v)[len(k) + 1:]}" + (f"(반응 {B.kv(f'sns.eng_median_season.{dim}.', k, e)[len(k) + 1:]})" if e is not None else ""))
            w(f"  - {dim}: " + " · ".join(seg))
    cw = pack.get("china_weekly") or {}
    if cw:
        w(f"- 중국 지사 주간 리포트 `china_weekly.week` {cw.get('week')} (현재 시장 분위기로만): 티몰 카테고리 최근 4주 `china_weekly.market_cat_month.yoy` {num(g(cw, 'market_cat_month', 'yoy'))} · MLB 카테고리 `china_weekly.mlb_cat_month.yoy` {num(g(cw, 'mlb_cat_month', 'yoy'))}")
        for x in (cw.get("comp_top5") or [])[:5]:
            bn = x.get("brand")
            p0 = (x.get("products") or [{}])[0]
            w(f"  - {bn} " + B.kv(f"china_weekly.comp_top5.{bn}.", "units") + " · 1위 상품 " + " ".join(y for y in (B.kv(f"china_weekly.comp_top5.{bn}.products.0.", "price_cny"), B.kv(f"china_weekly.comp_top5.{bn}.products.0.", "qty")) if y))

    # ── 7. 후보
    cands = candidates(pack, B, rg, closed)
    w(f"\n## 7. 인사이트 후보 (코드가 계산 · 큰 순 최대 {o['cands']}개) — 표만 봐서는 모르는 것의 출발점. 쓰기 전에 표본(모델 3개 이상)·RAW 미입력을 확인")
    for i, c in enumerate(cands[: o["cands"]], 1):
        w(f"{i}. {c}")
    if not cands:
        w("- 기준을 넘는 후보 없음")

    lf = itn.get("label_fix") or []
    if lf:
        w("\n## 8. RAW 라벨 바로잡기 `internal.label_fix.<번호>`")
        for i, x in enumerate(lf[:4]):
            w(f"- {i}. {x.get('part_cd')} {x.get('field')}: {x.get('raw')} → {x.get('value')} — {sq(x.get('why', ''), o['fix_chars'])}")
    return "\n".join(out) + "\n", B


def candidates(pack, B, rg, closed):
    itn = pack["internal"]
    cat = g(itn, "scale", "category", d={})
    rows = g(cat, "cells", "rows", d=[])
    C = []   # (type, score, text, dedupe_key)
    # 축
    for a in itn.get("axes") or []:
        if a.get("usable") is False:
            continue
        tb_ny, tb_cy = (a.get("tba_ny_pct") or 0) >= 50, (a.get("tba_cy_pct") or 0) >= 50
        if tb_cy:
            continue
        for r in a["rows"]:
            if r.get("value") == "TBA" or (r.get("cy_n") or 0) < 3:
                continue
            b = f"internal.axes.{a['key']}/{r['value']}/"
            nm = f"{a['name']} {r['value']}"
            dk = (r.get("cy_n"), r.get("cy_st"), r.get("ny_n"), r.get("cy_idx"))
            ci, li = r.get("cy_idx"), r.get("ly_cl_idx")
            if ci is not None and ci >= 1.10 and not tb_ny and r.get("ny_style_pct") is not None and r.get("cy_sale_pct") is not None and r["ny_style_pct"] <= r["cy_sale_pct"]:
                sc = (r["cy_sale_pct"] - r["ny_style_pct"]) + (ci - 1) * 50
                C.append(("숨은 승자", sc, f"[숨은 승자] {nm}: " + " ".join(x for x in (B.kv(b, "cy_idx"), B.kv(b, "cy_sale_pct"), B.kv(b, "ny_style_pct"), B.kv(b, "ny_n")) if x) + f" — 평균보다 잘 팔렸는데 기준 구성 비중이 판매 비중 이하 (`{b}`)", dk))
            k, c = r.get("kor_idx"), r.get("chn_idx")
            if k is not None and c is not None and (r.get("kor_n") or 0) >= 3 and (r.get("chn_n") or 0) >= 3 and ((k >= 1.10 and c <= 0.90) or (c >= 1.10 and k <= 0.90)):
                C.append(("지역 차이", abs(k - c) * 100, f"[지역 차이] {nm}: " + " ".join(x for x in (B.kv(b, "kor_idx"), B.kv(b, "chn_idx"), B.kv(b, "kor_n"), B.kv(b, "chn_n")) if x) + f" (`{b}`)", dk))
            if ci is not None and li is not None and abs(ci - 1) >= 0.05 and abs(li - 1) >= 0.05 and (ci - 1) * (li - 1) < 0:
                C.append(("시점 착시", (abs(ci - 1) + abs(li - 1)) * 100, f"[시점 착시] {nm}: " + " ".join(x for x in (B.kv(b, "cy_idx"), B.kv(b, "ly_cl_idx"), B.kv(b, "cy_n")) if x) + f" — 판매 시즌과 전년 마감의 방향이 반대 (`{b}`)", dk))
            d = r.get("d_ny_cy_pp")
            if d is not None and d >= 5 and ci is not None and ci < 0.95 and not tb_ny:
                C.append(("RAW 불일치", d, f"[RAW 불일치] {nm}: " + " ".join(x for x in (B.kv(b, "d_ny_cy_pp"), B.kv(b, "cy_idx"), B.kv(b, "ny_style_pct")) if x) + f" — 기준 구성 비중은 늘었는데 판매율은 평균 아래 (`{b}`)", dk))
    # 칸
    tot_sale = sum(r.get("sale_cy") or 0 for r in rows) or None
    tot_ord = sum(r.get("ord_base") or 0 for r in rows) or None
    tot_nb = sum(r.get("n_base") or 0 for r in rows) or None
    avg_all = cat.get("st_cy") if closed else (cat.get("est_close_st") or cat.get("st_cy"))
    for i, r in enumerate(rows):
        if (r.get("n_cy") or 0) < 3:
            continue
        b = f"internal.scale.category.cells.rows.{i}."
        nm = f"{r['lifestyle']}×{r['fit']}"
        ix = idx_of(r.get("st_cy") if closed else (r.get("est_close_st") or r.get("st_cy")), avg_all)
        sale_sh = (r.get("sale_cy") or 0) / tot_sale * 100 if tot_sale else None
        nb_sh = (r.get("n_base") or 0) / tot_nb * 100 if tot_nb else None
        ord_sh = (r.get("ord_base") or 0) / tot_ord * 100 if tot_ord else None
        dk = ("cell", r.get("n_cy"), r.get("st_cy"), r.get("n_base"))
        if ix is not None and ix >= 1.10 and sale_sh is not None and nb_sh is not None and nb_sh <= sale_sh:
            C.append(("숨은 승자", (sale_sh - nb_sh) + (ix - 1) * 50, f"[숨은 승자] 칸 {nm}: " + " ".join(x for x in (B.kv(b, "st_cy"), f"x{ix}(전체 평균 대비)", B.kv(b, "sale_cy"), B.kv(b, "n_base")) if x) + f" — 판매 비중 {sale_sh:.1f}% ≥ 기준 모델 비중 {nb_sh:.1f}%(계산) (`{b}`)", dk))
        K = idx_of(g(r, "reg", "KOR", "st"), rg.get("KOR"))
        Cn = idx_of(g(r, "reg", "CHN", "st"), rg.get("CHN"))
        if K is not None and Cn is not None and (g(r, "reg", "KOR", "n") or 0) >= 3 and (g(r, "reg", "CHN", "n") or 0) >= 3 and ((K >= 1.10 and Cn <= 0.90) or (Cn >= 1.10 and K <= 0.90)):
            C.append(("지역 차이", abs(K - Cn) * 100, f"[지역 차이] 칸 {nm}: " + " ".join(x for x in (B.kv(b, "reg.KOR.st"), f"x{K}", B.kv(b, "reg.CHN.st"), f"x{Cn}") if x) + f" (`{b}`)", dk))
        if ix is not None and ix < 0.90 and ord_sh is not None and sale_sh is not None and ord_sh > sale_sh:
            C.append(("무거운 약세", (ord_sh - sale_sh) + (1 - ix) * 50, f"[약세인데 많이 실림] 칸 {nm}: " + " ".join(x for x in (B.kv(b, "st_cy"), f"x{ix}", B.kv(b, "ord_base"), B.kv(b, "sale_cy")) if x) + f" — 발주 비중 {ord_sh:.1f}% > 판매 비중 {sale_sh:.1f}%(계산) (`{b}`)", dk))
    # 중복 제거 + 종류별 번갈아
    seen, by = set(), {}
    for t, sc, txt, dk in sorted(C, key=lambda x: -x[1]):
        if dk in seen:
            continue
        seen.add(dk)
        by.setdefault(t, []).append(txt)
    out, order = [], ["숨은 승자", "지역 차이", "시점 착시", "RAW 불일치", "무거운 약세"]
    while any(by.get(t) for t in order):
        for t in order:
            if by.get(t):
                out.append(by[t].pop(0))
    return out


DEFAULT = dict(limits=6, limit_chars=80, cells=20, axes=6, axis_vals=8, styles=8, naver=8, brands=6, comp=5, cands=12, name_chars=18, fix_chars=110)
TRIM = [dict(limit_chars=60), dict(axis_vals=6), dict(cells=14, comp=4), dict(styles=6, limits=4), dict(axis_vals=5, name_chars=12), dict(cells=10, comp=3, brands=4, naver=6),
        dict(axis_vals=4, cands=10), dict(axes=5, styles=5, limits=3), dict(axis_vals=3, cells=8, cands=8), dict(axes=4, styles=4)]


def fit_section(pack):
    f = ROOT / "plan/fit_guide.json"
    if not f.exists():
        return ""
    G = json.loads(f.read_text(encoding="utf-8")).get("ballcap") or {}
    st = (pack.get("internal") or {}).get("styles") or {}
    fits = {((s.get("labels") or {}).get("FIT_INFO1")) for k in ("cy_all", "ny_all") for s in st.get(k) or []}
    rows = [f"- **{k}** {v['name']}({v['type']}): 깊이 {v['depth']}/4 · 챙 너비 {v['brim_width']}/4 · 챙 길이 {v['brim_length']}/4 — {v['means']}" for k, v in G.items() if k in fits]
    if not rows:
        return ""
    head = "## 볼캡 핏 정의 (MLB 공식몰 핏 가이드, plan/fit_guide.json — 화면 문장은 핏 코드 대신 이 우리말 이름을 함께 쓴다)"
    return "\n\n" + head + "\n" + "\n".join(rows) + "\n"


def acc_order_section(pack, stem):
    """cache/acc_orders_<ALIAS>_<판매 시즌>.json(acc_orders.py)이 있으면: 지역 합계, 라이프스타일 × 핏 조합별 이니셜·리오더·소진 속도, 기획 시즌 이니셜 진행."""
    se = (pack.get("meta") or {}).get("seasons") or {}
    alias = stem.split("_")[0]
    f, fl = ROOT / f"cache/acc_orders_{alias}_{se.get('sales')}.json", ROOT / f"cache/acc_orders_{alias}_{se.get('ly')}.json"
    if not f.exists():
        return ""
    A = json.loads(f.read_text(encoding="utf-8"))
    L = json.loads(fl.read_text(encoding="utf-8")) if fl.exists() else None
    lab = {s["part_cd"]: s.get("labels") or {} for k in ("ly_all", "cy_all", "ny_all") for s in ((pack.get("internal") or {}).get("styles") or {}).get(k) or []}   # 26S 라벨, RAW에 이어지면 RAW 라벨(scale.acc_attach 와 같게)
    pct = lambda a, b: f"{a / b * 100:.0f}%" if b else "–"
    sv = lambda m, k: "–" if not m or m.get(k) is None else (f"{m[k]}%" if k != "wk_50" and k != "wk_100" else f"{m[k]}주")
    o = [f"\n\n## ACC 이니셜 오더 관점 (규칙: {A['rule']}) — cache/acc_orders_{alias}_{se.get('sales')}.json",
         f"- 판매 창 {A['window'][0]}~{A['window'][1]}, 주 {len(A['weeks'])}개. ACC는 수주회 이니셜 발주 뒤 리오더로 채우는 구조라, 물량 판단은 '입고를 늘린다'가 아니라 이니셜 대비 소진 속도·리오더 비중·구성 효율로 한다.",
         "| 시즌 | 지역 | 이니셜 | 리오더 | 리오더 비중 | 판매(창) | 판매÷이니셜 4주·8주·13주·마지막 | 50%·100% 도달 |", "|---|---|---|---|---|---|---|---|"]
    for X in [A] + ([L] if L else []):
        for r in ("KOR", "CHN", "ETC"):
            t = X["total"][r]
            m = t.get("sell")
            sl = "–" if t.get("sale") is None else f"{t['sale']:,.0f}"
            o.append(f"| {X['season']} | {r} | {t['init']:,.0f} | {t['re']:,.0f} | {t['re_share']}% | {sl} | "
                     f"{sv(m, 'w4')}·{sv(m, 'w8')}·{sv(m, 'w13')}·{sv(m, 'last')} | {sv(m, 'wk_50')}·{sv(m, 'wk_100')} |")
    # 12/6 2차 ⑤: 핏 칸이 없는 그룹(가방·신발·양말·소품)은 그룹 축(meta.acc_group.order_axis — 판매 시즌에 채워진 첫 축)으로, 그것도 없으면 라이프스타일만
    oa = ((pack.get("meta") or {}).get("acc_group") or {}).get("order_axis")
    ok_, on_ = ("FIT_INFO1", "핏") if oa is None else (oa.get("key"), oa.get("name") or "")
    on_ = on_.split("(")[0].strip()
    cmb = {}
    for x in A["parts"]:
        lb = lab.get(x["part_cd"], {})
        k = (lb.get("lifestyle") or "TBA", (lb.get(ok_) or "TBA") if ok_ else "-")
        c = cmb.setdefault(k, dict(n=0, KOR=[0, 0, 0, 0], CHN=[0, 0, 0, 0]))
        c["n"] += 1
        for r in ("KOR", "CHN"):
            g = x["regions"][r]
            cv = g.get("curve") or []
            c[r][0] += g["init"]; c[r][1] += g["re"]; c[r][2] += (cv[7] if len(cv) > 7 else (cv[-1] if cv else 0)); c[r][3] += g.get("sale") or 0
    o += [f"\n### 라이프스타일{' × ' + on_ if ok_ else ''} 조합 — {A['season']} (8주 소진 = 창 8주차 누적 판매 ÷ 이니셜, 평균보다 빠르면 리오더 후보·이니셜 확대 후보)",
          "| 조합 | 모델 | 한국 이니셜·리오더·8주 소진·시즌 판매÷이니셜 | 중국 이니셜·리오더·8주 소진·시즌 판매÷이니셜 |", "|---|---|---|---|"]
    for (v, fit), c in sorted(cmb.items(), key=lambda z: -(z[1]["KOR"][3] + z[1]["CHN"][3])):
        K, C = c["KOR"], c["CHN"]
        o.append(f"| {v}{' × ' + fit if ok_ else ''} | {c['n']} | {K[0]:,.0f}·{K[1]:,.0f}·{pct(K[2], K[0])}·{pct(K[3], K[0])} | {C[0]:,.0f}·{C[1]:,.0f}·{pct(C[2], C[0])}·{pct(C[3], C[0])} |")
    if A.get("plan"):
        P = A["plan"]
        o.append(f"\n- **{P['season']} 이니셜 진행({P['asof']} 기준, 스타일 {P['parts']}개)**: 한국 {P['init']['KOR']:,.0f} · 중국 {P['init']['CHN']:,.0f} · 동남아 등 {P['init']['ETC']:,.0f}장 (리오더 이미 {sum(P['re'].values()):,.0f}장). "
                 f"수주회가 끝나지 않은 시즌은 제목에 두 기준(이니셜 진행 대비 · {se.get('sales')} 시즌 판매 대비)을 함께 쓴다.")
    return "\n".join(o) + "\n"


def make(stem):
    pack = json.loads((ROOT / f"packs/{stem}.json").read_text(encoding="utf-8"))
    o = dict(DEFAULT)
    txt, B = build(pack, stem, o)
    for t in TRIM:
        if len(txt) <= LIMIT:
            break
        o.update(t)
        txt, B = build(pack, stem, o)
    bad = B.verify()
    txt += fit_section(pack)   # R18: 볼캡 핏 정의(공식몰 핏 가이드)
    txt += acc_order_section(pack, stem)   # R18: ACC 이니셜 대비 소진 속도·리오더 비중
    (ROOT / f"packs/{stem}_brief.md").write_text(txt, encoding="utf-8")
    return txt, o, bad, len(B.checks)


if __name__ == "__main__":
    for st in sys.argv[1:] or ["TS_28S"]:
        txt, o, bad, n = make(st)
        print(f"[{st}] packs/{st}_brief.md {len(txt):,}자 (한도 {LIMIT:,}) · 경로 확인 {n}개 · 불일치 {len(bad)}" + ("" if len(txt) <= LIMIT else " ⚠ 한도 초과"))
        for p_, v, ok in bad[:8]:
            print("   ✗", p_, v, "경로없음" if not ok else "값불일치")

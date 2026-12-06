"""카테고리 AI 분석 — ACC(용품) 카테고리 자료 받아오기. fetch_season.fetch() 와 같은 모양의 dict 를 돌려준다.

의류는 시즌이 db_prdt.sesn 에 그대로 들어 있지만, ACC 스타일은 대부분 시즌이 '26N'(연중)이다.
그래서 ACC 는 이렇게 본다(사용자 규칙 2026-12-03).
  1) 어느 시즌 스타일인가 = FNF.DASHFF.PREP_PRDT_PLAN 의 SESN + CATEGORY(대소문자·공백 무시) 로만 정한다.
  2) 판매 창: S/S = 3/1~8/31, F/W = 9/1~다음 해 2월 말.
     시즌 판매 = (창 안 마지막 주 누적) − (창 시작 직전 주 누적).  입고·발주 = 창 안 마지막 주 누적.
  3) 비교 시즌(전년)은 같은 창을 1년 앞으로. 끝난 시즌이면 '같은 주' = 마감.
  4) 지역 컬럼은 의류 SQL(update_category_dashboard.py)과 똑같이 쓴다: 한국 *_kor/*_cns, 중국 *_chn(_local), 동남아 등 = 출고(gvl+gvl_bb)·HMD 판매 + GB_SCS_W.
행 모양 = PART_MATRIX_COLS (그쪽 파일은 읽기만 한다). Snowflake 는 SELECT 만.
"""
import calendar
import datetime as dt
import re
from pathlib import Path

import fetch_season as FS

# 짧은 이름(파일 이름·팩 item) ↔ PREP CATEGORY
ALIAS = {"UnstructuredBallCap": "UBC"}
CATEGORY = {v: k for k, v in ALIAS.items()}
# 시장 표(무신사 랭킹·인스타·경쟁사 카탈로그)에서 이 카테고리를 부르는 ITEM_CODE
MKT_CODES = {"UBC": ["UNSTRUCTURED BALLCAP", "UNSTRUCTUREDBALLCAP"]}


def norm_cat(s):
    return re.sub(r"[\s\-_]+", "", str(s or "")).lower()


def parse_item(arg):
    """'ACC:UnstructuredBallCap' → 'UBC' (짧은 이름). ACC 표기가 아니면 None. 모르는 카테고리는 이름 그대로 짧은 이름으로 쓴다."""
    a = str(arg or "").strip()
    if not a.upper().startswith("ACC:"):
        return None
    cat = a[4:].strip()
    if not re.fullmatch(r"[A-Za-z0-9 _\-]+", cat):
        raise SystemExit(f"ACC 카테고리 이름이 이상함: {cat!r}")
    by_norm = {norm_cat(k): v for k, v in ALIAS.items()}
    if norm_cat(cat) in by_norm:
        return by_norm[norm_cat(cat)]
    alias = re.sub(r"[^A-Za-z0-9]", "", cat).upper()[:12]
    ALIAS[cat] = alias
    CATEGORY[alias] = cat
    return alias


def is_acc(item):
    return item in CATEGORY


# ═══ 판매 창 ════════════════════════════════════════════════════
def acc_window(sesn):
    """ACC 판매 창 → (시작일, 끝일). S/S 3/1~8/31, F/W 9/1~다음 해 2월 말."""
    y, k = FS.parse_season(sesn)
    y += 2000
    if k == "S":
        return dt.date(y, 3, 1), dt.date(y, 8, 31)
    return dt.date(y, 9, 1), dt.date(y + 1, 2, calendar.monthrange(y + 1, 2)[1])


def window_weeks(sesn):
    """(직전 주, 마지막 주) — 직전 주 = 창 시작 전 마지막 일요일, 마지막 주 = 창 끝 이전(포함) 마지막 일요일."""
    a, b = acc_window(sesn)
    pre = a - dt.timedelta(days=((a.weekday() + 1) % 7) or 7)
    end = b - dt.timedelta(days=(b.weekday() + 1) % 7)
    return pre, end


def ref_weeks(sales, ly):
    pre_c, end_c = window_weeks(sales)
    pre_l, end_l = window_weeks(ly)
    cur = FS.last_sunday()
    if cur >= end_c:
        return dict(cy_pre=pre_c, cy_end=end_c, ly_pre=pre_l, ly_end=end_l, lyc_end=end_l, closed=True)
    return dict(cy_pre=pre_c, cy_end=cur, ly_pre=pre_l, ly_end=cur - dt.timedelta(days=364), lyc_end=end_l, closed=False)


# ═══ SQL ════════════════════════════════════════════════════════
def _prep_where(alias, sesns, tbl="p"):
    cat = CATEGORY[alias]
    ss = ",".join(f"'{FS.norm_season(s)}'" for s in sesns)
    return (f"{tbl}.BRD_CD = 'M' AND {tbl}.PART_CD IS NOT NULL AND REPLACE(UPPER(TRIM({tbl}.SESN)),'SS','S') IN ({ss}) "
            f"AND REPLACE(REPLACE(REPLACE(LOWER(TRIM({tbl}.CATEGORY)),' ',''),'-',''),'_','') = '{norm_cat(cat)}'")


def _S(expr, d):
    return f"SUM(CASE WHEN a.end_dt = DATE('{d}') THEN {expr} ELSE 0 END)"


# 한국(의류 SQL 과 같은 식). 중국은 이 글자를 update_category_dashboard._part_matrix_to_chn 으로 바꿔 쓴다
_KOR = dict(
    ord="a.ac_ord_qty_kor - COALESCE(a.ac_ord_qty_kor_mkt,0)",
    ord_amt="a.ac_ord_tag_amt_kor - COALESCE(a.ac_ord_tag_amt_kor_mkt,0)",
    stor="a.ac_stor_qty_kor - COALESCE(a.ac_stor_qty_kor_mkt,0)",
    stor_amt="a.ac_stor_tag_amt_kor - COALESCE(a.ac_stor_tag_amt_kor_mkt,0)",
    wk="a.sale_nml_qty_cns + a.sale_ret_qty_cns",
    wk_amt="a.sale_nml_sale_amt_cns + a.sale_ret_sale_amt_cns",
    sale="a.ac_sale_nml_qty_cns + a.ac_sale_ret_qty_cns",
    sale_amt="a.ac_sale_nml_sale_amt_cns + a.ac_sale_ret_sale_amt_cns",
)
# 동남아 등(의류 SEA 와 같은 식): 입고·발주 = 출고(gvl + gvl_bb), 판매 = HMD(gvl) + GB_SCS_W
_SEA = dict(
    ord="a.sea_delv_qty", ord_amt="a.sea_delv_amt", stor="a.sea_delv_qty", stor_amt="a.sea_delv_amt",
    wk="(a.sea_wk_qty + COALESCE(gb.sale_qty_dt, 0))", wk_amt="(a.sea_wk_amt + COALESCE(gb.sale_amt_dt, 0))",
    sale="(a.sea_ac_sale_qty + COALESCE(gb.ac_sale_qty_dt, 0))", sale_amt="(a.sea_ac_sale_amt + COALESCE(gb.ac_sale_amt_dt, 0))",
)


def _exprs(reg, mod):
    if reg == "KOR":
        return dict(_KOR)
    if reg == "CHN":
        return {k: mod._part_matrix_to_chn(v) for k, v in _KOR.items()}
    return dict(_SEA)


def _metric_lines(E, d):
    """d = dict(cy_end, cy_pre, ly_end, ly_pre, lyc_end) 날짜 글자. 시즌 판매 = 끝 주 누적 − 직전 주 누적."""
    dl = lambda k, a, b: f"{_S(E[k], d[a])} - {_S(E[k], d[b])}"

    def stq(end, pre):
        """판매율 분모 = 창 안 가용 수량 = 끝 주 누적 입고 − 창 직전 주 누적 판매(= 창 시작 시점 남은 수량 + 창 안 입고). 시즌 판매보다 작지 않게."""
        return f"GREATEST({_S(E['stor'], d[end])} - {_S(E['sale'], d[pre])}, {dl('sale', end, pre)})"

    def sta(end, pre):
        """같은 보정을 입고 금액(정가)에 — 수량 보정 비율만큼"""
        raw = _S(E['stor'], d[end])
        return f"CASE WHEN {raw} > 0 THEN {_S(E['stor_amt'], d[end])} * {stq(end, pre)} / {raw} ELSE 0 END"
    return f"""
        {_S(E['ord'], d['cy_end'])} AS cy_ord_qty,
        {_S(E['ord_amt'], d['cy_end'])} AS cy_ord_amt,
        {stq('cy_end', 'cy_pre')} AS cy_stor_qty,
        {sta('cy_end', 'cy_pre')} AS cy_stor_amt,
        {_S(E['wk'], d['cy_end'])} AS cy_wk_qty,
        {_S(E['wk_amt'], d['cy_end'])} AS cy_wk_amt,
        {dl('sale', 'cy_end', 'cy_pre')} AS cy_ac_sale_qty,
        {dl('sale_amt', 'cy_end', 'cy_pre')} AS cy_ac_sale_amt,
        {stq('ly_end', 'ly_pre')} AS ly_stor_qty,
        {sta('ly_end', 'ly_pre')} AS ly_stor_amt,
        {_S(E['wk'], d['ly_end'])} AS ly_wk_qty,
        {_S(E['wk_amt'], d['ly_end'])} AS ly_wk_amt,
        {dl('sale', 'ly_end', 'ly_pre')} AS ly_ac_sale_qty,
        {dl('sale_amt', 'ly_end', 'ly_pre')} AS ly_ac_sale_amt,
        {_S(E['ord'], d['lyc_end'])} AS ly_ord_qty,
        {_S(E['ord_amt'], d['lyc_end'])} AS ly_ord_amt,
        {dl('sale', 'lyc_end', 'ly_pre')} AS ly_cl_ac_sale_qty,
        {dl('sale_amt', 'lyc_end', 'ly_pre')} AS ly_cl_ac_sale_amt,
        {stq('lyc_end', 'ly_pre')} AS ly_cl_stor_qty"""


def _sales_from(reg, dates, parts_sql):
    """db_scs_w(+ 동남아는 GB_SCS_W)를 스타일(part_cd) 단위로 읽는 FROM·WHERE. dates = 읽을 날짜 글자 목록."""
    dl = ", ".join(f"DATE('{x}')" for x in dates)
    if reg != "SEA":
        return f"""FROM FNF.PRCS.DB_SCS_W a
    JOIN FNF.PRCS.DB_PRDT b
        ON  a.brd_cd = b.brd_cd AND a.sesn = b.sesn AND a.prdt_cd = b.prdt_cd AND a.part_cd = b.part_cd
    WHERE a.brd_cd = 'M' AND b.part_cd IN ({parts_sql}) AND a.end_dt IN ({dl})"""
    return f"""FROM (
        SELECT brd_cd, sesn, prdt_cd, part_cd, end_dt,
               SUM(ac_delv_nml_qty_gvl + ac_delv_ret_qty_gvl + ac_delv_nml_qty_gvl_bb + ac_delv_ret_qty_gvl_bb)                 AS sea_delv_qty,
               SUM(ac_delv_nml_tag_amt_gvl + ac_delv_ret_tag_amt_gvl + ac_delv_nml_tag_amt_gvl_bb + ac_delv_ret_tag_amt_gvl_bb) AS sea_delv_amt,
               SUM(sale_nml_qty_gvl + sale_ret_qty_gvl)                 AS sea_wk_qty,
               SUM(sale_nml_sale_amt_gvl + sale_ret_sale_amt_gvl)       AS sea_wk_amt,
               SUM(ac_sale_nml_qty_gvl + ac_sale_ret_qty_gvl)           AS sea_ac_sale_qty,
               SUM(ac_sale_nml_sale_amt_gvl + ac_sale_ret_sale_amt_gvl) AS sea_ac_sale_amt
        FROM FNF.PRCS.DB_SCS_W
        WHERE brd_cd = 'M' AND end_dt IN ({dl}) AND part_cd IN ({parts_sql})
        GROUP BY 1, 2, 3, 4, 5
    ) a
    JOIN FNF.PRCS.DB_PRDT b
        ON  a.brd_cd = b.brd_cd AND a.sesn = b.sesn AND a.prdt_cd = b.prdt_cd AND a.part_cd = b.part_cd
    LEFT JOIN (
        SELECT g.sesn, g.prdt_cd, g.part_cd, g.end_dt,
               SUM(g.sale_qty)                  AS sale_qty_dt,
               SUM(g.sale_qty * p.tag_price)    AS sale_amt_dt,
               SUM(g.ac_sale_qty)               AS ac_sale_qty_dt,
               SUM(g.ac_sale_qty * p.tag_price) AS ac_sale_amt_dt
        FROM FNF.GLOBAL.GB_SCS_W g
        JOIN FNF.PRCS.DB_PRDT p
            ON p.brd_cd = 'M' AND g.sesn = p.sesn AND g.prdt_cd = p.prdt_cd AND g.part_cd = p.part_cd
        WHERE g.brd_cd = 'M' AND g.end_dt IN ({dl}) AND g.part_cd IN ({parts_sql})
        GROUP BY 1, 2, 3, 4
    ) gb
        ON  gb.sesn = a.sesn AND gb.prdt_cd = a.prdt_cd AND gb.part_cd = a.part_cd AND gb.end_dt = a.end_dt
    WHERE 1 = 1"""


def _date_args(w, reg):
    """SQL 에 넣을 날짜 글자. 동남아는 진행 중 시즌에 1주 늦게 들어오는 자료를 한 주 앞 날짜로 읽는다(끝난 시즌은 보정 없음)."""
    sh = dt.timedelta(days=0 if (w["closed"] or reg != "SEA") else 7)
    return dict(cy_end=w["cy_end"] - sh, cy_pre=w["cy_pre"] - sh, ly_end=w["ly_end"] - sh, ly_pre=w["ly_pre"] - sh, lyc_end=w["lyc_end"])


def sql_part_matrix(alias, sales, ly, reg, w, mod):
    d = {k: v.isoformat() for k, v in _date_args(w, reg).items()}
    E = _exprs(reg, mod)
    parts_sql = f"SELECT PART_CD FROM FNF.DASHFF.PREP_PRDT_PLAN p WHERE {_prep_where(alias, [sales, ly])}"
    gm = f"""CASE SUBSTR(p.PART_CD, 2, 1) WHEN 'A' THEN 'UNISEX' WHEN 'F' THEN 'WOMEN''S' WHEN 'L' THEN 'MEN''S' ELSE 'TBA' END"""
    cy_if = lambda c: f"CASE WHEN p.sesn = '{FS.norm_season(sales)}' THEN COALESCE(s.{c}, 0) ELSE 0 END AS {c}"
    ly_if = lambda c: f"CASE WHEN p.sesn = '{FS.norm_season(ly)}' THEN COALESCE(s.{c}, 0) ELSE 0 END AS {c}"
    cy_cols = ["cy_ord_qty", "cy_ord_amt", "cy_stor_qty", "cy_stor_amt", "cy_wk_qty", "cy_wk_amt", "cy_ac_sale_qty", "cy_ac_sale_amt"]
    ly_cols = ["ly_stor_qty", "ly_stor_amt", "ly_wk_qty", "ly_wk_amt", "ly_ac_sale_qty", "ly_ac_sale_amt", "ly_ord_qty", "ly_ord_amt",
               "ly_cl_ac_sale_qty", "ly_cl_ac_sale_amt", "ly_cl_stor_qty"]
    metric_sel = ",\n        ".join([cy_if(c) for c in cy_cols] + [ly_if(c) for c in ly_cols])
    prep_outer = "\n".join(f"        p.{c} AS {c}," for c in mod.PREP_ATTR_COLS)
    return f"""
WITH prep AS (
    SELECT
        p.PART_CD                                                           AS part_cd,
        REPLACE(UPPER(TRIM(p.SESN)),'SS','S')                               AS sesn,
        '{alias}'                                                           AS item,
        MAX(COALESCE(NULLIF(TRIM(p.LIFESTYLE1_NM),''),'TBA'))                AS lifestyle,
        MAX(COALESCE(NULLIF(TRIM(p.GRAPHIC),''),'TBA'))                      AS domain,
        MAX(COALESCE(NULLIF(TRIM(p.FIT_INFO1),''),'TBA'))                    AS fit,
        MAX({gm})                                                           AS gender,
        MAX(COALESCE(NULLIF(TRIM(p.SEASON_NON),''),'TBA'))                   AS sub_sesn,
        MAX(COALESCE(img.resize_url, pi.resize_url))                         AS prdt_img,
        MAX(NULLIF(p.IMG_URL, ''))                                           AS cad_url,
        MAX(p.PRDT_NM)                                                       AS prdt_nm,
{mod._P_PREP_MAX_LINES.rstrip().rstrip(',')}
    FROM FNF.DASHFF.PREP_PRDT_PLAN p
    LEFT JOIN FNF.PRCS.DB_STYLE_IMG img
        ON  img.brd_cd = 'M' AND img.style_cd = COALESCE(NULLIF(TRIM(p.STYLE_CD), ''), p.PART_CD) AND img.default_yn = TRUE
    LEFT JOIN (
        SELECT b.part_cd, MAX(i.resize_url) AS resize_url
        FROM FNF.PRCS.DB_PRDT b
        JOIN FNF.PRCS.DB_STYLE_IMG i ON i.brd_cd = 'M' AND i.style_cd = b.style_cd AND i.default_yn = TRUE
        WHERE b.brd_cd = 'M' AND b.parent_prdt_kind_nm = 'ACC'
        GROUP BY b.part_cd
    ) pi ON pi.part_cd = p.PART_CD
    WHERE {_prep_where(alias, [sales, ly])}
    GROUP BY p.PART_CD, REPLACE(UPPER(TRIM(p.SESN)),'SS','S')
),
sales AS (
    SELECT b.part_cd AS part_cd, {_metric_lines(E, d)}
    {_sales_from(reg, sorted(set(d.values())), parts_sql)}
    GROUP BY b.part_cd
)
SELECT
        p.part_cd, p.sesn, p.item, p.lifestyle, p.domain AS domain, p.fit, p.gender, p.sub_sesn, p.prdt_img, p.cad_url, p.prdt_nm,
{prep_outer}
        {metric_sel}
FROM prep p
LEFT JOIN sales s ON s.part_cd = p.part_cd
"""


def sql_color(alias, sales, ly, w):
    """컬러별 시즌 판매·입고(한국 기준) — 의류 SQL_COLOR 와 같은 컬럼."""
    d = {k: v.isoformat() for k, v in _date_args(w, "KOR").items()}

    def one(sesn, end, pre, with_stor):
        parts = f"SELECT PART_CD FROM FNF.DASHFF.PREP_PRDT_PLAN p WHERE {_prep_where(alias, [sesn])}"
        sale = f"{_S(_KOR['sale'], end)} - {_S(_KOR['sale'], pre)}"
        return f"""SELECT a.color_cd AS color_cd, {sale} AS sale, GREATEST({_S(_KOR['stor'], end)} - {_S(_KOR['sale'], pre)}, {sale}) AS stor, {_S(_KOR['wk'], end)} AS wk
        FROM FNF.PRCS.DB_SCS_W a JOIN FNF.PRCS.DB_PRDT b
          ON a.brd_cd = b.brd_cd AND a.sesn = b.sesn AND a.prdt_cd = b.prdt_cd AND a.part_cd = b.part_cd
        WHERE a.brd_cd = 'M' AND b.part_cd IN ({parts}) AND a.color_cd IS NOT NULL AND a.end_dt IN (DATE('{end}'), DATE('{pre}'))
        GROUP BY a.color_cd"""
    return one(sales, d["cy_end"], d["cy_pre"], True), one(ly, d["ly_end"], d["ly_pre"], False)


def sql_raw(alias, sesn, mod):
    """한 시즌 RAW(PREP) — 의류 NY SQL 과 같은 컬럼, 스타일 키 = PART_CD(발주 SQL 과 맞춤)."""
    sesn = FS.norm_season(sesn)
    gm = """CASE SUBSTR(p.PART_CD, 2, 1) WHEN 'A' THEN 'UNISEX' WHEN 'F' THEN 'WOMEN''S' WHEN 'L' THEN 'MEN''S' ELSE 'TBA' END"""
    return f"""
SELECT
        p.PART_CD                                                          AS part_cd,
        '{sesn}'                                                            AS sesn,
        '{alias}'                                                           AS item,
        MAX(COALESCE(NULLIF(TRIM(p.LIFESTYLE1_NM),''),'TBA'))               AS lifestyle,
        MAX(COALESCE(NULLIF(TRIM(p.GRAPHIC),''),'TBA'))                     AS domain,
        MAX(COALESCE(NULLIF(TRIM(p.FIT_INFO1),''),'TBA'))                   AS fit,
        MAX({gm})                                                          AS gender,
        MAX(COALESCE(NULLIF(TRIM(p.SEASON_NON),''),'TBA'))                  AS sub_sesn,
        MAX(COALESCE(img.resize_url, pi.resize_url))                       AS prdt_img,
        MAX(NULLIF(p.IMG_URL,''))                                          AS cad_url,
        MAX(p.PRDT_NM)                                                     AS prdt_nm,
        {mod._PREP_NY_ATTR_LINES}
FROM FNF.DASHFF.PREP_PRDT_PLAN p
LEFT JOIN FNF.PRCS.DB_STYLE_IMG img
    ON  img.brd_cd = 'M' AND img.style_cd = COALESCE(NULLIF(TRIM(p.STYLE_CD), ''), p.PART_CD) AND img.default_yn = TRUE
LEFT JOIN (
    SELECT b.part_cd, MAX(i.resize_url) AS resize_url
    FROM FNF.PRCS.DB_PRDT b
    JOIN FNF.PRCS.DB_STYLE_IMG i ON i.brd_cd = 'M' AND i.style_cd = b.style_cd AND i.default_yn = TRUE
    WHERE b.brd_cd = 'M' AND b.parent_prdt_kind_nm = 'ACC'
    GROUP BY b.part_cd
) pi ON pi.part_cd = p.PART_CD
WHERE {_prep_where(alias, [sesn])}
GROUP BY p.PART_CD
"""


# ═══ 받아오기 ═══════════════════════════════════════════════════
def fetch_acc_raw(conn, alias, sesn):
    mod = FS.cat_module()
    return [dict(zip(mod.PART_MATRIX_NY_COLS, r)) for r in FS._run(conn, sql_raw(alias, sesn, mod))]


def prep_parts(conn, alias, sesn):
    """PREP 에서 이 카테고리·시즌에 속한 품번(PART_CD) 목록."""
    sql = f"SELECT DISTINCT p.PART_CD FROM FNF.DASHFF.PREP_PRDT_PLAN p WHERE {_prep_where(alias, [sesn])} ORDER BY 1"
    return [r[0] for r in FS._run(conn, sql)]


def carry_parts(conn, parts, base):
    """기준 시즌 품번 중 '이월'(상품 마스터 시즌 연도가 기준 시즌보다 앞선 연중 스타일) 집합. 마스터에 아직 없으면 새 스타일로 본다."""
    if not parts:
        return set()
    y = f"{FS.parse_season(base)[0]:02d}"
    ph = ",".join(["%s"] * len(parts))
    cur = conn.cursor()
    cur.execute(f"SELECT part_cd, MAX(SUBSTR(sesn,1,2)) FROM FNF.PRCS.DB_PRDT WHERE brd_cd='M' AND part_cd IN ({ph}) GROUP BY 1", tuple(parts))
    rows = cur.fetchall()
    return {p for p, ys in rows if ys and ys < y}


def order_cut_week(base):
    """이월 스타일 발주에서 빼는 기준 = 바로 앞 같은 계절(예: 기준 27S → 26S) 판매 창의 마지막 주"""
    return window_weeks(FS.shift_season(base, -1))[1]


def fetch_acc(conn, alias, sales, ly, base, plan=None):
    mod = FS.cat_module()
    sales, ly, base = FS.norm_season(sales), FS.norm_season(ly), FS.norm_season(base)
    plan = FS.norm_season(plan) if plan else None
    w = ref_weeks(sales, ly)
    print(f"  ACC {CATEGORY[alias]}: 판매 {sales} 창 {acc_window(sales)[0]}~{acc_window(sales)[1]} (직전 주 {w['cy_pre']} → 끝 주 {w['cy_end']}{' · 마감' if w['closed'] else ' · 진행 중'})"
          f" / 비교 {ly} (직전 주 {w['ly_pre']} → 같은 주 {w['ly_end']}, 마감 {w['lyc_end']})")
    out = {}
    cols = mod.PART_MATRIX_COLS
    for key, reg in (("kor", "KOR"), ("chn", "CHN"), ("sea", "SEA")):
        out[key] = [dict(zip(cols, r)) for r in FS._run(conn, sql_part_matrix(alias, sales, ly, reg, w, mod))]
        print(f"  {reg} 스타일 줄 {len(out[key])}")
    cy_sql, ly_sql = sql_color(alias, sales, ly, w)
    col = {}
    for tag, sql in (("cy", cy_sql), ("ly", ly_sql)):
        for c, sale, stor, wk in FS._run(conn, sql):
            x = col.setdefault(c, dict(item=alias, color_cd=c, cy_ac_sale_qty=0.0, ly_ac_sale_qty=0.0, cy_stor_qty=0.0, cy_wk_qty=0.0))
            if tag == "cy":
                x["cy_ac_sale_qty"], x["cy_stor_qty"], x["cy_wk_qty"] = float(sale or 0), float(stor or 0), float(wk or 0)
            else:
                x["ly_ac_sale_qty"] = float(sale or 0)
    out["color"] = [x for x in col.values() if x["cy_ac_sale_qty"] > 0 or x["ly_ac_sale_qty"] > 0]
    print(f"  컬러 줄 {len(out['color'])}")
    raw = {}
    for s in dict.fromkeys([base] + ([plan] if plan else [])):
        raw[s] = fetch_acc_raw(conn, alias, s)
        print(f"  RAW {s} 스타일 {len(raw[s])}" + ("" if raw[s] else "  ← 아직 없음"))
    out["raw"] = raw
    codes = sorted({str(x.get("part_cd") or "").strip().upper() for rows in (out["kor"], out["chn"], *raw.values()) for x in rows} - {"", "TBA"})
    out["voc"], voc_status = FS.fetch_voc(conn, [c for c in codes if len(c) >= 6])
    print(f"  중국 VOC 줄 {len(out['voc'])} ({voc_status})")
    out["meta"] = dict(sales=sales, ly=ly, base=base, plan=plan, cy_wk=w["cy_end"].isoformat(), ly_wk=w["ly_end"].isoformat(),
                       ly_cl_wk=w["lyc_end"].isoformat(), closed=w["closed"], scope=f"ACC {CATEGORY[alias]}", voc_status=voc_status,
                       sea_delay="없음(마감 주끼리 비교)" if w["closed"] else "1주(카테고리 분석과 같음)",
                       acc=dict(category=CATEGORY[alias], alias=alias, window_cy=[d.isoformat() for d in acc_window(sales)],
                                window_ly=[d.isoformat() for d in acc_window(ly)], cy_pre_wk=w["cy_pre"].isoformat(), ly_pre_wk=w["ly_pre"].isoformat(),
                                rule="시즌 소속 = PREP_PRDT_PLAN(SESN·CATEGORY). 판매 = 창 끝 주 누적 − 창 시작 직전 주 누적. S/S 3/1~8/31, F/W 9/1~2월 말"),
                       fetched_at=dt.datetime.now().strftime("%Y-%m-%d %H:%M"),
                       sql_source="acc_source.py (지역 컬럼은 pilgu/Category_analysis_detail/update_category_dashboard.py 의 의류 SQL 과 동일, 읽기 전용)")
    return out

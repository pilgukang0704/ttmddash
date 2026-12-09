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

# 짧은 이름(파일 이름·팩 item) ↔ PREP CATEGORY. 전체 분류·묶음·근거 = plan/acc_groups.json · plan/ACC_PREP_1206.md (2026-12-06)
ALIAS = {
    # HEADWEAR
    "UnstructuredBallCap": "UBC", "Structured BallCap": "SBC", "CP66": "CBC", "CP77": "CBC", "BEANIE": "BNE", "HAT": "HAT",
    "SUN CAP": "SUC", "MESH CAP": "MSC", "WINTER CAP": "WTC",
    # BAG
    "HOBO BAG": "HOB", "CROSS BAG": "CRB", "TOTE BAG": "TOB", "BUCKET BAG": "BKB", "BACKPACK": "BPK",
    # SHOES
    "SNEAKERS": "SNK", "LINER": "LNR", "RUNNER": "RUN", "OUTDOOR": "ODR", "CHUNKY": "CHK", "SUMMER SHOES": "SMS", "WINTER SHOES": "WTS",
    # ETC_ACC
    "SOCKS": "SOX", "POUCH": "POU", "ETC ACC": "ETC", "KEYRING": "ETC", "SUNGLASSES": "SGL", "MUFFLER": "MUF",
}
CATEGORY = {}
for _k, _v in ALIAS.items():
    CATEGORY.setdefault(_v, _k)
# 여러 PREP 칸을 한 짧은 이름으로 읽는 경우(표시 이름). 조건은 MATCH 에 있다
CATEGORY.update({"CBC": "CP66+CP77", "POU": "POUCH", "SGL": "SUNGLASSES", "MUF": "MUFFLER", "ETC": "ETC ACC+KEYRING", "BGX": "BUCKET BAG+BACKPACK"})
# PREP 조건이 CATEGORY 하나로 끝나지 않는 짧은 이름: [(CATEGORY, 이 ITEM 만, 이 ITEM 빼고)]
# 시즌마다 같은 물건이 다른 칸에 들어간다(12/6 확인): 파우치 26S=POUCH, 27S·27F=ETC ACC/ITEM PO · 선글라스 26S=ETC ACC/GA, 27F=SUNGLASSES
#  · 머플러 26F=ETC ACC/MF, 27F=MUFFLER · 키링 26F=KEYRING(ITEM ET, ETC ACC 와 같은 ITEM)
MATCH = {
    "CBC": [("CP66", None, None), ("CP77", None, None)],
    "POU": [("POUCH", None, None), ("ETC ACC", ["PO"], None)],
    "SGL": [("SUNGLASSES", None, None), ("ETC ACC", ["GA"], None)],
    "MUF": [("MUFFLER", None, None), ("ETC ACC", ["MF"], None)],
    "ETC": [("ETC ACC", None, ["PO", "GA", "MF"]), ("KEYRING", None, None)],
    "BGX": [("BUCKET BAG", None, None), ("BACKPACK", None, None)],          # F/W 묶음 페이지(버킷백+백팩)
}
# 시장 표(무신사 랭킹·인스타·경쟁사 카탈로그)에서 이 카테고리를 부르는 ITEM_CODE (12/6 세 표의 실제 값으로 확인)
MKT_CODES = {
    "UBC": ["UNSTRUCTURED BALLCAP", "UNSTRUCTUREDBALLCAP"],
    "SBC": ["STRUCTURED BALLCAP"], "CBC": ["UNSTRUCTURED BALLCAP", "UNSTRUCTUREDBALLCAP", "STRUCTURED BALLCAP"],
    "BNE": ["BEANIE", "BN"],                                                # 경쟁사 카탈로그는 비니를 'BN' 으로 적음(사진 검토 323개), 'BEANIE' 29개는 검토 전
    "HAT": ["HAT"], "SUC": ["SUN CAP"], "MSC": ["MESH CAP"], "WTC": ["WINTER CAP"],
    "HOB": ["HOBO BAG"], "CRB": ["CROSS BAG"], "TOB": ["TOTE BAG"], "BKB": ["BUCKET BAG"], "BPK": ["BACKPACK"], "BGX": ["BUCKET BAG", "BACKPACK"],
    "SNK": ["SNEAKERS"], "LNR": ["LINER"], "RUN": ["RUNNER"], "ODR": ["OUTDOOR"], "CHK": ["CHUNKY"], "SMS": ["SUMMER SHOES"], "WTS": ["WINTER SHOES"],
    "SOX": ["SOCKS"], "POU": ["POUCH"], "ETC": ["ETC ACC", "KEYRING"], "SGL": ["SUNGLASS"], "MUF": ["MUFFLER"],
}
# 중국 지사 주간 리포트(티몰 ACC 표 ACC_ALL_CAT_* · ACC_MLB_CAT_*)의 cat 값. 없는 짧은 이름 = 티몰 자료 없음
TMALL_CAT = {
    "UBC": "BALLCAP", "SBC": "BALLCAP", "CBC": "BALLCAP", "BNE": "FW BEANIE", "HAT": "HAT", "SUC": "SUMMER CAP", "MSC": "SUMMER CAP", "WTC": "FW ETC",   # WTC→FW ETC 는 추정(방한모 전용 칸 없음)
    "HOB": "HOBO BAG", "CRB": "CROSS BAG", "TOB": "TOTE BAG", "BKB": "BUCKET BAG", "BPK": "BACKPACK",
    "SNK": "SNEAKERS", "LNR": "LINER", "RUN": "RUNNER", "ODR": "OUTDOOR", "CHK": "CHUNKY", "SMS": "SUMMER SHOES", "WTS": "WINTER SHOES",
}


# 12/6 2차: 그룹·라벨 축·DNA 키워드·무신사 필터·페이지(묶음 절) = plan/acc_groups.json 에서 읽는다
GROUPS_JSON = Path(__file__).resolve().parents[1] / "plan/acc_groups.json"
_CFG = None


def groups_cfg():
    global _CFG
    if _CFG is None:
        import json
        _CFG = json.loads(GROUPS_JSON.read_text(encoding="utf-8")) if GROUPS_JSON.exists() else {"groups": {}, "subs": {}, "pages": []}
    return _CFG


def sub_cfg(alias):
    return groups_cfg()["subs"].get(alias) or {}


def group_cfg(alias):
    g = sub_cfg(alias).get("group")
    return (g, groups_cfg()["groups"].get(g) or {}) if g else (None, {})


def page_cfg(stem):
    return next((p for p in groups_cfg()["pages"] if p["stem"] == stem), None)


# 티몰 브랜드 표 이름: ACC_BRAND_<cat>_M (볼캡만 CAP). 그룹 표 = ACC_CAP/BAG/SHOES_BRAND_M
TMALL_BRAND_KEY = {"BALLCAP": "CAP"}
TMALL_GROUP_KEY = {"HEADWEAR": "CAP", "BAG": "BAG", "SHOES": "SHOES"}

# PREP 칸 중 의류 SQL(PREP_ATTR_COLS)에 없어 따로 읽는 칸: 가방 크기·신발 굽 높이·비니 길이(FABRIC_BLEND) · 챙 길이·마치·로고 기법(UPF)
EXTRA_COLS = ("FABRIC_BLEND", "UPF")


def prep_extra(conn, alias, sesns, cols=EXTRA_COLS):
    """{(시즌, PART_CD): {칸: 값}} — 그룹 라벨 축용(UBC 기존 페이지는 쓰지 않음). 기본 = FABRIC_BLEND·UPF."""
    cols = tuple(dict.fromkeys(cols))
    if not all(re.fullmatch(r"[A-Z0-9_]+", c) for c in cols):
        raise SystemExit(f"PREP 칸 이름이 이상함: {cols}")
    sel = ", ".join(f"MAX(NULLIF(TRIM(p.{c}::string),''))" for c in cols)
    cur = conn.cursor()
    cur.execute(f"SELECT REPLACE(UPPER(TRIM(p.SESN)),'SS','S'), p.PART_CD, {sel} FROM FNF.DASHFF.PREP_PRDT_PLAN p "
                f"WHERE {_prep_where(alias, sesns)} GROUP BY 1, 2")
    return {(s, p): dict(zip(cols, v)) for s, p, *v in cur.fetchall()}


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
    if cat.upper() in CATEGORY:                      # 'ACC:SBC' 처럼 짧은 이름(묶음 BGX 포함)을 바로 준 경우
        return cat.upper()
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
def _cat_eq(tbl, cat):
    return f"REPLACE(REPLACE(REPLACE(LOWER(TRIM({tbl}.CATEGORY)),' ',''),'-',''),'_','') = '{norm_cat(cat)}'"


def _prep_where(alias, sesns, tbl="p"):
    ss = ",".join(f"'{FS.norm_season(s)}'" for s in sesns)
    head = f"{tbl}.BRD_CD = 'M' AND {tbl}.PART_CD IS NOT NULL AND REPLACE(UPPER(TRIM({tbl}.SESN)),'SS','S') IN ({ss}) "
    if alias not in MATCH:                           # CATEGORY 하나(UBC 등) — 원래 글자 그대로
        return head + f"AND {_cat_eq(tbl, CATEGORY[alias])}"
    ors = []
    for cat, only, drop in MATCH[alias]:
        c = _cat_eq(tbl, cat)
        if only:
            c += f" AND UPPER(TRIM({tbl}.ITEM)) IN ({','.join(repr(x) for x in only)})"
        if drop:
            c += f" AND COALESCE(UPPER(TRIM({tbl}.ITEM)),'') NOT IN ({','.join(repr(x) for x in drop)})"
        ors.append(f"({c})")
    return head + "AND (" + " OR ".join(ors) + ")"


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


# ═══ v2(12/7): 기간 입고 대비 기간 판매 · 재고 주수 — 주간 원자료 ══════════════════════════════
# 기존 fetch_acc()·이니셜 오더(acc_orders.py) 경로는 건드리지 않는다. 계산은 scripts/acc_v2_attach.py.
# 지역 열(INFORMATION_SCHEMA 12/7 확인):
#   한국   입고 ac_stor_qty_kor − ac_stor_qty_kor_mkt · 판매 ac_sale_(nml+ret)_qty_cns · 재고 STOCK_QTY(= WH_STOCK_QTY + SH_STOCK_QTY, 실제)
#   중국   입고 ac_stor_qty_chn_local(기존 팩 숫자와 같은 열) · 판매 ac_sale_(nml+ret)_qty_chn · 재고 = 누적 입고 − 누적 판매(추정: DB_SCS_W 에 중국 재고 열 없음)
#   동남아 등 입고 = 출고(ac_delv gvl + gvl_bb) · 판매 = HMD(gvl) + GB_SCS_W.AC_SALE_QTY · 재고 = GB_SCS_W.STOCK_QTY(유통사 실제 재고, HK·TW 포함)
#   STOCK_QTY_KOR_ESTIMATED 는 12/7 확인 때 0 만 있어 쓰지 않는다. 동남아(GB)는 진행 중 시즌에 1주 늦게 들어온다 → 한 주 앞 날짜를 '지금'으로 본다.
V2_REGS = ("KOR", "CHN", "SEA")


def v2_dates(sales, ly, asof=None):
    """주간 원자료를 읽을 날짜 구간. 창 직전 주보다 4주 앞부터(손실 보정용 직전 4주 평균)."""
    asof = asof or FS.last_sunday()
    cp, ce = window_weeks(sales)
    lp, le = window_weeks(ly)
    closed = asof >= ce
    return dict(asof=asof, closed=closed, cy_pre=cp, cy_end=ce if closed else asof, ly_pre=lp, ly_end=le,
                cy_from=cp - dt.timedelta(weeks=4), cy_to=max(ce if closed else asof, asof), ly_from=lp - dt.timedelta(weeks=4), ly_to=le)


def sql_v2_weekly(parts, d):
    ps = ",".join(f"'{p}'" for p in parts if re.fullmatch(r"[A-Z0-9]+", p))
    rng = f"(a.end_dt BETWEEN DATE('{d['cy_from']}') AND DATE('{d['cy_to']}') OR a.end_dt BETWEEN DATE('{d['ly_from']}') AND DATE('{d['ly_to']}'))"
    main = f"""SELECT a.part_cd, a.end_dt,
        SUM(a.ac_stor_qty_kor - COALESCE(a.ac_stor_qty_kor_mkt,0))          AS kor_stor,
        SUM(a.ac_sale_nml_qty_cns + a.ac_sale_ret_qty_cns)                  AS kor_sale,
        SUM(a.sale_nml_qty_cns + a.sale_ret_qty_cns)                        AS kor_wk,
        SUM(a.stock_qty)                                                    AS kor_stock,
        SUM(a.wh_stock_qty)                                                 AS kor_wh,
        SUM(a.sh_stock_qty)                                                 AS kor_sh,
        SUM(a.ac_stor_qty_chn_local)                                        AS chn_stor,
        SUM(a.ac_sale_nml_qty_chn + a.ac_sale_ret_qty_chn)                  AS chn_sale,
        SUM(a.sale_nml_qty_chn + a.sale_ret_qty_chn)                        AS chn_wk,
        SUM(a.ac_delv_nml_qty_gvl + a.ac_delv_ret_qty_gvl + a.ac_delv_nml_qty_gvl_bb + a.ac_delv_ret_qty_gvl_bb) AS sea_stor,
        SUM(a.ac_sale_nml_qty_gvl + a.ac_sale_ret_qty_gvl)                  AS sea_sale_hmd,
        SUM(a.sale_nml_qty_gvl + a.sale_ret_qty_gvl)                        AS sea_wk_hmd
    FROM FNF.PRCS.DB_SCS_W a
    WHERE a.brd_cd = 'M' AND a.part_cd IN ({ps}) AND {rng}
    GROUP BY 1, 2"""
    gb = f"""SELECT a.part_cd, a.end_dt, SUM(a.ac_sale_qty) AS gb_sale, SUM(a.sale_qty) AS gb_wk, SUM(a.stock_qty) AS gb_stock
    FROM FNF.GLOBAL.GB_SCS_W a
    WHERE a.brd_cd = 'M' AND a.part_cd IN ({ps}) AND {rng}
    GROUP BY 1, 2"""
    return main, gb


def fetch_v2(conn, alias, sales, ly, parts_cy, parts_ly, asof=None):
    """스타일 × 지역 × 주 원자료 → dict(meta, weeks, rows). rows[part][REG] = dict(stor, sale, wk, stock) 각 weeks 순서 목록(누적 입고·누적 판매·주 판매·재고)."""
    sales, ly = FS.norm_season(sales), FS.norm_season(ly)
    d = v2_dates(sales, ly, asof)
    parts = sorted(set(parts_cy) | set(parts_ly))
    main, gb = sql_v2_weekly(parts, d)
    M = FS._run(conn, main)
    G = {(p, e): (g1, g2, g3) for p, e, g1, g2, g3 in FS._run(conn, gb)}
    weeks = sorted({e for _, e, *_ in M})
    idx = {e: i for i, e in enumerate(weeks)}
    n = len(weeks)
    rows = {}
    f = lambda v: float(v or 0)
    for p, e, ks, kl, kw, kst, kwh, ksh, cs, cl, cw, ss, sl, sw in M:
        i = idx[e]
        R = rows.setdefault(p, {r: dict(stor=[0.0] * n, sale=[0.0] * n, wk=[0.0] * n, stock=[0.0] * n) for r in V2_REGS})
        g1, g2, g3 = G.get((p, e), (0, 0, 0))
        for r, vals in (("KOR", (ks, kl, kw, kst)), ("CHN", (cs, cl, cw, f(cs) - f(cl))), ("SEA", (ss, f(sl) + f(g1), f(sw) + f(g2), g3))):
            for k, v in zip(("stor", "sale", "wk", "stock"), vals):
                R[r][k][i] = round(f(v), 1)
    out = dict(meta=dict(alias=alias, category=CATEGORY.get(alias), sales=sales, ly=ly, closed=d["closed"], asof=d["asof"].isoformat(),
                         cy_window=[x.isoformat() for x in acc_window(sales)], ly_window=[x.isoformat() for x in acc_window(ly)],
                         cy_pre=d["cy_pre"].isoformat(), cy_end=d["cy_end"].isoformat(), ly_pre=d["ly_pre"].isoformat(), ly_end=d["ly_end"].isoformat(),
                         sea_lag_weeks=0 if d["closed"] else 1, parts_cy=sorted(parts_cy), parts_ly=sorted(parts_ly),
                         stock_src=dict(KOR="DB_SCS_W.STOCK_QTY(= WH_STOCK_QTY + SH_STOCK_QTY) — 실제",
                                        CHN="누적 입고(ac_stor_qty_chn_local) − 누적 판매(ac_sale_chn) — 추정(DB_SCS_W·GB_SCS_W 에 중국 재고 열 없음)",
                                        SEA="GB_SCS_W.STOCK_QTY(유통사·HK·TW) — 실제"),
                         fetched_at=dt.datetime.now().strftime("%Y-%m-%d %H:%M"),
                         sql_source="acc_source.fetch_v2 (DB_SCS_W·GB_SCS_W, SELECT 만)"),
               weeks=[w.isoformat() for w in weeks], rows=rows)
    return out


def v2_cache_path(alias, sales):
    return Path(__file__).resolve().parents[1] / f"cache/acc_v2_{alias}_{FS.norm_season(sales)}.json"


# ═══ v2: Premium(Oldmoney) 레퍼런스 · 이슈 상품 ═══════════════════════════════════════════
PREMIUM_EXTRA_CODES = {"UBC": ["STRUCTURED BALLCAP"], "SBC": ["UNSTRUCTURED BALLCAP"]}   # 12/7 Brand 답변 2: 럭셔리 볼캡 172개 중 165개는 사진으로 구조 판정 불가 → 구조 구분 없이 "볼캡" 하나로 비교
# MEDIA_URL = Brand 쪽이 S3(static-dashff)에 저장한 사진 사본. 12/7 CELINE·Prada·Miu Miu·LV 원본 CDN 사진이 화면에서 비거나 403 → 화면은 사본 먼저, 원본은 대체.
PREMIUM_COLS = ("BRAND", "PRODUCT_NAME", "PRODUCT_NAME_KO", "PRICE_TEXT", "IMAGE_URL", "MEDIA_URL", "PRODUCT_URL", "ITEM_CODE", "DESIGN_TYPE", "DESIGN_TYPE_LABEL",
                "MATERIAL", "COLOR", "SILHOUETTE", "PATTERN", "BAG_CARRY_STYLE", "BAG_STRUCTURE", "TOE_SHAPE", "HEEL_TYPE", "CATALOG_SEASON", "DESIGN_CONFIDENCE", "STYLE_GROUP_ID")


def fetch_premium_ref(conn, alias, n=24):
    """ORG_MLB_AX.V_BRAND_PRODUCT 의 LIFESTYLE5='Oldmoney' · PARENT_KIND='ACC' · 같은 ITEM_CODE 상품을 브랜드별로 돌아가며 n개."""
    codes = list(MKT_CODES.get(alias) or [CATEGORY.get(alias, alias)])
    extra = [c for c in PREMIUM_EXTRA_CODES.get(alias, []) if c not in codes]
    codes += extra
    ph = ",".join(["%s"] * len(codes))
    cur = conn.cursor()
    cur.execute(f"SELECT {', '.join(PREMIUM_COLS)} FROM FNF.ORG_MLB_AX.V_BRAND_PRODUCT "
                f"WHERE LIFESTYLE5 = 'Oldmoney' AND PARENT_KIND = 'ACC' AND ITEM_CODE IN ({ph}) AND DUPLICATE_LISTING_OF IS NULL "
                f"ORDER BY BRAND, DESIGN_CONFIDENCE DESC NULLS LAST, LAST_SEEN_AT DESC NULLS LAST, PRODUCT_ID", tuple(codes))
    by, seen = {}, set()
    for r in cur.fetchall():
        x = {k.lower(): v for k, v in zip(PREMIUM_COLS, r) if v not in (None, "")}
        sg = (x.get("brand"), x.pop("style_group_id", None) or x.get("product_url"))   # 12/8 Brand 알림 6: 성별·색상 변형은 한 스타일로(같은 사진 중복 방지)
        if sg in seen:
            continue
        seen.add(sg)
        by.setdefault(x.get("brand") or "?", []).append(x)
    pick, i = [], 0
    while len(pick) < n and any(len(v) > i for v in by.values()):
        for b in sorted(by):
            if len(by[b]) > i and len(pick) < n:
                pick.append(by[b][i])
        i += 1
    for k, x in enumerate(pick):
        x["id"] = f"pr:{k + 1}"
        if "design_confidence" in x:
            x["design_confidence"] = round(float(x["design_confidence"]), 2)
    return dict(source="FNF.ORG_MLB_AX.V_BRAND_PRODUCT (LIFESTYLE5='Oldmoney', PARENT_KIND='ACC')", item_codes=codes,
                extra_codes=extra or None,
                extra_note=("럭셔리 볼캡은 상품 사진으로 구조(Structured/Unstructured) 구분 불가 — 볼캡 전체로 비교" if extra else None),
                rule=f"스타일(STYLE_GROUP_ID)당 1행·제휴 사본 제외, 브랜드별로 돌아가며 1개씩(브랜드 안 순서 = 디자인 판정 확신도 높은 순 → 최근 본 순), 최대 {n}개",
                brands_total={b: len(v) for b, v in sorted(by.items())}, n=len(pick),
                by_brand=dict(sorted({b: sum(1 for x in pick if x.get("brand") == b) for b in by}.items())), items=pick)


def fetch_issue(conn, alias, mk_window, ig_window, top=10):
    """이슈 상품 — 무신사 랭킹 급상승(창 안 주를 앞·뒤 절반으로 나눠 가장 좋은 순위 비교, 앞에 없으면 21위로 봄) · 인스타 반응 상위(반응 수, 팔로워 대비 비율 함께)."""
    codes = list(MKT_CODES.get(alias) or [CATEGORY.get(alias, alias)])
    ph = ",".join(["%s"] * len(codes))
    cur = conn.cursor()
    cur.execute(f"""SELECT PERIOD_DATE::string, GOODS_NO::string, GOODS_NAME, BRAND_NAME, RANK, FINAL_PRICE, IMAGE_URL
        FROM FNF.ORG_MLB_AX.MUSINSA_RANKING WHERE ITEM_CODE IN ({ph}) AND PERIOD_TYPE='weekly' AND PERIOD_DATE BETWEEN %s AND %s""",
                (*codes, mk_window[0], mk_window[1]))
    rows = cur.fetchall()
    weeks = sorted({r[0][:10] for r in rows})
    mus = dict(weeks=len(weeks), period=[weeks[0], weeks[-1]] if weeks else None, items=[])
    if len(weeks) >= 2:
        h = len(weeks) // 2
        early, late = set(weeks[:h]), set(weeks[h:])
        g = {}
        for w, gno, nm, br, rk, px, img in rows:
            x = g.setdefault(gno, dict(goods=gno, name=nm, brand=br, price=float(px) if px is not None else None, img=img, early=21, late=21, late_weeks=set()))
            if w[:10] in early:
                x["early"] = min(x["early"], int(rk))
            else:
                x["late"] = min(x["late"], int(rk))
                x["late_weeks"].add(w[:10])
        up = [dict(id=f"mu:{x['goods']}", goods=x["goods"], name=x["name"], brand=x["brand"], price=x["price"], img=x["img"],
                   rank_early=x["early"] if x["early"] < 21 else None, rank_late=x["late"], jump=x["early"] - x["late"],
                   new_entry=x["early"] >= 21, late_weeks=len(x["late_weeks"]))
              for x in g.values() if x["late"] < 21 and x["early"] - x["late"] > 0]
        up.sort(key=lambda x: (-x["jump"], x["rank_late"], -x["late_weeks"]))
        mus.update(early_weeks=[weeks[0], weeks[h - 1]], late_weeks=[weeks[h], weeks[-1]], items=up[:top],
                   rule="창 안 주를 앞·뒤 절반으로 나눠 상품별 가장 좋은 순위 비교. 오른 칸 수 = 앞 순위(앞에 없으면 21) − 뒤 순위. 많이 오른 순, 같으면 뒤 순위가 좋은 순")
    else:
        mus["note"] = "창 안 무신사 랭킹 주가 2주 미만 → 급상승을 셀 수 없음"
    cur.execute(f"""SELECT i.POST_ID, MIN(i.PUBLISHED_DATE)::string, MIN(i.USERNAME), MIN(i.DESIGN_TYPE_LABEL), MIN(i.MEDIA_URL), MIN(i.PERMALINK),
                           MAX(p.ENGAGEMENT_TOTAL), MAX(p.LIKE_COUNT), MAX(p.ACCOUNT_FOLLOWERS)
        FROM FNF.ORG_MLB_AX.IG_TREND_ITEM i LEFT JOIN FNF.ORG_MLB_AX.IG_TREND_POST p ON p.POST_ID = i.POST_ID
        WHERE i.ITEM_CODE IN ({ph}) AND i.IS_RELEASED AND i.PUBLISHED_DATE::date BETWEEN %s AND %s
        GROUP BY 1""", (*codes, ig_window[0], ig_window[1]))
    ig = []
    for pid, d, u, dsg, media, link, eng, like, fol in cur.fetchall():
        eng = float(eng or 0)
        ig.append(dict(id=f"ig:{pid}", date=(d or "")[:10], user=u, design=dsg, img=media, url=link, eng=eng,
                       like=float(like or 0), followers=float(fol) if fol else None,
                       eng_per_1k_followers=round(eng / float(fol) * 1000, 1) if fol else None))
    n_ig = len(ig)
    ig.sort(key=lambda x: -x["eng"])
    return dict(musinsa_surge=mus,
                instagram_top=dict(posts=n_ig, period=list(ig_window), items=ig[:top],
                                   rule="판매 창 안 게시물을 반응 수(좋아요+댓글 등, ENGAGEMENT_TOTAL) 큰 순으로. 팔로워 1천 명당 반응 수 함께"),
                rednote=dict(status="없음", note="저장소·Snowflake 에 RedNote(샤오홍슈) 수집 자료 없음(12/7 확인: Trend_dashboard/tools/xiaohongshu-mcp 도구만 있고 수집분 없음)"),
                item_codes=codes)

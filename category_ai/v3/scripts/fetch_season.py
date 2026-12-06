"""카테고리 AI 분석 — 시즌 자료 받아오기(어느 시즌이든).

카테고리 분석 주간 캐시(pilgu/Category_analysis_detail/cache)는 FW(26F·25F·27F)만 있다.
다른 시즌(예: 26S 판매로 28S 방향을 잡을 때)은 이 스크립트가 Snowflake에서 같은 모양의 줄을 직접 받아
category_ai/cache/rows_<판매시즌>_<기준주>.pkl 로 저장한다. build_pack.py 가 그 파일을 읽는다.

사용:
  venv_py311\\Scripts\\python.exe -X utf8 Total_Merchandising_Dashboard\\category_ai\\scripts\\fetch_season.py --sales 26S --ly 25S --base 27S --plan 28S

  --sales  판매 근거 시즌        --ly  비교(전년) 시즌
  --base   기준 구성 시즌(RAW)   --plan 기획 시즌(선택 — RAW가 있는지 같이 확인해 저장)
  --week   기준주(일요일, 선택). 안 주면: 판매 시즌이 끝났으면 그 시즌 마감 주, 진행 중이면 지난 일요일

규칙
  · 끝난 시즌: 기준주 = 판매 시즌 마감 주(판매율 = 마감 판매율), 비교 = 전년 시즌 마감 주.
  · 진행 중 시즌: 기준주 = 지난 일요일, 비교 = 364일 전 같은 주 + 전년 마감 주(카테고리 분석과 같은 방식).
  · SQL은 카테고리 분석(update_category_dashboard.py)의 것을 읽기 전용으로 빌려 쓴다.
    그 파일은 고치지 않고, main()도 돌리지 않고, 그쪽 cache/·html/ 폴더에는 아무것도 쓰지 않는다.
  · Snowflake는 SELECT만 한다.
"""
import argparse, calendar, datetime as dt, importlib.util, os, pickle, sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]                               # category_ai (V3 사본)
F = ROOT.parents[1]                                  # FNF_DATA
CAT_SCRIPT = F / "pilgu/Category_analysis_detail/update_category_dashboard.py"
CACHE_DIR = ROOT / "cache"

# 마감 주를 규칙(8월 말·2월 말에 가장 가까운 일요일)과 다르게 쓰는 시즌 — 카테고리 분석 SEASON_CONFIG 와 같은 값
CLOSE_OVERRIDE = {"26F": "2027-03-07"}


# ═══ 시즌 계산(읽기만, Snowflake 불필요) ═══════════════════════════
def parse_season(s):
    """'26F' → (26, 'F'), '28S' → (28, 'S'). '27SS'·'27FW' 표기도 받는다."""
    t = str(s or "").strip().upper().replace("SS", "S").replace("FW", "F")
    if len(t) != 3 or not t[:2].isdigit() or t[2] not in "SF":
        raise SystemExit(f"시즌 표기를 알 수 없음: {s!r} (예: 26F, 28S)")
    return int(t[:2]), t[2]


def norm_season(s):
    y, k = parse_season(s)
    return f"{y:02d}{k}"


def shift_season(s, years):
    """같은 계절의 앞·뒤 해. shift_season('28S', -1) → '27S'"""
    y, k = parse_season(s)
    return f"{y + years:02d}{k}"


def season_label(s):
    """'26F' → '26FW', '26S' → '26SS' (경쟁사 카탈로그 시즌 표기)"""
    y, k = parse_season(s)
    return f"{y:02d}{'FW' if k == 'F' else 'SS'}"


def _nearest_sunday(d):
    back = (d.weekday() + 1) % 7                     # 그 주 일요일까지 거꾸로 며칠
    return d - dt.timedelta(days=back) if back <= 3 else d + dt.timedelta(days=7 - back)


def season_close(s):
    """시즌 마감 주(일요일). S = 그 해 8월 말, F = 다음 해 2월 말에 가장 가까운 일요일."""
    s = norm_season(s)
    if s in CLOSE_OVERRIDE:
        return dt.date.fromisoformat(CLOSE_OVERRIDE[s])
    y, k = parse_season(s)
    if k == "S":
        return _nearest_sunday(dt.date(2000 + y, 8, 31))
    yy = 2000 + y + 1
    return _nearest_sunday(dt.date(yy, 2, calendar.monthrange(yy, 2)[1]))


def season_windows(s):
    """시장 자료를 보는 기간. F: 무신사 8/1~, 인스타 9/1~ (시즌 마감까지) · S: 2/1~8/31."""
    y, k = parse_season(s)
    if k == "F":
        end = season_close(s).isoformat()
        return dict(mkt_from=f"{2000 + y}-08-01", mkt_to=end, ig_from=f"{2000 + y}-09-01", ig_to=end)
    a, b = f"{2000 + y}-02-01", f"{2000 + y}-08-31"
    return dict(mkt_from=a, mkt_to=b, ig_from=a, ig_to=b)


def last_sunday(today=None):
    """지난 일요일(오늘이 일요일이면 한 주 전) — 카테고리 분석과 같은 규칙."""
    today = today or dt.datetime.now(dt.timezone(dt.timedelta(hours=9))).date()
    off = (today.weekday() + 1) % 7 or 7
    return today - dt.timedelta(days=off)


def ref_weeks(sales, ly, week=None):
    """기준주 정하기 → dict(cy_wk, ly_wk, ly_cl_wk, closed)"""
    close, ly_close = season_close(sales), season_close(ly)
    cur = dt.date.fromisoformat(week) if week else last_sunday()
    if cur.weekday() != 6:
        raise SystemExit(f"기준주는 일요일이어야 함: {cur}")
    if cur >= close:                                 # 끝난 시즌 → 마감 주끼리 비교
        return dict(cy_wk=close.isoformat(), ly_wk=ly_close.isoformat(), ly_cl_wk=ly_close.isoformat(), closed=True)
    return dict(cy_wk=cur.isoformat(), ly_wk=(cur - dt.timedelta(days=364)).isoformat(),
                ly_cl_wk=ly_close.isoformat(), closed=False)


# ═══ 카테고리 분석 SQL 빌려 쓰기(읽기 전용) ═════════════════════════
_MOD = None


def cat_module():
    """update_category_dashboard.py 를 '모듈'로만 읽는다(main 실행 없음, 파일 쓰기 없음).
    그 파일은 읽힐 때 .env 값을 환경변수에 넣고 sys.path 를 바꾸므로, 읽은 뒤 둘 다 원래대로 돌려놓는다."""
    global _MOD
    if _MOD is not None:
        return _MOD
    env0, path0, nobc0 = dict(os.environ), list(sys.path), sys.dont_write_bytecode
    sys.dont_write_bytecode = True                   # 그쪽 폴더에 __pycache__ 도 만들지 않는다
    try:
        spec = importlib.util.spec_from_file_location("category_dashboard_readonly", CAT_SCRIPT)
        mod = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(mod)
    finally:
        sys.dont_write_bytecode = nobc0
        sys.path[:] = path0
        os.environ.clear()
        os.environ.update(env0)
    _MOD = mod
    return mod


def _fill(sql, sales, ly, w):
    """시즌·주차 자리표시를 채운다(그쪽 _run_query 는 그쪽 시즌으로 채우므로 쓰지 않는다)."""
    out = (sql.replace("__CY_SESN__", sales).replace("__LY_SESN__", ly).replace("__LY_CL_WK__", w["ly_cl_wk"])
           .replace("{CY_WK}", w["cy_wk"]).replace("{LY_WK}", w["ly_wk"])
           # 아래 넷은 SEA 날짜 목록에만 쓰이는 자리 — 이 스크립트는 12주 전후 자료를 안 쓰므로 기준주로 채운다
           .replace("{CY_B12W}", w["cy_wk"]).replace("{CY_W4}", w["cy_wk"])
           .replace("{LY_B12W}", w["ly_wk"]).replace("{LY_A12W}", w["ly_wk"]))
    left = [t for t in ("__CY_SESN__", "__LY_SESN__", "__NY_SESN__", "__LY_CL_WK__", "{CY_", "{LY_") if t in out]
    if left:
        raise RuntimeError(f"SQL에 안 채워진 자리가 남음: {left}")
    return out


def _sea_no_delay(sql):
    """끝난 시즌용 SEA SQL: '1주 늦게 들어오는 자료' 보정(-7일)을 뺀다.
    마감 주끼리 비교할 때는 늦게 들어올 자료가 없고, 보정을 두면 전년 같은 주와 전년 마감 주가 같은 날이 되어 두 번 더해진다."""
    a = "DATEADD(day, -7, DATE('"
    b = "CASE WHEN end_dt = '__LY_CL_WK__' THEN end_dt ELSE DATEADD(day, 7, end_dt) END AS end_dt"
    if a not in sql or b not in sql:
        raise RuntimeError("SEA SQL 모양이 바뀜 — fetch_season._sea_no_delay 를 확인하세요")
    out = sql.replace(b, "end_dt AS end_dt")
    import re
    out, n = re.subn(r"DATEADD\(day, -7, DATE\('(\{[A-Z0-9_]+\})'\)\)", r"DATE('\1')", out)
    if n == 0 or "DATEADD(day, -7" in out:
        raise RuntimeError("SEA SQL 날짜 보정 제거 실패")
    return out


def _select_only(sql):
    head = sql.lstrip().split(None, 1)[0].upper()
    if head not in ("SELECT", "WITH"):
        raise RuntimeError("SELECT 가 아닌 SQL은 실행하지 않음")


def _run(conn, sql):
    _select_only(sql)
    cur = conn.cursor()
    cur.execute(sql)
    return cur.fetchall()


def fetch_raw(conn, sesn):
    """한 시즌의 RAW(PREP_PRDT_PLAN) 의류 스타일 줄. 없으면 빈 목록."""
    mod = cat_module()
    sesn = norm_season(sesn)
    keep = mod.SEASON_NY
    try:
        mod.SEASON_NY = sesn                         # 메모리 안에서만 잠깐 바꿔 SQL 글자를 만든다(파일은 그대로)
        sql = mod._sql_part_matrix_ny("Apparel")
    finally:
        mod.SEASON_NY = keep
    rows = [dict(zip(mod.PART_MATRIX_NY_COLS, r)) for r in _run(conn, sql)]
    return rows


def fetch_voc(conn, codes):
    """중국 VOC 줄. 권한이 없거나 표가 없으면 빈 목록과 사유를 돌려준다(지어내지 않는다)."""
    mod = cat_module()
    if not codes:
        return [], "대상 품번 없음"
    try:
        rows = mod._fetch_voc_comments(conn, codes)
    except Exception as e:  # noqa: BLE001
        msg = " ".join(str(e).split())
        if "not authorized" in msg or "does not exist" in msg:
            return [], "중국 온라인 VOC 표(FNF.CN_AX.VOC_PRDT_W_SH)는 지금 계정으로 볼 수 없음 → 중국 고객 의견은 지사 매장 조사 자료만 사용"
        return [], f"조회 실패: {msg[:120]}"
    return [dict(zip(mod.VOC_COLS, r)) for r in rows], "ok"


def fetch(conn, sales, ly, base, plan=None, week=None):
    mod = cat_module()
    sales, ly, base = norm_season(sales), norm_season(ly), norm_season(base)
    plan = norm_season(plan) if plan else None
    w = ref_weeks(sales, ly, week)
    cols = mod.PART_MATRIX_COLS
    sea_sql = mod.SQL_PART_MATRIX_APP_SEA
    if w["closed"]:
        sea_sql = _sea_no_delay(sea_sql)
    print(f"  판매 {sales}(기준주 {w['cy_wk']}{' · 마감' if w['closed'] else ' · 진행 중'}) / 비교 {ly}(같은 주 {w['ly_wk']}, 마감 {w['ly_cl_wk']})")
    out = {}
    for key, sql in (("kor", mod.SQL_PART_MATRIX_APP), ("chn", mod.SQL_PART_MATRIX_APP_CHN), ("sea", sea_sql)):
        out[key] = [dict(zip(cols, r)) for r in _run(conn, _fill(sql, sales, ly, w))]
        print(f"  {key.upper()} 스타일 줄 {len(out[key])}")
    out["color"] = [dict(zip(mod.COLOR_COLS, r)) for r in _run(conn, _fill(mod.SQL_COLOR, sales, ly, w))]
    print(f"  컬러 줄 {len(out['color'])}")
    raw = {}
    for s in dict.fromkeys([base] + ([plan] if plan else [])):
        raw[s] = fetch_raw(conn, s)
        print(f"  RAW {s} 스타일 {len(raw[s])}" + ("" if raw[s] else "  ← 아직 없음"))
    out["raw"] = raw
    codes = sorted({str(x.get("part_cd") or "").strip().upper() for rows in (out["kor"], out["chn"], *raw.values()) for x in rows} - {"", "TBA"})
    codes = [c for c in codes if len(c) >= 6]
    out["voc"], voc_status = fetch_voc(conn, codes)
    print(f"  중국 VOC 줄 {len(out['voc'])} ({voc_status})")
    out["meta"] = dict(sales=sales, ly=ly, base=base, plan=plan, cy_wk=w["cy_wk"], ly_wk=w["ly_wk"], ly_cl_wk=w["ly_cl_wk"],
                       closed=w["closed"], scope="의류(Apparel)만", voc_status=voc_status,
                       sea_delay="없음(마감 주끼리 비교)" if w["closed"] else "1주(카테고리 분석과 같음)",
                       fetched_at=dt.datetime.now().strftime("%Y-%m-%d %H:%M"),
                       sql_source="pilgu/Category_analysis_detail/update_category_dashboard.py (읽기 전용)")
    return out


def cache_path(sales, week):
    return CACHE_DIR / f"rows_{norm_season(sales)}_{week}.pkl"


def latest_cache(sales):
    fs = sorted(CACHE_DIR.glob(f"rows_{norm_season(sales)}_*.pkl"))
    return fs[-1] if fs else None


def main():
    ap = argparse.ArgumentParser(description="시즌 자료 받아오기(Snowflake SELECT → category_ai/cache)")
    ap.add_argument("--sales", required=True, help="판매 근거 시즌 (예: 26S)")
    ap.add_argument("--ly", help="비교 시즌 (기본: 판매 시즌의 전년)")
    ap.add_argument("--base", help="기준 구성 시즌 RAW (기본: 판매 시즌의 다음 해)")
    ap.add_argument("--plan", help="기획 시즌 (선택 — RAW 유무를 같이 저장)")
    ap.add_argument("--week", help="기준주 일요일 YYYY-MM-DD (선택)")
    a = ap.parse_args()
    sales = norm_season(a.sales)
    ly = norm_season(a.ly) if a.ly else shift_season(sales, -1)
    base = norm_season(a.base) if a.base else shift_season(sales, 1)
    sys.path.insert(0, str(ROOT.parent / "hub"))
    import sf
    conn = sf.connect()                              # 접속을 먼저 한다(그쪽 .env 가 접속 설정에 섞이지 않게)
    try:
        print(f"[fetch_season] {sales} / {ly} / 기준 구성 {base}" + (f" / 기획 {a.plan}" if a.plan else ""))
        data = fetch(conn, sales, ly, base, a.plan, a.week)
    finally:
        conn.close()
    CACHE_DIR.mkdir(exist_ok=True)
    p = cache_path(sales, data["meta"]["cy_wk"])
    with open(p, "wb") as f:
        pickle.dump(data, f)
    print(f"[fetch_season] 저장: {p}")


if __name__ == "__main__":
    main()

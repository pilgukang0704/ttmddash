"""스타일 × 컬러 × 지역 판매·입고 (12/7 사용자 지적: "러너는 이미 그레이·베이지를 출시했었는데 못 찾는 것 아닐까?").

원본 SQL = Report/HTML_Dashboard/mlb_style_card_pipeline.py (Style Description 카드, ACC_KOR_CN_SQL · ACC_SEA_SQL) 과 같은 식:
  한국   입고 = ac_stor_qty_kor − ac_stor_qty_kor_mkt(면세 제외), 판매 = ac_sale_nml/ret_qty_cns
  중국   입고 = ac_stor_qty_chn_local, 판매 = ac_sale_nml/ret_qty_chn
  동남아 등 입고 = 출고(ac_delv_nml/ret_qty_gvl + _bb), 판매 = HMD(ac_sale_*_gvl) + GLOBAL.GB_SCS_W.ac_sale_qty(8개국)
  컬러 = PRCS.DB_PRDT_COLOR_MAP(style_cd · color_cd → color_cd_aft) 적용, 이름 = PRCS.PREP_COLOR_GROUP_MAP(코드 3~5번째 글자)
범위 = 팩의 판매 시즌·전년·차기 RAW·acc_v2 스타일 품번 + 같은 STYLE_CD 로 묶인 이전 시즌 품번(+ --like 로 이름이 닮은 같은 TYPE1 품번).

팩에 붙는 키: pack.internal.style_color
  styles[part_cd] = 품번 정보 + colors[] (컬러별 지역 누적 입고·판매·판매율·첫 판매 주, 판매 창(S/S 3~8월 · F/W 9~2월)별 판매·입고)
  families[style_cd] = 같은 STYLE_CD 품번 목록(첫 판매 순)
  monthly[part_cd][지역] = 월별 판매(컬러 합) — 운영 기간·상품 수명 주기(PLC) 판단용
  groups[이름] = --group 으로 묶은 계열(상품명 글자)의 판매 창별 판매·입고·판매율·컬러 단위 상품 수·컬러당 판매, 진행 중 창은 전년 같은 주 판매
  released_colors[part_cd] = 그 품번 계열(같은 STYLE_CD, --like 포함)에서 한 번이라도 입고된 컬러 계열 목록(지역별)

사용:
  python -X utf8 scripts/style_color_sales.py RUN_28S --like "커브러너,커브 러너,청키러너" --group "Curve Runner=커브"
  python -X utf8 scripts/style_color_sales.py HOB
  python -X utf8 scripts/style_color_sales.py SOX_28S --dry      # 팩에 쓰지 않고 요약만
팩의 다른 키는 건드리지 않는다(build_pack.py 를 다시 돌리지 않음). SELECT 만 실행한다.
"""
import argparse
import collections
import datetime as dt
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
sys.path.insert(0, str(ROOT.parents[1] / "hub"))
import acc_source as AS  # noqa: E402
import fetch_season as FS  # noqa: E402
from labels import color_family  # noqa: E402

REGS = ("KOR", "CHN", "SEA")
SINCE = "2023-06-01"     # 커브러너 계열 첫 판매 2023-12 → 그 앞부터
GROUP_FAMILY = {"GRAY": "grey", "GREY": "grey"}


def _q(xs):
    return ",".join(f"'{x}'" for x in sorted(set(xs)) if re.fullmatch(r"[A-Z0-9]+", str(x)))


def pack_parts(pack):
    st = (pack.get("internal") or {}).get("styles") or {}
    ps = set()
    for k in ("cy_all", "ly_all", "ny_all"):
        ps |= {s["part_cd"] for s in st.get(k) or [] if s.get("part_cd")}
    v2 = (((pack.get("internal") or {}).get("scale") or {}).get("category") or {}).get("acc_v2") or {}
    ps |= {s["part_cd"] for s in v2.get("styles") or [] if s.get("part_cd")}
    return ps


def sql_master(parts, like, type1s):
    lk = " OR ".join(f"b.prdt_nm ILIKE '%{x}%'" for x in like if re.fullmatch(r"[0-9A-Za-z가-힣 ]+", x))
    t1 = _q(type1s) if type1s else ""
    extra = f" OR (({lk}) AND b.type1 IN ({t1}))" if lk and t1 else ""
    return f"""SELECT b.part_cd, b.style_cd, b.sesn, MAX(b.prdt_nm), MAX(b.type1), MAX(b.prdt_kind_nm),
        TO_VARCHAR(MIN(b.sale_dt_1st), 'YYYY-MM-DD'), MAX(b.tag_price), MAX(b.color_cnt)
    FROM FNF.PRCS.DB_PRDT b
    WHERE b.brd_cd = 'M' AND (b.style_cd IN (SELECT style_cd FROM FNF.PRCS.DB_PRDT WHERE brd_cd = 'M' AND part_cd IN ({_q(parts)})){extra})
    GROUP BY 1, 2, 3"""


def sql_weekly(parts, since, until):
    ps = _q(parts)
    main = f"""SELECT a.part_cd, COALESCE(cm.color_cd_aft, a.color_cd) AS color_cd, TO_VARCHAR(a.end_dt, 'YYYY-MM-DD') AS wk,
        SUM(a.ac_stor_qty_kor - COALESCE(a.ac_stor_qty_kor_mkt, 0))                                                   AS kor_stor,
        SUM(a.ac_sale_nml_qty_cns + a.ac_sale_ret_qty_cns)                                                            AS kor_sale,
        SUM(a.ac_stor_qty_chn_local)                                                                                  AS chn_stor,
        SUM(a.ac_sale_nml_qty_chn + a.ac_sale_ret_qty_chn)                                                            AS chn_sale,
        SUM(a.ac_delv_nml_qty_gvl + a.ac_delv_ret_qty_gvl + a.ac_delv_nml_qty_gvl_bb + a.ac_delv_ret_qty_gvl_bb)       AS sea_stor,
        SUM(a.ac_sale_nml_qty_gvl + a.ac_sale_ret_qty_gvl)                                                            AS sea_sale_hmd
    FROM FNF.PRCS.DB_SCS_W a
    JOIN FNF.PRCS.DB_PRDT b ON a.brd_cd = b.brd_cd AND a.sesn = b.sesn AND a.prdt_cd = b.prdt_cd AND a.part_cd = b.part_cd
    LEFT JOIN FNF.PRCS.DB_PRDT_COLOR_MAP cm ON cm.style_cd = b.style_cd AND cm.color_cd = a.color_cd
    WHERE a.brd_cd = 'M' AND a.part_cd IN ({ps}) AND a.end_dt BETWEEN DATE('{since}') AND DATE('{until}')
    GROUP BY 1, 2, 3"""
    gb = f"""SELECT g.part_cd, COALESCE(cm.color_cd_aft, g.color_cd) AS color_cd, TO_VARCHAR(g.end_dt, 'YYYY-MM-DD') AS wk, SUM(g.ac_sale_qty)
    FROM FNF.GLOBAL.GB_SCS_W g
    JOIN FNF.PRCS.DB_PRDT b ON b.brd_cd = 'M' AND b.sesn = g.sesn AND b.prdt_cd = g.prdt_cd AND b.part_cd = g.part_cd
    LEFT JOIN FNF.PRCS.DB_PRDT_COLOR_MAP cm ON cm.style_cd = b.style_cd AND cm.color_cd = g.color_cd
    WHERE g.brd_cd = 'M' AND g.part_cd IN ({ps}) AND g.end_dt BETWEEN DATE('{since}') AND DATE('{until}') AND g.end_dt <= CURRENT_DATE()
    GROUP BY 1, 2, 3"""
    return main, gb


SQL_COLOR_NAMES = "SELECT origin_color_cd, MAX(color_nm_en), MAX(color_group_nm) FROM FNF.PRCS.PREP_COLOR_GROUP_MAP GROUP BY 1"


def windows_between(first, last):
    """판매 창 목록 [(라벨, 시작 전 주, 끝 주)] — S/S 3~8월 · F/W 9~2월 (acc_source.window_weeks 와 같은 규칙)."""
    out = []
    for y in range(first.year - 1, last.year + 1):
        for k in ("S", "F"):
            lab = f"{y % 100:02d}{k}"
            a, b = AS.acc_window(lab)
            if b < first or a > last:
                continue
            pre, end = AS.window_weeks(lab)
            out.append((lab, pre.isoformat(), min(end, last).isoformat(), end > last))
    return out


def _r(v, d=1):
    return None if v is None else round(v, d)


def build(pack, like, since=SINCE, groups=None):
    import sf
    conn = sf.connect()
    parts0 = pack_parts(pack)
    # 이 아이템의 TYPE1 (--like 대상 제한)
    mrows = FS._run(conn, sql_master(parts0, [], []))
    type1s = sorted({r[4] for r in mrows if r[0] in parts0 and r[4]})
    if like:
        mrows = FS._run(conn, sql_master(parts0, like, type1s))
    master = {}
    for p, sc, se, nm, t1_, kind, d1, tag, ncol in mrows:
        master[p] = dict(part_cd=p, style_cd=sc, sesn=se, prdt_nm=nm, type1=t1_, kind=kind, sale_dt_1st=d1,
                         tag_price=float(tag) if tag is not None else None, color_cnt=ncol, in_pack=p in parts0)
    parts = sorted(master)
    until = FS.last_sunday().isoformat()
    main, gb = sql_weekly(parts, since, until)
    M = FS._run(conn, main)
    G = {(p, c, w): float(v or 0) for p, c, w, v in FS._run(conn, gb)}
    names = {c: (en, grp) for c, en, grp in FS._run(conn, SQL_COLOR_NAMES)}
    # 누적 시계열 (part, color) → {wk: [kor_stor, kor_sale, chn_stor, chn_sale, sea_stor, sea_sale]}
    ser = collections.defaultdict(dict)
    f = lambda v: float(v or 0)
    seen = set()
    for p, c, w, ks, kl, cs, cl, ss, sl in M:
        ser[(p, c)][w] = [f(ks), f(kl), f(cs), f(cl), f(ss), f(sl) + G.get((p, c, w), 0.0)]
        seen.add((p, c, w))
    for (p, c, w), v in G.items():      # 동남아 8개국 판매만 있는 주
        if (p, c, w) not in seen:
            ser[(p, c)][w] = [0, 0, 0, 0, 0, v]
    all_wks = sorted({w for d in ser.values() for w in d})
    last_wk = {r: None for r in REGS}
    for d in ser.values():
        for w, v in d.items():
            for i, r in enumerate(REGS):
                if v[2 * i] or v[2 * i + 1]:
                    last_wk[r] = max(last_wk[r] or w, w)
    first_date = dt.date.fromisoformat(all_wks[0]) if all_wks else dt.date.today()
    last_date = dt.date.fromisoformat(all_wks[-1]) if all_wks else dt.date.today()
    wins = windows_between(first_date, last_date)

    def at(d, wk, i):
        """wk 이전(포함) 마지막 값 — 누적이라 마지막 관측치를 쓴다."""
        best = None
        for w in d:
            if w <= wk and (best is None or w > best):
                best = w
        return d[best][i] if best else 0.0

    styles = {}
    monthly = collections.defaultdict(lambda: {r: collections.Counter() for r in REGS})
    for (p, c), d in sorted(ser.items()):
        if p not in master:
            continue
        wks = sorted(d)
        code3 = c[2:5] if len(c) >= 5 else c
        en, grp = names.get(code3, (None, None))
        fam = GROUP_FAMILY.get(str(grp or "").upper(), str(grp).lower()) if grp else color_family(c)
        regs = {}
        for i, r in enumerate(REGS):
            lw = last_wk[r] or wks[-1]
            stor, sale = at(d, lw, 2 * i), at(d, lw, 2 * i + 1)
            fs = next((w for w in wks if d[w][2 * i + 1] > 0), None)
            fi = next((w for w in wks if d[w][2 * i] > 0), None)
            if not (stor or sale):
                continue
            regs[r] = dict(stor=round(stor), sale=round(sale), st=_r(sale / stor * 100) if stor > 0 else None,
                           first_stor_wk=fi, first_sale_wk=fs, asof=lw)
            prev = 0.0
            for w in wks:       # 월별 판매(누적 차이)
                v = d[w][2 * i + 1]
                monthly[p][r][w[:7]] += v - prev
                prev = v
        win = {}
        for lab, pre, end, running in wins:
            row = {}
            for i, r in enumerate(REGS):
                s1, s0 = at(d, end, 2 * i + 1), at(d, pre, 2 * i + 1)
                t1_, t0 = at(d, end, 2 * i), at(d, pre, 2 * i)
                sale, stor_in, opn = s1 - s0, t1_ - t0, t0 - s0
                if abs(sale) < 0.5 and abs(stor_in) < 0.5:
                    continue
                avail = max(opn + stor_in, sale)
                row[r] = dict(sale=round(sale), stor_in=round(stor_in), open=round(opn), st=_r(sale / avail * 100) if avail > 0 else None)
            if row:
                win[lab] = dict(row, running=running) if running else row
        if not regs:
            continue
        s = styles.setdefault(p, dict(master[p], colors=[]))
        s["colors"].append(dict(color_cd=c, name=en, family=fam, regions=regs, windows=win))
    for s in styles.values():
        s["colors"].sort(key=lambda x: -sum(g["sale"] for g in x["regions"].values()))
        s["n_colors_sold"] = len(s["colors"])
    fams = collections.defaultdict(list)
    for p, m in master.items():
        fams[m["style_cd"]].append(p)
    for k in fams:
        fams[k].sort(key=lambda p: (master[p].get("sale_dt_1st") or "9999", p))
    # 품번 계열(같은 STYLE_CD) 안에서 입고된 컬러 계열 — 지역별
    released = {}
    for p in styles:
        sc = master[p]["style_cd"]
        rel = {r: set() for r in REGS}
        for q in fams[sc]:
            for col in (styles.get(q) or {}).get("colors", []):
                for r, g in col["regions"].items():
                    if g.get("stor", 0) > 0:
                        rel[r].add(col["family"])
        released[p] = {r: sorted(v) for r, v in rel.items()}
    mon = {p: {r: {m: round(v) for m, v in sorted(c.items()) if round(v)} for r, c in rr.items()} for p, rr in monthly.items() if p in styles}
    # 상품 계열 묶음(이름 패턴) — 운영 기간·판매 창별 추이·컬러 단위 상품 수 (상품 수명 주기 판단용)
    grp_out = {}
    for gname, pat in (groups or {}).items():
        gp = sorted(p for p, s in styles.items() if pat in str(s.get("prdt_nm")))
        if not gp:
            continue
        gw = {}
        for lab, pre, end, running in wins:
            row = {}
            for i, r in enumerate(REGS):
                sale = stor_in = opn = 0.0
                nsku, nparts = 0, set()
                for (p, c), d in ser.items():
                    if p not in gp:
                        continue
                    s1, s0 = at(d, end, 2 * i + 1), at(d, pre, 2 * i + 1)
                    t1_, t0 = at(d, end, 2 * i), at(d, pre, 2 * i)
                    sale += s1 - s0
                    stor_in += t1_ - t0
                    opn += t0 - s0
                    if s1 - s0 >= 1:
                        nsku += 1
                        nparts.add(p)
                if abs(sale) < 0.5 and abs(stor_in) < 0.5:
                    continue
                avail = max(opn + stor_in, sale)
                row[r] = dict(sale=round(sale), stor_in=round(stor_in), open=round(opn), st=_r(sale / avail * 100) if avail > 0 else None,
                              n_sku=nsku, n_parts=len(nparts), per_sku=round(sale / nsku) if nsku else None)
            if running:      # 진행 중 창: 한 해 전 같은 주까지의 판매도 함께
                y_pre = (dt.date.fromisoformat(pre) - dt.timedelta(weeks=52)).isoformat()
                y_end = (dt.date.fromisoformat(end) - dt.timedelta(weeks=52)).isoformat()
                for i, r in enumerate(REGS):
                    ly = sum(at(d, y_end, 2 * i + 1) - at(d, y_pre, 2 * i + 1) for (p, c), d in ser.items() if p in gp)
                    if r in row:
                        row[r]["ly_same_weeks_sale"] = round(ly)
                row["running"] = dict(to=end, ly_to=y_end)
            if row:
                gw[lab] = row
        gm = {r: collections.Counter() for r in REGS}
        for p in gp:
            for r in REGS:
                for m, v in (mon.get(p) or {}).get(r, {}).items():
                    gm[r][m] += v
        first = min((styles[p].get("sale_dt_1st") or "9999") for p in gp)
        grp_out[gname] = dict(pattern=pat, parts=gp, first_sale=first, n_parts=len(gp),
                              parts_by_first=[dict(part_cd=p, prdt_nm=styles[p]["prdt_nm"], sesn=styles[p]["sesn"], first_sale=styles[p].get("sale_dt_1st"),
                                                   n_colors=styles[p]["n_colors_sold"]) for p in sorted(gp, key=lambda p: styles[p].get("sale_dt_1st") or "9999")],
                              windows=gw, monthly={r: dict(sorted(c.items())) for r, c in gm.items()})
    meta = dict(built_at=dt.datetime.now().strftime("%Y-%m-%d %H:%M"), since=since, asof=last_wk,
                parts_in_pack=len(parts0 & set(styles)), parts_total=len(styles), like=like,
                windows=[dict(label=a, pre=b, end=c, running=d) for a, b, c, d in wins],
                rule=("한국 입고 = ac_stor_qty_kor − mkt, 판매 = cns / 중국 입고 = ac_stor_qty_chn_local, 판매 = chn / "
                      "동남아 등 입고 = 출고(gvl + bb), 판매 = HMD(gvl) + GB_SCS_W 8개국 — Style Description 카드(mlb_style_card_pipeline.py ACC_KOR_CN_SQL·ACC_SEA_SQL)와 같은 열. "
                      "컬러 = DB_PRDT_COLOR_MAP color_cd_aft, 이름 = PREP_COLOR_GROUP_MAP. 판매 창 판매율 = 창 판매 ÷ (창 시작 남은 수량 + 창 안 입고)."),
                sql_source="style_color_sales.py (DB_SCS_W · GB_SCS_W · DB_PRDT · DB_PRDT_COLOR_MAP · PREP_COLOR_GROUP_MAP, SELECT 만)")
    return dict(meta=meta, styles=styles, families={k: v for k, v in fams.items() if any(p in styles for p in v)},
                monthly=mon, released_colors=released, groups=grp_out)


def summary(sc, only=None):
    for p, s in sc["styles"].items():
        if only and p not in only:
            continue
        print(f"{p} {s['style_cd']} {s['sesn']} {s['prdt_nm']} 첫판매 {s['sale_dt_1st']} 컬러 {s['n_colors_sold']}")
        for c in s["colors"]:
            rg = " · ".join(f"{r} {g['sale']}/{g['stor']}({g['st']}%)" for r, g in c["regions"].items())
            print(f"   {c['color_cd']:6} {c['family']:7} {str(c['name'])[:22]:22} {rg}")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("stem")
    ap.add_argument("--like", default="", help="이름이 닮은 같은 TYPE1 품번도 포함(쉼표)")
    ap.add_argument("--group", action="append", default=[], help="계열 묶음 '이름=상품명 글자' (여러 번)")
    ap.add_argument("--dry", action="store_true")
    a = ap.parse_args()
    pf = (__import__("pathlib").Path(__import__("os").environ["NE_PACKS"]) if __import__("os").environ.get("NE_PACKS") else ROOT / "packs") / f"{a.stem}.json"
    pack = json.loads(pf.read_text(encoding="utf-8"))
    like = [x.strip() for x in a.like.split(",") if x.strip()]
    groups = dict(g.split("=", 1) for g in a.group if "=" in g)
    sc = build(pack, like, groups=groups)
    summary(sc)
    for gn, g in sc["groups"].items():
        print(f"== {gn}: 품번 {g['n_parts']} · 첫 판매 {g['first_sale']}")
        for w, row in g["windows"].items():
            print("  ", w, " | ".join(f"{r} 판매 {v['sale']} 입고 {v['stor_in']} 이월 {v['open']} 판매율 {v['st']}% 컬러상품 {v['n_sku']} 컬러당 {v['per_sku']}" + (f" 전년같은주 {v['ly_same_weeks_sale']}" if 'ly_same_weeks_sale' in v else "") for r, v in row.items() if r in REGS))
    print(f"[{a.stem}] 품번 {sc['meta']['parts_total']}(팩 품번 {sc['meta']['parts_in_pack']}) · 계열 {len(sc['families'])} · 기준 주 {sc['meta']['asof']}")
    if a.dry:
        return
    pack = json.loads(pf.read_text(encoding="utf-8"))      # 쓰기 직전 다시 읽기(다른 작업이 붙인 키 보존)
    pack.setdefault("internal", {})["style_color"] = sc
    pf.write_text(json.dumps(pack, ensure_ascii=False, indent=1, default=str), encoding="utf-8")
    print(f"  → {pf.name} internal.style_color 저장")


if __name__ == "__main__":
    main()

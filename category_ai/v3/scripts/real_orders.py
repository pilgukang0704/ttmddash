"""R12 — 실제 발주(기획량)와 네이버 검색량을 팩에 넣는다.

발주: PREP_PRDT_PLAN 은 엑셀 기반 수기 라벨링 자료라 라벨·이미지·가격 참고만 한다.
      실제 발주는 HTML_Dashboard(mlb_style_card_pipeline.py)와 같은 SQL:
        한국 = prcs.db_scs_w 누적오더(ac_ord_qty_kor − ac_ord_qty_kor_mkt, 면세 마켓 제외) — 기준주(지난 일요일) 값
        중국 = prcs.dw_ord × dw_ord_scs PO 수량, po_cntry='5'
        동남아 등 = 같은 PO, po_cntry IN ('8','Z')   (모두 apv_stat_pr IN ('C','P'), po_cust_cntry != 'M')
네이버: PRCS.DB_SRCH_KWD_NAVER_W(주간, pc+mo). MKT.MST_KWD_NAVER_SRCH_W 는 2024-05-13 에서 멈춘 옛 표.
      아이템 관련 상위 키워드만, 키워드별로 본다(사용자 지시 2026-12-03 — 합치거나 네이버 전체로 나누지 않는다).

사용: python -X utf8 scripts/real_orders.py TR_28S SWT_28S DJ TR SWT   (팩 json 갱신 → 이어서 scale.py 로 augment)
Snowflake 는 SELECT 만.
"""
import datetime as dt
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import acc_source as AS  # noqa: E402  (ACC 카테고리 → PREP 품번 목록)

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent

CODES = {"SWT": ["KC", "KP"]}
NAVER_KW_OLD = {"TR": ["트레이닝집업", "트레이닝자켓", "트랙탑", "트랙자켓", "져지", "저지"],
            "SWT": ["니트", "가디건", "니트가디건", "카디건", "반팔니트", "스웨터"],
            "DJ": ["패딩", "다운점퍼", "다운자켓", "숏패딩", "롱패딩", "경량패딩", "패딩점퍼", "구스다운"]}


def ord_week(today=None):
    """지난 일요일(이번 주는 아직 진행 중이라 쓰지 않는다)."""
    t = today or dt.date.today()
    d = t - dt.timedelta(days=(t.weekday() + 1) % 7)
    return d - dt.timedelta(days=7) if d == t else d


def _q(conn, sql, args=()):
    assert sql.lstrip().upper().startswith(("SELECT", "WITH"))
    cur = conn.cursor()
    cur.execute(sql, args)
    return cur.fetchall()


def fetch_orders(conn, sesn, codes, wk, parts_list=None, carry=None, cut=None):
    """의류 = 시즌(sesn)·품목(codes) 으로 고른다. ACC 는 시즌이 26N 처럼 연중이라 PREP 에서 뽑은 품번 목록(parts_list)으로 고른다."""
    if parts_list is not None:
        ph = ",".join(["%s"] * len(parts_list))
        sel, selp = f"b.part_cd IN ({ph})", tuple(parts_list)
        kor_args, po_args = (*selp, wk.isoformat(), (cut or wk).isoformat()), selp
        parts = [(p,) for p in parts_list]
    else:
        ph = ",".join(["%s"] * len(codes))
        sel, selp = f"b.sesn=%s AND b.item IN ({ph})", (sesn, *codes)
        kor_args, po_args = (*selp, wk.isoformat()), selp
        parts = None
    if parts_list is not None:
        # ACC: KOR 은 기준주 누적 − (이월 스타일만) 컷 주 누적, PO 는 (이월 스타일만) 승인일이 컷 이후인 것만. 새 스타일은 전부 센다.
        kor = _q(conn, f"""SELECT a.part_cd, SUM(CASE WHEN a.end_dt = DATE(%s) THEN a.ac_ord_qty_kor - COALESCE(a.ac_ord_qty_kor_mkt, 0) END),
                  SUM(CASE WHEN a.end_dt = DATE(%s) THEN a.ac_ord_qty_kor - COALESCE(a.ac_ord_qty_kor_mkt, 0) END)
            FROM prcs.db_scs_w a JOIN prcs.db_prdt b ON a.brd_cd=b.brd_cd AND a.sesn=b.sesn AND a.prdt_cd=b.prdt_cd AND a.part_cd=b.part_cd
            WHERE a.brd_cd='M' AND {sel} AND a.end_dt IN (DATE(%s), DATE(%s)) GROUP BY 1""", (wk.isoformat(), (cut or wk).isoformat(), *selp, wk.isoformat(), (cut or wk).isoformat()))
        po = _q(conn, f"""SELECT a.part_cd, SUM(CASE WHEN a.po_cntry='5' THEN c.qty END), SUM(CASE WHEN a.po_cntry IN ('8','Z') THEN c.qty END),
                  SUM(CASE WHEN a.po_cntry='5' AND COALESCE(a.apv_dt, a.po_send_dt) > DATE(%s) THEN c.qty END),
                  SUM(CASE WHEN a.po_cntry IN ('8','Z') AND COALESCE(a.apv_dt, a.po_send_dt) > DATE(%s) THEN c.qty END)
            FROM prcs.dw_ord a JOIN prcs.dw_ord_scs c ON a.prdt_cd=c.prdt_cd AND a.po_no=c.po_no
            JOIN prcs.db_prdt b ON a.brd_cd=b.brd_cd AND a.sesn=b.sesn AND a.prdt_cd=b.prdt_cd AND a.part_cd=b.part_cd
            WHERE a.brd_cd='M' AND a.apv_stat_pr IN ('C','P') AND a.po_cust_cntry != 'M' AND {sel} GROUP BY 1""", ((cut or wk).isoformat(), (cut or wk).isoformat(), *selp))
        carry = carry or set()
        out = {p: dict(kor=0.0, chn=0.0, sea=0.0, all_kor=0.0, all_chn=0.0, all_sea=0.0, carry=p in carry) for p in parts_list}
        for p, k, kc in kor:
            o = out[p]
            o["all_kor"] = float(k or 0)
            o["kor"] = float(k or 0) - (float(kc or 0) if p in carry else 0.0)
        for p, c, sv, cn, sn in po:
            o = out[p]
            o["all_chn"], o["all_sea"] = float(c or 0), float(sv or 0)
            o["chn"], o["sea"] = (float(cn or 0), float(sn or 0)) if p in carry else (float(c or 0), float(sv or 0))
        return out
    kor = _q(conn, f"""SELECT a.part_cd, SUM(a.ac_ord_qty_kor) - SUM(COALESCE(a.ac_ord_qty_kor_mkt, 0))
        FROM prcs.db_scs_w a JOIN prcs.db_prdt b ON a.brd_cd=b.brd_cd AND a.sesn=b.sesn AND a.prdt_cd=b.prdt_cd AND a.part_cd=b.part_cd
        WHERE a.brd_cd='M' AND {sel} AND a.end_dt = DATE(%s) GROUP BY 1""", kor_args)
    po = _q(conn, f"""SELECT a.part_cd, SUM(CASE WHEN a.po_cntry='5' THEN c.qty END), SUM(CASE WHEN a.po_cntry IN ('8','Z') THEN c.qty END)
        FROM prcs.dw_ord a JOIN prcs.dw_ord_scs c ON a.prdt_cd=c.prdt_cd AND a.po_no=c.po_no
        JOIN prcs.db_prdt b ON a.brd_cd=b.brd_cd AND a.sesn=b.sesn AND a.prdt_cd=b.prdt_cd AND a.part_cd=b.part_cd
        WHERE a.brd_cd='M' AND a.apv_stat_pr IN ('C','P') AND a.po_cust_cntry != 'M' AND {sel} GROUP BY 1""", po_args)
    if parts is None:
        parts = _q(conn, f"SELECT DISTINCT part_cd FROM prcs.db_prdt WHERE brd_cd='M' AND sesn=%s AND item IN ({ph})", (sesn, *codes))
    out = {p: dict(kor=0.0, chn=0.0, sea=0.0) for (p,) in parts}
    for p, k in kor:
        out.setdefault(p, dict(kor=0.0, chn=0.0, sea=0.0))["kor"] = float(k or 0)
    for p, c, s in po:
        o = out.setdefault(p, dict(kor=0.0, chn=0.0, sea=0.0))
        o["chn"], o["sea"] = float(c or 0), float(s or 0)
    return out


def _season_window(sales, cy_wk):
    y = 2000 + int(sales[:2])
    if sales[2] == "S":
        a, b = dt.date(y, 3, 1), dt.date(y, 8, 31)
    else:
        a, b = dt.date(y, 9, 1), dt.date(y + 1, 2, 28)
    b = min(b, cy_wk)
    return a, b


NAVER_LIKE = {"MT": ["%맨투맨%", "%스웨트셔츠%"], "PT": ["%트랙팬츠%", "%조거팬츠%", "%트레이닝팬츠%", "%츄리닝바지%"], "WJ": ["%바람막이%", "%윈드브레이커%", "%아노락%"], "JP": ["%바시티%", "%봄버%", "%블루종%", "%점퍼%"], "DP": ["%청바지%", "%데님팬츠%", "%와이드데님%"],
              "TR": ["%트레이닝%", "%트랙%", "%져지%", "%저지%"],
              "SWT": ["%니트%", "%가디건%", "%카디건%", "%스웨터%"],
              "DJ": ["%패딩%", "%다운%"],
              "TS": ["%티셔츠%", "%반팔티%", "%긴팔티%", "%반팔%", "%긴팔%"],
              "WP": ["%와이드팬츠%", "%카고팬츠%", "%나일론팬츠%", "%파라슈트팬츠%", "%우븐팬츠%", "%트랙팬츠%", "%바지%"],
              "HD": ["%후드티%", "%후디%", "%후드%"],
              "UBC": ["%볼캡%", "%야구모자%", "%캡모자%", "%언스트럭쳐%"],
              "SM": ["%반바지%", "%카고반바지%", "%버뮤다%", "%쇼츠%", "%숏팬츠%"],
              "SP": ["%트레이닝반바지%", "%츄리닝반바지%", "%스웨트쇼츠%", "%반바지%", "%쇼츠%"],
              "PQ": ["%카라티%", "%피케티%", "%폴로티%", "%카라티셔츠%", "%pk티%"],
              "OP": ["%원피스%", "%드레스%"],
              "SK": ["%스커트%", "%치마%"],
              "TO": ["%나시%", "%슬리브리스%", "%민소매%", "%탱크탑%"],
              "DR": ["%데님셔츠%", "%청남방%", "%청셔츠%", "%데님남방%"],
              "WS": ["%셔츠%", "%남방%", "%셔켓%", "%셔캣%"],
              "DS": ["%데님스커트%", "%청치마%", "%청스커트%", "%진스커트%"],
              "DV": ["%패딩조끼%", "%패딩베스트%", "%다운베스트%", "%경량조끼%", "%경량패딩조끼%"],
              "PD": ["%패딩점퍼%", "%패딩자켓%", "%숏패딩%", "%경량패딩%", "%커브패딩%"],
              "FD": ["%플리스%", "%후리스%", "%뽀글이%", "%페이크퍼%", "%양털자켓%"],
              "DK": ["%데님자켓%", "%청자켓%", "%데님재킷%", "%트러커자켓%"],
              "RS": ["%반팔맨투맨%", "%반팔스웨트%", "%반팔스웨트셔츠%"]}
NAVER_TOP = 8
NAVER_EXCL = {"MT": ["아기", "키즈", "유아", "원피스"], "PT": ["아기", "키즈", "유아", "반바지"], "WJ": ["아기", "키즈", "유아"], "JP": ["아기", "키즈", "유아", "패딩", "다운"], "DP": ["아기", "키즈", "유아", "반바지", "스커트", "자켓"],
              "TR": ["바지", "팬츠", "세트", "셋업", "쇼츠", "조거", "트레이닝복", "홈트"], "SWT": ["조끼", "베스트", "원피스", "스커트", "팬츠"], "DJ": ["조끼", "베스트", "바지", "팬츠", "부츠", "신발"],
              "TS": ["원피스", "바지", "팬츠", "셔츠원피스", "남방", "니트", "가디건", "패딩", "잠옷", "파자마", "수영", "래쉬가드", "아기", "키즈", "유아"],
              "WP": ["반바지", "청바지", "데님", "잠옷", "레깅스", "트레이닝", "츄리닝", "아기", "키즈", "유아", "슬랙스"],
              "HD": ["집업", "패딩", "자켓", "원피스", "아기", "키즈", "유아", "조끼"],
              "UBC": ["아기", "키즈", "유아"],
              "SM": ["아기", "키즈", "유아", "데님", "청바지", "수영", "래쉬가드", "레깅스", "트레이닝", "츄리닝", "스웨트"],
              "SP": ["아기", "키즈", "유아", "데님", "청바지", "수영", "래쉬가드", "레깅스", "카고", "나일론"],
              "PQ": ["아기", "키즈", "유아", "니트", "원피스", "골프"],
              "OP": ["아기", "키즈", "유아", "잠옷", "파자마", "수영", "웨딩", "하객", "드레스룸", "드레스셔츠", "투피스"],
              "SK": ["아기", "키즈", "유아", "데님", "청치마", "청스커트", "진스커트", "골프", "테니스", "수영", "원피스", "레깅스"],
              "TO": ["아기", "키즈", "유아", "원피스", "브라", "런닝", "속옷", "니트", "조끼", "패딩", "가디건"],
              "DR": ["아기", "키즈", "유아", "원피스", "자켓", "재킷"],
              "WS": ["아기", "키즈", "유아", "데님", "청", "폴로", "원피스", "티셔츠", "드레스셔츠", "와이셔츠", "블라우스", "잠옷", "파자마", "골프", "스웨트셔츠"],
              "DS": ["아기", "키즈", "유아", "원피스", "팬츠", "바지"],
              "DV": ["아기", "키즈", "유아", "강아지", "니트", "플리스", "후리스"],
              "PD": ["아기", "키즈", "유아", "강아지", "조끼", "베스트", "바지", "팬츠", "부츠", "신발", "롱패딩"],
              "FD": ["아기", "키즈", "유아", "강아지", "조끼", "베스트", "바지", "팬츠", "담요", "슬리퍼", "잠옷", "파자마", "니트"],
              "DK": ["아기", "키즈", "유아", "셔츠", "남방", "바지", "팬츠", "스커트"],
              "RS": ["아기", "키즈", "유아", "긴팔", "후드"]}


def fetch_naver(conn, item, sales, cy_wk):
    """아이템 관련 키워드(이름에 아이템 단어가 들어간 것) 중 판매 시즌 검색량 상위 NAVER_TOP 개 — 키워드별로만 본다(합치거나 전체로 나누지 않음)."""
    likes = NAVER_LIKE.get(item) or []
    if not likes:
        return None
    a, b = _season_window(sales, cy_wk)
    la, lb = a - dt.timedelta(days=364), b - dt.timedelta(days=364)
    r4a, r4b = cy_wk - dt.timedelta(days=27), cy_wk
    l4a, l4b = r4a - dt.timedelta(days=364), r4b - dt.timedelta(days=364)
    win = lambda x, y: f"SUM(CASE WHEN END_DT BETWEEN '{x.isoformat()}' AND '{y.isoformat()}' THEN SRCH_CNT END)"
    cond = " OR ".join(["KWD LIKE %s"] * len(likes))
    ex = NAVER_EXCL.get(item) or []
    if ex:
        cond = f"({cond}) AND " + " AND ".join(["KWD NOT LIKE %s"] * len(ex))
    rows = _q(conn, f"""SELECT KWD, {win(a, b)} c, {win(la, lb)} l, {win(r4a, r4b)} c4, {win(l4a, l4b)} l4, TO_VARCHAR(MAX(END_DT))
        FROM FNF.PRCS.DB_SRCH_KWD_NAVER_W WHERE ({cond}) GROUP BY 1 HAVING c > 0 ORDER BY c DESC LIMIT {NAVER_TOP}""", tuple(likes) + tuple(f"%{x}%" for x in ex))
    pct = lambda c, l: round((c / l - 1) * 100, 1) if c and l else None
    kw = [dict(kwd=k, cy=float(c or 0), ly=float(l or 0), yoy=pct(c, l), r4_cy=float(c4 or 0), r4_ly=float(l4 or 0), r4_yoy=pct(c4, l4)) for k, c, l, c4, l4, _ in rows]
    return dict(table="PRCS.DB_SRCH_KWD_NAVER_W", rule=f"키워드 이름에 {'·'.join(x.strip('%') for x in likes)} 가 들어간 키워드({'·'.join(ex)} 제외) 중 판매 시즌 검색량 상위 {NAVER_TOP}개, 키워드별 전년 같은 주 대비",
                max_week=max((r[5] for r in rows), default=None),
                window=dict(cy=[a.isoformat(), b.isoformat()], ly=[la.isoformat(), lb.isoformat()], recent4=[r4a.isoformat(), r4b.isoformat()]),
                top=kw)


def apply_to_pack(pack, conn, today=None):
    m = pack["meta"]
    item, se = m["item"], m["seasons"]
    codes = CODES.get(item, [item])
    wk = ord_week(today)
    if AS.is_acc(item):                              # ACC: 기준 구성 시즌 PREP 의 이 카테고리 품번으로 발주를 모은다
        pl = AS.prep_parts(conn, item, se["base"])
        carry = AS.carry_parts(conn, pl, se["base"])
        cut = AS.order_cut_week(se["base"])
        orders = fetch_orders(conn, se["base"], codes, wk, pl, carry, cut)
    else:
        orders = fetch_orders(conn, se["base"], codes, wk)
    ny = pack["internal"]["styles"]["ny_all"]
    have = {s["part_cd"] for s in ny}
    for s in ny:
        o = orders.get(s["part_cd"]) or dict(kor=0.0, chn=0.0, sea=0.0)
        for k, src in (("ord_kor", "kor"), ("ord_chn", "chn"), ("ord_gvl", "sea")):
            if "prep_" + k not in s:
                s["prep_" + k] = s.get(k)
            s[k] = o[src]
    acc_info = None
    if AS.is_acc(item):
        at = {k: sum(o.get("all_" + k, 0) for o in orders.values()) for k in ("kor", "chn", "sea")}
        ct = {k: sum(o.get("all_" + k, 0) for o in orders.values() if o["carry"]) for k in ("kor", "chn", "sea")}
        acc_info = dict(cut_week=cut.isoformat(), carry_parts=sorted(carry), totals_cumulative=at, carry_cumulative=ct,
                        carry_share_pct=round(100 * sum(ct.values()) / sum(at.values()), 1) if sum(at.values()) else None)
    extra = sorted(p for p, o in orders.items() if p not in have and (o["kor"] + o["chn"] + o["sea"]) > 0)
    se["order_src"] = dict(kind="HTML_Dashboard SQL", week=wk.isoformat(),
                           sql="한국 db_scs_w 누적오더(ac_ord_qty_kor − ac_ord_qty_kor_mkt) · 중국 dw_ord PO po_cntry='5' · 동남아 등 dw_ord PO po_cntry IN ('8','Z')",
                           totals=dict(kor=sum(s["ord_kor"] for s in ny), chn=sum(s["ord_chn"] for s in ny), sea=sum(s["ord_gvl"] for s in ny)),
                           prep_totals=dict(kor=sum(s.get("prep_ord_kor") or 0 for s in ny), chn=sum(s.get("prep_ord_chn") or 0 for s in ny), sea=sum(s.get("prep_ord_gvl") or 0 for s in ny)),
                           not_in_raw=extra)
    if acc_info:
        se["order_src"].update(acc_info)
        se["order_src"]["rule"] = (f"ACC 연중 스타일은 발주가 품번 단위로 해마다 쌓여 있어서, 이월 스타일({len(acc_info['carry_parts'])}개)은 바로 앞 같은 계절 창이 끝난 주({acc_info['cut_week']}) 이후에 낸 발주만 센다. "
                                   "한국 = 기준주 누적 발주 − 그 주 누적 발주, 중국·동남아 = 승인일이 그 날짜 이후인 발주서만. 새 스타일은 전부 센다")
    nv = fetch_naver(conn, item, se["sales"], dt.date.fromisoformat(m["sales_week"]))
    if nv:
        pack["naver_kwd"] = nv
    lim = m.setdefault("limits", [])
    m["limits"] = [x for x in lim if "MST_KWD_NAVER_SRCH_W" not in str(x) and "DB_SRCH_KWD_NAVER_W" not in str(x) and not str(x).startswith(("네이버 검색량 =", "ACC 발주 ="))]
    if nv:
        m["limits"].append(f"네이버 검색량 = 네이버 주간 검색량 자료({nv['window']['cy'][0]}~{nv['window']['cy'][1]}) — {nv['rule']}. 키워드를 합치지 않는다")
    if acc_info:
        o = se["order_src"]
        m["limits"].append(f"ACC 발주 = {o['rule']}(앞 같은 계절 창 마감 {o['cut_week']}). " +
                           (f"이월 스타일 {len(o['carry_parts'])}개의 누적 발주 합은 {sum(o['carry_cumulative'].values()):,.0f}pcs로 전체 누적 발주의 {o['carry_share_pct']}%였음"
                            if o['carry_parts'] and o.get('carry_share_pct') is not None else "이월 스타일 없음"))
    return se["order_src"]


def main(stems):
    sys.path.insert(0, str(ROOT.parents[1] / "hub"))   # Total_Merchandising_Dashboard/hub/sf.py
    import sf  # noqa
    conn = sf.connect()
    try:
        for stem in stems:
            f = ROOT / f"packs/{stem}.json"
            pack = json.loads(f.read_text(encoding="utf-8"))
            o = apply_to_pack(pack, conn)
            f.write_text(json.dumps(pack, ensure_ascii=False, default=str, indent=1), encoding="utf-8")
            t, p = o["totals"], o["prep_totals"]
            nv = pack.get("naver_kwd") or {}
            print(f"[{stem}] 발주({o['week']}) 한국 {t['kor']:,.0f} · 중국 {t['chn']:,.0f} · 동남아 {t['sea']:,.0f} = {sum(t.values()):,.0f}  (PREP {sum(p.values()):,.0f}) · RAW 밖 발주 품번 {o['not_in_raw']}")
            print("   네이버 상위: " + " · ".join(f"{x['kwd']} {x['cy']:,.0f}({x['yoy']}%)" for x in nv.get("top") or []))
    finally:
        conn.close()


if __name__ == "__main__":
    main(sys.argv[1:])

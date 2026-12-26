"""ACC v2(12/7 사용자 승인) — 기간 판매율 · 재고 주수 · 호조/부진 · 다음 시즌 물량 v2 · Premium 레퍼런스 · 이슈 상품.

기존 이니셜 오더 기준(scale.acc_attach → internal.scale.category.acc, scale.py --alloc)은 그대로 두고, 새 키에만 덧붙인다.
  pack.internal.scale.category.acc_v2   기간 판매율·재고 주수·분류(스타일/칸/라이프스타일)·목표 재고 주수·물량 v2(alloc)
  pack.market.premium_ref               V_BRAND_PRODUCT Oldmoney 같은 ITEM_CODE 상품(브랜드별 골고루)
  pack.market.issue                     무신사 랭킹 급상승 · 인스타 반응 상위 · 티몰 브랜드 급성장(팩에 있으면) · RedNote(없으면 '없음')

계산(쉬운 말):
  기간 = 판매 창(S/S 3~8월, F/W 9~2월). 진행 중 시즌은 지금(지난 일요일)까지. 동남아 등은 자료가 1주 늦어 한 주 앞까지.
  창 시작 재고(이월 재고) = 창 직전 주 누적 입고 − 누적 판매, 기간 입고 = 창 끝 주 누적 입고 − 창 직전 주 누적 입고, 기간 판매 = 같은 방식.
  이월 판매(추정) = 기간 판매 × 이월 재고 ÷ (이월 재고 + 기간 입고)  — 팔린 몫을 이월 재고와 새 입고가 비율대로 나눠 가졌다고 본다.
  기간 판매율 = (기간 판매 − 이월 판매) ÷ 기간 입고  (= 기간 판매 ÷ (이월 재고 + 기간 입고))
  재고 주수 = 끝 주 재고 ÷ 최근 4주 평균 판매(스타일 × 지역)
  호조 = 기간 판매율 ≥ 가운데값 그리고 재고 주수 < 가운데값, 부진 = 판매율 < 가운데값 그리고 재고 주수 > 가운데값, 그 밖 보통
       (가운데값 = 같은 카테고리·같은 지역 스타일들의 가운데값)
  품절 손실 = 창 안 각 주에서 '직전 주 재고 < 직전 4주 평균 판매'(재고 주수 1 미만)이면 (직전 4주 평균 − 그 주 판매)만큼을 놓친 판매로 본다
  칸 물량 v2 = 기간 판매 예상 + 목표 기말 재고
      기간 판매 예상 = 판매 시즌 기간 판매(호조 칸은 + 품절 손실) (진행 중 시즌은 ÷ 전년 같은 주 진도)
      목표 기말 재고 = 목표 재고 주수 × 시즌 말 4주 평균 판매
      목표 재고 주수 = plan/acc_groups.json v2_params.target_woc[그룹] (null 이면 전년 같은 카테고리 스타일들의 시즌 말 재고 주수 가운데값, 지역별)
  모델 수 n(판매 시즌) → m(기획): m < n 이면 보통·부진 칸은 판매 상위 m개 몫만, 호조 칸은 줄이지 않음.
      m > n 이면 늘린 모델 × 모델당 물량(호조 칸 = 그 칸 모델당, 그 밖 = 같은 라이프스타일 칸 모델당의 가운데값). 새 칸 = m × 같은 라이프스타일 칸 모델당 가운데값.

사용:
  python -X utf8 scripts/acc_v2_attach.py RUN_28S HOB SOX_28S          # 캐시 있으면 캐시, 없으면 Snowflake
  python -X utf8 scripts/acc_v2_attach.py HOB --refresh                # 원자료 다시 받기
  python -X utf8 scripts/acc_v2_attach.py HOB --no-market              # acc_v2 만(premium_ref·issue 건너뜀)
  python -X utf8 scripts/scale.py --alloc-v2 HOB [--save]              # 물량 v2 표 보기(--save 면 acc_v2.alloc 만 다시 씀)
  python -X utf8 scripts/acc_v2_attach.py --dec HOB                     # 결정 선택지별 v2 물량(effect 문장 숫자 확인)
"""
import datetime as dt
import json
import math
import os
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
sys.path.insert(0, str(ROOT.parents[1] / "hub"))
import acc_source as AS  # noqa: E402
import fetch_season as FS  # noqa: E402

REGS = ("KOR", "CHN", "SEA")
REG_KO = {"KOR": "한국", "CHN": "중국", "SEA": "동남아 등"}
CLS = ("호조", "보통", "부진")


def _r(v, d=1):
    return None if v is None or (isinstance(v, float) and (math.isnan(v) or math.isinf(v))) else round(v, d)


def _med(xs):
    xs = sorted(xs)
    n = len(xs)
    if not n:
        return None
    return xs[n // 2] if n % 2 else (xs[n // 2 - 1] + xs[n // 2]) / 2


def _d(s):
    return dt.date.fromisoformat(s) if isinstance(s, str) else s


# ═══ 원자료 읽기 ═══════════════════════════════════════════════════════
class Series:
    def __init__(self, cache):
        self.c = cache
        self.idx = {w: i for i, w in enumerate(cache["weeks"])}

    def v(self, part, reg, key, date):
        """그 주 값. 그 주 줄이 없으면(출시 전 등) 0."""
        i = self.idx.get(_d(date).isoformat())
        R = (self.c["rows"].get(part) or {}).get(reg)
        if i is None or not R:
            return 0.0
        return float(R[key][i] or 0)

    def stock(self, part, reg, date):
        return max(0.0, self.v(part, reg, "stock", date))


def window_dates(meta, which, reg):
    """(직전 주, 끝 주). 동남아 등은 진행 중 시즌이면 둘 다 한 주 앞(기존 acc_source._date_args 와 같은 규칙)."""
    pre, end = _d(meta[f"{which}_pre"]), _d(meta[f"{which}_end"])
    if which == "cy" and reg == "SEA" and meta.get("sea_lag_weeks"):
        lag = dt.timedelta(weeks=meta["sea_lag_weeks"])
        pre, end = pre - lag, end - lag
    return pre, end


# 12/26 이월 재고 새 정의(agent/R119_ACC_CARRYOVER.md) — 환경 변수 NE_ACC_CARRY=season 일 때만 켜진다. 기본은 지금 정의.
#   품번 시즌 해(DB_PRDT)가 판매 시즌 해와 같고 PREP_PRDT_PLAN 에 처음 오른 시즌이 판매 시즌인 품번은, 창 전에 받은 입고를 이월 재고가 아니라 그 시즌 입고로 본다.
#   기간 판매는 그대로 판매 창 안 판매만 센다(12/22 결정 유지). PREP 시즌 표 = cache/acc_prep_sesn.json(없는 품번이 있으면 멈춤).
CARRY_SEASON = os.environ.get("NE_ACC_CARRY") == "season"
_PREP = None


def season_part(part, sesn, sales):
    global _PREP
    if not CARRY_SEASON:
        return False
    if _PREP is None:
        _PREP = json.loads((ROOT / "cache/acc_prep_sesn.json").read_text(encoding="utf-8"))["sesn"]
    a, b = FS_norm(sesn), FS_norm(sales)
    if not a or a[:2] != b[:2]:
        return False
    if part not in _PREP:
        raise SystemExit(f"{part}: cache/acc_prep_sesn.json 에 PREP 시즌이 없음 — 표를 다시 받아야 함")
    ss = sorted((x for x in _PREP[part] if len(x) == 3 and x[:2].isdigit() and x[2] in "SF"), key=lambda x: (x[:2], x[2] == "F"))
    return bool(ss) and ss[0] == b


def style_metrics(S, part, reg, pre, end, now=None, own=False):
    W = dt.timedelta(weeks=1)
    # 12/7: 판매 시즌 자기 품번(SESN = 판매 시즌)은 창 전에 들어온 입고·판매도 그 시즌 몫 → 이월 재고 0, 입고·판매는 첫 입고부터 창 끝까지.
    #       이월 재고는 이전 시즌 품번(N·전 시즌)만 — 창 시작 전 재고를 이월로 본다.
    # 창 시작 재고(이월 재고) = 창 직전 주 누적 입고 − 누적 판매(입고·판매와 같은 장부로 맞춤, 기존 팩 판매율 분모와 같은 정의).
    # 실제 재고 열(한국 STOCK_QTY·동남아 GB)은 재고 주수·품절 판단에만 쓴다 — 동남아는 출고일과 유통사 입고일이 달라 섞으면 어긋남(12/7 HOB 3ABQBQ16N 확인)
    if own:
        opn, stor, sale = 0.0, S.v(part, reg, "stor", end), S.v(part, reg, "sale", end)
    else:
        opn = max(0.0, S.v(part, reg, "stor", pre) - S.v(part, reg, "sale", pre))
        stor = S.v(part, reg, "stor", end) - S.v(part, reg, "stor", pre)
        sale = S.v(part, reg, "sale", end) - S.v(part, reg, "sale", pre)
        if CARRY_SEASON and opn > 0:
            _m = S.c["meta"]
            _s = _m["sales"] if pre >= _d(_m["cy_pre"]) - dt.timedelta(weeks=1) else _m["ly"]
            if season_part(part, (_m.get("sesn") or {}).get(part), _s):   # 새 정의: 창 전 첫 입고 = 그 시즌 입고(판매율 분모는 같음)
                opn, stor = 0.0, stor + opn
    avail = opn + max(0.0, stor)
    fixed = False
    if sale > avail:                       # 자료 어긋남(반품·이동 등) — 판매보다 작지 않게
        avail, fixed = sale, True
    carry = sale * opn / avail if avail > 0 else 0.0
    st = sale / avail * 100 if avail > 0 else None
    end_stock = S.stock(part, reg, end)
    avg4 = (S.v(part, reg, "sale", end) - S.v(part, reg, "sale", end - 4 * W)) / 4
    woc = (0.0 if end_stock <= 0 else (end_stock / avg4 if avg4 > 0 else None))
    lost, out_wk = 0.0, 0
    t = pre + W
    while t <= end:
        a4 = (S.v(part, reg, "sale", t - W) - S.v(part, reg, "sale", t - 5 * W)) / 4
        if a4 > 0 and S.stock(part, reg, t - W) < a4:
            out_wk += 1
            lost += max(0.0, a4 - (S.v(part, reg, "sale", t) - S.v(part, reg, "sale", t - W)))
        t += W
    m = dict(open=_r(opn, 0), stor=_r(stor, 0), sale=_r(sale, 0), carry_sale=_r(carry, 0), sale_new=_r(sale - carry, 0), st=_r(st),
             end_stock=_r(end_stock, 0), avg4=_r(avg4, 1), woc=_r(woc), no_recent_sale=bool(end_stock > 0 and avg4 <= 0),
             lost=_r(lost, 0), out_weeks=out_wk, avail_fixed=fixed or None)
    if now and now != end:
        ns = S.stock(part, reg, now)
        na = (S.v(part, reg, "sale", now) - S.v(part, reg, "sale", now - 4 * W)) / 4
        m.update(now_stock=_r(ns, 0), now_avg4=_r(na, 1), now_woc=_r(0.0 if ns <= 0 else (ns / na if na > 0 else None)))
    return m


def active(m):
    return (m["open"] or 0) + (m["stor"] or 0) > 0 or (m["sale"] or 0) > 0


def woc_key(m):
    """정렬·비교용 재고 주수: 최근 4주 판매가 없는데 재고가 있으면 끝없이 긴 것으로 본다."""
    return math.inf if m.get("no_recent_sale") else (m.get("woc") if m.get("woc") is not None else 0.0)


def classify(st, wk, med_st, med_woc):
    if st is None or med_st is None or med_woc is None:
        return "보통"
    if st >= med_st and wk < med_woc:
        return "호조"
    if st < med_st and wk > med_woc:
        return "부진"
    return "보통"


def agg(ms):
    """여러 스타일 지표 합 → 같은 정의의 판매율·재고 주수"""
    s = {k: sum((m.get(k) or 0) for m in ms) for k in ("open", "stor", "sale", "carry_sale", "end_stock", "avg4", "lost")}
    avail = max(s["open"] + s["stor"], s["sale"])
    st = s["sale"] / avail * 100 if avail > 0 else None
    woc = 0.0 if s["end_stock"] <= 0 else (s["end_stock"] / s["avg4"] if s["avg4"] > 0 else None)
    return dict(n=len(ms), open=_r(s["open"], 0), stor=_r(s["stor"], 0), sale=_r(s["sale"], 0), carry_sale=_r(s["carry_sale"], 0),
                sale_new=_r(s["sale"] - s["carry_sale"], 0), st=_r(st), end_stock=_r(s["end_stock"], 0), avg4=_r(s["avg4"], 1), woc=_r(woc),
                no_recent_sale=bool(s["end_stock"] > 0 and s["avg4"] <= 0), lost=_r(s["lost"], 0))


# ═══ 팩 → v2 지표 ═══════════════════════════════════════════════════════
def target_woc_cfg(pack):
    g = ((pack.get("meta") or {}).get("acc_group") or {}).get("group")
    P = (AS.groups_cfg().get("v2_params") or {}).get("target_woc") or {}
    return g, P.get(g)


def FS_norm(x):
    return str(x or "").upper().replace("SS", "S")


def own_of(sesn, sales):
    """자기 시즌 품번인가: 팩 판매 시즌 스타일(PREP 시즌 기준)이고 DB_PRDT 시즌 해가 판매 시즌 해와 같으면(26N·26S·26F ↔ 26S/26F).
    앞 해 품번(25N 등)이 이번 창에 팔리면 그 창 시작 재고는 이월 재고다."""
    a, b = FS_norm(sesn), FS_norm(sales)
    # 12/22 사용자: 용품은 판매 창(S/S 3~8월·F/W 9~2월) 기간 판매로 본다 → 연중 품번(26N)은 창 밖 판매를 넣지 않는다(창 시작 재고 = 이월).
    #   예전(12/7)엔 해만 같으면(26N ↔ 26F) 자기 시즌으로 봐서 FW 기간 판매에 봄·여름 판매가 들어갔다(UBC 3ACPB096N 한국 55,201 → 150,093pcs).
    return bool(a) and a == b


def build_v2(pack, cache):
    import scale as SC
    S = Series(cache)
    M = cache["meta"]
    st_ = pack["internal"]["styles"]
    life = lambda s: (s.get("labels") or {}).get("lifestyle") or "TBA"
    CAX = SC.cell_axis(pack)
    cy, ly, ny = st_.get("cy_all") or [], st_.get("ly_all") or [], st_.get("ny_all") or []
    # 칸 라벨: 판매 시즌 라벨, 다음 기획(RAW)에도 이어지는 스타일은 RAW 라벨(기존 acc_attach 와 같은 규칙)
    lab = {s["part_cd"]: (life(s), (s.get("labels") or {}).get(CAX) or "TBA") for g in (cy, ny) for s in g}
    name = {s["part_cd"]: s.get("prdt_nm") for g in (cy, ly, ny) for s in g}
    closed = bool(M["closed"])
    now = _d(M["asof"])
    styles, by_reg = [], {r: [] for r in REGS}
    SES = cache["meta"].get("sesn") or {}
    for s in cy:
        p = s["part_cd"]
        row = dict(part_cd=p, prdt_nm=name.get(p), lifestyle=lab[p][0], cell=lab[p][1], regions={})
        for r in REGS:
            pre, end = window_dates(M, "cy", r)
            nw = (now - dt.timedelta(weeks=M.get("sea_lag_weeks") or 0)) if (r == "SEA" and not closed) else now
            m = style_metrics(S, p, r, pre, end, now=nw if closed else None, own=own_of(SES.get(p), M["sales"]))
            row["regions"][r] = m
            if active(m):
                by_reg[r].append((p, m))
        styles.append(row)
    med = {}
    for r in REGS:
        sts = [m["st"] for _, m in by_reg[r] if m["st"] is not None]
        wks = [woc_key(m) for _, m in by_reg[r]]
        mw = _med(wks)
        med[r] = dict(n=len(by_reg[r]), st=_r(_med(sts)), woc=_r(mw) if mw is not None and mw != math.inf else None, woc_inf=mw == math.inf)
    for row in styles:
        for r in REGS:
            m = row["regions"][r]
            m["active"] = active(m)
            if m["active"]:
                mw = math.inf if med[r]["woc_inf"] else med[r]["woc"]
                m["class"] = classify(m["st"], woc_key(m), med[r]["st"], mw)
    # 칸·라이프스타일 합
    cells, lifes = {}, {}
    for row in styles:
        for r in REGS:
            m = row["regions"][r]
            if not m["active"]:
                continue
            cells.setdefault((row["lifestyle"], row["cell"]), {q: [] for q in REGS})[r].append((row["part_cd"], m))
            lifes.setdefault(row["lifestyle"], {q: [] for q in REGS})[r].append((row["part_cd"], m))

    def pack_rows(D, key_names):
        out = []
        for k, regs in D.items():
            o = dict(zip(key_names, k if isinstance(k, tuple) else (k,)))
            o["regions"] = {}
            for r in REGS:
                if not regs[r]:
                    continue
                a = agg([m for _, m in regs[r]])
                mw = math.inf if med[r]["woc_inf"] else med[r]["woc"]
                a["class"] = classify(a["st"], math.inf if a["no_recent_sale"] else (a["woc"] or 0.0), med[r]["st"], mw)
                a["styles"] = {c: [p for p, m in regs[r] if m.get("class") == c] for c in CLS}
                a["sales_by_style"] = sorted([m["sale"] or 0 for _, m in regs[r]], reverse=True)
                o["regions"][r] = a
            out.append(o)
        out.sort(key=lambda o: -sum((o["regions"].get(r) or {}).get("sale") or 0 for r in REGS))
        return out
    cell_rows = pack_rows(cells, ("lifestyle", "cell"))
    life_rows = pack_rows(lifes, ("lifestyle",))
    # 전년 시즌 말 재고 주수(목표 재고 주수 기본값) · 진행 중 시즌 진도
    lyM = {}
    for r in REGS:
        pre, end = window_dates(M, "ly", r)
        ms = [style_metrics(S, s["part_cd"], r, pre, end, own=own_of(SES.get(s["part_cd"]), M["ly"])) for s in ly]
        ms = [m for m in ms if active(m)]
        wk = [woc_key(m) for m in ms if (m["end_stock"] or 0) > 0 or (m["avg4"] or 0) > 0]
        mw = _med(wk)
        tot = agg(ms) if ms else None
        lyM[r] = dict(n=len(wk), woc_median=_r(mw) if mw not in (None, math.inf) else None, woc_list=[_r(x) if x != math.inf else "판매 없음" for x in sorted(wk)] if len(wk) <= 40 else None,
                      total=tot)
    grp, cfg = target_woc_cfg(pack)
    tw = {}
    for r in REGS:
        v = cfg.get(r) if isinstance(cfg, dict) else cfg
        if isinstance(v, (int, float)):
            tw[r] = dict(value=float(v), src=f"plan/acc_groups.json v2_params.target_woc.{grp} (사용자 값)")
        else:
            tw[r] = dict(value=None, src=f"미정 — plan/acc_groups.json v2_params.target_woc.{grp} 에 생산 리드타임 주수를 넣어야 함"
                         f"(참고: {M['ly']} 시즌 말 실제 재고 주수 가운데값 {lyM[r]['woc_median']} 은 과재고가 섞여 목표로 쓰지 않음)")
    prog = {}
    if not closed:
        for r in REGS:
            cpre, cend = window_dates(M, "cy", r)
            lpre, lend = window_dates(M, "ly", r)
            same = lpre + (cend - cpre)
            a = sum(S.v(s["part_cd"], r, "sale", same) - S.v(s["part_cd"], r, "sale", lpre) for s in ly)
            b = sum(S.v(s["part_cd"], r, "sale", lend) - S.v(s["part_cd"], r, "sale", lpre) for s in ly)
            W = dt.timedelta(weeks=1)
            a4s = sum(S.v(s["part_cd"], r, "sale", same) - S.v(s["part_cd"], r, "sale", same - 4 * W) for s in ly) / 4
            a4e = sum(S.v(s["part_cd"], r, "sale", lend) - S.v(s["part_cd"], r, "sale", lend - 4 * W) for s in ly) / 4
            prog[r] = dict(ly_same_week=same.isoformat(), ly_sale_same=_r(a, 0), ly_sale_close=_r(b, 0), progress=_r(a / b, 3) if b > 0 else None,
                           ly_avg4_same=_r(a4s, 1), ly_avg4_close=_r(a4e, 1), end_avg4_ratio=_r(a4e / a4s, 3) if a4s > 0 else None)

    def top(r, c, k=3):
        xs = [(row, row["regions"][r]) for row in styles if row["regions"][r].get("class") == c]
        key = (lambda x: -(x[1]["sale"] or 0)) if c == "호조" else (lambda x: -(x[1]["end_stock"] or 0))
        return [dict(part_cd=row["part_cd"], prdt_nm=row["prdt_nm"], lifestyle=row["lifestyle"], cell=row["cell"], st=m["st"], woc=m["woc"],
                     no_recent_sale=m["no_recent_sale"] or None, sale=m["sale"], stor=m["stor"], open=m["open"], end_stock=m["end_stock"], lost=m["lost"] or None)
                for row, m in sorted(xs, key=key)[:k]]
    pre_c, end_c = M["cy_pre"], M["cy_end"]
    v2 = dict(
        version="v2 (2026-12-07)", season=M["sales"], ly=M["ly"], closed=closed, asof=M["asof"], window=M["cy_window"],
        period=dict(pre=pre_c, end=end_c, sea=[x.isoformat() for x in window_dates(M, "cy", "SEA")],
                    note=("마감 시즌 — 창 끝 주 기준" if closed else f"진행 중 — {end_c}까지(동남아 등은 자료가 1주 늦어 {window_dates(M, 'cy', 'SEA')[1]}까지)")),
        cell_axis=CAX, stock_src=M["stock_src"],
        rule=dict(period_st="기간 판매율 = (기간 판매 − 이월 판매) ÷ 기간 입고 = 기간 판매 ÷ (창 시작 재고 + 기간 입고)",
                  carry="이월 판매(추정) = 기간 판매 × 창 시작 재고 ÷ (창 시작 재고 + 기간 입고)",
                  woc="재고 주수 = 끝 주 재고 ÷ 최근 4주 평균 판매(스타일 × 지역). 최근 4주 판매 0·재고 있음 = '판매 없음'(가장 긴 쪽)",
                  cls="호조 = 판매율 ≥ 가운데값 그리고 재고 주수 < 가운데값 · 부진 = 판매율 < 가운데값 그리고 재고 주수 > 가운데값 · 그 밖 보통 (가운데값 = 같은 카테고리·지역 스타일)",
                  lost="품절 손실 = 창 안 각 주, 직전 주 재고 < 직전 4주 평균 판매(재고 주수 1 미만)이면 (직전 4주 평균 − 그 주 판매)"),
        medians=med, target_woc=tw, ly_season_end=lyM, progress=prog or None,
        styles=styles, cells=cell_rows, lifestyles=life_rows,
        top={r: dict(호조=top(r, "호조"), 부진=top(r, "부진")) for r in REGS},
        counts={r: {c: sum(1 for row in styles if row["regions"][r].get("class") == c) for c in CLS} for r in REGS},
        limits=[f"중국 재고는 테이블에 없어 '누적 입고 − 누적 판매'로 추정(지역 간 이동·폐기·반품 처리 차이는 반영 못 함)",
                "한국 재고 = DB_SCS_W.STOCK_QTY(창고 + 매장, 실제). STOCK_QTY_KOR_ESTIMATED 는 0 만 있어 쓰지 않음",
                "동남아 등 재고 = GB_SCS_W.STOCK_QTY(유통사·홍콩·대만 실제 재고)",
                "이월 판매는 비율로 나눈 추정(먼저 들어온 재고부터 팔렸는지는 알 수 없음). 창 시작 재고는 누적 입고 − 누적 판매(장부 기준 추정)",
                "동남아 등은 입고 = 출고일 기준, 재고 = 유통사 재고라 날짜가 어긋날 수 있음 → 판매율은 장부(출고·판매)로, 재고 주수는 유통사 실제 재고로 계산",
                "가운데값 분류는 스타일 수가 적으면(지역별 5개 안팎) 거칠다 — 가운데 스타일 하나로 경계가 정해짐",
                "중국 입고 = ac_stor_qty_chn_local(기존 팩 숫자와 같은 열). STOR_QTY_CHN 과 다른 스타일이 있음(예: 3ABQBQ16N CHN 0 · CHN_LOCAL 9,480)"]
        + ([] if closed else [f"진행 중 시즌 — 판매 예상은 전년 같은 주 진도로 나눈 값, 시즌 말 4주 평균 판매는 지금 4주 평균 × 전년(시즌 말 4주 ÷ 같은 주 4주)으로 추정"]))
    return v2


# ═══ 물량 v2 ═══════════════════════════════════════════════════════
def plan_models(pack, stem, cells=None):
    """칸별 기획 모델 수: analysis/<STEM>.json plan_top.cells 가 있으면 그것(지역별 값 포함), 없으면 기준 구성 RAW 모델 수.
    cells 를 주면(결정 선택지 계산 — build_site·validate_analysis) 파일 대신 그 칸 목록을 쓴다."""
    import scale as SC
    CAX = SC.cell_axis(pack)
    life = lambda s: (s.get("labels") or {}).get("lifestyle") or "TBA"
    raw = {}
    for s in pack["internal"]["styles"].get("ny_all") or []:
        k = (life(s), (s.get("labels") or {}).get(CAX) or "TBA")
        raw[k] = raw.get(k, 0) + 1
    f = ROOT / f"analysis/{stem}.json"
    ct = cells
    if ct is None and f.exists():
        ct = ((json.loads(f.read_text(encoding="utf-8")).get("plan_top") or {}).get("cells")) or None
    if ct:
        M = {}
        for c in ct:
            k = (c.get("lifestyle"), c.get("fit"))
            rg = c.get("regions") or {}
            M[k] = {r: (rg.get(r) if rg.get(r) is not None else (c.get("models_to") or 0)) for r in ("KOR", "CHN")}
            M[k]["SEA"] = c.get("models_to") or 0
        return M, raw, f"analysis/{stem}.json plan_top.cells(지역별 값, 동남아 등 = 전체 모델 수)"
    return {k: {r: v for r in REGS} for k, v in raw.items()}, raw, f"{pack['meta']['seasons'].get('base_label')} RAW 칸별 모델 수(analysis 없음)"


def old_alloc(pack, stem):
    """비교용: 기존 이니셜 기준(scale.alloc → alloc_acc) 칸 값. 읽기만(파일 쓰기 없음)."""
    import scale as SC
    try:
        an = json.loads((ROOT / f"analysis/{stem}.json").read_text(encoding="utf-8"))
        LS = (an.get("plan_top") or {}).get("lifestyles") or []
        mt = {x["value"]: x.get("models_to") or 0 for x in LS}
        rm = {x["value"]: {r: ((x.get("regions") or {}).get(r) or {}).get("models_to") for r in ("KOR", "CHN")} for x in LS}
        ct = (an.get("plan_top") or {}).get("cells")
        sc = json.loads(json.dumps(pack["internal"]["scale"]))
        if not ct or "acc" not in sc["category"]:
            return None
        out = SC.alloc(sc, mt, rm, ct)
        cells = {}
        for v, o in out.items():
            if v.startswith("_"):
                continue
            for fit, cr in (o.get("cells") or {}).items():
                cells[(v, fit)] = {r: cr.get(r) for r in ("KOR", "CHN")}
        return dict(cells=cells, plan={k: out["_plan"].get(k) for k in ("KOR", "CHN", "ETC", "total")})
    except Exception as e:  # noqa: BLE001
        print(f"  (기존 이니셜 기준 비교 못 함: {e})", file=sys.stderr)
        return None


def carry_left(pack, v2):
    """12/22 (칸, 셀, 지역) → 지금 남은 이월 재고: 창 시작 재고가 있던(이전 시즌) 스타일 중 다음 시즌에 같은 품번으로 이어지지 않는 스타일의 끝 주 재고.
    이어지는 품번 재고는 alloc_v2 가 따로 뺀다(두 번 빼지 않게 여기서 제외)."""
    NYC = {x["part_cd"] for x in (pack["internal"]["styles"].get("ny_all") or [])}
    out = {}
    for st_ in v2["styles"]:
        if st_["part_cd"] in NYC:
            continue
        for r_ in REGS:
            g = st_["regions"].get(r_) or {}
            if (g.get("open") or 0) > 0:
                k = (st_["lifestyle"], st_["cell"], r_)
                out[k] = out.get(k, 0) + max(g.get("end_stock") or 0, 0)
    return out


def alloc_v2(pack, stem, v2=None, cells=None, compare=True):
    """cells: plan_top.cells 대신 쓸 칸 목록(결정 선택지). compare=False 면 기존 이니셜 기준 비교(old_alloc)를 건너뛴다(빠름)."""
    v2 = v2 or pack["internal"]["scale"]["category"]["acc_v2"]
    closed = v2["closed"]
    PM, RAWN, msrc = plan_models(pack, stem, cells)
    OLD = old_alloc(pack, stem) if compare else None
    INIT = {(c["lifestyle"], c["fit"]): c["reg"] for c in (pack["internal"]["scale"]["category"].get("acc") or {}).get("cells") or []}
    CL = {(c["lifestyle"], c["cell"]): c for c in v2["cells"]}
    keys = list(dict.fromkeys(list(CL) + list(PM)))
    tw = {r: v2["target_woc"][r]["value"] for r in REGS}
    if any(v is None for v in tw.values()):   # 12/7: 사용자 미정이면 과재고가 섞인 전년 값으로 대신 계산하지 않는다
        raise SystemExit(f"[{stem}] 목표 재고 주수 미정 — plan/acc_groups.json v2_params.target_woc 에 그룹 값을 넣어야 계산")
    NYC = {x["part_cd"] for x in (pack["internal"]["styles"].get("ny_all") or [])}
    CARRY = {}                                 # (칸, 지역) → 다음 시즌에 같은 품번으로 이어지는 스타일의 지금 재고
    for st_ in v2["styles"]:
        if st_["part_cd"] in NYC:
            for r_ in REGS:
                e = (st_["regions"].get(r_) or {}).get("end_stock") or 0
                CARRY[(st_["lifestyle"], st_["cell"], r_)] = CARRY.get((st_["lifestyle"], st_["cell"], r_), 0) + max(e, 0)
    ADJ = carry_left(pack, v2)
    prog = v2.get("progress") or {}
    rows = []
    for r in REGS:
        pr = (prog.get(r) or {}).get("progress") if not closed else None
        er = (prog.get(r) or {}).get("end_avg4_ratio") if not closed else None

        def base_of(g, key=None):
            hot = g["class"] == "호조"
            loss = (g.get("lost") or 0) if hot else 0
            # 12/22 사용자 승인: 이월 재고에서 나간 판매(carry_sale)는 새 물량 수요가 아니다 → 이월 판매 뺀 판매(sale_new)로 계산
            #   (28S 중국 UBC 판매 655,425 중 이월 512,412 — 전부 수요로 보면 물량이 실제 입고의 2.5배)
            adj = min(g.get("carry_sale") or 0, ADJ.get(key, 0)) if key else 0   # 단, 지금 남은 이월 재고(이어지는 품번 제외)보다 많이 빼지 않는다
            sn = (g["sale"] or 0) - adj
            s = sn + loss
            sp = s / pr if (pr and pr > 0) else s
            a4 = (g["avg4"] or 0) * (er if er else 1.0)
            end_t = tw[r] * a4
            return dict(sale=g["sale"], carry_sale=g.get("carry_sale"), carry_left=_r(ADJ.get(key, 0), 0) if key else None, carry_cut=_r(adj, 0), sale_new=_r(sn, 0), loss=_r(loss, 0) if loss else None, sale_proj=_r(sp, 0), avg4_end=_r(a4, 1), end_target=_r(end_t, 0), base=sp + end_t)
        per = {}
        for k, c in CL.items():
            g = c["regions"].get(r)
            if g and g["n"]:
                per[k] = base_of(g, (k[0], k[1], r))["base"] / g["n"]
        for k in keys:
            c = CL.get(k)
            g = (c or {}).get("regions", {}).get(r)
            m = ((PM.get(k) or {}).get(r)) or 0
            n = g["n"] if g else 0
            same_life = [v for kk, v in per.items() if kk[0] == k[0]]
            fb = not same_life                        # 같은 라이프스타일 판매 이력 없음 → 지역 전체 칸
            lmed = _med(same_life or list(per.values())) or 0
            lname = "지역 전체 칸(같은 라이프스타일 이력 없음)" if fb else "같은 라이프스타일 칸"
            o = dict(lifestyle=k[0], cell=k[1], region=r, n=n, n_raw=RAWN.get(k, 0), m=m, cls=g["class"] if g else None,
                     st=g["st"] if g else None, woc=g["woc"] if g else None, no_recent_sale=(g or {}).get("no_recent_sale") or None,
                     stor_cy=_r((g or {}).get("stor") or 0, 0), sale_cy=_r((g or {}).get("sale") or 0, 0))   # 12/7 비교 기준 = 판매 시즌 실제 입고(시즌 전체, 자기 시즌 품번은 창 전 입고 포함)
            if not m:
                o.update(vol=0, how="기획 모델 0 → 0" + (" (호조 칸인데 빠짐 — 확인 필요)" if g and g["class"] == "호조" else ""))
            elif not n:
                o.update(vol=_r(m * lmed, 0), per_model=_r(lmed, 0), how=f"판매 이력 없는 라벨 조합 — 기획 모델 수 × {lname} 모델당 물량의 가운데값")
            else:
                b = base_of(g, (k[0], k[1], r))
                o.update({k2: v for k2, v in b.items() if k2 != "base"})
                vol = b["base"]
                how = ("기간 판매 − 이월 재고 판매(남은 이월 재고까지)" if b.get("carry_cut") else "기간 판매") + (" + 품절 손실" if b.get("loss") else "") + (" ÷ 전년 같은 주 진도" if pr else "") + " + 목표 기말 재고"
                if m < n:
                    if g["class"] == "호조":
                        how += f" · 모델 {n}→{m}개지만 호조 칸이라 줄이지 않음"
                    else:
                        ss = g.get("sales_by_style") or []
                        f_ = (sum(ss[:m]) / sum(ss)) if sum(ss) else m / n
                        vol *= f_
                        o["models_factor"] = _r(f_, 3)
                        how += f" × 판매 상위 {m}개 몫({f_:.2f})"
                elif m > n:
                    pm = (b["base"] / n) if g["class"] == "호조" else lmed
                    vol += (m - n) * pm
                    o["per_model_extra"] = _r(pm, 0)
                    how += f" + 늘린 모델 {m - n}개 × " + ("그 칸 모델당" if g["class"] == "호조" else f"{lname} 모델당 가운데값")
                o.update(vol=_r(vol, 0), how=how)
            cs = CARRY.get((k[0], k[1], r)) or 0
            if cs and o.get("vol"):
                o["carry_stock"] = _r(cs, 0)
                o["vol"] = _r(max(0, o["vol"] - cs), 0)
                o["how"] += f" − 이어지는 품번의 지금 재고 {cs:,.0f}"
            ig = INIT.get(k) or {}
            o["init_cy"] = _r(((ig.get("ETC" if r == "SEA" else r)) or {}).get("init"), 0) if ig else None
            if OLD and r in ("KOR", "CHN"):
                o["old_vol"] = (OLD["cells"].get(k) or {}).get(r)
            rows.append(o)
    tot = {r: _r(sum(x["vol"] or 0 for x in rows if x["region"] == r), 0) for r in REGS}
    tot["total"] = _r(sum(tot[r] for r in REGS), 0)
    # 12/7 비교 기준: 판매 시즌 실제 입고(시즌 전체 공급 = 이니셜 + 리오더). 칸 합 = 지역 합.
    sto = {r: _r(sum(((c["regions"].get(r) or {}).get("stor") or 0) for c in v2["cells"]), 0) for r in REGS}
    sto["total"] = _r(sum(sto[r] for r in REGS), 0)
    vs = {k: (_r((tot[k] / sto[k] - 1) * 100) if sto.get(k) else None) for k in list(REGS) + ["total"]}
    life = {}
    for x in rows:
        L = life.setdefault(x["lifestyle"], {r: dict(vol=0, stor_cy=0, m=0, n=0) for r in REGS})
        q = L[x["region"]]
        q["vol"] += x["vol"] or 0; q["stor_cy"] += x.get("stor_cy") or 0; q["m"] += x["m"] or 0; q["n"] += x["n"] or 0
    by_life = [dict(lifestyle=k, regions={r: {kk: _r(vv, 0) for kk, vv in q[r].items()} for r in REGS}) for k, q in life.items()]
    old = None
    if OLD:
        old = dict(OLD["plan"])
        old["SEA"] = old.pop("ETC", None)
    init_tot = {r: _r(sum((((c.get("reg") or {}).get("ETC" if r == "SEA" else r)) or {}).get("init") or 0
                          for c in (pack["internal"]["scale"]["category"].get("acc") or {}).get("cells") or []), 0) for r in REGS}
    init_tot["total"] = _r(sum(init_tot[r] for r in REGS), 0)
    models = {r: dict(n=sum(1 for row in v2["styles"] if row["regions"][r].get("active")), m=sum(((PM.get(k) or {}).get(r) or 0) for k in keys)) for r in REGS}
    return dict(models_src=msrc, models=models, target_woc={r: v2["target_woc"][r]["value"] for r in REGS}, rows=rows, total=tot,
                stor_cy=sto, vs_stor_pct=vs, by_life=by_life,
                old_init_rule=old, init_cy=init_tot,
                formula="칸 물량 = 기간 판매 예상(이월 재고에서 나간 판매는 지금 남은 이월 재고까지 뺌, 호조 칸은 + 품절 손실" + ("" if closed else ", ÷ 전년 같은 주 진도") + ") + 목표 재고 주수(생산 리드타임) × 시즌 말 4주 평균 판매 − 다음 시즌에 이어지는 같은 품번의 지금 재고. "
                        "모델 줄임: 보통·부진 칸만 판매 상위 m개 몫, 호조 칸은 줄이지 않음. 늘린 모델: 호조 칸 = 그 칸 모델당, 그 밖 = 같은 라이프스타일 칸 모델당 가운데값. 새 칸 = m × 같은 라이프스타일 칸 모델당 가운데값",
                compare_note="비교 기준 = stor_cy 판매 시즌 실제 입고(시즌 전체 = 이니셜 + 리오더" + ("" if closed else f", 진행 중 시즌은 {v2.get('asof')}까지") + "). old_vol = 기존 이니셜 기준(scale.py --alloc 과 같은 계산, 참고), init_cy = 판매 시즌 이니셜 오더(참고)")


def print_alloc(stem, A):
    print(f"[{stem}] 물량 v2 — 모델 출처 {A['models_src']} · 목표 재고 주수 {A['target_woc']}")
    for r in REGS:
        print(f"  ── {REG_KO[r]} ──")
        for x in [x for x in A["rows"] if x["region"] == r]:
            print(f"   {x['lifestyle']:9s}×{str(x['cell']):14s} n{x['n']}(RAW {x['n_raw']})→m{x['m']} {x['cls'] or '-':3s} 판매율 {x['st']} 주수 {x['woc']}"
                  f" | v2 {x['vol']} · 실제 입고 {x.get('stor_cy')} · 기존 {x.get('old_vol')} · 이니셜 {x.get('init_cy')} | {x['how']}")
    print(f"  합계 v2 {A['total']} · 판매 시즌 실제 입고 {A.get('stor_cy')} (대비 % {A.get('vs_stor_pct')}) · 기존 이니셜 기준 {A['old_init_rule']} · 판매 시즌 이니셜 {A['init_cy']}")


# ═══ 팩에 덧붙이기 ═══════════════════════════════════════════════════
def attach(stem, refresh=False, market=True):
    import sf
    jf = ROOT / f"packs/{stem}.json"
    pack = json.loads(jf.read_text(encoding="utf-8"))
    alias = pack["meta"]["acc"]["alias"]
    se = pack["meta"]["seasons"]
    cf = AS.v2_cache_path(alias, se["sales"])
    conn = None
    st_ = pack["internal"]["styles"]
    pc, pl = [s["part_cd"] for s in st_.get("cy_all") or []], [s["part_cd"] for s in st_.get("ly_all") or []]
    cache = json.loads(cf.read_text(encoding="utf-8")) if cf.exists() and not refresh else None
    if cache and not (set(pc) <= set(cache["meta"]["parts_cy"]) and set(pl) <= set(cache["meta"]["parts_ly"])):
        cache = None                                  # 팩 스타일이 캐시보다 많으면 다시 받기
    if cache is None:
        conn = sf.connect()
        cache = AS.fetch_v2(conn, alias, se["sales"], se["ly"], pc, pl)
    if "sesn" not in cache["meta"]:                    # 품번 시즌(DB_PRDT SESN) — 자기 시즌 품번 판별용
        conn = conn or sf.connect()
        cur = conn.cursor(); ps = sorted(set(pc) | set(pl))
        cur.execute("SELECT PART_CD, MAX(REPLACE(UPPER(TRIM(SESN)),'SS','S')) FROM FNF.PRCS.DB_PRDT WHERE BRD_CD='M' AND PART_CD IN ("
                    + ",".join(["%s"] * len(ps)) + ") GROUP BY 1", ps)
        cache["meta"]["sesn"] = dict(cur.fetchall())
        cf.write_text(json.dumps(cache, ensure_ascii=False), encoding="utf-8")
        cf.write_text(json.dumps(cache, ensure_ascii=False), encoding="utf-8")
        print(f"  원자료 → {cf.name} (스타일 {len(cache['rows'])} · 주 {len(cache['weeks'])})")
    v2 = build_v2(pack, cache)
    v2["source_cache"] = f"cache/{cf.name}"
    v2["alloc"] = alloc_v2(pack, stem, v2)
    add = {}
    if market:
        conn = conn or sf.connect()
        w = se.get("windows") or {}
        add["premium_ref"] = AS.fetch_premium_ref(conn, alias)
        iss = AS.fetch_issue(conn, alias, w.get("musinsa") or v2["window"], w.get("instagram") or v2["window"])
        cw = pack.get("china_weekly") or {}
        br = ((cw.get("brand_rank_month") or {}).get("cat")) or []
        if br:
            g = [dict(rank=b["rank"], name=b["name"], share_pct=_r(b.get("share_pct"), 2), yoy=b.get("yoy")) for b in br if b.get("yoy") is not None]
            iss["tmall_brand_up"] = dict(source=f"pack.china_weekly({cw.get('source')}, {cw.get('week')}) 티몰 {cw.get('tmall_cat')} 브랜드 월 순위", n=len(br),
                                         items=sorted(g, key=lambda x: -x["yoy"])[:5], rule="순위표 안 브랜드 중 매출 전년 대비 증가율 높은 순 5개")
        else:
            iss["tmall_brand_up"] = dict(status="없음", note="이 팩에 티몰 카테고리 브랜드 순위(china_weekly)가 없음 — 지사 주간 리포트 티몰 ACC 표는 F/W 만 있음")
        add["issue"] = iss
    # 쓰기 직전에 다시 읽어 새 키만 덧붙인다(다른 작업이 같은 팩을 쓰는 중일 수 있음)
    pack2 = json.loads(jf.read_text(encoding="utf-8"))
    pack2["internal"]["scale"]["category"]["acc_v2"] = v2
    for k, v in add.items():
        pack2.setdefault("market", {})[k] = v
    jf.write_text(json.dumps(pack2, ensure_ascii=False, default=str, indent=1), encoding="utf-8")
    c = v2["counts"]
    print(f"[{stem}] acc_v2 붙임 — 칸 {len(v2['cells'])} · 분류 " + " · ".join(f"{REG_KO[r]} {c[r]}" for r in REGS)
          + f" · 목표 재고 주수 " + ", ".join(f"{REG_KO[r]} {v2['target_woc'][r]['value']}" for r in REGS)
          + (f" · premium_ref {add['premium_ref']['n']} · 무신사 급상승 {len(add['issue']['musinsa_surge']['items'])} · 인스타 {len(add['issue']['instagram_top']['items'])}" if add else ""))
    print_alloc(stem, v2["alloc"])
    return v2


def print_dec(stem):
    """결정 선택지별 v2 물량(화면·검사기와 같은 계산: build_site.plan_alloc_v2) — effect 문장에 쓸 숫자 확인용(파일 쓰기는 review/_decision_check.json 만)."""
    import importlib.util as ilu
    sp_ = ilu.spec_from_file_location("bs_dec", ROOT / "scripts" / "build_site.py"); bs = ilu.module_from_spec(sp_); sp_.loader.exec_module(bs)
    pack = json.loads((ROOT / f"packs/{stem}.json").read_text(encoding="utf-8"))
    an = json.loads((ROOT / f"analysis/{stem}.json").read_text(encoding="utf-8"))
    pa = bs.plan_alloc_v2(pack, an, stem)
    P = pa["life"]["_plan"]
    print(f"[{stem}] 맨 위 계획(plan_top.cells): 한국 {P['KOR']:,.0f} · 중국 {P['CHN']:,.0f} · 동남아 등 {P['ETC']:,.0f} · 전체 {P['total']:,.0f}pcs · 실제 입고 대비 {P['vs_base_pct']}")
    for d in an.get("decisions") or []:
        for od in d.get("options_detail") or []:
            e = (pa["dec"].get(d.get("id")) or {}).get(od.get("label"))
            tag = "권고" if od.get("label") == d.get("recommend") else ""
            if e:
                print(f"  {d.get('id')} [{tag}] {od.get('label')}: 한국 {e['KOR']:,.0f} · 중국 {e['CHN']:,.0f} · 동남아 등 {e['ETC']:,.0f} · 전체 {e['total']:,.0f}pcs")
            else:
                print(f"  {d.get('id')} [{tag}] {od.get('label')}: (cells 없음 — {'맨 위 계획 물량' if tag else '계산식 물량 없음'})")
    for it in pa.get("issues") or []:
        print(f"  ✗ {it['decision']} '{it['option']}' effect 물량 ≠ 계산값 {it['key']} {it['calc_total']:,.0f}: {it['effect'][:90]}")


if __name__ == "__main__":
    a = sys.argv[1:]
    stems = [x for x in a if not x.startswith("--")]
    if "--dec" in a:   # python -X utf8 scripts/acc_v2_attach.py --dec HOB  (선택지별 v2 물량 보기)
        for s in stems:
            print_dec(s)
        sys.exit(0)
    for s in stems:
        attach(s, refresh="--refresh" in a, market="--no-market" not in a)

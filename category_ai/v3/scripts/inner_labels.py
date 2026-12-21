"""이너 라벨링 분석 — PREP_PRDT_PLAN 의 소재·가공 라벨(이너라벨링값.xlsx 에 O 표시된 컬럼)을
판매(26S 마감)·전년(25S 마감)·다음 시즌 실제 발주(27S)와 품번으로 묶어 값별 성과를 낸다.

사용: python -X utf8 scripts/inner_labels.py TS_28S
  · 라벨 = PREP_PRDT_PLAN(엑셀 기반 수기 라벨, 라벨 참고용). 판매·발주 숫자는 팩(packs/<STEM>.json)의
    internal.styles.cy_all / ly_all / ny_all 그대로(발주 = HTML_Dashboard SQL 실제 발주).
  · 품번 하나에 컬러별 줄이 여러 개 → 컬럼마다 가장 많은 값.
  · Snowflake 는 SELECT 만.
출력: analysis/inner/<STEM>.json
"""
import json
import re
import sys
from collections import Counter, defaultdict
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent

# 이너라벨링값.xlsx Sheet1 (아이템별 O 표시)
COLS = {
    "TS": ["GRAPHIC", "GRAPHIC_DETAIL", "TYPE", "FB_WEIGHT", "WEAVE", "STRECH", "FINISHING", "WASHED",
           "FUNCTION", "SHEER", "PRDT_WEIGHT", "NECK_TYPE", "FABRIC_BLEND"],
    "MT": ["GRAPHIC", "GRAPHIC_DETAIL", "FB_WEIGHT", "WEAVE", "DENIER_YARN", "RA", "STRECH", "FINISHING", "WASHED",
           "FUNCTION", "SLOT1_NM", "SLOT2_NM", "UPF", "PRDT_WEIGHT", "NECK_TYPE", "FABRIC_BLEND"],
}
COLS["HD"] = COLS["MT"]
COLS["TR"] = COLS["MT"] + ["SHEER"]
COLS["PT"] = [c for c in COLS["TR"] if c != "NECK_TYPE"]

EMPTY = {"", "0", "NAN", "NONE", "TBA", "X", "-"}


def clean(v):
    s = re.sub(r"\s+", " ", str(v if v is not None else "")).strip()
    return s


def norm(col, v):
    """표기 흔들림만 맞춘다(대소문자·공백). 값 자체는 RAW 그대로."""
    s = clean(v)
    u = s.upper()
    if col == "NECK_TYPE":
        return "미입력" if u in EMPTY else s.title().replace("Neck", "Neck")
    if col in ("WASHED",):
        return "X" if u in EMPTY else s.replace("VI-", "Vi-")
    if col == "STRECH":
        return s.upper() if u in ("O", "X") else "미입력"
    if col == "TYPE":
        return s if s and u not in EMPTY else "미입력"
    if col == "WEAVE":
        return {"SINGLE JERSEY": "Single Jersey", "RIB": "Rib", "DOUBLE KNIT": "Double Knit"}.get(u, s or "미입력")
    if col == "FUNCTION":
        if u in EMPTY:
            return "X"
        return s.replace("UV-protection", "UV-Protection").replace("Quick Drying", "Quick drying")
    if col == "FINISHING":
        return "미입력" if u in EMPTY else s
    return s if s and u not in {"", "NAN"} else "미입력"


# ── 묶음(파생) 축 ─────────────────────────────────────────────
def weight_band(v):
    try:
        g = float(v)
    except Exception:
        return "미입력"
    if g < 180:
        return "180g 미만"
    if g < 200:
        return "180~199g"
    if g < 220:
        return "200~219g"
    if g < 240:
        return "220~239g"
    return "240g 이상"


def func_flags(v):
    u = str(v).upper()
    out = []
    if "COOL" in u:
        out.append("Cool Touch")
    if "UV" in u:
        out.append("UV-Protection")
    if "QUICK" in u:
        out.append("Quick drying")
    if "BACTER" in u:
        out.append("Anti-Bacterial")
    return out or ["X(기능 없음)"]


def finish_flags(v):
    """후가공 값은 시즌마다 적는 방식이 달라(26S 'Tenter', 27S 'PD+ENZYME') 공정 단어로 나눠 본다."""
    u = str(v).upper()
    if u in EMPTY or u == "미입력":
        return ["없음·미입력"]
    out = []
    if re.search(r"ENZYME|BIO", u):
        out.append("효소·바이오 워싱(Enzyme·Bio)")
    if re.search(r"SOFT|CREAMY", u):
        out.append("유연 가공(Soft·Creamy)")
    if "TENTER" in u or "SETTING" in u or "COMPACT" in u or "SHAPING" in u:
        out.append("형태 고정(Tenter·Compact·Setting)")
    if "COOL" in u:
        out.append("쿨링 가공(Cool)")
    if "UV" in u or "UPF" in u:
        out.append("자외선 가공(UV·UPF)")
    if "PD" in u or "PIECE DYE" in u:
        out.append("후염(PD)")
    if "YD" in u:
        out.append("선염(YD)")
    if "PRINT" in u:
        out.append("프린트 후처리(Print)")
    if "QUICK" in u:
        out.append("속건 가공(Quick Dry)")
    if "BLEACH" in u or "DYE" in u and "DOUBLE" in u:
        out.append("표백·이중 염색")
    return out or ["기타"]


def gfx_size(gd, g):
    s = f"{gd} {g}".upper()
    if "ALLOVER" in s or "AOP" in s:
        return "전체 패턴(Allover)"
    if "BIG" in s or "MEGA" in s:
        return "대형(Big·Mega)"
    if "SMALL" in s:
        return "소형(Small)"
    if "STRIPE" in s:
        return "스트라이프(Stripe)"
    return "중형 이상 그래픽(Graphic·Lettering·Character)"


def gfx_pos(gd):
    s = str(gd).upper()
    if s.startswith("FRONT") or s == "BASIC SMALL LOGO":
        return "앞판(Front)"
    if s.startswith("BACK"):
        return "등판(Back)"
    if "ALLOVER" in s or "STRIPE" in s or "MONOGRAM" in s:
        return "전체(Allover·Stripe·Monogram)"
    return "위치 미표기(New Year·Monotive 등)"


TECH = [("자수", "자수"), ("아플리케", "아플리케"), ("와펜", "와펜"), ("패치", "패치"), ("플록", "플록"),
        ("나염", "프린트"), ("프린트", "프린트"), ("타이다이", "타이다이"), ("피그먼트", "피그먼트"),
        ("자카드", "자카드"), ("모노그램", "모노그램(패턴)")]


def gfx_tech(nm):
    n = str(nm or "")
    for k, t in TECH:
        if k in n:
            return t
    return "상품명에 기법 표기 없음"


DERIVED = {
    "FB_WEIGHT_BAND": ("원단 중량 구간", lambda r: [weight_band(r["FB_WEIGHT"])]),
    "FUNCTION_FLAG": ("기능(나눠 셈)", lambda r: func_flags(r["FUNCTION"])),
    "FINISHING_FLAG": ("후가공 공정(나눠 셈)", lambda r: finish_flags(r["FINISHING"])),
    "GFX_SIZE": ("그래픽 크기", lambda r: [gfx_size(r["GRAPHIC_DETAIL"], r["GRAPHIC"])]),
    "GFX_POS": ("그래픽 위치", lambda r: [gfx_pos(r["GRAPHIC_DETAIL"])]),
    "GFX_TECH": ("그래픽 기법(상품명)", lambda r: [gfx_tech(r["prdt_nm"])]),
    # 자카드(톤톤 모노그램) 한 갈래가 스트레치·기능 없음 칸을 같이 끌어올려, 그 품번을 뺀 값을 따로 본다
    "STRECH_NONJ": ("스트레치(Jacquard 뺀)", lambda r: [] if r.get("WEAVE") == "Jacquard" else [r["STRECH"]]),
    "FUNCTION_NONJ": ("기능(Jacquard 뺀, 나눠 셈)",
                      lambda r: [] if r.get("WEAVE") == "Jacquard" else func_flags(r["FUNCTION"])),
}

KO = {"GRAPHIC": "그래픽", "GRAPHIC_DETAIL": "그래픽 세부", "TYPE": "반팔/긴팔", "FB_WEIGHT": "원단 중량(g)",
      "WEAVE": "조직", "DENIER_YARN": "두께/수", "RA": "텍스처(터치감)", "STRECH": "스트레치", "FINISHING": "후가공",
      "WASHED": "워싱(빈티지)", "FUNCTION": "기능", "SLOT1_NM": "SLOT1", "SLOT2_NM": "SLOT2", "SHEER": "비침(SHEER)",
      "UPF": "UPF", "PRDT_WEIGHT": "제품 무게감", "NECK_TYPE": "넥 타입", "FABRIC_BLEND": "혼용(Blend)"}


def fetch_prep(item, seasons, cols):
    sys.path.insert(0, str(ROOT.parents[1] / "hub"))
    import sf  # noqa
    conn = sf.connect()
    try:
        sel = ", ".join(f'"{c}"' if c == "FUNCTION" else c for c in cols)
        sql = (f"SELECT SESN, PART_CD, PRDT_NM, {sel} FROM FNF.DASHFF.PREP_PRDT_PLAN "
               f"WHERE BRD_CD='M' AND ITEM=%s AND SESN IN ({','.join(['%s'] * len(seasons))})")
        cur = conn.cursor()
        cur.execute(sql, [item] + list(seasons))
        names = [d[0] for d in cur.description]
        rows = [dict(zip(names, r)) for r in cur.fetchall()]
    finally:
        conn.close()
    by = defaultdict(list)
    for r in rows:
        by[(r["SESN"], r["PART_CD"])].append(r)
    out = {}
    for (se, pc), rs in by.items():
        d = {"prdt_nm": Counter(clean(x["PRDT_NM"]) for x in rs).most_common(1)[0][0]}
        for c in cols:
            d[c] = Counter(norm(c, x[c]) for x in rs).most_common(1)[0][0]
        out[(se, pc)] = d
    return out, len(rows)


def pct(a, b):
    return round(a / b * 100, 1) if b else None


def main(stem):
    item = stem.split("_")[0]
    pack = json.loads((ROOT / f"packs/{stem}.json").read_text(encoding="utf-8"))
    meta = pack["meta"]
    cy, ly, ny = meta["cy"], meta["ly"], meta["ny"]
    cols = COLS[item]
    lab, nrows = fetch_prep(item, [cy, ly, ny], cols)
    S = pack["internal"]["styles"]

    def rows_of(key, se):
        out, miss = [], []
        for s in S[key]:
            L = lab.get((se, s["part_cd"]))
            if not L:
                miss.append(s["part_cd"])
                continue
            r = dict(L)
            r["part_cd"] = s["part_cd"]
            r["img"] = s.get("img")
            r["prdt_nm"] = s.get("prdt_nm") or L["prdt_nm"]
            r["tag_price"] = s.get("tag_price")
            if key == "cy_all":
                g = s.get("reg") or {}
                r.update(stor=s["stor"], sale=s["sale"],
                         kor_stor=(g.get("KOR") or {}).get("stor", 0), kor_sale=(g.get("KOR") or {}).get("sale", 0),
                         chn_stor=(g.get("CHN") or {}).get("stor", 0), chn_sale=(g.get("CHN") or {}).get("sale", 0))
            elif key == "ly_all":
                r.update(stor=s["cl_stor"], sale=s["cl_sale"])
            else:
                r.update(ord=(s.get("ord_kor") or 0) + (s.get("ord_chn") or 0) + (s.get("ord_gvl") or 0),
                         ord_kor=s.get("ord_kor") or 0, ord_chn=s.get("ord_chn") or 0)
            out.append(r)
        return out, miss

    C, mc = rows_of("cy_all", cy)
    L_, ml = rows_of("ly_all", ly)
    N, mn = rows_of("ny_all", ny)

    tot = {"cy_stor": sum(r["stor"] for r in C), "cy_sale": sum(r["sale"] for r in C),
           "ly_stor": sum(r["stor"] for r in L_), "ly_sale": sum(r["sale"] for r in L_),
           "ny_ord": sum(r["ord"] for r in N)}
    for k2 in ("kor_sale", "chn_sale"):
        tot[k2] = sum(r[k2] for r in C)
    tot["ny_ord_kor"] = sum(r["ord_kor"] for r in N)
    tot["ny_ord_chn"] = sum(r["ord_chn"] for r in N)
    tot["cy_st"] = pct(tot["cy_sale"], tot["cy_stor"])
    tot["ly_st"] = pct(tot["ly_sale"], tot["ly_stor"])

    axes = []
    keys = [(c, KO.get(c, c), (lambda c: lambda r: [r[c]])(c)) for c in cols]
    keys += [(k, v[0], v[1]) for k, v in DERIVED.items()]
    for key, ko, fn in keys:
        agg = defaultdict(lambda: defaultdict(float))
        sts = defaultdict(list)          # 값별 품번 판매율(입고 1,000장 이상) — 한 품번이 값 전체를 끌고 가는지 보기
        tops = defaultdict(lambda: (0, 0, 0))
        for tag, rows in (("cy", C), ("ly", L_), ("ny", N)):
            for r in rows:
                for v in fn(r):
                    a = agg[v]
                    a[f"{tag}_n"] += 1
                    if tag == "ny":
                        a["ny_ord"] += r["ord"]
                        a["ny_ord_kor"] += r["ord_kor"]
                        a["ny_ord_chn"] += r["ord_chn"]
                    else:
                        a[f"{tag}_stor"] += r["stor"]
                        a[f"{tag}_sale"] += r["sale"]
                        if tag == "cy":
                            if r["stor"] >= 1000:
                                sts[v].append(r["sale"] / r["stor"] * 100)
                            if r["stor"] > tops[v][0]:
                                tops[v] = (r["stor"], r["sale"], r["part_cd"])
                            for k2 in ("kor_stor", "kor_sale", "chn_stor", "chn_sale"):
                                a[k2] += r[k2]
        vals = []
        for v, a in agg.items():
            vals.append({
                "value": v,
                "cy_n": int(a["cy_n"]), "cy_stor": a["cy_stor"], "cy_sale": a["cy_sale"],
                "cy_st": pct(a["cy_sale"], a["cy_stor"]),
                "cy_med_st": round(sorted(sts[v])[len(sts[v]) // 2], 1) if sts[v] else None,
                "cy_top": tops[v][2] or None, "cy_top_stor_share": pct(tops[v][0], a["cy_stor"]),
                "cy_st_ex_top": pct(a["cy_sale"] - tops[v][1], a["cy_stor"] - tops[v][0]) if a["cy_n"] > 1 else None,
                "cy_sale_share": pct(a["cy_sale"], tot["cy_sale"]),
                "kor_st": pct(a["kor_sale"], a["kor_stor"]) if a["kor_stor"] >= 300 else None,
                "chn_st": pct(a["chn_sale"], a["chn_stor"]) if a["chn_stor"] >= 300 else None,
                "kor_sale": a["kor_sale"], "chn_sale": a["chn_sale"],
                "kor_sale_share": pct(a["kor_sale"], tot["kor_sale"]), "chn_sale_share": pct(a["chn_sale"], tot["chn_sale"]),
                "ny_kor_share": pct(a["ny_ord_kor"], tot["ny_ord_kor"]), "ny_chn_share": pct(a["ny_ord_chn"], tot["ny_ord_chn"]),
                "ly_n": int(a["ly_n"]), "ly_st": pct(a["ly_sale"], a["ly_stor"]), "ly_sale": a["ly_sale"],
                "ny_n": int(a["ny_n"]), "ny_ord": a["ny_ord"], "ny_ord_share": pct(a["ny_ord"], tot["ny_ord"]),
            })
        vals.sort(key=lambda x: (-(x["cy_sale"]), -x["ny_ord"]))
        axes.append({"key": key, "name": ko, "derived": key in DERIVED, "values": vals})

    def card(r, tag):
        d = {k: r.get(k) for k in ["part_cd", "prdt_nm", "img", "tag_price"] + cols}
        if tag == "cy":
            d.update(stor=r["stor"], sale=r["sale"], st=pct(r["sale"], r["stor"]))
        else:
            d.update(ord=r["ord"])
        return d

    out = {
        "stem": stem, "item": item, "cols": cols, "seasons": {"cy": cy, "ly": ly, "ny": ny},
        "source": {"labels": "FNF.DASHFF.PREP_PRDT_PLAN (엑셀 기반 수기 라벨, 품번별 최다 값)",
                   "prep_rows": nrows, "sales": f"packs/{stem}.json internal.styles (26S·25S 마감 주 누적, 한국+중국+동남아)",
                   "orders": meta["seasons"].get("order_src", {}).get("kind", "")
                             + " " + meta["seasons"].get("order_src", {}).get("week", ""),
                   "spec": "이너라벨링값.xlsx Sheet1(아이템별 O 표시 컬럼)"},
        "missing": {"cy": mc, "ly": ml, "ny": mn},
        "totals": tot, "n": {"cy": len(C), "ly": len(L_), "ny": len(N)},
        "axes": axes,
        "styles_cy": [card(r, "cy") for r in sorted(C, key=lambda r: -r["sale"])],
        "styles_ny": [card(r, "ny") for r in sorted(N, key=lambda r: -r["ord"])],
    }
    f = ROOT / f"analysis/inner/{stem}.json"
    f.parent.mkdir(parents=True, exist_ok=True)
    f.write_text(json.dumps(out, ensure_ascii=False, indent=1, default=float), encoding="utf-8")
    print(f"[{stem}] PREP {nrows}줄 · 품번 {cy} {len(C)}/{len(S['cy_all'])} · {ly} {len(L_)}/{len(S['ly_all'])}"
          f" · {ny} {len(N)}/{len(S['ny_all'])} · 라벨 없음 {mc[:5]} {ml[:5]} {mn[:5]} → {f}")


if __name__ == "__main__":
    for s in sys.argv[1:]:
        main(s)

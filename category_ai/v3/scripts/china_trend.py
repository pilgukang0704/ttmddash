"""중국 지사 주간 리포트 여러 주 → 아이템별 주간 흐름 (티몰 카테고리 시장 증감 · MLB 증감 · MLB 순위).

원본: S3 s3://op-milkyway-pub-s3/mlb_ax/key_meeting_notes/<날짜>/*CN*W## weekly report.html
      (받아 둔 곳: category_ai/cache/key_meeting_notes/)
각 주를 china_weekly.py 로 풀고(cache/china_weekly_W##.json), build_pack.china_weekly() 로 아이템 몫을 뽑아
pack["china_weekly_trend"] = [{week, w0, m0, market_cat_week, market_cat_month, mlb_cat_week, mlb_cat_month, mlb_rank_month, top3_month}]
근거 경로 예: china_weekly_trend.W46.market_cat_month.yoy
실행: python -X utf8 v3/scripts/china_trend.py DJ TR SWT TR_28S SWT_28S
"""
import json
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
CA = HERE.parents[1]                       # category_ai
KMN = CA / "cache/key_meeting_notes"
V3 = HERE.parent
sys.path.insert(0, str(HERE))


def week_files():
    out = {}
    for f in KMN.rglob("*.html"):
        m = re.search(r"W(\d\d)\s*weekly report", f.name, re.I)
        if m:
            out[f"W{m.group(1)}"] = f
    return dict(sorted(out.items()))


def extract_all():
    res = {}
    for wk, f in week_files().items():
        dst = CA / f"cache/china_weekly_{wk}.json"
        if dst.exists() and "ACC_ALL_CAT_M" not in dst.read_text(encoding="utf-8")[:4000000] and "ACC_ALL_CAT_M" in f.read_text(encoding="utf-8"):
            dst.unlink()                             # 12/6 2차: ACC 표 없이 풀어 둔 옛 파일 → 다시 푼다(의류 키는 같음)
        if not dst.exists():
            r = subprocess.run([sys.executable, "-X", "utf8", str(HERE / "china_weekly.py"), "--src", str(f), "--out", str(dst)], capture_output=True, text=True)
            if r.returncode != 0:
                print(f"[{wk}] 실패: {r.stderr[-300:]}")
                continue
        res[wk] = dst
    return res


def mlb_rank(rows):
    for r in rows or []:
        if "MLB" in str(r.get("name") or "").upper():
            return dict(rank=r.get("rank"), share_pct=r.get("share_pct"), yoy=r.get("yoy"), last_rank=r.get("last_rank"))
    return None


def trend(item, files, sales=None, stem=None):
    import build_pack as BP
    import fetch_season as FS
    acc = BP.acc_grouped(item, stem or item)                       # 12/6 2차: ACC 는 티몰 ACC 표(china_weekly_acc), S/S 페이지는 비움(리포트가 26FW 뿐)
    if acc and sales and FS.parse_season(sales)[1] == "S":
        return []
    if acc and sales:
        BP.CY = FS.norm_season(sales)
    out = []
    keep = BP.ROOT
    tmp = Path(tempfile.mkdtemp())
    (tmp / "cache").mkdir()
    try:
        BP.ROOT = tmp
        for wk, f in files.items():
            shutil.copy(f, tmp / "cache/china_weekly.json")
            try:
                cw = BP.china_weekly_acc(item)[0] if acc else BP.china_weekly(item)[0]
            except Exception as e:  # 오래된 리포트는 상수 구조가 다를 수 있다
                print(f"  [{item} {wk}] 건너뜀: {e}")
                continue
            if not cw:
                continue
            per = cw.get("period") or {}
            allm = (cw.get("brand_rank_month") or {}).get("all") or (cw.get("brand_rank_month") or {}).get("cat") or []
            out.append(dict(week=wk, w0=per.get("w0"), m0=per.get("m0"), market_cat_week=cw.get("market_cat_week"), market_cat_month=cw.get("market_cat_month"),
                            mlb_cat_week=cw.get("mlb_cat_week"), mlb_cat_month=cw.get("mlb_cat_month"), mlb_rank_month=mlb_rank(allm),
                            top3_month=[dict(name=r.get("name"), share_pct=r.get("share_pct"), yoy=r.get("yoy")) for r in allm[:3]]))
    finally:
        BP.ROOT = keep
    return out


def md_section(tr):
    if not tr:
        return ""
    f = lambda d, k: "–" if not d or d.get(k) is None else (f"{d[k]:+.1f}%" if k == "yoy" and isinstance(d[k], (int, float)) else str(d[k]))
    o = ["## 12-T. 중국 지사 주간 리포트 — 주별 흐름 (`china_weekly_trend.<W##>.<키>`)",
         "- 원본: S3 mlb_ax/key_meeting_notes 의 CN 주간 리포트. 티몰 카테고리 = 신상(FW NEW) 시장, MLB = MLB 26FW 판매. yoy 는 작년 같은 기간 대비.",
         "| 주 | 기간 시작(주·월) | 시장 주간 yoy | 시장 4주 yoy | MLB 주간 yoy | MLB 4주 yoy | MLB 순위(4주) | 4주 상위 3 브랜드 |", "|---|---|---|---|---|---|---|---|"]
    for t in tr:
        r = t.get("mlb_rank_month") or {}
        top = " · ".join(x["name"] + " " + str(x["share_pct"]) + "%" for x in t.get("top3_month") or [])
        o.append(f"| {t['week']} | {t.get('w0')}·{t.get('m0')} | {f(t.get('market_cat_week'), 'yoy')} | {f(t.get('market_cat_month'), 'yoy')} | {f(t.get('mlb_cat_week'), 'yoy')} | {f(t.get('mlb_cat_month'), 'yoy')} | "
                 + (f"{r['rank']}위 ({r.get('share_pct')}%)" if r else "20위 밖") + " | " + f"{top} |")
    return "\n".join(o) + "\n"


def augment(stem, files):
    jf, mf = V3 / f"packs/{stem}.json", V3 / f"packs/{stem}.md"
    pack = json.loads(jf.read_text(encoding="utf-8"))
    tr = trend(stem.split("_")[0], files, (pack.get("meta") or {}).get("cy"), stem)
    pack["china_weekly_trend"] = {t["week"]: t for t in tr}
    jf.write_text(json.dumps(pack, ensure_ascii=False, default=str, indent=1), encoding="utf-8")
    md = mf.read_text(encoding="utf-8")
    head = "## 12-T. 중국 지사 주간 리포트"
    if head in md:
        a = md.index(head)
        b = md.find("\n## ", a + 5)
        md = md[:a] + (md[b + 1:] if b > 0 else "")
    b = md.find("\n## 12-I.")
    sec = md_section(tr)
    md = (md[:b + 1] + sec + "\n" + md[b + 1:]) if b > 0 else (md + "\n" + sec)
    mf.write_text(md, encoding="utf-8")
    print(f"[{stem}] 중국 주별 흐름 {len(tr)}주: " + ", ".join(f"{t['week']} 시장4주 {((t.get('market_cat_month') or {}).get('yoy'))} MLB4주 {((t.get('mlb_cat_month') or {}).get('yoy'))}" for t in tr))


if __name__ == "__main__":
    files = extract_all()
    print("주간 리포트:", list(files))
    for s in sys.argv[1:] or ["DJ"]:
        augment(s, files)

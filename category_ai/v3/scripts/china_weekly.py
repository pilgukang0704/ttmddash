"""중국 지사 주간 리포트(HTML)에서 카테고리 분석에 쓸 자료를 뽑는다 — 티몰 경쟁 브랜드 순위·경쟁사 상위 상품·시장 인사이트·MLB 상품 VOC.

사용:  python -X utf8 scripts/china_weekly.py            # 가장 최근 리포트 → cache/china_weekly.json
       python -X utf8 scripts/china_weekly.py --src "<리포트.html>"
리포트 원본: Total_Merchandising_Dashboard/Other_Teams/chn_01_W*.html (중국 지사가 수요일마다 갱신, 나중에는 S3)
자바스크립트 상수(CAT_B, COMP_TOP5_DATA 등)를 node 로 읽어 JSON 으로 바꾼다. 리포트 안의 스크립트는 실행하지 않고, 상수 값만 따로 평가한다.
"""
import argparse, glob, json, re, subprocess, sys, tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OT = ROOT.parent / "Other_Teams"
CONSTS = ["CAT_B", "CAT_B_W", "COMP_TOP5_DATA", "ALL_TOP", "ALL_TOP_W", "FEM_TOP", "FEM_TOP_W", "SPO_TOP", "SPO_TOP_W",
          "INSIGHT_M", "INSIGHT_W", "MLB_FW26_D", "MLB_FW26_D_W", "ALL_NEW_D", "ALL_NEW_D_W", "KPI_NEW_M", "KPI_NEW_W", "MKT_NEW_META"]
WINDOW = ["FW_VOCSEC"]
# 12/6 2차: ACC(용품) 표 — 티몰 시장·MLB 카테고리(cat)별 매출, 인사이트, 그룹(모자·가방·신발)·카테고리별 브랜드 순위. 숫자 상수(*_TOTAL 값 하나)는 뺀다
ACC_CONSTS = ["ACC_ALL_CAT_M", "ACC_ALL_CAT_W", "ACC_MLB_CAT_M", "ACC_MLB_CAT_W", "ACC_ALL_TOTAL_M", "ACC_ALL_TOTAL_W", "ACC_MLB_TOTAL_M", "ACC_MLB_TOTAL_W",
              "ACC_INSIGHT_M", "ACC_INSIGHT_W", "ACC_KPI_SUB_M", "ACC_KPI_SUB_W", "ACC_CAP_BRAND_M", "ACC_CAP_BRAND_W", "ACC_BAG_BRAND_M", "ACC_BAG_BRAND_W",
              "ACC_SHOES_BRAND_M", "ACC_SHOES_BRAND_W"]
ACC_BRAND_RE = r"const\s+(ACC_BRAND_[A-Z_]+?_M)\s*="                # 카테고리별 브랜드 순위(월), 예: ACC_BRAND_SNEAKERS_M · ACC_BRAND_CAP_M


def literal(t, start):
    j = start
    while t[j] in " \n\r\t":
        j += 1
    op = t[j]
    cl = {"[": "]", "{": "}"}[op]
    d, k, q = 0, j, None
    while True:
        c = t[k]
        if q:
            if c == "\\":
                k += 2
                continue
            if c == q:
                q = None
        elif c in "'\"`":
            q = c
        elif c == op:
            d += 1
        elif c == cl:
            d -= 1
            if d == 0:
                return t[j:k + 1]
        k += 1


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--src")
    ap.add_argument("--out", default=str(ROOT / "cache/china_weekly.json"))
    a = ap.parse_args()
    src = Path(a.src) if a.src else Path(sorted(glob.glob(str(OT / "chn_01_W*weekly report*.html")))[-1])
    t = src.read_text(encoding="utf-8")
    parts = {}
    for n in CONSTS:
        m = re.search(r"const\s+" + n + r"\s*=", t)
        if m:
            parts[n] = literal(t, m.end())
    for n in ACC_CONSTS:
        m = re.search(r"const\s+" + n + r"\s*=", t)
        if m and t[m.end():m.end() + 20].lstrip()[:1] in "[{":
            parts[n] = literal(t, m.end())
    for m in re.finditer(ACC_BRAND_RE, t):
        if t[m.end():m.end() + 20].lstrip()[:1] in "[{":
            parts[m.group(1)] = literal(t, m.end())
    for n in WINDOW:
        m = re.search(r"window\." + n + r"\s*=", t)
        if m:
            parts[n] = literal(t, m.end())
    # base64 사진은 뺀다(용량) — 외부 주소 사진만 남긴다
    for k in parts:
        parts[k] = re.sub(r"data:[a-z/+]+;base64,[A-Za-z0-9+/=]+", "", parts[k])
    js = "const vm=require('vm');const P=" + json.dumps(parts, ensure_ascii=False) + ";const out={};for(const k in P){try{out[k]=vm.runInNewContext('('+P[k]+')',{},{timeout:5000})}catch(e){out[k]={__error:String(e)}}}process.stdout.write(JSON.stringify(out));"
    with tempfile.NamedTemporaryFile("w", suffix=".js", delete=False, encoding="utf-8") as f:
        f.write(js)
        jf = f.name
    r = subprocess.run(["node", jf], capture_output=True, text=True, encoding="utf-8")
    if r.returncode:
        sys.exit(r.stderr[:2000])
    d = json.loads(r.stdout)
    wk = re.search(r"W(\d+)", src.name)
    d["_meta"] = dict(source=src.name, week=f"W{wk.group(1)}" if wk else None, meta=d.get("MKT_NEW_META"))
    Path(a.out).parent.mkdir(exist_ok=True)
    Path(a.out).write_text(json.dumps(d, ensure_ascii=False), encoding="utf-8")
    bad = [k for k, v in d.items() if isinstance(v, dict) and "__error" in v]
    print(f"{src.name} → {a.out}  상수 {len(d) - 1}개" + (f" · 실패 {bad}" if bad else ""))


if __name__ == "__main__":
    main()

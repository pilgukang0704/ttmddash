"""V3 게시 + 라운드 저장.  python -X utf8 v2/scripts/publish.py --label <이름> --note "<메모>"
 - v3/rounds/Rnn_<날짜>_<이름>/ 에 plan·text·backtest·site·scripts 사본
 - S3: s3://op-milkyway-pub-s3/mlb_ax/category_ai/v3/ (현재본) + v3/rounds/Rnn/ (라운드본)
"""
import argparse, datetime as dt, json, re, shutil, subprocess, sys
from pathlib import Path

V2 = Path(__file__).resolve().parents[1]
B = "s3://op-milkyway-pub-s3/mlb_ax/category_ai/v3"
PROFILE = "fnf-trend-dashboard"
URL = "https://static-dashff.fnf.co.kr/mlb_ax/category_ai/v3"


def up(src, dst):
    subprocess.run(["aws", "s3", "cp", str(src), dst, "--profile", PROFILE, "--content-type", "text/html; charset=utf-8",
                    "--cache-control", "max-age=300"], check=True, capture_output=True)


def round_links(rid, site_dir, base=None):
    """라운드 목록의 페이지 링크 — 전체 카테고리(index)와 같은 이름·순서·묶음(시즌 → APPAREL OUTER·INNER·BOTTOM / ACC HEADWEAR·SHOES·BAG·ACC ETC)."""
    import build_site as BS
    pre = base if base is not None else rid
    if not Path(site_dir).exists():
        return ""
    stems = [f.stem for f in Path(site_dir).glob("*.html") if f.stem != "index" and f.stem not in ("HD_A", "HD_B", "TR_codex") and not f.stem.endswith("_codex")]
    out = []
    for key, _, fn in BS.SEASON_GROUPS:
        ss = [x for x in stems if fn(x) and not x.startswith("GRP_")]
        if not ss:
            continue
        parts = []
        for g in BS.GROUPS:
            gs = sorted((x for x in ss if BS.ITEM_EN.get(x.split("_")[0], ("INNER", ""))[0] == g), key=BS.nav_key)
            gp = BS.GROUP_PAGES.get(g)
            head = [f'<a href="{pre}/{gp[0]}.html">개요</a>'] if gp and gp[0] in stems and gs else []
            if gs:
                parts.append(f'<span style="color:#888">{"ACC · " if g in BS.ACC_GROUPS else ""}{BS.glbl(g)}</span> '
                             + " · ".join(head + [f'<a href="{pre}/{x}.html">{BS.ITEMS.get(x.split("_")[0], x)}</a>' for x in gs]))
        out.append(f'<div><b>{"F/W" if key == "FW" else "S/S"}</b> — ' + " &nbsp;|&nbsp; ".join(parts) + "</div>")
    return f'<a href="{pre}/index.html">전체 카테고리</a>' + "".join(out)


def main():
    ap = argparse.ArgumentParser(); ap.add_argument("--label", required=True); ap.add_argument("--note", default="")
    ap.add_argument("--allow-broken-images", action="store_true", help="깨진 이미지가 있어도 게시")
    ap.add_argument("--site", default="site_round", help="게시할 화면 폴더(12/9 R55: 기본 site_round = 공식 게시 화면 · 옛 site/ 는 --site site 로만)")
    ap.add_argument("--rid", default="", help="라운드 번호를 정해서 쓴다(예: R54) — 없으면 rounds/ 다음 번호"); a = ap.parse_args()
    SD = V2 / a.site
    sys.path.insert(0, str(Path(__file__).resolve().parent)); import check_images   # 게시 전 이미지 깨짐 검사
    if check_images.main([], site_dir=SD) and not a.allow_broken_images:
        raise SystemExit("깨진 이미지가 있어 게시를 멈춤 — 고친 뒤 다시 돌리거나 --allow-broken-images 로 넘긴다")
    R = V2 / "rounds"; R.mkdir(exist_ok=True)
    n = max([int(m.group(1)) for p in R.iterdir() if (m := re.match(r"R(\d+)_", p.name))] + [0]) + 1
    rid = a.rid or f"R{n:02d}"
    dst = R / f"{rid}_{dt.date.today()}_{a.label}"
    for sub in ("plan", "packs", "analysis", "research", "agent", "scripts"):
        # plan/backup_* 는 v3/plan/ 원본 1벌만 둔다(12/15 정리: 회차마다 같은 백업 840MB가 복사돼 rounds/ 27GB가 됐음, 화면 빌드는 백업을 읽지 않음)
        shutil.copytree(V2 / sub, dst / sub, ignore=shutil.ignore_patterns("__pycache__", "_pooled.json", "backup_*"))
    shutil.copytree(SD, dst / "site", ignore=shutil.ignore_patterns("__pycache__", "*.txt"))
    (dst / "NOTE.md").write_text(f"# V3 {rid} · {dt.datetime.now():%Y-%m-%d %H:%M} · {a.label}\n\n{a.note}\n", encoding="utf-8")
    import tempfile
    tmp = Path(tempfile.mkdtemp())
    for f in SD.glob("*.html"):
        up(f, f"{B}/{f.name}")
        rf = tmp / f.name   # 라운드 사본: '라운드별 기록' 링크를 ../index.html 로
        rf.write_text(f.read_text(encoding="utf-8").replace('href="rounds/index.html"', 'href="../index.html"'), encoding="utf-8")
        up(rf, f"{B}/rounds/{rid}/{f.name}")
    # 12/26 R119: 보고서의 '프레젠테이션' 버튼이 여는 파일도 함께 올린다(따로 올리다 61개가 옛 판으로 남았던 것을 막음)
    pres = sorted((SD / "presentations").glob("*_summary.html")) if (SD / "presentations").is_dir() else []
    for f in pres:
        up(f, f"{B}/presentations/{f.name}")
    print(f"프레젠테이션 {len(pres)}개 올림")
    # 라운드 목록
    rows = []
    for p in sorted(R.iterdir()):
        m = re.match(r"(R\d+)_(\d{4}-\d\d-\d\d)_(.+)", p.name)
        if m:
            note = (p / "NOTE.md").read_text(encoding="utf-8").split("\n", 2)[-1].strip() if (p / "NOTE.md").exists() else ""
            lk = round_links(m[1], p / "site")
            rows.append(f'<tr><td><b>{m[1]}</b></td><td>{m[2]}</td><td>{m[3]}</td><td>{lk}</td><td>{note}</td></tr>')
    idx = V2 / "rounds/_index.html"
    idx.write_text('<!doctype html><meta charset="utf-8"><title>V3 라운드</title><style>body{font:14px/1.6 "Malgun Gothic",sans-serif;background:#f2f2f0;padding:24px}table{border-collapse:collapse;background:#fff}td,th{padding:8px 12px;border-bottom:1px solid #eee;text-align:left;vertical-align:top}</style><h2>카테고리 AI V3 — 라운드</h2><table><tr><th>라운드</th><th>날짜</th><th>이름</th><th>보고서</th><th>메모</th></tr>' + "".join(reversed(rows)) + "</table>", encoding="utf-8")
    up(idx, f"{B}/rounds/index.html")
    import sys as _s; _s.path.insert(0, str(Path(__file__).resolve().parents[2] / "scripts")); import rounds_all; rounds_all.publish()  # V1·V2·V3 통합 목록
    print(f"저장: {dst}\n현재본: {URL}/DJ.html · {URL}/TR.html · {URL}/SWT.html · {URL}/TS.html · {URL}/TR_28S.html · {URL}/SWT_28S.html · {URL}/TS_28S.html\n라운드: {URL}/rounds/{rid}/index.html · 목록 {URL}/rounds/index.html")


if __name__ == "__main__":
    main()

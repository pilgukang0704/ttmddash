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


def main():
    ap = argparse.ArgumentParser(); ap.add_argument("--label", required=True); ap.add_argument("--note", default="")
    ap.add_argument("--allow-broken-images", action="store_true", help="깨진 이미지가 있어도 게시"); a = ap.parse_args()
    sys.path.insert(0, str(Path(__file__).resolve().parent)); import check_images   # 게시 전 이미지 깨짐 검사
    if check_images.main([]) and not a.allow_broken_images:
        raise SystemExit("깨진 이미지가 있어 게시를 멈춤 — 고친 뒤 다시 돌리거나 --allow-broken-images 로 넘긴다")
    R = V2 / "rounds"; R.mkdir(exist_ok=True)
    n = max([int(m.group(1)) for p in R.iterdir() if (m := re.match(r"R(\d+)_", p.name))] + [0]) + 1
    rid = f"R{n:02d}"
    dst = R / f"{rid}_{dt.date.today()}_{a.label}"
    for sub in ("plan", "packs", "analysis", "research", "agent", "site", "scripts"):
        shutil.copytree(V2 / sub, dst / sub, ignore=shutil.ignore_patterns("__pycache__", "_pooled.json"))
    (dst / "NOTE.md").write_text(f"# V3 {rid} · {dt.datetime.now():%Y-%m-%d %H:%M} · {a.label}\n\n{a.note}\n", encoding="utf-8")
    import tempfile
    tmp = Path(tempfile.mkdtemp())
    for f in (V2 / "site").glob("*.html"):
        up(f, f"{B}/{f.name}")
        rf = tmp / f.name   # 라운드 사본: '라운드별 기록' 링크를 ../index.html 로
        rf.write_text(f.read_text(encoding="utf-8").replace('href="rounds/index.html"', 'href="../index.html"'), encoding="utf-8")
        up(rf, f"{B}/rounds/{rid}/{f.name}")
    # 라운드 목록
    rows = []
    for p in sorted(R.iterdir()):
        m = re.match(r"(R\d+)_(\d{4}-\d\d-\d\d)_(.+)", p.name)
        if m:
            note = (p / "NOTE.md").read_text(encoding="utf-8").split("\n", 2)[-1].strip() if (p / "NOTE.md").exists() else ""
            lk = " · ".join(f'<a href="{m[1]}/{k}.html">{v}</a>' for k, v in (("DJ", "다운"), ("TR", "트레이닝"), ("SWT", "스웨터"), ("TS", "티셔츠"), ("TR_28S", "트레이닝 28S"), ("SWT_28S", "스웨터 28S"), ("TS_28S", "티셔츠 28S"), ("HD", "후드"), ("UBC_28S", "볼캡 28S"), ("GRP_HEADWEAR", "모자 개요"), ("SBC_28S", "스트럭쳐 볼캡 28S"), ("CRB_28S", "크로스백 28S"), ("SNK_28S", "스니커즈 28S"), ("MT", "맨투맨"), ("PT", "트레이닝 팬츠"), ("WJ", "바람막이"), ("JP", "점퍼"), ("DP", "데님"), ("WP_28S", "우븐 팬츠 28S"), ("WJ_28S", "바람막이 28S"), ("SM_28S", "우븐 반바지 28S"), ("MT_28S", "맨투맨 28S"), ("PT_28S", "트레이닝 팬츠 28S"), ("SP_28S", "니트 반바지 28S"), ("DP_28S", "데님 28S"), ("PQ_28S", "카라 티셔츠 28S"), ("JP_28S", "점퍼 28S"), ("HD_28S", "후드 28S"), ("OP_28S", "원피스 28S"), ("SK_28S", "스커트 28S"), ("TO_28S", "탑 28S"), ("DR_28S", "데님셔츠 28S"), ("WS_28S", "우븐셔츠 28S"), ("DS_28S", "진스커트 28S"), ("DV", "다운베스트"), ("WS", "우븐셔츠"), ("PD", "패딩점퍼"), ("FD", "플리스"), ("DK", "데님재킷"), ("DR", "데님셔츠 F/W"), ("SK", "스커트 F/W"), ("RS_28S", "반팔맨투맨 28S"), ("DK_28S", "데님재킷 28S")) if (p / "site" / f"{k}.html").exists())
            rows.append(f'<tr><td><b>{m[1]}</b></td><td>{m[2]}</td><td>{m[3]}</td><td>{lk}</td><td>{note}</td></tr>')
    idx = V2 / "rounds/_index.html"
    idx.write_text('<!doctype html><meta charset="utf-8"><title>V3 라운드</title><style>body{font:14px/1.6 "Malgun Gothic",sans-serif;background:#f2f2f0;padding:24px}table{border-collapse:collapse;background:#fff}td,th{padding:8px 12px;border-bottom:1px solid #eee;text-align:left;vertical-align:top}</style><h2>카테고리 AI V3 — 라운드</h2><table><tr><th>라운드</th><th>날짜</th><th>이름</th><th>보고서</th><th>메모</th></tr>' + "".join(reversed(rows)) + "</table>", encoding="utf-8")
    up(idx, f"{B}/rounds/index.html")
    import sys as _s; _s.path.insert(0, str(Path(__file__).resolve().parents[2] / "scripts")); import rounds_all; rounds_all.publish()  # V1·V2·V3 통합 목록
    print(f"저장: {dst}\n현재본: {URL}/DJ.html · {URL}/TR.html · {URL}/SWT.html · {URL}/TS.html · {URL}/TR_28S.html · {URL}/SWT_28S.html · {URL}/TS_28S.html\n라운드: {URL}/rounds/{rid}/index.html · 목록 {URL}/rounds/index.html")


if __name__ == "__main__":
    main()

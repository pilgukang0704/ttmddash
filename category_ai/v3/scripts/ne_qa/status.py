"""12/21 전체 페이지 새 판 전환 상태표 — 누락 점검용.
사용: python -X utf8 scripts/ne_qa/status.py [--md review/new/STATUS.md]
페이지마다: 새 판(data-r84 화면 코드) · 핵심 인사이트 · 발표본 파일 · 메인 목록 프레젠테이션 버튼 · 최근 검토(review/new/<STEM>_review.md 결과) · 공개본 일치(--live)
"""
import hashlib
import re
import sys
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
SITE = ROOT / "site_round"
PUB = "https://static-dashff.fnf.co.kr/mlb_ax/category_ai/v3/"
live = "--live" in sys.argv
pages = sorted(p.stem for p in SITE.glob("*.html") if p.stem != "index" and not re.search(r"_r\d+$", p.stem))
rows = []
for s in pages:
    h = (SITE / f"{s}.html").read_text(encoding="utf-8", errors="ignore")
    ne = "data-r84" in h
    ins = "neInsJs" in h
    deck = (SITE / "presentations" / f"{s}_summary.html").exists()
    btn = "presentations/" + s + "_summary.html" in h
    rv = ROOT / "review/new" / f"{s}_review.md"
    rres = ""
    if rv.exists():
        t = rv.read_text(encoding="utf-8")
        rres = "문제 0" if "## 문제 없음" in t else "문제 " + str(t.split("## 문제", 1)[1].count("\n- "))
    lv = ""
    if live:
        try:
            b = urllib.request.urlopen(PUB + s + ".html?v=st", timeout=20).read()
            lv = "같음" if hashlib.md5(b).hexdigest() == hashlib.md5((SITE / f"{s}.html").read_bytes()).hexdigest() else "다름"
        except Exception as e:
            lv = "오류"
    grp = "GRP" if s.startswith("GRP_") else ("28S" if s.endswith("_28S") else "FW")
    rows.append((grp, s, ne, ins, deck, btn, rres, lv))
done = [r for r in rows if r[2] and r[3] and ((r[4] and r[5]) or r[0] == "GRP") and r[6] == "문제 0"]  # 12/22 그룹 개요는 발표본 없음(8쪽 품목 요약 틀이 그룹에 맞지 않음)
out = [f"# 새 판 전환 상태 — 전체 {len(rows)}페이지 중 완료 {len(done)}", "",
       "| 묶음 | 페이지 | 새 판 화면 | 인사이트 | 발표본 | 버튼 | 검토 | 공개본 |", "|---|---|---|---|---|---|---|---|"]
for g, s, ne, ins, deck, btn, rres, lv in sorted(rows):
    o = lambda x: "○" if x else "—"
    dk, bt = (("해당 없음", "해당 없음") if g == "GRP" else (o(deck), o(btn)))
    out.append(f"| {g} | {s} | {o(ne)} | {o(ins)} | {dk} | {bt} | {rres or '—'} | {lv or '—'} |")
txt = "\n".join(out) + "\n"
if "--md" in sys.argv:
    (ROOT / sys.argv[sys.argv.index("--md") + 1]).write_text(txt, encoding="utf-8")
print(txt)

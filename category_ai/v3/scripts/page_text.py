"""빌드된 화면 텍스트 전체(접힘 포함)를 review/clarity/<STEM>_page.txt 로 뽑는다 — 사람 읽기 단계용(WRITING_STANDARD §3).
usage: python scripts/page_text.py <STEM> [--src site_round]"""
import sys
from pathlib import Path
from playwright.sync_api import sync_playwright
ROOT = Path(__file__).resolve().parents[1]
def main():
    a = sys.argv[1:]; src = "site_round"
    if "--src" in a:
        i = a.index("--src"); src = a[i + 1]; del a[i:i + 2]
    out = ROOT / "review/clarity"; out.mkdir(parents=True, exist_ok=True)
    with sync_playwright() as p:
        b = p.chromium.launch()
        for st in a:
            pg = b.new_page(viewport={"width": 1440, "height": 1000}); errs = []
            pg.on("pageerror", lambda e: errs.append(str(e)))
            pg.goto((ROOT / src / f"{st}.html").as_uri()); pg.wait_for_timeout(2500)
            pg.evaluate("document.querySelectorAll('details').forEach(d=>d.open=true)")
            t = pg.inner_text("body"); (out / f"{st}_page.txt").write_text(t, encoding="utf-8")
            print(f"[{st}] {len(t.splitlines())}줄 · 스크립트 오류 {len(errs)}" + (f" {errs[:2]}" if errs else "")); pg.close()
        b.close()
if __name__ == "__main__":
    main()

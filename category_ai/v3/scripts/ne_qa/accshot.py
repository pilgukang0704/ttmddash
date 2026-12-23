import sys
from pathlib import Path
from playwright.sync_api import sync_playwright
stem, out = sys.argv[1], Path(sys.argv[2])
with sync_playwright() as p:
    b = p.chromium.launch(); pg = b.new_page(viewport={"width": 1440, "height": 1000}); errs=[]
    pg.on("pageerror", lambda e: errs.append(str(e)))
    pg.goto(Path(f"site_round/{stem}.html").resolve().as_uri())
    pg.wait_for_function("document.body.getAttribute('data-accv2')==='1'", timeout=30000); pg.wait_for_timeout(1500)
    pg.evaluate("document.querySelectorAll('details').forEach(d=>d.open=true)"); pg.wait_for_timeout(500)
    for sel, nm in (("#c1", "p1"), ("#c4", "p3"), (".l10, #pt2", "bars")):
        el = pg.locator(sel).first
        try: el.screenshot(path=str(out / f"{stem}_{nm}.png"))
        except Exception as e: print("shot fail", sel, e)
    t = pg.evaluate("document.body.innerText")
    (out / f"{stem}_acc_text.txt").write_text(t, encoding="utf-8")
    print("errors", errs[:3])
    b.close()

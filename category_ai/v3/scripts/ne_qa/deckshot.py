"""발표본 쪽 캡처 — 사용: deckshot.py <out_dir> <deck.html> [쪽 번호...]"""
import sys, os
from playwright.sync_api import sync_playwright
out, f = sys.argv[1], sys.argv[2]; pages = [int(x) for x in sys.argv[3:]] or list(range(1, 9))
os.makedirs(out, exist_ok=True)
with sync_playwright() as p:
    b = p.chromium.launch(); pg = b.new_page(viewport={'width': 1500, 'height': 845})
    pg.goto('file:///' + f); pg.evaluate("document.querySelectorAll('img').forEach(i=>i.loading='eager')"); pg.wait_for_timeout(6000)
    for i in range(1, max(pages) + 1):
        if i in pages:
            pg.wait_for_timeout(1200); pg.screenshot(path=os.path.join(out, f"{os.path.basename(f)[:6]}_s{i}.png"))
        pg.keyboard.press('ArrowRight'); pg.wait_for_timeout(400)
    b.close()

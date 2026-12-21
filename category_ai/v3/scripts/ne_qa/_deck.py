import sys
from playwright.sync_api import sync_playwright
js=open(sys.argv[1],encoding='utf8').read()
with sync_playwright() as p:
    b=p.chromium.launch()
    for f in sys.argv[2:]:
        pg=b.new_page(viewport={'width':1600,'height':900}); pg.goto('file:///'+f)
        pg.evaluate("document.querySelectorAll('img').forEach(i=>i.loading='eager')"); pg.wait_for_timeout(7000)
        print(f.split('/')[-1], pg.evaluate(js)); pg.close()
    b.close()

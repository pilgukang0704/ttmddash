import sys
from playwright.sync_api import sync_playwright
f,js=sys.argv[1],open(sys.argv[2],encoding='utf8').read()
with sync_playwright() as p:
    b=p.chromium.launch(); pg=b.new_page(viewport={'width':1440,'height':1000})
    pg.goto('file:///'+f); pg.wait_for_timeout(11000)
    print(pg.evaluate(js)); b.close()

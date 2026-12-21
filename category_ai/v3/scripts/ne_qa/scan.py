import os, sys, re
from playwright.sync_api import sync_playwright
f=sys.argv[1]; toks=sys.argv[2].split('|')
with sync_playwright() as p:
    b=p.chromium.launch(); pg=b.new_page(viewport={'width':1440,'height':1000}); errs=[]
    pg.on('pageerror', lambda e: errs.append(str(e)))
    pg.goto('file:///'+os.path.abspath(f).replace('\\','/')); pg.wait_for_timeout(9000)
    opened=pg.evaluate("document.querySelectorAll('details[open]').length")
    pg.evaluate("document.querySelectorAll('details').forEach(d=>d.open=true)")
    t=pg.evaluate("document.querySelector('main')?document.querySelector('main').innerText:document.body.innerText")
    open(sys.argv[3],'w',encoding='utf-8').write(t)
    print('errors',errs[:5],'open_at_start',opened,'chars',len(t))
    for k in toks:
        hits=[m.start() for m in re.finditer(re.escape(k),t)]
        print(f'[{k}] {len(hits)}', ' || '.join(t[max(0,h-70):h+50].replace('\n',' ') for h in hits[:4]))
    b.close()

import sys,json,pathlib
from playwright.sync_api import sync_playwright
D=pathlib.Path(sys.argv[1]); out={}
JS=r"""()=>[...document.querySelectorAll('#pt2 .lmRow')].map(r=>({n:(r.dataset.life||''),t:(r.querySelector('.sh.life-head')?.textContent||'').replace(/\s+/g,' ').trim(),d:(r.querySelector('.brief-line')?.textContent||'').replace(/\s+/g,' ').trim()}))"""
with sync_playwright() as p:
    b=p.chromium.launch()
    for f in sorted(D.glob("*.html")):
        if f.stem=="index" or f.stem.startswith(("GRP","_")): continue
        pg=b.new_page(viewport={"width":1440,"height":900}); pg.goto(f.as_uri(),wait_until="load",timeout=90000); pg.wait_for_timeout(900); out[f.stem]=pg.evaluate(JS); pg.close()
    b.close()
json.dump(out,open(sys.argv[2],"w",encoding="utf-8"),ensure_ascii=False,indent=1); print(len(out))

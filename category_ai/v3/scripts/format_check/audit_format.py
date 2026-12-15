import sys, json, pathlib
from playwright.sync_api import sync_playwright
D = pathlib.Path(sys.argv[1])
JS = r"""() => {
 const vis=e=>{if(!e)return false;const r=e.getBoundingClientRect();return r.width>0&&r.height>0};
 const q=s=>document.querySelector(s), qa=s=>[...document.querySelectorAll(s)];
 const txt=e=>e?e.textContent.replace(/\s+/g,' ').trim():null;
 const life=qa('#pt2 .lmRow');
 const parts=qa('.rsec.part, [id^=c]').length;
 const c1=qa('#c1 .sec>.sec-h, #c1 > .sec-h').filter(vis);
 return {
  title:txt(q('h1')), strategy:txt(q('.u7st, h2')),
  lead:!!txt(q('.brief-lead')), leadLen:(txt(q('.brief-lead'))||'').length, briefLabel:txt(q('.brief-label')),
  pair:qa('.brief-pair .brief-item').filter(vis).length, pairLabels:qa('.brief-pair .brief-item').map(b=>qa.call?0:0).length,
  pairAttr:qa('.brief-pair .brief-item').filter(b=>/·/.test(b.innerText.split('\n')[1]||'')).length,
  metricsCount:/개 → \d+개/.test(txt(q('.brief-metrics'))||''), metricsQty:/pcs/.test(txt(q('.brief-metrics'))||''), basisFold:!!q('#ptH details'),
  lifeRows:life.length, lifeHead:life.filter(r=>vis(r.querySelector('.sh.life-head'))).length, lifeDelta:life.filter(r=>vis(r.querySelector('.brief-line .note'))).length,
  lifeLocal:life.filter(r=>vis(r.querySelector('.life-local'))).length, lifeFold:life.filter(r=>vis(r.querySelector('details'))).length,
  lifeHeadLens:life.map(r=>(txt(r.querySelector('.sh.life-head'))||'').length), lifeNote:txt(q('#pt2 .l3G')), lifeSum:/합계/.test(txt(q('#pt2'))||''),
  partsVisible:['c1','c3','c4','c5','c7'].map(id=>vis(document.getElementById(id))), partTitles:['c1','c3','c4','c5','c7'].map(id=>txt(document.querySelector('#'+id+' .ph h2, #'+id+'>h2, #'+id+' h2'))),
  c1secs:c1.length, c1titles:c1.map(txt), soOpen:qa('#c1 .so-open').filter(vis).length, c1lab:!!q('#c1lab'), labCards:qa('#c1lab .u7lc').length, labEx:qa('#c1lab .u7lc .example').length,
  mk:!!q('#market-signals'), mkRows:qa('#market-signals .mk-top .mk-row').length, mkPh:qa('#market-signals .mk-gallery a').length, mkCompare:!!qa('#market-signals button, #market-signals summary').find(e=>/사진 비교/.test(e.textContent)), mkFold:!!q('#market-signals details'),
  mkCards:qa('#c3 .u7mk, #c3 .sit, #c3 [id^=sit-]').length,
  prod:!!q('#c5prod'), prodGroups:qa('#c5prod .u7g').length, prodMain:qa('#c5prod .u7g.main').length, prodCards:qa('#c5prod .u7n, #c5prod .u7c').length,
  matrix:!!q('#c5 table, #c5 .mx, #mx, .matrix'), dec:qa('#c7 .dcard, #c7 .dq, #c7 [id^=dec]').length, decRec:qa('#c7 .rec, #c7 .dreco').length,
  pend:qa('.pend').filter(vis).length, pendIds:['end_sales','end_market','end_dna','end_line','end_plan'].map(id=>vis(document.getElementById(id))),
  nav:qa('nav.cnav a').map(txt).join('|'), details:qa('details').filter(vis).length, h:document.documentElement.scrollHeight,
  oldWhy:qa('b').filter(b=>vis(b)&&/^왜\?/.test(b.textContent)).length, oldSo:qa('b').filter(b=>vis(b)&&/^그래서 /.test(b.textContent)).length,
  ids:qa('main [id], body > [id], .rsec[id]').map(e=>e.id).filter(i=>/^(pt|c\d|end_|market|ptH)/.test(i)).slice(0,40).join(',')
 }}"""
res={}
with sync_playwright() as p:
    b=p.chromium.launch()
    for f in sorted(D.glob("*.html")):
        if f.stem=="index" or f.stem.startswith("_"): continue
        errs=[]; pg=b.new_page(viewport={"width":1440,"height":900}); pg.on("pageerror",lambda e:errs.append(str(e)[:160]))
        try:
            pg.goto(f.as_uri(),wait_until="load",timeout=90000); pg.wait_for_timeout(1200); m=pg.evaluate(JS); m["errs"]=errs
        except Exception as e: m={"fail":str(e)[:200]}
        res[f.stem]=m; pg.close()
    b.close()
json.dump(res,open(sys.argv[2],"w",encoding="utf-8"),ensure_ascii=False,indent=1); print(len(res))

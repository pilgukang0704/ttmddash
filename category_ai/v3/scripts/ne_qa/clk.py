import sys
from playwright.sync_api import sync_playwright
f=sys.argv[1]
with sync_playwright() as p:
    b=p.chromium.launch(); pg=b.new_page(viewport={'width':1440,'height':1000})
    pg.goto('file:///'+f); pg.wait_for_timeout(12000)
    for sel in ['#c2r .r82pc','#sit-0 .pc, #sit-0 button','#sit-6 button.pc','#c5 #mx img']:
        el=pg.locator(sel).first
        try:
            el.scroll_into_view_if_needed(); el.click(timeout=3000); pg.wait_for_timeout(700)
            t=pg.evaluate("(()=>{const m=document.getElementById('mdl'); return m? (getComputedStyle(m).display+' | '+m.innerText.replace(/\\s+/g,' ').slice(0,260)) : 'no mdl'})()")
            print(sel,'->',t)
            pg.screenshot(path='cap82/click_'+sel[:6].replace('#','').replace(' ','')+'.png')
            pg.keyboard.press('Escape'); pg.wait_for_timeout(300)
            pg.evaluate("(()=>{const m=document.getElementById('mdl'); if(m){m.classList.remove('on'); m.style.display='';} document.querySelectorAll('.mdl .x, .mdl [data-x]').forEach(x=>x.click());})()")
        except Exception as e: print(sel,'ERR',str(e)[:120])
    print('gal links',pg.evaluate("document.querySelectorAll('.r82gal a[href^=http]').length"),'u7pk onclick',pg.evaluate("document.querySelectorAll('.u7pk [onclick]').length"))
    b.close()

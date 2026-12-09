"""화면 틀 검수기 — 브라우저로 페이지를 열고 접힘을 모두 펼친 뒤 깨진 곳을 잰다 (12/7 보고서 재설계 틀).

사용: python -X utf8 scripts/qa_layout.py TR DJ ... [--dir site_proto] [--shot]
  --dir   : 검사할 HTML 폴더(기본 site_proto)
  --shot  : review/qa_shots/<STEM>_*.png 로 섹션별 캡처도 남김(사람 눈 검수용)
  종료코드 1 = ✗ 있음.

점검(✗)
  세로 깨짐   : 긴 글(13자+)이 폭 70px 미만·높이 60px 초과 칸에 갇힘(표 칸 제외) — 블록을 옮겨 조상 CSS 를 잃은 경우
  줄 안 격자  : 문단·목록 안 굵은 글씨(b·strong·span)가 grid/flex 로 바뀜 — 문장이 세로로 쪼개짐
  넘침        : 섹션 오른쪽 밖으로 나간 블록(가로 스크롤 상자 안 표 제외)
  카드 잘림   : 상품·시장 카드(.pc·.mc)·주력 줄·라인 카드 안 글자가 overflow 로 잘림(2줄 말줄임 상품명 제외)
  카드 세로 쌓임: 넓은 섹션 안 카드 묶음(3장+)이 한 줄에 1장씩 쌓임(묶음 폭이 쪼그라듦)
  표 잘림     : 부모보다 넓은 표가 가로 스크롤 없이 잘림
  틀 순서     : layout 이 있는 파트에서 섹션 수 ≠ layout 수, 또는 섹션 헤드라인(h3.sec-h) 없음
  제목 크기   : 파트 안 제목 크기가 정해진 단계(28·22·20·18·16·15·14·13) 밖
"""
import json
import sys
from pathlib import Path

from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parents[1]

JS = r"""async () => {
 document.querySelectorAll('img[loading=lazy]').forEach(i=>i.loading='eager');
 document.querySelectorAll('main details').forEach(d=>d.open=true);
 await new Promise(r=>setTimeout(r,1200));
 const M=document.querySelector('main')||document.body, out={narrow:[],inlineGrid:[],overflow:[],cardClip:[],tableClip:[],frame:[],heading:[],cardStack:[]};
 const T=e=>e.textContent.trim().replace(/\s+/g,' ').slice(0,24), sec=e=>(e.closest('section')||{}).id||'?';
 M.querySelectorAll('*').forEach(e=>{const r=e.getBoundingClientRect(); if(!r.width) return; const t=e.textContent.trim();
   if(t.length>12&&r.width<70&&r.height>60&&!e.closest('td,th')&&![...e.children].some(c=>c.getBoundingClientRect().height>60)) out.narrow.push(sec(e)+':'+T(e));});
 M.querySelectorAll('p b,p strong,p span,li b,li strong,li span').forEach(e=>{const d=getComputedStyle(e).display; if((d==='grid'||d==='flex')&&e.getBoundingClientRect().width) out.inlineGrid.push(sec(e)+':'+T(e));});
 const scrollable=e=>{for(let a=e;a&&a!==M;a=a.parentElement){const s=getComputedStyle(a); if(/auto|scroll/.test(s.overflowX)) return true;} return false;};
 M.querySelectorAll('section').forEach(s=>{const sr=s.getBoundingClientRect(); if(!sr.width) return;
   s.querySelectorAll('div,figure,img,p,table,ul').forEach(e=>{const r=e.getBoundingClientRect(); if(r.width&&r.right>sr.right+6&&!scrollable(e)&&!e.closest('#mx')) out.overflow.push(s.id+':'+e.tagName+'.'+String(e.className).split(' ')[0]);});});
 M.querySelectorAll('.pc,.mc,.r3r,.lnx,.r4>div,.dna5>div').forEach(c=>{if(!c.getBoundingClientRect().width) return;
   c.querySelectorAll('*').forEach(e=>{if(e.childElementCount||!e.textContent.trim()) return; const s=getComputedStyle(e); if(s.display==='none') return; const r=e.getBoundingClientRect();
     for(let a=e.parentElement;a&&a!==c.parentElement;a=a.parentElement){const as=getComputedStyle(a); if(as.overflowY!=='visible'||as.overflow!=='visible'){const ar=a.getBoundingClientRect();
       const clamp=s.webkitLineClamp&&s.webkitLineClamp!=='none', ell=s.textOverflow==='ellipsis';
       if(r.top>=ar.bottom-2||(r.bottom>ar.bottom+2&&!clamp&&!ell&&e.scrollHeight<=e.clientHeight+2)){out.cardClip.push(sec(c)+':'+String(c.className).split(' ')[0]+'>'+e.className+':'+T(e)); break;}}}});});
 M.querySelectorAll('table').forEach(x=>{const p=x.parentElement; if(!x.offsetWidth) return; if(x.getBoundingClientRect().width>p.getBoundingClientRect().width+4&&!scrollable(x)&&getComputedStyle(x).display!=='block') out.tableClip.push(sec(x)+':'+x.className);});
 M.querySelectorAll('.pcs,.mcs,.r3k,.r3g,.dsc').forEach(b=>{const cs=[...b.children].filter(c=>c.getBoundingClientRect().width); if(cs.length<3) return; const xs=new Set(cs.map(c=>Math.round(c.getBoundingClientRect().left))); const sw=b.parentElement.getBoundingClientRect().width; if(xs.size===1&&sw>3*132) out.cardStack.push(sec(b)+':'+String(b.className).split(' ')[0]+'<'+String(b.parentElement.className).split(' ')[0]+' '+cs.length+'장 한 줄에 1장');});
 const LY=((window.__D||{}).a||{}).layout||{}, want=['sales','dna','plan'].reduce((n,k)=>n+(Array.isArray(LY[k])?LY[k].length:0),0), secs=[...M.querySelectorAll('.sec')];
 if(want&&secs.length!==want) out.frame.push('섹션 '+secs.length+' ≠ layout '+want);
 secs.forEach((x,i)=>{if(!x.querySelector(':scope>h3.sec-h')) out.frame.push('섹션 '+i+': 헤드라인 없음');});
 const OK=new Set([28,22,20,18,16,15,14,13]);
 M.querySelectorAll('section.rsec.part h2,section.rsec.part h3,section.rsec.part h4').forEach(h=>{if(!h.getBoundingClientRect().width) return; const f=Math.round(parseFloat(getComputedStyle(h).fontSize)); if(!OK.has(f)) out.heading.push(sec(h)+':'+f+'px:'+T(h));});
 for(const k in out) out[k]=[...new Set(out[k])];
 return out;}"""


def main(argv):
    stems = [a for a in argv if not a.startswith("--")]
    d = "site_proto"
    if "--dir" in argv:
        d = argv[argv.index("--dir") + 1]
        stems = [s for s in stems if s != d]
    shot = "--shot" in argv
    site = ROOT / d
    bad = 0
    with sync_playwright() as p:
        br = p.chromium.launch()
        pg = br.new_page(viewport={"width": 1568, "height": 900})
        for st in stems:
            pg.goto((site / f"{st}.html").as_uri(), wait_until="networkidle")
            pg.wait_for_function("document.readyState==='complete'", timeout=60000)   # file:// 에서 networkidle 이 문서 다 읽기 전에 끝나는 일이 있다
            r = pg.evaluate(JS)
            n = sum(len(v) for v in r.values())
            bad += n > 0
            print(f"{'✗' if n else '✓'} {st}: " + (" · ".join(f"{k} {len(v)}" for k, v in r.items() if v) or "문제 0"))
            for k, v in r.items():
                for x in v[:6]:
                    print(f"    {k}: {x}")
            if shot:
                od = ROOT / "review" / "qa_shots"
                od.mkdir(parents=True, exist_ok=True)
                for i, h in enumerate(pg.query_selector_all("main section.rsec.part")):
                    h.screenshot(path=str(od / f"{st}_{i:02d}.png"))
        br.close()
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))

"""R82 — R81 축약판에 사진을 되살린다(로컬 검토본, 게시 전). 글은 R81처럼 줄이고, 사람·상품 사진과 클릭(링크·판매·발주 실적)은 R79처럼 둔다.
입력  new/r79/<STEM>_r80.html (ne_r80_layout.py 결과)
출력  new/r79/<STEM>_r82.html
남기는 기준: 인사이트 문장 1개 + 그 문장을 보여 주는 그림·표 1개. 뺀 블록은 원고 JSON·계산 파일에 그대로 있다(화면에서만 지움).
  PART 01  ② 라이프스타일 사진 표 · ④ 컬럼별 순위 표·사진 · ⑤ 라벨값 하나씩 · ⑥ 조합 · ⑦ 칸 안 사양 · ⑧ 컬러 상세 접힘 · 근거 숫자 표 → 뺌
  PART 02  출처별 원자료(관련 상품 사진·전체 자료·근거 숫자) → 뺌(출처마다 결론 줄과 핵심 숫자만), 기사 → 부록
  PART 04  모델 수 띠 · 유지 110개 목록(#c5prod) · 제안 구성 내역(#bridge) · 근거 자료 접힘 · 라인별 자세히 · 물량 계산 상세 → 뺌, 매트릭스는 남김
  부록     뺀 모델 목록 · 숫자로 본 핵심 근거 → 뺌
  python scripts/ne_r82_trim.py TS_28S
  R81과 다른 점: ② 라이프스타일·지역 사진 카드, ④ 컬럼별 1위·꼴찌 사진(누르면 스타일 카드), 컬러 사진 접힘, 시장 관련 상품 사진(누르면 원문 링크), 무신사·티몰·경쟁사·인스타·RED 사진 모음을 남긴다.
"""
import os as _os, sys as _sys; _sys.path.insert(0, _os.path.dirname(_os.path.abspath(__file__)))
from ne_season import SN as _SN   # 12/21 A2 시즌 매핑(scripts/ne_season.py)
import sys
from pathlib import Path
import json

ROOT = Path(__file__).resolve().parents[1]

JS = fr"""
<script>var FX=__FX__;</script>
<style>
.r81vol{{font-size:14.5px;line-height:1.7;margin:6px 0 18px;padding:10px 14px;background:#f8fafc;border:1px solid #e5e7eb;border-radius:10px}}
#c1lab .ncard.crc{{padding-bottom:10px}}
.r82pc{{border:0;background:none;padding:0;cursor:pointer}}
#c2r .crk{{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:12px}}.r82tl{{display:grid;grid-template-columns:repeat(4,minmax(0,1fr));gap:8px;margin-top:8px}}#c2r .ncard.crc{{min-width:0;overflow:hidden}}.r82t{{min-width:0;overflow-wrap:anywhere}}.r82t{{border:1px solid #e5e7eb;border-top:3px solid #15803d;border-radius:10px;padding:6px;background:#fff;font-size:12px}}.r82t.dn{{border-top-color:#b42318}}.r82t img{{width:100%;aspect-ratio:1;object-fit:cover;border-radius:8px;background:#f3f4f6}}.r82c small{{display:block;color:#6b7280}}.r82c b{{display:block;font-size:12.5px;margin:2px 0}}.r82c span{{color:#374151}}@media(max-width:900px){{#c2r .crk{{grid-template-columns:1fr}}}}.r82gal{{margin:10px 0 4px}}.r82gal h3{{font-size:14px;margin:10px 0 6px}}
</style>
<script>
(function(){{
  function hd(e){{ var h=e.querySelector(':scope>h3,:scope>.sec-h,:scope>summary'); return h?h.textContent.replace(/\s+/g,' ').trim():''; }}
  function kill(list){{ list.forEach(function(e){{ if(e&&e.isConnected) e.remove(); }}); }}
  function q(s,r){{ return Array.from((r||document).querySelectorAll(s)); }}
  function run(){{
    // PART 01
    q('#c1 .sec').forEach(function(s){{ var t=hd(s).replace(/^[①-⑫]/,'');
      if(/^Oldmoney\(Jacquard\) 판매율/.test(t)) kill(q(':scope>.sec-ev, :scope>.brief-more',s));
      if(/^라벨값 하나씩|^조합 —|^라이프스타일 × 핏 칸 안 사양/.test(t)) s.remove(); }});
    var lab=document.getElementById('c1lab');
    if(lab){{ kill(q('details',lab).filter(function(d){{ return /^근거 숫자/.test(hd(d)); }}));
      var lh=lab.querySelector('.ne-lab .sec-h'); if(lh){{ var sk=lh.querySelector('.sk'); lh.textContent='이너 라벨 컬럼별 순위 · 컬러 — 새 판 분석'; if(sk) lh.prepend(sk); }}
      var r=document.getElementById('c2r'); if(r){{ q('table.crt',r).forEach(function(t){{ var rs=q('tbody tr',t); rs.forEach(function(tr,i){{ if(i>0&&i<rs.length-1) tr.remove(); }}); }});
        q('.ncard.crc',r).forEach(function(cd){{ var tiles=document.createElement('div'); tiles.className='r82tl';
          q('.crg>div',cd).forEach(function(g){{ var reg=(g.querySelector('.crh')||{{textContent:''}}).textContent.trim().split(' ')[0]; var rs=q('tbody tr',g);
            rs.forEach(function(tr,i){{ var td=tr.children; if(td.length<5) return; var t=document.createElement('div'); t.className='r82t '+(i===0?'up':'dn');
              var im=td[1].querySelector('img'); if(im) t.appendChild(im);
              var c=document.createElement('div'); c.className='r82c'; var k=document.createElement('small'); k.textContent=reg+' '+(i===0?'가장 높음':'가장 낮음'); var v=document.createElement('b'); v.textContent=td[2].textContent.trim();
              var n=document.createElement('span'); n.textContent='{_SN.sales} 판매율 '+td[4].textContent.trim()+' · 모델 '+td[3].textContent.trim()+'개'; c.appendChild(k); c.appendChild(v); c.appendChild(n); t.appendChild(c); tiles.appendChild(t); }}); }});
          var crg=cd.querySelector('.crg'); if(crg){{ crg.replaceWith(tiles); }} }});
        q('img',r).forEach(function(im){{ var m=(im.getAttribute('src')||'').match(/\/M\d\dS(\w{{9}})/); im.className='ct'; if(!m||im.closest('.pc')) return; var b=document.createElement('button'); b.type='button'; b.className='pc r82pc'; b.setAttribute('data-pc',m[1]); im.replaceWith(b); b.appendChild(im); }});
        var d=r.querySelector(':scope>.sec-d'); if(d) d.textContent='컬럼마다 {_SN.sales} 판매율이 가장 높은 값과 가장 낮은 값을 한국·중국으로 나눠 적었습니다. 모델이 3개 이상인 값만 비교했습니다. 사진은 그 값에서 입고가 가장 많은 {_SN.sales} 모델이고, 사진을 누르면 그 모델의 판매·발주 실적이 열립니다.'; }}
    }}
    // PART 02
    q('#sitB .u7mk>.card.pt').forEach(function(cd){{ var box=document.createElement('div'); box.className='r82gal';
      q('details.u7full',cd).forEach(function(u){{ q('.gal, #cnm, .u7tm',u).forEach(function(g){{ var pv=g.previousElementSibling; if(pv&&/^(H3|P)$/.test(pv.tagName)&&!pv.querySelector('table')){{ var pv2=pv.previousElementSibling; if(pv.tagName==='P'&&pv2&&pv2.tagName==='H3') box.appendChild(pv2); box.appendChild(pv); }} box.appendChild(g); }}); u.remove(); }});
      if(box.children.length){{ var cols=cd.querySelector('.cols'); (cols||cd.firstChild).after(box); }} kill(q('details.evt',cd)); }});
    var nw=document.getElementById('news'), apx=document.getElementById('apx');
    // PART 04
    kill(q('#c5>.u45br, #c5prod, #bridge, #c5>details.fold'));
    q('#c5 .sec').forEach(function(s){{ if(/^[①-⑫]?라이프스타일별 구성/.test(hd(s))) kill(q(':scope>details.sec-ev',s)); }});
    var vol=document.querySelector('#c5>details.u7vol'); if(vol){{ var t=hd(vol); var m=t.match(/{_SN.base_ord} ([\d,]+pcs) → ([\d,]+pcs) \(([-+]?[\d.]+)% · 한국 ([-+]?[\d.]+)% · 중국 ([-+]?[\d.]+)%/), p=document.createElement('p'); p.className='r81vol';
      function w(x,a,b){{ return Math.abs(+x)+'% '+(+x>0?a:b); }}
      p.textContent=m?('{_SN.plan} 티셔츠 물량은 {_SN.base_ord} '+m[1]+'에서 '+m[2]+'로 '+w(m[3],'늘어납니다','줄어듭니다')+'. 한국 물량은 '+w(m[4],'늘고','줄고')+', 중국 물량은 '+w(m[5],'늘어납니다','줄어듭니다')+'.'):t; vol.replaceWith(p); }}
    // 부록
    if(apx){{ var first=apx.querySelector(':scope>div:not(.sh)'); if(first&&/{_SN.plan}에서 뺀 {_SN.base} 모델은 모두/.test(first.textContent)) first.remove();
      kill(q(':scope>details',apx).filter(function(d){{ return /^숫자로 본 핵심 근거/.test(hd(d)); }}));
      if(nw){{ var dd=document.createElement('details'); var sm=document.createElement('summary'); var nn=nw.querySelectorAll('table.nwx tr').length-1; sm.textContent='기사로 본 시장 — 판단을 바꾼 기사'+(nn>0?' '+nn+'건':''); dd.appendChild(sm); dd.appendChild(nw); var sh=apx.querySelector(':scope>.sh'); if(sh) sh.after(dd); else apx.prepend(dd); }} }}
    q('#c1lab p, #c1lab div').forEach(function(e){{ if(e.children.length===0&&/^먼저 라벨값 하나씩/.test(e.textContent.trim())) e.textContent='이 블록은 이너 라벨 컬럼마다 {_SN.sales} 판매율이 가장 높은 값과 가장 낮은 값을 보여 주고, 이어서 한국·중국에서 판매율이 높았던 컬러를 보여 줍니다.'; }});
    var tw=document.createTreeWalker(document.querySelector('main')||document.body, NodeFilter.SHOW_TEXT), nd; while((nd=tw.nextNode())){{ if(nd.nodeValue.indexOf('모델 수 변화표는 {_SN.sales}')>=0) nd.nodeValue=nd.nodeValue.replace('모델 수 변화표는 {_SN.sales}','이 {_SN.plan} 구성은 {_SN.sales}'); }}
    // 맨 위 결론 상자: 결론 문장만(숫자 띠·발주 설명·상품 짝은 KPI 카드와 겹침)
    kill(q('#ptH .brief-metrics, #ptH .ss27, #ptH details, #ptH .brief-pair'));
    // 원자료 근거 숫자 표(출처·무엇·값)는 화면에서 뺌
    q('details').forEach(function(d){{ if(!d.isConnected) return; if(/^(결론 |가격 )?근거 숫자/.test(hd(d))){{ var par=d.parentElement; d.remove();
      while(par&&!/^(SECTION|MAIN)$/.test(par.tagName)){{ var r=par.textContent.replace(/\s+/g,' ').trim(); if(r===''||/^(가격 |결론 )?근거 숫자$/.test(r)){{ var up=par.parentElement; par.remove(); par=up; }} else break; }} }} }});
    // PART 01 ③ 한국·중국: 지역 카드(위 문장과 겹침)·라벨값 나열을 빼고 요약 문장과 비교표만
    kill(q('#c1 .rq .lv'));
    // PART 02: 채널 요약 카드(아래 출처별 결론과 겹침)
    kill(q('#market-signals'));
    // 모든 칸이 'PART 04'인 표 열은 지우고, 남은 'PART 04' 칸은 –
    q('main table').forEach(function(t){{ var rows=q('tr',t); if(!rows.length) return; var n=rows[0].children.length;
      for(var c=n-1;c>=0;c--){{ var body=rows.slice(1).map(function(r){{ return r.children[c]; }}).filter(Boolean); if(body.length&&body.every(function(td){{ return td.textContent.trim()==='PART 04'; }})) rows.forEach(function(r){{ if(r.children[c]) r.children[c].remove(); }}); }}
      q('td',t).forEach(function(td){{ if(td.textContent.trim()==='PART 04') td.textContent='–'; }}); }});
    // PART 03: '반영한 방향' 상자는 PART 끝 실행안과 같은 문장이라 뺌
    kill(q('#c4 .u45dna'));
    var tw2=document.createTreeWalker(document.getElementById('c4')||document.body, NodeFilter.SHOW_TEXT), nd2; while((nd2=tw2.nextNode())){{ if(nd2.nodeValue.indexOf('아래 표는 DNA가 말하는 것')>=0) nd2.nodeValue=nd2.nodeValue.replace('아래 표는 DNA가 말하는 것','위 표는 DNA가 말하는 것'); }}
    // 빈 표(머리글만 있는 담당자·기한 표)는 제목과 함께 뺌
    q('#c7 table').forEach(function(t){{ if(q('tr',t).length<=1){{ var box=t.closest('.tw')||t, pv=box.previousElementSibling; if(pv&&/^담당자\s*·\s*기한$/.test(pv.textContent.trim())) pv.remove(); box.remove(); }} }});
    // 사라진 대상을 가리키는 링크 정리
    q('a[href^="#"]').forEach(function(a){{ var id=a.getAttribute('href').slice(1); if(id&&!document.getElementById(id)) a.remove(); }});
    ['c1','c3','c5'].forEach(function(id){{ var n=0; q('#'+id+' .sec-h .sk').forEach(function(e){{ n++; e.textContent='①②③④⑤⑥⑦⑧⑨⑩⑪⑫'[n-1]||n; }}); }});
    q('details[open]').forEach(function(d){{ d.open=false; }});
    q('#c7 *').forEach(function(e){{ if(e.children.length===0&&/^이 조합은 계산식으로 물량을 계산할 수 없어 적지 않았습니다/.test(e.textContent.trim())) e.textContent='이 안을 고르면 물량을 다시 계산합니다.'; }});
    function fx(root){{ FX.forEach(function(p){{ var o=p.old.replace(/\.$/,''), n=p.new.replace(/\.$/,''); var tw=document.createTreeWalker(root, NodeFilter.SHOW_TEXT), nd, done=false;
        while((nd=tw.nextNode())){{ var v=nd.nodeValue.replace(/[ \u00a0]{{2,}}/g,' '); if(v.indexOf(o)>=0){{ nd.nodeValue=v.split(o).join(n); done=true; }} }}
        if(done) return; var best=null; root.querySelectorAll('*').forEach(function(e){{ if(e.textContent.replace(/[ \u00a0]{{2,}}/g,' ').indexOf(o)>=0) best=e; }});
        if(best&&!best.querySelector('img,table,details,button')){{ best.textContent=best.textContent.replace(/[ \u00a0]{{2,}}/g,' ').split(o).join(n); }} }}); }}
    fx(document.querySelector('main')||document.body); document.addEventListener('toggle', function(ev){{ if(ev.target.open) fx(ev.target); }}, true);
    document.body.setAttribute('data-r82','1');
  }}
  var n=0; (function wait(){{ if(document.getElementById('neStory')||n>660){{ setTimeout(function(){{ try{{ run(); }}catch(e){{ console.error(e); }} document.body.setAttribute('data-r82','1'); }},30); }} else {{ n++; setTimeout(wait,30); }} }})();
}})();
</script>
"""


def main(stem):
    base = (ROOT / "new/r79" / f"{stem}_r80.html").read_text(encoding="utf-8")
    if stem == "DS_28S":   # 12/21 DS 짧은 판: 라벨 컬럼 순위가 없어(col_rank 빈 목록) 핏·기장·상품명 판정은 '라벨값 하나씩' 칸에만 있다 → 이름을 바꿔 남긴다(다른 품목 그대로)
        base = base.replace(f"라벨값 하나씩 — {_SN.sales}와 {_SN.ly} 마감에서 같은 쪽으로 나온 값", f"핏·기장·상품명 묶음 — {_SN.sales}와 {_SN.ly} 마감 판매율 비교")
    fx = json.loads((ROOT / "new/r79/humanize/fix_conflicts_r82.json").read_text(encoding="utf-8"))
    if not stem.startswith("TS_"):
        fx = []   # 숫자 충돌 교정표는 TS 원문 전용
    out = base.replace("</body>", JS.replace(f"{_SN.plan} 티셔츠", f"{_SN.plan} " + {"TS": "티셔츠", "MT": "맨투맨", "HD": "후드티", "TR": "트레이닝 집업", "PT": "트레이닝 팬츠", "SWT": "스웨터", "TO": "탑", "PQ": "카라 티셔츠", "DR": "데님 셔츠", "OP": "원피스", "WS": "우븐 셔츠", "RS": "반팔 맨투맨", "WP": "우븐 팬츠", "SM": "우븐 반바지", "SP": "니트 반바지", "DP": "데님 팬츠", "SK": "스커트", "DS": "데님 스커트", "WJ": "바람막이", "JP": "점퍼", "DK": "데님 재킷", "DJ": "다운 점퍼", "DV": "다운 베스트", "PD": "패딩 점퍼", "FD": "플리스 점퍼", "UBC": "언스트럭처 볼캡", "SOX": "양말", "ETC": "기타 ACC"}.get(stem.split("_")[0], getattr(_SN, "acc_ko", None) or stem.split("_")[0])).replace("__FX__", json.dumps(fx, ensure_ascii=False).replace("</", "<\\/")) + "</body>")
    of = ROOT / "new/r79" / f"{stem}_r82.html"
    of.write_text(out, encoding="utf-8")
    print("ok", of, f"{len(out):,}자")


if __name__ == "__main__":
    main(sys.argv[1])

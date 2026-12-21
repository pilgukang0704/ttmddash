"""R83 — R82 검토본을 한 번 더 소화한다(로컬 검토본, 게시 전).

입력  new/r79/<STEM>_r82.html · review/new/<STEM>_calc.json · packs/<STEM>.json
출력  new/r79/<STEM>_r83.html
  python scripts/ne_r83_digest.py TS_28S

R82와 다른 점
  - 컬럼별 순위: 컬럼마다 긴 문단을 접고, "28S 계획에서는 …" 문장을 계산으로 만들어 보여 준다
    (27S 라벨 기준, 28S 기본 구성 110개의 지역별 모델 수·물량 비중).
  - PART 01 번호: 묶음 제목(②이너 라벨…)의 번호를 빼고 뒤 번호를 ⑤⑥으로 잇는다.
  - 시장 vs MLB 표: 판정이 '비슷함'인 행은 숨기고 '비슷한 라벨 n개 보기'로 연다.
    RED 열 머리의 게시물 수는 '라벨 있는 n건 · 전체 133건'으로 적는다.
  - 인스타 사진 설명의 팔로워·반응률 줄을 빼고, RED 카드 안 티몰 자료는 접는다.
  - 결정 3 근거 문장을 결론과 같은 방향의 숫자(한국 Cool Touch 판매율)로 바꾼다.
"""
import os as _os, sys as _sys; _sys.path.insert(0, _os.path.dirname(_os.path.abspath(__file__)))
from ne_season import SN as _SN   # 12/21 A2 시즌 매핑(scripts/ne_season.py)
import json
import sys
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def pct(a, b):
    return round(a * 100 / b, 1) if b else 0.0


def col_plan(calc):
    """컬럼 → 값 → 지역별 {27S 모델 수, 28S 모델 수, 27S 발주 비중, 28S 물량 비중}."""
    rows = calc["plan"]["rows"]
    cols = calc["own"]["cols"]
    out = {}
    tot = {"KOR": [0.0, 0.0], "CHN": [0.0, 0.0]}
    for m in calc["models27"]:
        r = rows.get(m["code"], {"KOR": 0, "CHN": 0})
        tot["KOR"][0] += m["ord_kor"] or 0
        tot["CHN"][0] += m["ord_chn"] or 0
        tot["KOR"][1] += r["KOR"]
        tot["CHN"][1] += r["CHN"]
    for col in cols:
        agg = defaultdict(lambda: {"KOR": [0, 0, 0.0, 0.0], "CHN": [0, 0, 0.0, 0.0]})
        for m in calc["models27"]:
            v = (m.get("labels") or {}).get(col)
            if not v:
                continue
            r = rows.get(m["code"], {"KOR": 0, "CHN": 0})
            for reg, o in (("KOR", m["ord_kor"] or 0), ("CHN", m["ord_chn"] or 0)):
                a = agg[v][reg]
                if o > 0:
                    a[0] += 1
                    a[2] += o
                if r[reg] > 0:
                    a[1] += 1
                    a[3] += r[reg]
        out[col] = {v: {reg: {"n27": a[reg][0], "n28": a[reg][1],
                              "s27": pct(a[reg][2], tot[reg][0]), "s28": pct(a[reg][3], tot[reg][1])}
                        for reg in ("KOR", "CHN")} for v, a in agg.items()}
    return cols, out


def main():
    stem = sys.argv[1] if len(sys.argv) > 1 else "TS_28S"
    src = ROOT / "new/r79" / f"{stem}_r82.html"
    calc = json.loads((ROOT / "review/new" / f"{stem}_calc.json").read_text(encoding="utf-8"))
    pack = json.loads(((__import__("pathlib").Path(__import__("os").environ["NE_PACKS"]) if __import__("os").environ.get("NE_PACKS") else ROOT / "packs") / f"{stem}.json").read_text(encoding="utf-8"))
    cols, cp = col_plan(calc)
    fn = calc["own"]["singles"].get("FUNCTION_G") or {}
    if not (stem.startswith("TS_") and "Cool Touch" in fn and "기능 없음" in fn):   # 결정 3 문장은 TS 전용
        fn = {"Cool Touch": {r: {"n": 0, "st": 0} for r in ("ALL", "KOR", "CHN")}, "기능 없음": {r: {"n": 0, "st": 0} for r in ("ALL", "KOR", "CHN")}, "_skip": 1}
    ct, no = fn["Cool Touch"], fn["기능 없음"]
    d3_old = (f"{_SN.sales} 기능 없는 모델 판매율 {no['ALL']['st']}%가 기능 있는 모델 판매율 {ct['ALL']['st']}%보다 높아, "
              "기능 없는 모델은 빼지 않고 Cool Touch 사양만 더하는 안을 권합니다.")
    d3_new = (f"{_SN.sales} 한국 판매율은 Cool Touch 모델 {ct['KOR']['n']}개가 {ct['KOR']['st']}%로 기능 없는 모델 "
              f"{no['KOR']['n']}개의 {no['KOR']['st']}%보다 높았습니다. 다만 TS 전체로는 기능 없는 모델 판매율 "
              f"{no['ALL']['st']}%가 기능 있는 모델 판매율 {ct['ALL']['st']}%보다 높아서, 기능 없는 모델은 빼지 않고 "
              "Cool Touch 사양만 더하는 안을 권합니다.")
    data = {"cols": cols, "cp": cp, "red_posts": ((pack.get("red") or {}).get("season") or {}).get("posts") or 0, "d3": ["@@none@@", ""] if fn.get("_skip") else [d3_old, d3_new], "nbase": sum(1 for v in calc["plan"]["rows"].values() if (v.get("KOR") or 0) + (v.get("CHN") or 0) > 0)}
    if stem.startswith("SP_"):   # 12/21 SP: 원사 굵기·원단 중량 값이 숫자뿐(40·300)이라 칸 이름을 붙여 읽는다(다른 품목 그대로)
        data["numpfx"] = {"DENIER_YARN": "원사 굵기 ", "FB_WEIGHT": "원단 중량 "}
    html = src.read_text(encoding="utf-8")
    js = JS.replace("__D__", json.dumps(data, ensure_ascii=False).replace("</", "<\\/"))
    of = ROOT / "new/r79" / f"{stem}_r83.html"
    of.write_text(html.replace("</body>", js + "</body>"), encoding="utf-8")
    print("ok", of, f"{len(html):,}자")


JS = fr"""
<script>var D83=__D__;</script>
<style>
.r83p{{margin:8px 0 2px;font-size:14px;line-height:1.6;color:#111827}}.r83p b{{color:#15803d}}.r83p i{{font-style:normal;color:#b42318;font-weight:700}}
.r83more{{margin:6px 0 0}}.r83more>summary{{cursor:pointer;color:#6b7280;font-size:12.5px}}
tr.r83same{{display:none}}table.r83show tr.r83same{{display:table-row;color:#9ca3af}}
.r83tg{{border:0;background:none;color:#2563eb;cursor:pointer;font-size:12.5px;padding:4px 0}}
.r83mis{{margin:10px 0 14px;padding:12px 14px;border:1px solid #fecaca;background:#fff7f7;border-radius:10px;font-size:14px;line-height:1.65}}.r83mis p{{margin:6px 0 0}}.r83mis .r83n{{color:#6b7280;font-size:12.5px}}
.r83div{{margin:28px 0 6px;font-size:15px;font-weight:800;color:#374151;border-top:1px solid #e5e7eb;padding-top:14px}}
</style>
<script>
(function(){{
  function q(s,r){{return Array.prototype.slice.call((r||document).querySelectorAll(s));}}
  function ready(){{ return document.body.getAttribute('data-r82')==='1'; }}
  function regWord(r){{ return r==='KOR'?'한국':'중국'; }}
  function run(){{
    // 1) 컬럼별 순위 — {_SN.plan} 문장 + 긴 문단 접기
    var MIS=[];
    q('#c2r .ncard.crc').forEach(function(cd,i){{
      var col=D83.cols[i], tab=D83.cp[col]; if(!tab) return;
      var lines=[];
      q('.r82t',cd).forEach(function(t){{
        var k=(t.querySelector('small')||{{}}).textContent||'', v=((t.querySelector('b')||{{}}).textContent||'').trim();
        var reg=/^한국/.test(k)?'KOR':'CHN', up=/높음/.test(k), x=tab[v]&&tab[v][reg]; if(!x) return; var vn=(v==='없음'&&col==='FINISHING_G')?'후가공 없음':v; if(D83.numpfx&&D83.numpfx[col]&&/^\d+$/.test(v)) vn=D83.numpfx[col]+v;
        var gap=Math.round((x.s28-x.s27)*10)/10; if((up&&gap<=-0.5)||(!up&&gap>=0.5)) MIS.push({{up:up,reg:reg,v:vn,x:x,label:((cd.querySelector('.ntag')||{{textContent:''}}).textContent.split('·')[0].trim())}});
        var dir=x.s28>x.s27?'늘어납니다':(x.s28<x.s27?'줄어듭니다':'같습니다');
        var nw=x.n27===x.n28?(' 모델 수는 {_SN.base}와 {_SN.plan} 모두 '+x.n28+'개이고, '):(' 모델은 {_SN.base} '+x.n27+'개에서 {_SN.plan} '+x.n28+'개로 바뀌고, ');
        lines.push({{up:up, s:regWord(reg)+' '+(up?'판매율 1위':'판매율 꼴찌')+' '+vn+nw+regWord(reg)+' 물량에서 차지하는 비중은 {_SN.base_ord} '+x.s27.toFixed(1)+'%에서 {_SN.plan} '+x.s28.toFixed(1)+'%로 '+dir}});
      }});
      var p0=cd.querySelector(':scope>p'); if(!lines.length||!p0) return;
      var box=document.createElement('div');
      lines.forEach(function(l){{ var p=document.createElement('p'); p.className='r83p'; p.innerHTML=(l.up?'<b>▲</b> ':'<i>▼</i> ')+l.s.replace(/&/g,'&amp;').replace(/</g,'&lt;')+'.'; box.appendChild(p); }});
      var det=document.createElement('details'); det.className='r83more'; det.innerHTML='<summary>{_SN.sales}·{_SN.ly} 판매율 설명 자세히</summary>';
      p0.replaceWith(box); det.appendChild(p0); var tl=cd.querySelector('.r82tl'); (tl||box).after(det);
    }});
    var d=document.querySelector('#c2r>.sec-d'); if(d) d.textContent='컬럼마다 {_SN.sales} 판매율 1위와 꼴찌 값을 한국·중국으로 나눠 보여 주고, 그 값의 모델이 {_SN.plan} 계획에서 늘었는지 줄었는지 적었습니다. 모델이 3개 이상인 값만 비교했고, {_SN.plan}는 {_SN.base} 라벨 기준 기본 구성 '+D83.nbase+'개로 셉니다. 사진을 누르면 그 모델의 판매·발주 실적이 열립니다.';
    if(d&&MIS.length){{ var bx=document.createElement('div'); bx.className='r83mis';
      var a=MIS.filter(function(m){{return m.up;}}), b=MIS.filter(function(m){{return !m.up;}});
      var f=function(m){{ return regWord(m.reg)+' '+m.v+'('+m.label+', '+m.x.s27.toFixed(1)+'% → '+m.x.s28.toFixed(1)+'%)'; }};
      var h='<b>{_SN.plan} 계획과 {_SN.sales} 판매 순위가 어긋나는 곳 '+MIS.length+'곳</b>';
      if(a.length) h+='<p>판매율 1위인데 {_SN.plan} 물량 비중이 0.5%p 이상 줄어드는 값은 '+a.length+'개입니다. '+a.map(f).join(', ')+'.</p>';
      if(b.length) h+='<p>판매율 꼴찌인데 {_SN.plan} 물량 비중이 0.5%p 이상 늘어나는 값은 '+b.length+'개입니다. '+b.map(f).join(', ')+'.</p>';
      h+='<p class="r83n">괄호 안은 그 지역 물량에서 그 값이 차지하는 비중이고, {_SN.base_ord} → {_SN.plan} 계획 순서입니다. {_SN.plan} 모델 물량을 확정하기 전에 이 값들을 한 번 더 확인합니다.</p>';
      bx.innerHTML=h; d.after(bx); }}
    // 2) PART 01 번호
    q('#c1 .sec>.sec-h').forEach(function(h){{
      if(/^②이너 라벨 컬럼별 순위/.test(h.textContent.trim())){{ var s=h.closest('.sec'); var dv=document.createElement('div'); dv.className='r83div'; dv.textContent='이너 라벨 컬럼과 컬러로 다시 본 {_SN.sales}'; s.replaceWith(dv); }}
    }});
    q('#c2r .sk, #c2c .sk').forEach(function(sk){{ sk.textContent= sk.closest('#c2r')?'⑤':'⑥'; }});
    // 3) 시장 vs MLB — 비슷함 행 숨김, RED 머리
    q('#neMkt details.gx table').forEach(function(tb){{
      var n=0; q('tbody tr, tr',tb).forEach(function(tr){{ var c=tr.lastElementChild; if(c&&c.tagName==='TD'&&c.textContent.trim()==='비슷함'){{ tr.classList.add('r83same'); n++; }} }});
      if(n){{ var b=document.createElement('button'); b.type='button'; b.className='r83tg'; b.textContent='비슷한 라벨 '+n+'개 보기';
        b.onclick=function(){{ var on=tb.classList.toggle('r83show'); b.textContent=(on?'비슷한 라벨 '+n+'개 숨기기':'비슷한 라벨 '+n+'개 보기'); }}; tb.after(b); }}
      q('th',tb).forEach(function(th){{ var m=th.textContent.replace(/\s+/g,'').match(/^RED(\d+)건게시물$/); if(m) th.innerHTML='RED<br><small>라벨 있는 '+m[1]+'건 · 전체 '+D83.red_posts+'건</small>'; }});
    }});
    // 4) 인스타 사진 설명 — 팔로워 줄 빼기
    q('#sit-4 .gal a *').forEach(function(e){{ if(e.children.length===0&&/팔로워/.test(e.textContent)) e.remove(); }});
    q('#sit-4 .r82gal *').forEach(function(e){{ if(e.children.length===0&&/^나노 1만 미만/.test(e.textContent.trim())) e.remove(); }});
    q('#sit-4 .r82gal h3').forEach(function(h){{ if(/팔로워 규모별로/.test(h.textContent)) h.textContent='인스타 착장 사진 — 팔로워 규모별로 고른 계정 48개에서 계정당 1개(반응률 높은 순)'; }});
    // 5) RED 카드 안 티몰 자료 접기
    var s7=document.getElementById('sit-7');
    if(s7){{ var fold=document.createElement('details'); fold.className='r83more'; fold.innerHTML='<summary>티몰 월간 판매 순위 · 라벨 비중 자료 보기</summary>';
      var tm=q('#cnm .card',s7).filter(function(c){{return /티몰 월간 판매 순위/.test(c.textContent);}});
      var h=q('.r82gal>h3',s7).filter(function(x){{return /티몰 판매 상위/.test(x.textContent);}});
      var moved=[]; tm.forEach(function(c){{moved.push(c);}}); h.forEach(function(x){{ moved.push(x); if(x.nextElementSibling&&x.nextElementSibling.classList.contains('gal')) moved.push(x.nextElementSibling); }});
      if(moved.length){{ var g=s7.querySelector('.r82gal'); g.appendChild(fold); moved.forEach(function(e){{ fold.appendChild(e); }}); }}
    }}
    // 6) 결정 3 근거
    var tw=document.createTreeWalker(document.getElementById('c7')||document.body, NodeFilter.SHOW_TEXT), nd; while((nd=tw.nextNode())){{ if(nd.nodeValue.indexOf(D83.d3[0])>=0) nd.nodeValue=nd.nodeValue.split(D83.d3[0]).join(D83.d3[1]); }}
    q('#c7 details, #c2r details, #sit-7 details').forEach(function(x){{ x.open=false; }});
    document.body.setAttribute('data-r83','1');
  }}
  var t=setInterval(function(){{ if(ready()){{ clearInterval(t); setTimeout(function(){{ try{{ run(); }}catch(e){{ console.error(e); }} document.body.setAttribute('data-r83','1'); }},30); }} }},30);
}})();
</script>
"""

if __name__ == "__main__":
    main()

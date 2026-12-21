"""카테고리 발표본 V2 — 12/16 사용자: Codex JP V9(28S 점퍼 발표본)의 레이아웃 · 맥락 문장 · 사진 활용을 따라 TR부터.

한 장 = 눈썹(구분) → 근거→결론 헤드라인 → 큰 사진 3장(26S 실상품 · 시장 실상품 · 착장) + 근거 패널 → 맥락 문장 3칸(마지막 = 28S 결론) → 출처 줄.
문장 · 사진 선택은 analysis/deck/<STEM>_v2.json, 숫자 표 · 매트릭스 · 물량은 이미 만든 화면의 {"a","p"}와 packs/<STEM>.json 에서 읽는다(새 숫자를 만들지 않는다).

실행: python -X utf8 scripts/deck_v2.py TR_28S [--src site_ss27] [--out site_deck]
"""
import argparse, html, json, re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
E = lambda s: html.escape(str(s if s is not None else ""))


def n0(v):
    try:
        return f"{round(float(v)):,}"
    except (TypeError, ValueError):
        return "–"


def rich(t):
    """내가 쓴 문장 안의 <b> 만 살린다"""
    return E(t).replace("&lt;b&gt;", "<b>").replace("&lt;/b&gt;", "</b>")


def head_html(t):
    h = re.sub(r"\[\[(.+?)\]\]", r"<span>\1</span>", E(t))
    if len(re.sub(r"\[\[|\]\]", "", t)) > 45:   # 12/17 긴 헤드라인은 "때문에," 뒤 줄바꿈(근거 줄 → 결론 줄)
        h = h.replace("때문에, ", "때문에,<br>", 1)
    return h


def load(stem, src):
    h = (ROOT / src / f"{stem}.html").read_text(encoding="utf-8")
    i = h.find('{"a": {')
    d, _ = json.JSONDecoder().raw_decode(h[i:].replace("<\\/", "</"))
    return d["a"], d["p"]


CSS = r"""
@import url(https://cdn.jsdelivr.net/gh/orioncactus/pretendard/dist/web/static/pretendard.css);
*{box-sizing:border-box;margin:0;padding:0}
html{--ink:#151e2c;--b:#2266e7;--g:#00846d;--o:#c55a19;--m:#59687d;background:#dfe5ec;color:var(--ink);font:17px/1.45 Pretendard,'Malgun Gothic',sans-serif;letter-spacing:-.022em;word-break:keep-all;font-variant-numeric:tabular-nums;scroll-snap-type:y mandatory}
a{color:inherit;text-decoration:none;cursor:pointer}
.wrap{height:100vh;display:grid;place-items:center;scroll-snap-align:center;overflow:hidden;position:relative}
section{position:absolute;width:1600px;height:900px;padding:20px 44px 22px;display:flex;flex-direction:column;background:#fff;border-radius:14px;transform:scale(var(--scale,1));box-shadow:0 10px 40px #1a2a4420}
header{display:flex;align-items:center;justify-content:space-between;border-bottom:1px solid #e3e8ef;margin:0 -44px;padding:0 44px 14px}
.logo{display:flex;align-items:baseline;gap:14px;font-size:22px;font-weight:900}.logo small{font-size:21px;font-weight:600;color:#3d4b5e;border-left:1px solid #c9d1dc;padding-left:14px}
nav{display:flex;gap:22px}nav a{font-size:16.5px;font-weight:650;color:#3d4b5e;padding:8px 0;border-bottom:2px solid transparent}nav a.on{color:var(--g);font-weight:800;border-color:var(--g)}
.pg{display:flex;align-items:center;gap:10px;font-weight:800}.pg a{border:1px solid #d5dce5;border-radius:6px;padding:4px 12px}
.eb{display:flex;align-items:center;gap:14px;margin-top:20px;font-size:17px;color:#3d4b5e;font-weight:600}.eb b{color:var(--g);font-size:18px;font-weight:900;letter-spacing:.05em;border-right:1px solid #c9d1dc;padding-right:14px}
h1{font-size:30px;line-height:1.32;font-weight:850;letter-spacing:-.04em;margin:8px 0 14px}h1 span{color:var(--g)}
.row{display:grid;grid-template-columns:1fr 1fr 1fr 1.42fr;grid-template-rows:430px;gap:18px}
.vis{display:flex;flex-direction:column;min-width:0;min-height:0;height:430px}.vis .ph{position:relative;flex:1;min-height:0;border-radius:10px;overflow:hidden;background:#eef2f6}
.vis .ph img{position:absolute;inset:0;width:100%;height:100%;object-fit:contain;display:block}.vis.wear .ph img{object-fit:cover;object-position:50% 25%}
.bd{position:absolute;left:12px;bottom:12px;background:#1d3b4a;color:#fff;font-size:15px;font-weight:750;padding:6px 11px;border-radius:5px}.bd.w{background:#0c6b55}.bd.c{background:#5b6573}
.vis h4{font-size:18px;font-weight:800;margin-top:10px;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}.vis small{font-size:15px;color:#59687d;font-weight:600}
.proof{background:#f1f6f5;border-radius:10px;padding:18px 22px;display:flex;flex-direction:column;gap:9px;min-height:0;overflow:hidden}.proof .ey{font-size:16px;font-weight:800;color:#17675a}
.bar{display:grid;grid-template-columns:118px 1fr 58px;align-items:center;gap:12px;font-size:15.5px;font-weight:650}.bar small{display:block;font-size:12.5px;color:#7a8696;font-weight:600}
.bar .tr{position:relative;height:12px;background:#dbe4e2;border-radius:6px}.bar .tr i{position:absolute;left:0;top:0;bottom:0;border-radius:6px;background:#1d5b6c}.bar .tr i.hi{background:var(--g)}.bar .tr i.lo{background:#b9c4c2}
.bar .tr u{position:absolute;top:-5px;bottom:-5px;width:2px;background:#e8590c}.bar b{text-align:right;font-size:17px}
.kv{display:grid;grid-template-columns:1fr auto;gap:8px 16px;font-size:16px}.kv span{color:#4d5b6c}.kv b{text-align:right}
.proof p{font-size:16.5px;line-height:1.6;color:#2e3b4d}.proof p b{color:var(--ink)}
.tri{display:grid;grid-template-columns:1fr 1fr 1fr;gap:18px;margin-top:20px}
.tri>div{border-top:1px solid #c9d1dc;padding:12px 4px 0}.tri h5{font-size:18px;font-weight:800;margin-bottom:6px}.tri p{font-size:16px;line-height:1.6;color:#3a4759}
.tri>div.em{background:#eef6f4;border-top:2px solid var(--g);padding:12px 18px 14px}.tri .em h5{color:#17675a}
footer{margin-top:auto;border-top:1px solid #e3e8ef;padding-top:12px;display:flex;justify-content:space-between;align-items:center;font-size:14.5px;color:#59687d}
footer a{border:1px solid #d5dce5;border-radius:6px;padding:6px 12px;color:#26364a;font-weight:700}
/* 요약 */
.lanes{display:grid;grid-template-columns:1fr 1fr;gap:18px}
.lane{display:grid;grid-template-columns:270px 1fr;background:#f1f4f8;border-radius:10px;overflow:hidden;height:278px}.lane.o{background:#f8f2ea}
.lane .ph{position:relative;background:#e6ebf1}.lane .ph img{width:100%;height:100%;object-fit:contain}
.lane .in{padding:18px 22px;display:flex;flex-direction:column;gap:7px}.lane .k{font-size:15px;font-weight:700;color:#1d5b8c}.lane.o .k{color:#9a4a12}
.lane h3{font-size:23px;font-weight:850}.lane p{font-size:16px;line-height:1.6;color:#3a4759}.lane a{margin-top:auto;font-weight:750;color:#1d5b8c}.lane.o a{color:#9a4a12}
.gl{display:flex;gap:16px;align-items:center;margin:14px 0 12px;font-size:16px}.gl b{color:var(--g);white-space:nowrap;font-size:17px}.gl span{color:#3a4759}
.kpi{display:grid;grid-template-columns:1.5fr 1fr 1fr 1fr 1.25fr;background:#17384a;color:#fff;border-radius:8px;padding:14px 26px;align-items:center}
.kpi>div{display:flex;align-items:baseline;gap:12px;border-left:1px solid #ffffff30;padding-left:22px}.kpi>div:first-child{border:0;padding:0;flex-direction:column;gap:0}
.kpi b{font-size:26px;font-weight:850}.kpi span{font-size:15px;color:#c6d6df}.kpi>div:first-child b{font-size:24px}
.hyp{display:grid;grid-template-columns:1fr 1fr;gap:18px;margin-top:14px}.hyp>div{background:#eef6f4;border-radius:8px;padding:12px 18px}.hyp h5{font-size:16.5px;color:#17675a;font-weight:800}.hyp p{font-size:15.5px;line-height:1.55;color:#2e3b4d}
/* 판매 변화 */
.reg{display:grid;grid-template-columns:1fr 1fr 1fr;gap:18px;height:548px}
.rc{border-top:3px solid var(--k);background:#f4f6f9;border-radius:0 0 10px 10px;padding:14px 22px;display:flex;flex-direction:column;gap:8px}
.rc .t{display:flex;justify-content:space-between;align-items:baseline}.rc .t b{font-size:24px;color:var(--k)}.rc .t small{font-size:15px;color:#59687d}
.rc .big{display:flex;align-items:baseline;gap:14px}.rc .big b{font-size:36px;font-weight:850;color:var(--k)}.rc .big span{font-size:19px;font-weight:650}
.rc .rows{display:grid;grid-template-columns:auto 1fr 18px 1fr;gap:6px 10px;font-size:16px;border-top:1px solid #dde3ea;border-bottom:1px solid #dde3ea;padding:9px 0}.rc .rows b{text-align:right}.rc .rows i{color:#8a95a3;font-style:normal;text-align:center}
.split{display:flex;height:30px;border-radius:4px;overflow:hidden;background:#dde3ea;font-size:14px;font-weight:800;color:#fff}.split i{display:flex;align-items:center;padding-left:10px;font-style:normal;white-space:nowrap}
.rc .eff{display:flex;justify-content:space-between;font-size:15.5px;font-weight:700}.rc p{font-size:16px;line-height:1.6;color:#3a4759}.rtp{margin-top:auto}.rtp small{font-size:13px;font-weight:800;color:#59687d}.rtp>div{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:8px;margin-top:6px}.rtp figure{min-width:0;background:#fff;border-radius:8px;padding:6px;font-size:12px;line-height:1.35}.rtp img{width:100%;height:92px;object-fit:contain;display:block}.rtp b{display:block;font-size:13px;margin-top:3px}.rtp span{display:block;color:#59687d;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}
.call2{margin-top:16px;border-left:3px solid #17384a;background:#f1f4f8;padding:13px 20px;font-size:17px}.call2 b{margin-right:12px}
/* 요인 이동표 */
.steps{gap:7px!important}
.st{display:grid;grid-template-columns:150px 1fr;gap:10px;align-items:center;background:#fff;border-radius:8px;padding:5px 12px}
.st .n>b{font-size:16px;margin-right:8px}.st .n small{font-size:12.5px;color:#59687d}
.st .x{display:flex;align-items:center;gap:6px}.st .x div{flex:1;text-align:center;border-radius:6px;padding:2px 0;font-size:18px;font-weight:850;background:#eef1f4}.st .x div small{display:block;font-size:10.5px;font-weight:700;color:#7a8696}
.st .x .b27{background:#fff4dc}.st .x .b28{background:#e2f1ee;color:#17675a}.st .x i{font-style:normal;color:#9aa5b1;font-weight:900}
/* 착장 */
.looks{display:grid;grid-template-columns:repeat(4,1fr);grid-template-rows:440px;gap:18px}.looks .vis{height:440px}
/* 매트릭스 */
.mx{display:grid;gap:8px;flex:1;min-height:0;margin-bottom:4px}
.mx .hd{font-size:15px;font-weight:800;color:#3d4b5e;text-align:center;background:#f1f4f8;border-radius:6px;padding:6px}
.mx .rl{background:#17384a;color:#fff;border-radius:8px;padding:10px 14px;display:flex;flex-direction:column;justify-content:center}.mx .rl b{font-size:18px}.mx .rl small{font-size:13px;color:#ffd84a;font-weight:700}
.mc{background:#f4f6f9;border-radius:8px;padding:8px 10px;overflow:hidden;display:flex;flex-direction:column;gap:5px;min-height:0}.mc.e{background:#fafbfc}
.mc .ct{display:flex;justify-content:space-between;font-size:13px;font-weight:800}.mc .ct span{color:#59687d}.mc .ct b.up{color:var(--g)}.mc .ct b.dn{color:#c0392b}
.mc .ts{display:flex;flex-wrap:wrap;gap:5px}.mc figure{width:61px;position:relative}.mc figure img{width:61px;height:44px;object-fit:contain;background:#fff;border-radius:5px;display:block}
.mc figure span{display:block;font-size:10.5px;color:#4d5b6c;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}
.mc figure.x img{opacity:.35}.mc figure.x:after{content:"28S 제외";position:absolute;left:4px;top:16px;background:#c0392b;color:#fff;font-size:10px;font-weight:800;padding:1px 5px;border-radius:3px}
.mc figure.nw img{outline:2px solid var(--g)}.mc figure.nw:after{content:"NEW";position:absolute;left:3px;top:3px;background:var(--g);color:#fff;font-size:10px;font-weight:800;padding:0 5px;border-radius:3px}
.lgd{display:flex;gap:22px;font-size:14px;color:#4d5b6c}
/* 물량 결정 */
.cnm{display:grid;grid-template-columns:1fr 1.35fr;gap:22px;flex:1;min-height:0;overflow:auto}.cnm h4{margin:0 0 8px;font-size:15px}.cnm small{display:block;color:#6b7684;margin:10px 0 4px;font-size:12.5px}
.cb{display:grid;grid-template-columns:150px 1fr 52px;align-items:center;gap:8px;font-size:13px;margin:3px 0}.cb i{display:block;height:9px;background:#3182f6;border-radius:3px}.cb b{text-align:right;font-weight:700}
.cg{display:grid;grid-template-columns:repeat(6,1fr);gap:8px}.cg a{color:inherit;text-decoration:none;font-size:12px}.cg img{width:100%;aspect-ratio:1;object-fit:cover;border-radius:6px;background:#f2f4f6}.cg b{display:block;margin-top:4px}.cg span{color:#6b7684}
.pl{display:grid;grid-template-columns:1.05fr 1.2fr 1fr;gap:18px;flex:1;min-height:0}
.pl>div{background:#f4f6f9;border-radius:10px;padding:18px 22px;display:flex;flex-direction:column;gap:10px;min-height:0}.pl h4{font-size:18px;font-weight:850}
.vb{display:grid;grid-template-columns:96px 1fr;gap:22px 12px;align-items:center;font-size:15px}.vb>b{font-size:17px}.vb .ln span{white-space:nowrap}
.vb .ln{display:flex;align-items:center;gap:8px;height:18px}.vb .ln i{display:block;height:12px;border-radius:3px;background:#c3ccd6}.vb .ln i.n{background:var(--g);height:16px}.vb small{font-size:12.5px;color:#59687d}
.pos{color:var(--g)}.neg{color:#c0392b}
.scs{display:grid;grid-template-columns:repeat(3,1fr);gap:10px}.scn{background:#fff;border-radius:8px;padding:12px;display:flex;flex-direction:column;gap:5px}.scn small{font-weight:800;color:#59687d}.scn b{font-size:28px;font-weight:900}.scn p{font-size:14px;line-height:1.5}.scn span{font-size:12.5px;color:#6b7684}
.scn.on{outline:2px solid var(--g);background:#eef6f4}.scn.on b{color:var(--g)}
.dc>div{background:#fff;border-radius:8px;padding:9px 12px;font-size:14px;margin-bottom:7px}.dc .q{display:block;color:#59687d;font-size:13px}
.ck>div{background:#fff;border-left:3px solid #e8590c;border-radius:0 8px 8px 0;padding:10px 12px;font-size:14px;line-height:1.5;margin-bottom:8px}.ck b{display:block}
/* 표지 */
.cv{flex:1;display:grid;grid-template-columns:1.05fr 1fr;gap:40px;align-items:center}
.cv .k{font-size:16px;font-weight:800;letter-spacing:.18em;color:#59687d}.cv h2{font-size:92px;line-height:1;font-weight:900;letter-spacing:-.04em;margin:18px 0}.cv h2 span{color:var(--g)}
.cv .ld{font-size:22px;line-height:1.55;color:#3a4759;font-weight:600;max-width:640px}
.cv .ms{margin-top:28px;display:grid;grid-template-columns:auto 1fr;gap:9px 26px;font-size:17px;max-width:620px;border-top:1px solid #e3e8ef;padding-top:18px}.cv .ms span{color:#59687d}
.cv .pics{display:grid;grid-template-columns:1fr 1fr 1fr;gap:14px;height:560px}.cv .pics div{border-radius:12px;overflow:hidden;background:#eef2f6}.cv .pics img{width:100%;height:100%;object-fit:cover}.cv .pics .p img{object-fit:contain;padding:18px}.cv .pics div:nth-child(2){margin-top:60px}
"""

CSS += r"""
.ck{cursor:zoom-in}img.ck:hover{outline:3px solid #00846d55;outline-offset:-3px}.mc .ct.ck{cursor:pointer}.mc .ct.ck:hover{text-decoration:underline}
#md{position:fixed;inset:0;background:#0d1622aa;display:grid;place-items:center;z-index:50}#md[hidden]{display:none}
.mb{width:min(920px,92vw);max-height:88vh;overflow:auto;background:#fff;border-radius:14px;padding:22px 28px 26px;font-size:16px;line-height:1.6}
.mh{display:flex;justify-content:space-between;align-items:center;border-bottom:1px solid #e3e8ef;padding-bottom:12px;margin-bottom:16px;font-size:17px}.mh a{font-size:20px;padding:0 6px}
.dg{display:grid;grid-template-columns:300px 1fr;gap:24px;align-items:start}.dp{background:#f2f5f8;border-radius:10px;padding:10px;text-align:center}.dp img{width:100%;height:300px;object-fit:contain;cursor:default;outline:0!important}.dp small{color:#59687d;font-weight:700}
#mc h3{font-size:22px;margin:2px 0 6px}#mc .k{color:#17675a;font-weight:800;font-size:14px}#mc .lb{color:#3d4b5e;font-weight:650}#mc p{margin:8px 0}
.mt{display:flex;gap:12px;margin:12px 0}.mt div{flex:1;background:#f1f6f5;border-radius:10px;padding:10px 14px}.mt small{display:block;color:#59687d;font-weight:700}.mt b{font-size:26px;margin-right:3px}
.kvs{display:grid;grid-template-columns:auto 1fr;gap:6px 18px;margin:10px 0}.kvs span{color:#59687d}
.vd{border-left:4px solid #00846d;background:#eef7f4;padding:10px 14px;border-radius:0 8px 8px 0;margin-top:10px}.vd b{display:block}.vd.x{border-color:#c0392b;background:#fbeeec}
#mc table{width:100%;border-collapse:collapse;margin:12px 0;font-size:15px}#mc th{background:#f2f5f8;text-align:left;padding:7px 9px}#mc td{border-bottom:1px solid #e8edf2;padding:7px 9px}
#mc details{margin-top:14px}#mc summary{cursor:pointer;font-weight:800}.nt{display:block;color:#6a7686;margin-top:12px;font-size:13.5px}.ext{display:inline-block;margin-top:8px;border:1px solid #c9d1dc;border-radius:6px;padding:5px 12px;font-weight:700}
.fb{display:inline-block;border:1px solid #9fb3c8;border-radius:6px;padding:3px 10px;margin-left:8px;font-weight:750;font-size:14px;color:#1d4f7a;cursor:pointer;background:#fff}.fb:hover{background:#eef4fb}
.lst img{width:64px;height:64px;object-fit:contain;background:#f2f5f8;border-radius:6px}.gal{display:grid;grid-template-columns:repeat(5,1fr);gap:10px}.gal img{width:100%;height:190px;object-fit:cover;border-radius:8px}.gal figcaption{font-size:12.5px;color:#59687d;line-height:1.35;margin-top:3px}
img.big{width:100%;max-height:46vh;object-fit:contain;background:#f2f5f8;border-radius:10px}.pos{color:#00846d}.neg{color:#c0392b}
"""

JS = r"""<script>
const S=[...document.querySelectorAll('.wrap')];
function fit(){const s=Math.min(innerWidth/1640,innerHeight/940);document.querySelectorAll('section').forEach(x=>x.style.setProperty('--scale',s))}
addEventListener('resize',fit);fit();
let at=0;const io=new IntersectionObserver(es=>es.forEach(e=>{if(e.isIntersecting)at=S.indexOf(e.target)}),{threshold:.6});S.forEach(s=>io.observe(s));
function go(i){i=Math.max(0,Math.min(S.length-1,i));S[i].scrollIntoView({behavior:'smooth'})}
addEventListener('keydown',e=>{if(!document.getElementById('md').hidden)return;if(['ArrowRight','ArrowDown','PageDown',' '].includes(e.key)){e.preventDefault();go(at+1)}if(['ArrowLeft','ArrowUp','PageUp'].includes(e.key)){e.preventDefault();go(at-1)}});
document.querySelectorAll('[data-go]').forEach(a=>a.addEventListener('click',e=>{e.preventDefault();go(+a.dataset.go)}));
const DET=JSON.parse(document.getElementById('det').textContent),md=document.getElementById('md');
function op(k){const d=DET[k];if(!d)return;document.getElementById('mt').textContent=d[0];document.getElementById('mc').innerHTML=d[1];md.hidden=false}
document.addEventListener('click',e=>{const t=e.target.closest('[data-k]');if(t&&!t.closest('.dp')){e.preventDefault();op(t.dataset.k);return}if(e.target===md||e.target.id==='mx')md.hidden=true});
addEventListener('keydown',e=>{if(e.key==='Escape')md.hidden=true},true);
</script>"""


VARIANT = ""


def build(stem, src, out):
    A, P = load(stem, src)
    PK = json.loads((ROOT / "packs" / f"{stem}.json").read_text(encoding="utf-8"))
    D = json.loads((ROOT / "analysis/deck" / f"{stem}_v2{VARIANT}.json").read_text(encoding="utf-8"))   # 12/17 --variant h = 문장 다듬기 비교본
    D1 = json.loads((ROOT / "analysis/deck" / f"{stem}.json").read_text(encoding="utf-8"))
    SE = (P.get("meta") or {}).get("seasons") or {}
    S0, PL, B, LY = SE.get("sales", "26S"), SE.get("plan", "28S"), SE.get("base_label", "27S"), SE.get("ly", "25S")
    iname = (P.get("meta") or {}).get("item_name") or stem
    ko = iname.split(" (")[0]
    code = stem.split("_")[0]
    ST = P.get("styles") or {}
    MK = P.get("market") or {}
    alloc = (P.get("alloc") or {}).get("life") or {}
    ot = (P.get("ss27") or {}).get("ord") or {}
    nylab = P.get("ny_labels") or {}
    ny = list(P.get("ny_codes") or [])
    cylab = P.get("cy_labels") or {}
    CARDS = (PK.get("style_cards") or {}).get("cards") or {}
    MI = PK.get("market_items") or {}
    LOOK = {}
    for f in ("red", "ig"):
        fp = ROOT.parents[1] / "_build/tr_review" / f"{f}.json"
        if fp.exists():
            for x in json.loads(fp.read_text(encoding="utf-8")):
                if x.get("cdn"):
                    LOOK[x["cdn"]] = x
    NYS = {}
    fp = ROOT.parents[1] / "_build/tr_review/ny_sources.json"
    if fp.exists():
        NYS = json.loads(fp.read_text(encoding="utf-8"))
        bref = {x["i"]: x["cdn"] for x in json.loads((fp.parent / "brandref.json").read_text(encoding="utf-8"))}
        for x in NYS.get("brand") or []:
            if bref.get(x["no"]):
                LOOK[bref[x["no"]]] = dict(x, k="brand")

    def src_img(ref):
        if not ref:
            return ""
        k, _, v = ref.partition(":")
        if k == "st":
            return (ST.get(v) or {}).get("img") or ""
        if k == "mk":
            return (MK.get(v) or {}).get("i") or ""
        return v

    USED = []

    def im(ref, cls=""):
        u = src_img(ref)
        if not u:
            return ""
        k = ref if ref.split(":")[0] in ("st", "mk") else ("url:" + u if LOOK.get(u) else "")
        if k and k not in USED:
            USED.append(k)
        return f'<img loading="lazy" referrerpolicy="no-referrer" src="{E(u)}" alt=""' + (f' data-k="{E(k)}" class="ck"' if k else "") + ">"

    # 장 목록(nav)
    order = [("cover", "표지"), ("summary", "기획 요약"), ("sales", "판매 변화")] + [(s["id"], s["nav"]) for s in D["slides"]] + [("matrix", D["matrix"]["nav"]), ("plan", D["plan"]["nav"])]
    _cf = ROOT / "plan" / "cn_market.json"   # 12/17 RED·티몰 부록 장(scripts/cn_market.py)
    CN = (json.loads(_cf.read_text(encoding="utf-8")).get("stems") or {}).get(stem) if _cf.exists() else None
    if CN and (CN.get("red") or CN.get("tmall")):
        order.append(("cnm", "중국 시장"))
    N = len(order)

    def header(i):
        nav = "".join(f'<a data-go="{j}" class="{"on" if j == i else ""}">{E(t)}</a>' for j, (_, t) in enumerate(order) if j > 0)
        return (f'<header><div class="logo">MLB<small>{E(PL)} {E(code)}</small></div><nav>{nav}</nav>'
                f'<div class="pg"><a class="fb" data-k="info">ⓘ 기준</a><a data-go="{i - 1}">←</a>{i} / {N - 1}<a data-go="{i + 1}">→</a></div></header>')

    def hd(i, eyebrow, head):
        return header(i) + f'<div class="eb"><b>{i:02d}</b>{E(eyebrow)}</div><h1>{head_html(head)}</h1>'

    def foot(t, btn=""):
        return f'<footer><span>{E(t)}</span><span>{btn}</span></footer>'

    def wrap(i, body):
        return f'<div class="wrap" id="p{i}"><section>{body}</section></div>'

    def visual(ref, badge, title, sub=""):
        wear = "착장" in badge
        cls = "w" if wear else ("c" if "도식" in badge else "")
        return f'<div class="vis{" wear" if wear else ""}"><div class="ph">{im(ref)}<span class="bd {cls}">{E(badge)}</span></div><h4>{E(title)}</h4><small>{E(sub)}</small></div>'

    def proof(p):
        h = f'<div class="ey">{E(p.get("title"))}</div>'
        if p.get("bars"):
            avg = p.get("avg") or 0
            mx = max([b[1] for b in p["bars"]] + [avg, 1]) * 1.08
            h += "".join(f'<div class="bar"><span>{E(b[0])}<small>{E(b[2] if len(b) > 2 else "")}</small></span><div class="tr"><i class="{"hi" if b[1] >= avg else "lo"}" style="width:{b[1] / mx * 100:.1f}%"></i><u style="left:{avg / mx * 100:.1f}%"></u></div><b>{b[1]}%</b></div>' for b in p["bars"])
        if p.get("kv"):
            h += '<div class="kv">' + "".join(f"<span>{E(a)}</span><b>{E(b)}</b>" for a, b in p["kv"]) + "</div>"
        h += "".join(f"<p>{rich(x)}</p>" for x in p.get("paras") or [])
        return f'<div class="proof">{h}</div>'

    def triplet(t):
        return '<div class="tri">' + "".join(f'<div class="{x[2] if len(x) > 2 else ""}"><h5>{E(x[0])}</h5><p>{rich(x[1])}</p></div>' for x in t) + "</div>"

    def steps():
        rows = (D1.get("s2") or {}).get("rows") or []
        avg = (P.get("scale") or {}).get("category", {}).get("st_cy") or 66.3
        h = f'<div class="ey">요인별 모델 수 — {E(S0)} 판매 → {E(B)} 발주(확정) → {E(PL)}</div>'
        for nm, kind, stv, a, b, c, note in rows:
            h += (f'<div class="st"><div class="n"><b>{E(nm)}</b><small>{E(S0)} 판매율 <b class="{"pos" if stv >= avg else "neg"}">{stv}%</b></small></div>'
                  f'<div class="x"><div><small>{E(S0)}</small>{a}</div><i>→</i><div class="b27"><small>{E(B)} 발주</small>{b}</div><i>→</i><div class="b28"><small>{E(PL)}</small>{c}</div></div></div>')
        return f'<div class="proof steps">{h}</div>'

    pages = []
    # ── 표지
    cv = D.get("cover") or {}
    cat = (P.get("scale") or {}).get("category") or {}
    ord_tot = sum(float(ot.get(k) or 0) for k in ("kor", "chn", "sea"))
    qty = (alloc.get("_plan") or {}).get("total")
    BR = A.get("bridge") or {}
    pics = "".join('<div class="' + ('p' if r.startswith('st:') else '') + '">' + im(r) + '</div>' for r in cv.get('photos') or [])
    pages.append(wrap(0, header(0) + f'<div class="cv"><div><div class="k">MLB · {E(PL)} CATEGORY GUIDE</div><h2>{E(PL)}<br><span>{E(ko)}</span></h2><div class="ld">{E(cv.get("lead"))}</div>'
                      f'<div class="ms"><span>{E(S0)} 판매</span><b>{E(SE.get("sales_week"))} 마감 · 판매율 {E(cat.get("st_cy"))}%</b><span>{E(B)} 발주</span><b>{n0(cat.get("styles_base"))}개 · {n0(ord_tot)}pcs (확정)</b>'
                      f'<span>{E(PL)} 제안</span><b>{E(BR.get("end"))}개 · {n0(qty)}pcs</b><span>{E(B)} 판매</span><b>2월 이후부터 붙입니다</b></div></div>'
                      f'<div class="pics">{pics}</div></div>'))
    # ── 기획 요약
    sm = D["summary"]
    lanes = "".join(f'<div class="lane {l["tone"]}"><div class="ph">{im(l["photo"])}<span class="bd">{E(l["badge"])}</span></div><div class="in"><div class="k">{E(l["kicker"])}</div><h3>{E(l["title"])}</h3><p>{E(l["text"])}</p><a data-go="{l["go"]}">{E(l["golab"])}</a></div></div>' for l in sm["lanes"])
    kpi = "".join(f'<div><b>{E(k[0])}</b><span>{E(k[1])}</span></div>' if i == 0 else f'<div><span>{E(k[0])}</span><b>{E(k[1])}</b></div>' for i, k in enumerate(sm["kpi"]))
    hyp = "".join(f'<div><h5>{E(h[0])}</h5><p>{E(h[1])}</p></div>' for h in sm["hyp"])
    pages.append(wrap(1, hd(1, sm["eyebrow"], sm["head"]) + f'<div class="lanes">{lanes}</div>'
                      f'<div class="gl"><b>{E(sm["line"][0])}　/　{E(sm["line"][1])}</b><span>{E(sm["line"][2])}</span></div>'
                      f'<div class="kpi">{kpi}</div><div class="hyp">{hyp}</div>' + foot(sm["note"], '<a class="fb" data-k="meet">Key Meeting 원문 ↗</a><a class="fb" data-k="info">자료 기준 ↗</a>')))
    # ── 판매 변화
    sa = D["sales"]
    SUM = (PK.get("internal") or {}).get("summary") or {}

    def dec(k):
        c, l = (SUM.get(k) or {}).get("cy") or {}, (SUM.get(k) or {}).get("ly_close") or {}
        if not l.get("stor"):
            return None
        se = round((c["stor"] - l["stor"]) * l["sale"] / l["stor"])
        return dict(cs=c["stor"], ls=l["stor"], csl=c["sale"], lsl=l["sale"], cst=c.get("st"), lst=l.get("st"), d=c["sale"] - l["sale"], se=se, re=c["sale"] - l["sale"] - se)

    RT = (PK.get("internal") or {}).get("region_top") or {}

    def rtop(k):
        xs = (RT.get(k) or [])[:3]
        if not xs:
            return ""
        return ('<div class="rtp"><small>' + E(S0) + ' 판매량 상위 모델</small><div>' + "".join(
            f'<figure>{im("st:" + x.get("part_cd", ""))}<b>{n0(x.get("sale"))}pcs · {x.get("st")}%</b><span>{E(x.get("part_cd"))} {E(x.get("prdt_nm"))}</span></figure>' for x in xs) + '</div></div>')

    def rcard(k, nm, col):
        x = dec(k)
        pct = (x["csl"] / x["lsl"] - 1) * 100
        tot = abs(x["se"]) + abs(x["re"]) or 1
        main = ("판매율" if abs(x["re"]) >= abs(x["se"]) else "입고")
        share = max(abs(x["re"]), abs(x["se"])) / tot * 100
        return (f'<div class="rc" style="--k:{col}"><div class="t"><b>{nm}</b><small>TR 전체</small></div>'
                f'<div class="big"><b>{pct:+.1f}%</b><span>{"+" if x["d"] >= 0 else ""}{n0(x["d"])} pcs</span></div>'
                f'<div class="rows"><span>입고량</span><b>{n0(x["ls"])}</b><i>→</i><b>{n0(x["cs"])}</b><span>판매량</span><b>{n0(x["lsl"])}</b><i>→</i><b>{n0(x["csl"])}</b><span>판매율</span><b>{x["lst"]}%</b><i>→</i><b>{x["cst"]}%</b></div>'
                f'<div class="split"><i style="width:{abs(x["se"]) / tot * 100:.1f}%;background:#9aa6b2">{"입고" if abs(x["se"]) / tot > .22 else ""}</i><i style="width:{abs(x["re"]) / tot * 100:.1f}%;background:{col}">{"판매율" if abs(x["re"]) / tot > .22 else ""}</i></div>'
                f'<div class="eff"><span>입고 효과 {"+" if x["se"] >= 0 else ""}{n0(x["se"])}</span><span>판매율 효과 {"+" if x["re"] >= 0 else ""}{n0(x["re"])}</span></div>'
                f'<p>{E(sa["r"].get(k))}</p>{rtop(k)}</div>')
    regs = rcard("KOR", "한국", "#1d4f7a") + rcard("CHN", "중국", "#8a4a1c") + rcard("SEA", "기타 지역", "#17675a")
    pages.append(wrap(2, hd(2, sa["eyebrow"], sa["head"]) + f'<div class="reg">{regs}</div><div class="call2"><b>{E(sa["call"][0])}</b>{E(sa["call"][1])}</div>' + foot(sa["foot"])))
    # ── 근거 장
    for n, s in enumerate(D["slides"]):
        i = 3 + n
        body = hd(i, s["eyebrow"], s["head"])
        if s.get("looks"):
            body += '<div class="looks">' + "".join(visual(r, b, t) for r, b, t in s["looks"]) + "</div>"
        else:
            right = steps() if s.get("steps") else proof(s["proof"])
            body += '<div class="row">' + "".join(visual(*v) for v in s["visuals"]) + right + "</div>"
        body += triplet(s["triplet"]) + foot(s["foot"], "".join(f'<a class="fb" data-k="{E(k)}">{E(t)} ↗</a>' for t, k in s.get("btns") or []))
        pages.append(wrap(i, body))
    # ── 매트릭스
    i = 3 + len(D["slides"])
    mxj = D["matrix"]
    cells = (A.get("plan_top") or {}).get("cells") or []
    new = (A.get("plan_top") or {}).get("new") or []
    removed = {c for st_ in BR.get("steps", []) for c in (st_.get("remove") or [])}
    lsv = [x["value"] for x in (P.get("scale") or {}).get("lifestyles") or []]
    by_cell, new_by, CELLS = {}, {}, {}
    for c in ny:
        lb = nylab.get(c) or {}
        by_cell.setdefault((lb.get("lifestyle"), lb.get("FIT_INFO1")), []).append(c)
    for nw in new:
        m = re.search(r"핏 ([A-Za-z &]+?)(?: ·|$)", nw.get("labels") or "")
        new_by.setdefault((nw.get("lifestyle"), (m.group(1).strip() if m else "")), []).append(nw)
    cellmap = {(c["lifestyle"], c["fit"]): c for c in cells}
    fits = [f for f in dict.fromkeys([c["fit"] for c in cells] + [k[1] for k in by_cell]) if any(by_cell.get((v, f)) or (cellmap.get((v, f)) or {}).get("models_to") for v in lsv)]
    import math
    fw = [max(1, math.ceil(max(len(by_cell.get((v, f), [])) + len(new_by.get((v, f), [])) for v in lsv) / 3)) for f in fits]
    grid = '<div></div>' + "".join(f'<div class="hd">{E(f)}</div>' for f in fits)
    lt_ = {x["value"]: x for x in (A.get("plan_top") or {}).get("lifestyles", [])}
    for v in lsv:
        lt = lt_.get(v, {})
        grid += f'<div class="rl"><b>{E(v)}</b><small>{E(B)} {lt.get("models_base", "–")}개 → {E(PL)} {lt.get("models_to", "–")}개</small></div>'
        for f in fits:
            cs, ns = by_cell.get((v, f), []), new_by.get((v, f), [])
            to = (cellmap.get((v, f)) or {}).get("models_to")
            if not cs and not ns and not to:
                grid += '<div class="mc e"></div>'
                continue
            dl = (to or 0) - len(cs)
            figs = "".join(f'<figure class="{"x" if c in removed else ""}">{im("st:" + c)}<span>{E(c)}</span></figure>' for c in cs)
            figs += "".join(f'<figure class="nw">{im("st:" + ((nw.get("products") or [""])[0]))}<span>{E(nw.get("name"))}</span></figure>' for nw in ns)
            CELLS[f"cell:{v}|{f}"] = (v, f, cs, ns, to)
            grid += f'<div class="mc"><div class="ct ck" data-k="cell:{E(v)}|{E(f)}"><span>{E(B)} {len(cs)}개</span><b class="{"up" if dl > 0 else ("dn" if dl < 0 else "")}">{E(PL)} {to or 0}개</b></div><div class="ts">{figs}</div></div>'
    pages.append(wrap(i, hd(i, mxj["eyebrow"], mxj["head"]) + f'<div class="mx" style="grid-template-columns:150px {" ".join(f"{w}fr" for w in fw)};grid-template-rows:32px repeat({len(lsv)},1fr)">{grid}</div>'
                      + foot(f"사진 = {B} 발주 모델(누르면 발주 실적) · 회색 '{PL} 제외' = {B} 발주 모델 중 {PL} 구성에서 빼는 모델 · '{PL} 신규' = {PL}에 새로 추가하는 모델(사진은 근거가 된 {S0} 판매 상품) · 라벨 조합 제목(27S n개 · 28S m개)을 누르면 모델별 표")))
    # ── 물량 · 결정
    i += 1
    pj = D["plan"]
    ord_ls = {}
    for c in ny:
        l = (nylab.get(c) or {}).get("lifestyle", "TBA")
        o = ord_ls.setdefault(l, [0.0, 0.0])
        o[0] += (ST.get(c) or {}).get("ok") or 0
        o[1] += (ST.get(c) or {}).get("oc") or 0
    vrows, vm = [], 1
    for v in lsv:
        al = alloc.get(v) or {}
        o = sum(ord_ls.get(v, [0, 0]))
        t = (al.get("KOR") or 0) + (al.get("CHN") or 0)
        vrows.append((v, o, t, ord_ls.get(v, [0, 0]), al))
        vm = max(vm, o, t)
    vb = "".join(f'<b>{E(v)}</b><div><div class="ln"><i style="width:{o / vm * 52:.1f}%"></i><small>{E(B)} 발주 {n0(o)}</small></div><div class="ln"><i class="n" style="width:{max(t / vm * 52, .4):.1f}%"></i><span><b>{E(PL)} {n0(t)}pcs</b> <span class="{"pos" if t > o else "neg"}">{((t / o - 1) * 100 if o else 0):+.1f}%</span></span></div><small>한국 {n0(r[0])} → {n0(al.get("KOR"))} · 중국 {n0(r[1])} → {n0(al.get("CHN"))}</small></div>' for v, o, t, r, al in vrows)
    sc = "".join(f'<div class="scn{" on" if j == 1 else ""}"><small>{E(x[0])}</small><b>{E(x[1])}</b><p>{E(x[2])}</p><span>{E(x[3])}</span></div>' for j, x in enumerate((D1.get("s5") or {}).get("scen") or []))
    decs = "".join(f'<div><span class="q">결정 {E(str(d.get("id") or "").lstrip("D"))} · {E(d.get("question"))}</span><b>{E(d.get("recommend"))}</b></div>' for d in (A.get("decisions") or [])[1:4])
    risks = "".join(f'<div><b>{E(r.get("check"))}</b>{E(r.get("then"))}</div>' for r in ((A.get("plan_top") or {}).get("risks") or [])[:3])
    pages.append(wrap(i, hd(i, pj["eyebrow"], pj["head"]) + f'<div class="pl"><div><h4>라이프스타일별 물량 — {E(B)} 발주 → {E(PL)}</h4><div class="vb">{vb}</div><small>한국 · 중국 합계 {E(B)} 발주 {n0(sum(x[1] for x in vrows))} → {E(PL)} {n0(sum(x[2] for x in vrows))}pcs · 기타 지역 {n0((alloc.get("_plan") or {}).get("ETC") or ot.get("sea"))}pcs 별도</small></div>'
                      f'<div><h4>결정 1 · 모델 수 세 가지 안</h4><div class="scs">{sc}</div><h4>나머지 결정 (제안)</h4><div class="dc">{decs}</div></div>'
                      f'<div><h4>{E(PL)} 확정 전 확인 — {E(B)} 판매(2월 이후)</h4><div class="ck">{risks}</div></div></div>'
                      + foot("물량 계산식 전문은 'ⓘ 기준'에 있습니다(한국 · 중국 각각 계산).")))

    # ── 부록: 중국 시장(RED 게시물 · 티몰 판매 상위) — 숫자는 plan/cn_market.json 그대로
    if order[-1][0] == "cnm":
        i = len(order) - 1
        R, T = CN.get("red"), CN.get("tmall")
        d8 = lambda x: f"{int(x[5:7])}/{int(x[8:10])}"
        def bars(rows):
            return "".join(f'<div class="cb"><span>{E(k)}</span><i style="width:{max(.5, v or 0) * .55:.1f}%"></i><b>{v:.1f}%</b></div>' for k, v in rows)
        head, left, right = [], "", ""
        if R:
            t0 = R["terms"][0]
            head.append(f"RED {d8(R['period'][0])}~{d8(R['period'][1])} {ko} 착장 게시물 {n0(R['posts'])}건 중 {t0['label']}이 {n0(t0['n'])}건")
            left = (f'<h4>RED 착장 게시물 — {d8(R["period"][0])}~{d8(R["period"][1])} · {n0(R["posts"])}건 · 계정 {n0(R["authors"])}개</h4>'
                    f'<small>디자인 타입별 게시물 비중</small>{bars([(x["label"], x["pct"]) for x in R["terms"][:5]])}'
                    + (f'<small>핏 — 착장 아이템 {n0(R["fit"]["n"])}개</small>{bars(list(R["fit"]["dist"].items()))}' if R.get("fit") else "")
                    + (f'<small>기장 — 착장 아이템 {n0(R["len"]["n"])}개</small>{bars(list(R["len"]["dist"].items()))}' if R.get("len") else ""))
        if T:
            mo = "·".join(f"{int(m[5:7])}월" for m in T["months"])
            g0 = T["top"][0]
            head.append(f"티몰 {mo} 판매액 1위는 {g0['brand']}({n0(g0['qty'])}개)입니다")
            ax = "".join(f'<small>{E(a["axis"])} — 판매액 비중</small>{bars([(x["label"], x["pct"]) for x in a["dist"][:3]])}' for a in (T.get("axes") or [])[:3])
            gal = "".join(f'<a href="{E(g["url"])}" target="_blank" rel="noopener"><img loading="lazy" referrerpolicy="no-referrer" src="{E(str(g["photo"] or "").replace("http:", "https:", 1))}" alt="">'
                          f'<b>{E(g["brand"])}{" (MLB)" if g["mlb"] else ""}</b><span>{n0(g["qty"])}개 · {n0(g["price"])}위안</span></a>' for g in T["top"][:6])
            mlb = (f'MLB 상위 20위 안 {T["mlb"]["n"]}개 · {n0(T["mlb"]["qty"])}개 · 최고 {T["mlb"]["best"]}위' if T["mlb"]["n"] else "MLB는 월간 상위 20위 안에 없음")
            right = (f'<h4>티몰 월간 판매 상위 — {mo} 합계 · 카테고리 전체 {n0(T["item_qty"])}개</h4><div class="cg">{gal}</div><small>{E(mlb)}</small>{ax}')
        W = CN.get("window") or ["", ""]
        note = f"판매 시즌 창 {W[0]}~{W[1]} 중 자료가 있는 기간만 · 출처 FNF.ORG_MLB_AX(RED V_XHS_TREND_ITEM, 티몰 V_TMALL_RANKING_LABEL·LABEL_SHARE 월간)"
        pages.append(wrap(i, hd(i, "부록 · 중국 시장 자료", ", ".join(head) + ("" if head and head[-1].endswith("니다") else "입니다")) +
                          f'<div class="cnm"><div>{left or "<small>RED 자료 없음</small>"}</div><div>{right or "<small>티몰 자료 없음</small>"}</div></div>' + foot(note)))

    # ── 클릭 상세(코덱스 V9 방식: 상품 = 판매 · 발주 실적, 시장 = 가격 · 순위, 착장 = 원문)
    rm_why = {}
    for st_ in BR.get("steps", []):
        rm_why.update(st_.get("remove_why") or {})
    raw_card = {}
    for grp in ("hero", "main", "other"):
        for x in (A.get("plan_top") or {}).get(grp) or []:
            for c in (x.get("card") or {}).get("raw") or []:
                raw_card[c] = x["card"]

    def tbl(head, rows):
        return '<table><tr>' + "".join(f"<th>{E(h)}</th>" for h in head) + "</tr>" + "".join("<tr>" + "".join(f"<td>{c}</td>" for c in r) + "</tr>" for r in rows) + "</table>"

    def pct(a, b):
        return f"{a / b * 100:.1f}%" if b else "—"

    def labs(d, keys):
        return " / ".join(E(d.get(k)) for k in keys if d.get(k) and d.get(k) != "TBA")

    def det_style(c):
        x = ST.get(c) or {}
        if x.get("ny"):
            lb = nylab.get(c) or {}
            ok, oc = x.get("ok") or 0, x.get("oc") or 0
            if c in removed:
                verdict = f'<div class="vd x"><b>{E(PL)} 구성에서 제외</b>{E(rm_why.get(c, ""))}</div>'
            else:
                cd = raw_card.get(c) or {}
                verdict = f'<div class="vd"><b>{E(PL)} 유지</b>{E(cd.get("change") or "")}</div>'
            body = (f'<div class="dg"><div class="dp">{im("st:" + c)}<small>{E(B)} 발주 도식</small></div><div><div class="k">{E(B)} 발주 모델 · {E(c)}</div><h3>{E(x.get("nm"))}</h3>'
                    f'<p class="lb">{labs(lb, ("lifestyle", "gender", "FIT_INFO1", "NECK_TYPE", "WEAVE", "LENGTH_NM"))}</p>'
                    f'<div class="mt"><div><small>한국 발주</small><b>{n0(ok)}</b>pcs</div><div><small>중국 발주</small><b>{n0(oc)}</b>pcs</div><div><small>한국 · 중국 합계</small><b>{n0(ok + oc)}</b>pcs</div></div>'
                    + (f'<p>중국 전용(한국 발주 0pcs) · 중국 정가 {n0(x.get("tpc"))}위안 · 컬러 {n0(x.get("nc"))}개</p>' if not ok else f'<p>정가 한국 {n0(x.get("tp"))}원 · 중국 {n0(x.get("tpc"))}위안 · 컬러 {n0(x.get("nc"))}개</p>') + f'{verdict}</div></div>' +
                    f'<small class="nt">{E(B)} 발주량은 실제 발주(2026-12-13 기준)이고, {E(B)} 판매 실적은 2월 이후부터 붙입니다. 기타 지역 발주는 품번별로 나뉘어 있지 않아 빠져 있습니다.</small>')
            return f"{B} 발주 실적　/　2026-12-13 기준", body
        lb = cylab.get(c) or {}
        cd = CARDS.get(c) or {}
        rows = []
        tot = {"kr": [0, 0], "cn": [0, 0], "sea": [0, 0]}
        for col in cd.get("colors") or []:
            r = [E(col.get("color"))]
            for g in ("kr", "cn", "sea"):
                q = col.get(g) or {}
                tot[g][0] += q.get("inb") or 0
                tot[g][1] += q.get("ac") or 0
                r.append(f'{n0(q.get("inb"))} / {n0(q.get("ac"))}' if q.get("inb") else "—")
            rows.append(r)
        if rows:
            rows.append(["<b>합계</b>"] + [f'<b>{n0(a)} / {n0(b)}</b>' if a else "—" for a, b in tot.values()])
        ctab = (f'<details><summary>컬러 × 지역 입고 / 누적 판매 (pcs)</summary>{tbl(["컬러", "한국", "중국", "기타 지역"], rows)}'
                f'<small>{E((PK.get("style_cards") or {}).get("source", {}).get("cy_wk", ""))} 주까지의 누적(마감 후 판매 포함)입니다. 판매율은 위의 마감 기준 숫자를 봅니다.</small></details>') if rows else ""
        reg = []
        if x.get("kst") is not None:
            reg.append(f"한국 판매율 {x['kst']}%")
        if x.get("cst") is not None:
            reg.append(f"중국 판매율 {x['cst']}%")
        if x.get("csh") is not None:
            reg.append(f"판매 중 중국 비중 {x['csh']}%")
        body = (f'<div class="dg"><div class="dp">{im("st:" + c)}<small>{E(S0)} 실상품</small></div><div><div class="k">{E(S0)} 판매 모델 · {E(c)}</div><h3>{E(x.get("nm") or cd.get("name"))}</h3>'
                f'<p class="lb">{labs(lb, ("lifestyle", "gender", "FIT_INFO1", "NECK_TYPE", "WEAVE", "LENGTH_NM"))}</p>'
                f'<div class="mt"><div><small>마감 판매량</small><b>{n0(x.get("sale"))}</b>pcs</div><div><small>입고량</small><b>{n0(x.get("stor"))}</b>pcs</div><div><small>판매율</small><b>{x.get("st")}</b>%</div></div>'
                f'<p>{" · ".join(reg)}</p><p>정가 한국 {n0(x.get("tp"))}원 · 중국 {n0(x.get("tpc"))}위안</p></div></div>{ctab}'
                f'<small class="nt">판매율 = 판매량 ÷ 입고량. TR 평균 {E(cat.get("st_cy"))}%와 비교해 읽습니다.</small>')
        return f"{S0} 판매 실적　/　{SE.get('sales_week')} 마감", body

    def det_mk(k):
        g = MI.get(k) or {}
        m = MK.get(k) or {}
        lb = g.get("labels") or {}
        ltxt = " · ".join(E(", ".join(v) if isinstance(v, list) else v) for v in lb.values() if v)
        if k.startswith("mu:"):
            kv = [("최종 표시가", f'{n0(g.get("price"))}원'), ("정가", f'{n0(g.get("normal"))}원'), ("무신사 TR 최고 순위", f'{n0(g.get("best_rank"))}위'), ("순위에 든 주 수", f'{n0(g.get("weeks"))}주')]
            nt = "무신사 주간 순위와 수집 시점 표시가입니다. 판매 수량은 원자료에 없습니다."
        elif k.startswith("cn:"):
            kv = [("가격", f'{n0(g.get("price_cny"))}위안'), ("판매량 · " + (g.get("qty_label") or "중국팀 W48 리포트 최근 4주(10/26~11/22)"), f'{n0(g.get("qty"))}개')]
            nt = "티몰 수집 점포의 추정 판매량입니다."
        else:
            kv = [("가격", f'{n0(g.get("price") or m.get("p"))}원'), ("시즌", E(g.get("season") or ""))]
            nt = "브랜드 공식몰 수집 자료입니다."
        u = g.get("url") or m.get("u")
        body = (f'<div class="dg"><div class="dp">{im("mk:" + k)}<small>{E(g.get("src") or m.get("s"))} 실상품</small></div><div><div class="k">{E(g.get("brand") or m.get("b"))}</div><h3>{E(g.get("name") or m.get("n"))}</h3>'
                f'<div class="kvs">' + "".join(f"<span>{E(a)}</span><b>{b}</b>" for a, b in kv) + f'</div><p class="lb">{ltxt}</p>'
                + (f'<a class="ext" href="{E(u)}" target="_blank" rel="noopener noreferrer">상품 원문 ↗</a>' if u else "") + f'</div></div><small class="nt">{nt}</small>')
        return f"{g.get('src') or m.get('s')} 실상품　/　{g.get('brand') or m.get('b')}", body

    def det_look(u):
        x = LOOK[u]
        if x.get("k") == "brand":
            body = (f'<img class="big" src="{E(u)}" referrerpolicy="no-referrer" alt=""><div class="kvs"><span>브랜드</span><b>{E(x.get("n"))}</b><span>상품</span><b>{E(x.get("c"))} · {E(x.get("t"))}</b></div>'
                    f'<p>{E(x.get("point"))}</p><a class="ext" href="{E(x.get("url"))}" target="_blank" rel="noopener noreferrer">공식몰 원문 ↗</a><small class="nt">디자인 참고용 브랜드 상품이며 판매 자료는 없습니다.</small>')
            return f"브랜드 참고 상품　/　{x.get('n')}", body
        plat = "샤오홍슈" if x.get("k") == "red" else "Instagram"
        at = " · ".join(E(a.split(".")[-1]) for a in x.get("attr") or [])
        body = (f'<img class="big" src="{E(u)}" referrerpolicy="no-referrer" alt=""><div class="kvs"><span>게시자</span><b>{E(x.get("name") or x.get("author"))}</b><span>게시일</span><b>{E(x.get("date"))}</b>'
                f'<span>착장 분류</span><b>{E(x.get("typ"))} · {E(x.get("fit"))} · {E(x.get("length"))}</b></div><p class="lb">{at}</p>'
                f'<a class="ext" href="{E(x.get("url"))}" target="_blank" rel="noopener noreferrer">게시물 원문 ↗</a><small class="nt">원문은 플랫폼 로그인이 필요할 수 있습니다. 사진은 디자인 참고용 선별 사례이고, 판매 판단에는 {E(S0)} 판매 실적을 씁니다.</small>')
        return f"참고 착장 · {plat}　/　{x.get('date')}", body

    def det_cell(key):
        v, f, cs, ns, to = CELLS[key]
        rows = []
        for c in cs:
            x = ST.get(c) or {}
            rows.append([f'<a class="ck" data-k="st:{E(c)}"><u>{E(c)}</u></a>', E(x.get("nm")), n0(x.get("ok")), n0(x.get("oc")), f'<b class="neg">{E(PL)} 제외</b>' if c in removed else f"{E(PL)} 유지"])
        for nw in ns:
            rows.append(["—", E(nw.get("name")), "—", "—", f'<b class="pos">{E(PL)} 신규</b>'])
        cl = cellmap.get((v, f)) or {}
        body = (f'<div class="mt"><div><small>{E(B)} 발주 모델</small><b>{len(cs)}</b>개</div><div><small>{E(PL)} 모델</small><b>{to or 0}</b>개</div>'
                + (f'<div><small>{E(S0)} 이 라벨 조합 판매율</small><b>{E(cl.get("st"))}</b>%</div>' if cl.get("st") is not None else "") + '</div>'
                + tbl(["품번", "모델", f"{B} 한국 발주", f"{B} 중국 발주", f"{PL} 판정"], rows)
                + (f'<p>{E(cl.get("why") or cl.get("reason") or "")}</p>' if (cl.get("why") or cl.get("reason")) else "")
                + '<small class="nt">발주량 단위 pcs · 2026-12-13 기준. 품번을 누르면 발주 실적을 봅니다.</small>')
        return f"{v} × {f}　/　{B} 발주 → {PL}", body

    def det_list(src):
        its = sorted((g for k, g in MI.items() if k.startswith(src + ":")), key=lambda g: (g.get("best_rank") or 999, -(g.get("points") or 0)) if src == "mu" else -(g.get("qty") or 0))
        rows = []
        for g in its[:40]:
            k = g["id"].split(":", 1)[1] if g["id"].startswith(src + ":") else g["id"]
            key = "mk:" + g["id"]
            if key not in USED:
                USED.append(key)
            img = f'<img class="ck" data-k="{E(key)}" src="{E(g.get("img"))}" referrerpolicy="no-referrer" loading="lazy" alt="">'
            if src == "mu":
                rows.append([f'{n0(g.get("best_rank"))}위', img, f'<small>{E(g.get("brand"))}</small><br>{E(g.get("name"))}', f'{n0(g.get("price"))}원', f'{n0(g.get("weeks"))}주'])
            else:
                rows.append([img, f'<small>{E(g.get("brand"))}</small><br>{E(g.get("name"))}', f'{n0(g.get("price_cny"))}위안', f'{n0(g.get("qty"))}개<br><small>{E(g.get("qty_label") or "중국팀 W48 리포트 최근 4주(10/26~11/22)")}</small>'])
        head = ["최고 순위", "", "상품", "최종 표시가", "순위에 든 주"] if src == "mu" else ["", "상품", "가격", "판매량(집계 기간)"]
        nt = "무신사 TR 주간 순위(26S 시즌) 기준 상위 40개입니다. 판매 수량은 원자료에 없습니다." if src == "mu" else "티몰 수집 점포 TR 상품을 판매량 순으로 정렬했습니다. 판매량의 집계 기간은 상품마다 다르므로 칸에 적힌 기간을 함께 봅니다."
        return ("무신사 TR 판매 상위 상품" if src == "mu" else "티몰 TR 판매 상위 상품"), '<div class="lst">' + tbl(head, rows) + f'</div><small class="nt">{nt} 사진을 누르면 상품 상세를 봅니다.</small>'

    def det_gallery():
        xs = [u for u, x in LOOK.items() if x.get("k") in ("ig", "red")]
        xs.sort(key=lambda u: LOOK[u].get("date") or "", reverse=True)
        for u in xs:
            if "url:" + u not in USED:
                USED.append("url:" + u)
        g = "".join(f'<figure><img class="ck" data-k="url:{E(u)}" src="{E(u)}" referrerpolicy="no-referrer" loading="lazy" alt=""><figcaption>{"샤오홍슈" if LOOK[u]["k"] == "red" else "Instagram"} · {E(LOOK[u].get("date"))}<br>{E(LOOK[u].get("typ"))} · {E(LOOK[u].get("fit"))}</figcaption></figure>' for u in xs)
        return f"SNS 참고 착장　/　{len(xs)}건", f'<div class="gal">{g}</div><small class="nt">Instagram · 샤오홍슈에서 TR 착장으로 분류된 사례입니다. 사진을 누르면 게시물 정보와 원문 링크를 봅니다. 사진만으로 소재를 판정하지 않았습니다.</small>'

    def det_meet():
        h = "".join(f'<details open><summary>{E(x.get("dt"))} · {E(x.get("title"))}</summary>' + "".join(f"<p>“{E(q)}”</p>" for q in x.get("q") or [])
                    + f'<a class="ext" href="{E(x.get("url"))}" target="_blank" rel="noopener noreferrer">Teams 회의 원문 ↗</a></details>' for x in NYS.get("dna") or [])
        return "Key Meeting 원문 발췌　/　Teams 02. Key Meeting Notes", h + '<small class="nt">원문 열람에는 Teams 로그인이 필요합니다.</small>'

    def det_info():
        return "자료 기준과 읽는 법", (f'<div class="vd"><b>{E(LY)} · {E(S0)} = 판매 실적, {E(B)} = 확정 발주, {E(PL)} = 이번 제안</b>{E(S0)}는 {E(SE.get("sales_week"))} 마감 판매, {E(B)}는 2026-12-13 기준 실제 발주입니다. {E(B)} 판매 실적은 2월 이후부터 반영합니다.</div>'
               f'<details open><summary>숫자 읽는 법</summary><p>판매율 = 판매량 ÷ 입고량(한국 · 중국은 입고, 기타 지역은 출고 기준). %p는 두 비율의 차이입니다. pcs는 옷 수량입니다. 모델 수는 지역 중복을 뺀 품번 수이고 컬러 수와 다릅니다.</p></details>'
               f'<details open><summary>{E(PL)} 판정 용어</summary><p><b>{E(PL)} 유지</b> = {E(B)} 발주 모델을 {E(PL)}에도 같은 품번 구성으로 운영합니다. <b>{E(PL)} 구성에서 제외</b> = {E(B)} 발주 모델을 {E(PL)}에서는 빼는 것입니다. <b>{E(PL)} 신규 추가</b> = {E(B)} 발주에 없는 모델을 새로 넣는 것이며, 사진은 근거가 된 {E(S0)} 판매 모델입니다.</p></details>'
               f'<details open><summary>시장 · SNS 자료</summary><p>무신사는 주간 순위와 표시가(판매 수량 없음), 티몰은 수집 점포 추정 판매량입니다. 시장 자료는 {E(S0)} 시즌(2~8월) 기준이고 9~12월 자료는 참고로만 씁니다. 착장 사진은 디자인 참고용 선별 사례입니다.</p></details>'
               f'<details open><summary>물량 계산식</summary><p>{E((alloc.get("_plan") or {}).get("formula") or "")}</p><p>품번별 최종 결정은 MD가 합니다.</p></details>')

    EXTRA = {"list:mu": lambda: det_list("mu"), "list:cn": lambda: det_list("cn"), "list:look": det_gallery, "info": det_info}
    if NYS.get("dna"):
        EXTRA["meet"] = det_meet
    DET = {}
    for k, fn in EXTRA.items():
        DET[k] = fn()
    for k in list(USED) + list(CELLS):
        if k in DET:
            continue
        t, _, v = k.partition(":")
        try:
            if t == "st" and v in ST:
                DET[k] = det_style(v)
            elif t == "mk":
                DET[k] = det_mk(v)
            elif t == "cell":
                DET[k] = det_cell(k)
            elif t == "url" and v in LOOK:
                DET[k] = det_look(v)
        except Exception as e:
            print("  상세 실패", k, e)
    pages.append('<div id="md" hidden><div class="mb"><div class="mh"><b id="mt"></b><a id="mx">✕</a></div><div id="mc"></div></div></div>'
                 + '<script id="det" type="application/json">' + json.dumps(DET, ensure_ascii=False).replace("</", "<\\/") + "</script>")

    doc = (f'<!DOCTYPE html><html lang="ko"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">'
           f'<title>MLB {E(PL)} {E(ko)} | 상품 구성 제안</title><style>{CSS}</style></head><body>{"".join(pages)}{JS}</body></html>')
    for a, b in D.get("_replace", []):   # 원고 밖(분석 JSON)에서 오는 문구를 비교본에서만 고칠 때
        assert a in doc, a
        doc = doc.replace(a, b)
    (ROOT / out).mkdir(exist_ok=True)
    (ROOT / out / f"{stem}.html").write_text(doc, encoding="utf-8")
    print(f"[{stem}] {out}/{stem}.html · {len(pages)}장")


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("stems", nargs="+")
    ap.add_argument("--src", default="site_round")
    ap.add_argument("--out", default="site_deck")
    ap.add_argument("--variant", default="")
    a = ap.parse_args()
    VARIANT = a.variant
    for s in a.stems:
        build(s, a.src, a.out)

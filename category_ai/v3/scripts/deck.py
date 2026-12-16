"""카테고리별 발표본(1600×900 슬라이드) — 12/15 사용자: CEO 품평 보고(Other_Teams/27FW_DX_다운_CEO 3차 품평 보고_1110.html) 같은 표현.

숫자는 새로 만들지 않는다: 이미 만든 화면(site_round/<STEM>.html 등)에 들어 있는 분석·자료({"a","p"})를 그대로 읽어 슬라이드로 다시 배치한다.
지금은 S/S(28S) 흐름 — 26S 판매 → 27S 발주 결과 → 트렌드 → 28S 가이드.

실행: python -X utf8 scripts/deck.py TR_28S [--src site_ss27] [--out site_deck]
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


def load(stem, src):
    h = (ROOT / src / f"{stem}.html").read_text(encoding="utf-8")
    i = h.find('{"a": {')
    d, _ = json.JSONDecoder().raw_decode(h[i:].replace("<\\/", "</"))
    return d["a"], d["p"]


def first_sent(t, n=1):
    parts = re.split(r"(?<=다\.)\s+", str(t or "").strip())
    return " ".join(parts[:n])


def hl(t, words):
    """헤드라인 핵심어 파란 강조 — 숫자%·pcs·개 와 지정 단어"""
    s = E(t)
    s = re.sub(r"(\d[\d,.]*(?:%|pcs|개))", r"<em>\1</em>", s)
    for w in words:
        if w:
            s = s.replace(E(w), f"<em>{E(w)}</em>", 1)
    return s


CSS = r"""
*{box-sizing:border-box;margin:0}
body{background:#dfe3ea;font-family:Pretendard,'Malgun Gothic',sans-serif;color:#191f28;word-break:keep-all;letter-spacing:-.02em;padding:24px 0}
.wrap{width:1600px;margin:0 auto 22px;transform-origin:0 0}
.page{position:relative;width:1600px;height:900px;background:#f2f4f6 radial-gradient(#d9dee5 1px,transparent 1px) 0 0/22px 22px;border-radius:12px;padding:22px 34px 20px;display:flex;flex-direction:column;overflow:hidden}
.xh{display:flex;justify-content:space-between;align-items:center;margin-bottom:6px}
.lg{display:flex;gap:10px;align-items:center}.lg i{width:10px;height:10px;border-radius:50%;background:#00a86b;box-shadow:0 0 0 4px #00a86b22}
.lg b{font-size:16px;font-weight:800;letter-spacing:.16em}.lg small{font-size:11px;letter-spacing:.14em;color:#8b95a1;font-weight:700}
.xn{display:flex;gap:2px;background:#e5e8eb;border-radius:10px;padding:4px}.xn a{font:600 13px Pretendard;color:#8b95a1;padding:7px 12px;border-radius:7px;text-decoration:none}
.xn a i{font-style:normal;font-size:11px;margin-right:5px}.xn a.on{background:#fff;color:#191f28;box-shadow:0 1px 3px #0001}.xn a.on i{color:#3182f6}
.ag{font-size:13px;font-weight:800;color:#e8590c;letter-spacing:.04em;margin:6px 0 4px}
h1{font-size:34px;font-weight:900;line-height:1.3;letter-spacing:-.03em}h1 em,h2 em{font-style:normal;color:#3182f6}
.sub{font-size:14.5px;color:#4e5968;font-weight:600;margin-top:6px;line-height:1.5}
.body{flex:1;min-height:0;margin-top:14px;display:flex;gap:14px}
.card{background:#fff;border-radius:14px;padding:16px 18px;box-shadow:0 1px 3px #0000000d;display:flex;flex-direction:column;min-width:0}
.card h3{font-size:16px;font-weight:800;margin-bottom:8px;display:flex;align-items:center;gap:8px}.card h3 .no{width:24px;height:24px;border-radius:50%;background:#3182f6;color:#fff;font-size:12px;display:inline-flex;align-items:center;justify-content:center}
.tag{font-size:11px;font-weight:800;border-radius:4px;padding:2px 7px;white-space:nowrap}.t-b{background:#e6efff;color:#3c68b2}.t-o{background:#fdf0db;color:#a8620a}.t-g{background:#e4f4ec;color:#1c7d58}.t-r{background:#fde8e8;color:#c0392b}.t-k{background:#191f28;color:#ffd84a}
.kbar{margin-top:14px;display:flex;align-items:center;gap:18px;background:#191f28;color:#fff;border-radius:12px;padding:13px 20px}
.kbar b{font-size:12px;letter-spacing:.14em;color:#ffd84a;white-space:nowrap}.kbar span{font-size:15px;font-weight:700;line-height:1.5}.kbar em{margin-left:auto;font-style:normal;font-size:11.5px;color:#8b95a1;white-space:nowrap}
.note{font-size:12px;color:#8b95a1;line-height:1.5}
.big{font-size:30px;font-weight:900;letter-spacing:-.02em}.big small{font-size:14px;color:#8b95a1;font-weight:700;margin-left:4px}
.ph{width:100%;aspect-ratio:1;object-fit:contain;background:#f2f4f6;border-radius:10px}
/* cover */
.cover{background:linear-gradient(135deg,#f7f9fc 0%,#eef3fb 55%,#f6f0ff 100%)}
.cv{display:flex;flex:1;align-items:center;gap:40px;padding:0 50px}
.cv .k{font-size:12px;letter-spacing:.3em;color:#8b95a1;font-weight:700;margin-bottom:22px}
.cv h1.t{font-size:92px;line-height:1.02;font-weight:900;letter-spacing:-.04em}.cv h1.t span{background:linear-gradient(90deg,#3182f6,#7b61ff 55%,#00c4a7);-webkit-background-clip:text;color:transparent}
.cv .lead{margin-top:26px;background:#fff;border-radius:12px;padding:18px 20px;max-width:640px;border-top:3px solid #3182f6;font-size:19px;font-weight:800;line-height:1.5;color:#3182f6}
.cv .lead small{display:block;margin-top:10px;font-size:13.5px;font-weight:600;color:#4e5968;line-height:1.55}
.meta{background:#fff;border-radius:12px;padding:16px 22px;min-width:300px;font-size:13px}.meta div{display:flex;justify-content:space-between;padding:8px 0;border-bottom:1px solid #f2f4f6}.meta div span{color:#8b95a1}
.cvp{display:grid;grid-template-columns:repeat(3,150px);gap:10px;margin-top:16px}.cvp figure{background:#fff;border-radius:12px;padding:8px;font-size:11px;color:#4e5968}.cvp figure b{display:block;color:#191f28;font-size:12px}
/* flow */
.flow{display:grid;grid-template-columns:repeat(4,1fr);gap:14px;flex:1;min-height:0}
.fc{position:relative}.fc .n{font-size:40px;font-weight:900;color:#d1d6db;line-height:1}.fc.on{outline:2px solid #3182f6}.fc .n b{color:#3182f6}
.fc .cap{font-size:11px;letter-spacing:.12em;color:#8b95a1;font-weight:800;margin:6px 0 2px}.fc h2{font-size:19px;font-weight:900;line-height:1.35;margin-bottom:10px}
.fc .kv{display:flex;flex-direction:column;gap:6px;margin-bottom:10px}.fc .kv div{display:flex;justify-content:space-between;align-items:baseline;background:#f7f8fa;border-radius:8px;padding:8px 10px;font-size:13px}.fc .kv div b{font-size:17px}
.fc p{font-size:13px;line-height:1.6;color:#4e5968}
.fc .imgs{display:grid;grid-template-columns:repeat(3,1fr);gap:6px;margin-top:auto}
.fc:not(:last-child)::after{content:'→';position:absolute;right:-13px;top:46%;font-size:20px;color:#3182f6;font-weight:900;z-index:2}
.fl{display:flex;gap:10px;align-items:center;margin-top:12px;background:#fff;border-radius:10px;padding:10px 16px;font-size:13px;font-weight:700;color:#4e5968}.fl b{color:#3182f6;letter-spacing:.12em;font-size:12px}
/* bars */
.bars{display:flex;flex-direction:column;gap:10px}.br{display:grid;grid-template-columns:110px 1fr 64px;gap:10px;align-items:center;font-size:13px}
.br .tr{position:relative;height:22px;background:#f2f4f6;border-radius:6px}.br .fi{position:absolute;left:0;top:0;bottom:0;border-radius:6px;background:#3182f6}.br .fi.lo{background:#adb5bd}.br .fi.hi{background:#3182f6}
.br .av{position:absolute;top:-4px;bottom:-4px;width:2px;background:#e8590c}.br b{text-align:right}
.pc{display:grid;gap:10px}.pc figure{background:#f7f8fa;border-radius:10px;padding:8px;font-size:11.5px;line-height:1.4;position:relative}.pc figure b{display:block;font-size:12px}.pc figure .st{position:absolute;top:12px;left:12px;background:#191f28;color:#fff;font-weight:800;border-radius:6px;padding:2px 7px;font-size:12px}.pc figure .st.lo{background:#c0392b}
/* 27S */
.ls27{display:flex;flex-direction:column;gap:10px;flex:1}
.lr{display:grid;grid-template-columns:150px 260px 1fr;gap:14px;align-items:center;background:#fff;border-radius:12px;padding:10px 14px}
.lr .nm b{font-size:17px;display:block}.lr .nm small{color:#8b95a1;font-size:12px}
.vv{font-size:12.5px;line-height:1.7}.vv b{font-size:15px}
.th{display:flex;gap:6px;overflow:hidden}.th figure{width:66px;flex:none;font-size:10px;color:#4e5968;text-align:center}.th img{width:66px;height:66px;object-fit:contain;background:#f2f4f6;border-radius:8px}
/* trend */
.tf{display:grid;grid-template-columns:repeat(4,1fr);gap:12px;flex:1;min-height:0}
.tf .card{border-top:4px solid var(--k)}.tf .src{font-size:11px;letter-spacing:.12em;font-weight:800;color:var(--k)}.tf h2{font-size:18px;font-weight:900;line-height:1.35;margin:4px 0 8px}
.tf p{font-size:12.5px;line-height:1.6;color:#4e5968}.tf .g{display:grid;grid-template-columns:repeat(2,1fr);gap:6px;margin-top:auto}.tf .g img{width:100%;aspect-ratio:1;object-fit:cover;border-radius:8px;background:#f2f4f6}
.tf .kp{background:#f7f8fa;border-radius:8px;padding:8px 10px;font-size:12.5px;line-height:1.55;margin:6px 0;font-weight:600}
.now{margin-top:12px;background:#fff;border-radius:12px;padding:12px 16px;display:flex;gap:16px;align-items:center;font-size:13px;line-height:1.55}.now b.l{white-space:nowrap;font-size:12px;letter-spacing:.1em;color:#7b61ff}
/* matrix */
.mx{flex:1;min-height:0;display:grid;gap:8px}
.mx .hd{font-size:12px;font-weight:800;color:#8b95a1;text-align:center;align-self:end;padding-bottom:2px}
.mx .rl{background:#191f28;color:#fff;border-radius:10px;padding:10px;display:flex;flex-direction:column;justify-content:center}.mx .rl b{font-size:16px}.mx .rl small{font-size:11.5px;color:#ffd84a;font-weight:700;margin-top:4px}
.mc{background:#fff;border-radius:10px;padding:8px;min-height:0;display:flex;flex-direction:column;gap:6px}.mc.empty{background:#ffffff80}
.mc .ct{display:flex;justify-content:space-between;font-size:11.5px;font-weight:800;color:#4e5968}.mc .ct b{color:#3182f6}.mc .ct b.dn{color:#c0392b}.mc .ct b.up{color:#1c7d58}
.mc .ts{display:flex;flex-wrap:wrap;gap:5px}.mc figure{width:62px;font-size:9.5px;line-height:1.25;color:#4e5968;position:relative}.mc figure img{width:62px;height:62px;object-fit:contain;background:#f2f4f6;border-radius:7px}
.mc figure.x img{filter:grayscale(1);opacity:.35}.mc figure.x::after{content:'잇지 않음';position:absolute;top:22px;left:2px;right:2px;text-align:center;background:#c0392b;color:#fff;font-size:10px;font-weight:800;border-radius:4px}
.mc figure.nw img{outline:2px dashed #1c7d58;outline-offset:-2px}.mc figure.nw::before{content:'NEW';position:absolute;top:3px;left:3px;background:#1c7d58;color:#fff;font-size:9px;font-weight:800;border-radius:3px;padding:0 4px;z-index:1}
.lgd{display:flex;gap:14px;font-size:12px;color:#4e5968;align-items:center;margin-top:8px}.lgd span{display:inline-flex;gap:5px;align-items:center}
/* volume + decision */
.vb{display:grid;grid-template-columns:110px 1fr;gap:8px 12px;align-items:center;font-size:12.5px}
.vb .two{display:flex;flex-direction:column;gap:3px}.vb .ln{display:flex;align-items:center;gap:8px}.vb .ln i{display:block;height:14px;border-radius:4px;background:#c9d3df}.vb .ln i.n{background:#3182f6}.vb .ln span{white-space:nowrap}
.dc{display:flex;flex-direction:column;gap:8px}.dc div{background:#f7f8fa;border-radius:10px;padding:10px 12px;font-size:13px;line-height:1.5}.dc div b.q{display:block;font-size:12px;color:#8b95a1;font-weight:700}.dc div .r{font-weight:800}
.ck{display:flex;flex-direction:column;gap:6px;font-size:12.5px;line-height:1.5}.ck div{border-left:3px solid #e8590c;padding:4px 10px;background:#fffaf3;border-radius:0 8px 8px 0}
.kp2{background:#191f28;color:#fff;border-radius:10px;padding:10px 12px;font-size:13px;font-weight:700;line-height:1.5;margin-top:10px}.kp2 b{display:block;font-size:10.5px;letter-spacing:.14em;color:#ffd84a;margin-bottom:3px}
.g4{display:grid;grid-template-columns:repeat(4,1fr);gap:12px}.f4 .bars{gap:7px}.f4 .br{grid-template-columns:96px 1fr 50px;font-size:12px}.f4 .kp2{margin-top:auto}.f4{gap:8px}
.strip{margin-top:12px;flex:1;min-height:0}.pc6{display:grid;grid-template-columns:repeat(6,1fr);gap:10px;min-height:0}.pc6 figure{background:#f7f8fa;border-radius:10px;padding:6px;font-size:11px;line-height:1.35;position:relative}.pc6 figure img{height:150px;width:100%;object-fit:contain;aspect-ratio:auto}.pc6 figure b{display:block;font-size:11.5px}.pc6 figure .st{position:absolute;top:10px;left:10px;background:#191f28;color:#fff;font-weight:800;border-radius:6px;padding:2px 7px;font-size:12px}.pc6 figure .st.lo{background:#c0392b}
.pos{color:#1c7d58}.neg{color:#c0392b}
.srs{display:flex;flex-direction:column;gap:6px}.sr{display:grid;grid-template-columns:230px 470px 1fr;gap:16px;align-items:center;background:#f7f8fa;border-radius:10px;padding:8px 12px}
.sn{display:flex;align-items:center;gap:8px;flex-wrap:wrap}.sn>b{font-size:16px}.sn small{font-size:12px;color:#4e5968;width:100%}
.sx{display:flex;align-items:center;gap:8px}.sx .bx{flex:1;background:#fff;border:1px solid #e5e8eb;border-radius:8px;padding:5px 10px;display:flex;justify-content:space-between;align-items:baseline}.sx .bx small{font-size:11px;color:#8b95a1;font-weight:700}.sx .bx b{font-size:20px;font-weight:900}
.sx .b27{background:#fff8e6;border-color:#f5d48a}.sx .b28{background:#e8f1ff;border-color:#9cc0fa}.sx .b28 b{color:#3182f6}.sx i{font-style:normal;font-weight:900;font-size:16px}.sx i.up{color:#1c7d58}.sx i.dn{color:#c0392b}.sx i.eq{color:#adb5bd}
.sm{font-size:13px;font-weight:700;color:#333d4b}
.g4l{display:grid;grid-template-columns:repeat(4,1fr);gap:12px;margin-top:12px;flex:1;min-height:0}.lc{background:#fff;border-radius:12px;padding:10px 12px;display:flex;flex-direction:column;gap:4px;min-height:0;overflow:hidden}.lc .lh{display:flex;justify-content:space-between;align-items:baseline}.lc .lh b{font-size:15px}.lc .lh span{font-size:12px;color:#4e5968}.lc .th{flex-wrap:wrap;gap:4px}.lc .th figure{width:auto}.lc .th img{width:88px;height:52px;object-fit:contain;background:#f7f8fa;border-radius:6px}
.tf .card{gap:6px}.tf .g{display:grid;grid-template-columns:repeat(4,1fr);gap:5px;margin:4px 0}.tf .g img{aspect-ratio:3/4}.tf .kp2{margin-top:auto}
.mx figure span{display:block;overflow:hidden;white-space:nowrap;text-overflow:ellipsis}.mc{overflow:hidden}.mc figure{width:78px}.mc figure img{width:78px;height:50px}.mc figure.nw img{height:50px}
.scs{display:grid;grid-template-columns:repeat(3,1fr);gap:8px}.scn{background:#f7f8fa;border-radius:10px;padding:10px;display:flex;flex-direction:column;gap:4px}.scn small{font-size:11px;font-weight:800;color:#8b95a1}.scn b{font-size:24px;font-weight:900}.scn p{font-size:12px;line-height:1.45;font-weight:600}.scn.on{background:#e8f1ff;outline:2px solid #3182f6}.scn.on b{color:#3182f6}
.vb .note{font-size:11px}
.fc .imgs{flex:1;min-height:0;align-items:end;margin-top:10px}.fc .imgs img{aspect-ratio:auto;height:100%;max-height:230px;min-height:110px}
.tf .g{grid-template-columns:repeat(2,1fr)!important}.tf .g img{aspect-ratio:1!important}
.sx i,.sx i.up,.sx i.dn{color:#adb5bd}
.mc figure{width:74px}.mc figure img{width:74px;height:46px}.mc figure.nw img{height:46px}.mc .ts{gap:4px 5px}
.vt{grid-column:1/-1;border-top:1px solid #e5e8eb;padding-top:8px;margin-top:4px;display:flex;justify-content:space-between;font-weight:800;font-size:14px}
.g3r{flex:3;display:grid;grid-template-columns:repeat(3,1fr);gap:12px}.rc{border-top:4px solid var(--k);gap:10px}.rh{display:flex;justify-content:space-between;align-items:baseline}.rh b{font-size:20px}
.rb{display:flex;align-items:baseline;gap:12px}.rb b{font-size:40px;font-weight:900;color:var(--k,#191f28);letter-spacing:-.02em}.rb span{font-size:16px;font-weight:700;color:#4e5968}
.rt{display:grid;grid-template-columns:auto 1fr;gap:6px 14px;font-size:14px;border-top:1px solid #e5e8eb;border-bottom:1px solid #e5e8eb;padding:10px 0}.rt span{color:#8b95a1;font-weight:700}.rt b{text-align:right;font-size:16px}
.sp{display:flex;height:14px;border-radius:7px;overflow:hidden;background:#f2f4f6}.sl{display:flex;justify-content:space-between;font-size:13px;color:#4e5968}.sl b{color:#191f28}.rc p{font-size:14px;line-height:1.6;font-weight:600;color:#333d4b}.rtp{margin-top:auto}.rtp small{font-size:11px;font-weight:800;color:#8b95a1;letter-spacing:.04em}.rtp>div{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:8px;margin-top:6px}.rtp figure{min-width:0;background:#f7f8fa;border-radius:8px;padding:6px;font-size:11px;line-height:1.35}.rtp img{width:100%;height:120px;object-fit:contain}.rtp b{display:block;font-size:12px;margin-top:4px}.rtp span{display:block;color:#4e5968;overflow:hidden;white-space:nowrap;text-overflow:ellipsis}
.ctb{display:flex;flex-direction:column;gap:6px;margin-top:4px}.ctb small{font-size:11px;font-weight:800;color:#adb5bd;letter-spacing:.04em}.cr{display:grid;grid-template-columns:128px 1fr 58px;gap:8px;align-items:center;font-size:12.5px}.cr span{color:#d1d6db}.cr i{height:10px;background:#333d4b;border-radius:5px;overflow:hidden}.cr em{display:block;height:100%}.cr em.p{background:#ffd84a}.cr em.m{background:#f04452}.cr b{text-align:right}
.tt1{flex:1.05;background:#191f28;color:#fff;gap:12px}.tt1 .note,.tt1 .rt span,.tt1 .sl{color:#adb5bd}.tt1 .rb b{color:#fff}.tt1 .rb span{color:#d1d6db}.tt1 .sl b{color:#fff}.tt1 .rt{border-color:#333d4b}.tt1 .kp2{background:#3182f6;margin-top:auto}.tt1 .kp2 b{color:#fff}
.pn{position:absolute;right:34px;bottom:6px;font-size:11px;color:#adb5bd}
"""

JS = r"""<script>
(function(){const W=[...document.querySelectorAll('.wrap')];function fit(){const s=Math.min(1,(innerWidth-24)/1600);W.forEach(w=>{w.style.transform=`scale(${s})`;w.style.height=(900*s)+'px';w.style.marginLeft=Math.max(0,(innerWidth-1600*s)/2)+'px'})}
addEventListener('resize',fit);fit();let cur=0;addEventListener('keydown',e=>{if(!['ArrowRight','ArrowDown','PageDown','ArrowLeft','ArrowUp','PageUp'].includes(e.key))return;e.preventDefault();
const f=['ArrowRight','ArrowDown','PageDown'].includes(e.key);cur=W.findIndex(w=>w.getBoundingClientRect().top>-50);if(cur<0)cur=0;cur=Math.max(0,Math.min(W.length-1,cur+(f?1:-1)));W[cur].scrollIntoView({behavior:'smooth',block:'center'})});})();
</script>"""


def img(src, cls="ph"):
    return f'<img class="{cls}" loading="lazy" referrerpolicy="no-referrer" src="{E(src)}" alt="">' if src else f'<div class="{cls}"></div>'


def build(stem, src, out):
    A, P = load(stem, src)
    L = A.get("layout") or {}
    LC = L.get("category") or {}
    V = ((L.get("ui") or {}).get("v47") or {})
    SE = (P.get("meta") or {}).get("seasons") or {}
    S0, PL, B = SE.get("sales", "26S"), SE.get("plan", "28S"), SE.get("base_label", "27S")
    meta = P.get("meta") or {}
    iname = meta.get("item_name") or stem
    ko, en = (iname.split(" (")[0], (re.search(r"\(([^)]+)\)", iname) or [None, stem])[1])
    ST = P.get("styles") or {}
    sc = P.get("scale") or {}
    cat = sc.get("category") or {}
    lifes = sc.get("lifestyles") or []
    alloc = (P.get("alloc") or {}).get("life") or {}
    o27 = P.get("ss27") or {}
    ot = o27.get("ord") or {}
    ord_tot = sum(float(ot.get(k) or 0) for k in ("kor", "chn", "sea"))
    qty = (alloc.get("_plan") or {}).get("total")
    BR = A.get("bridge") or {}
    removed = {c for s in BR.get("steps", []) for c in (s.get("remove") or [])}
    new = (A.get("plan_top") or {}).get("new") or []
    cells = (A.get("plan_top") or {}).get("cells") or []
    nylab = P.get("ny_labels") or {}
    sales_heads = [x.get("head") for x in (L.get("sales") or [])]
    plan_heads = [x.get("head") for x in (L.get("plan") or [])]
    tabs = ["00 요약", "01 판매 변화", f"02 {S0} 요인", f"03 {B} 발주", "04 트렌드", f"05 {PL} 라인업", f"06 물량·결정"]

    def head(i):
        nav = "".join(f'<a href="#s{j}" class="{"on" if j == i else ""}"><i>{t.split()[0]}</i>{t.split(" ", 1)[1]}</a>' for j, t in enumerate(tabs))
        return f'<div class="xh"><div class="lg"><i></i><b>CATEGORY AI</b><small>MLB · {E(PL)} {E(en.upper())} GUIDE</small></div><div class="xn">{nav}</div></div>'

    def page(i, body, cls=""):
        return f'<div class="wrap" id="s{i}"><section class="page {cls}">{body}<div class="pn">{E(ko)} · {i + 1}</div></section></div>'

    DK = {}
    _dk = ROOT / "analysis/deck" / f"{stem}.json"
    if _dk.exists():
        DK = json.loads(_dk.read_text(encoding="utf-8"))
    g = lambda *ks: (lambda o: o)(__import__("functools").reduce(lambda o, k: (o or {}).get(k) if isinstance(o, dict) else None, ks, DK))
    KP = lambda t, lab="KEY POINT → " + PL: f'<div class="kp2"><b>{E(lab)}</b>{E(t)}</div>' if t else ""
    # 27S 발주(지역) — 스타일별 실제 발주 합(ok·oc)
    ny = list(P.get("ny_codes") or [])
    ord_ls = {}
    for c in ny:
        l = (nylab.get(c) or {}).get("lifestyle", "TBA")
        o = ord_ls.setdefault(l, [0.0, 0.0, 0])
        o[0] += (ST.get(c) or {}).get("ok") or 0
        o[1] += (ST.get(c) or {}).get("oc") or 0
        o[2] += 1
    pages = []
    sold = sorted([(c, v) for c, v in ST.items() if not v.get("ny") and v.get("st") is not None], key=lambda x: -x[1]["st"])
    hits = [x for x in sold if (x[1].get("stor") or 0) >= 1000][:3]
    # ── 표지
    pages.append(f'''<div class="wrap" id="cover"><section class="page cover"><div class="cv"><div style="flex:1">
<div class="k">MLB · {E(PL)} CATEGORY GUIDE · {E(ko)}</div><h1 class="t">{E(PL)} {E(en.split()[0].upper())}<br><span>{E(" ".join(en.split()[1:]).upper() or "GUIDE")}</span></h1>
<div class="lead">{E(S0)} 판매 · {E(B)} 발주 결과 · 트렌드로 짠 {E(PL)} 가이드<small>{E(g("s0", "insight") or LC.get("head"))}</small></div>
<div class="cvp">{"".join(f'<figure>{img(v.get("img"))}<b>{E(v.get("nm"))}</b>{E(c)} · {S0} 판매율 {v["st"]}%</figure>' for c, v in hits)}</div></div>
<div class="meta"><div><span>Brand</span><b>MLB</b></div><div><span>Category</span><b>{E(ko)}</b></div><div><span>Plan season</span><b>{E(PL)}</b></div>
<div><span>{E(S0)} 판매</span><b>{E(SE.get("sales_week"))} 마감</b></div><div><span>{E(B)} 발주</span><b>{E((SE.get("order_src") or {}).get("week"))} 기준</b></div><div><span>Models</span><b>{E(B)} 발주 {n0(cat.get("styles_base"))}개 → {E(PL)} {E(BR.get("end"))}개</b></div><div><span>Volume</span><b>{E(B)} {n0(ord_tot)} → {E(PL)} {n0(qty)}pcs</b></div></div></div></section></div>''')

    chg = (qty / ord_tot - 1) * 100 if qty and ord_tot else 0
    rows3 = g("s2", "rows") or []
    # ── 00 요약
    ph = lambda cs: "".join(img((ST.get(c) or {}).get("img")) for c in cs)
    flow = f'''<div class="flow">
<div class="card fc"><div class="n"><b>01</b></div><div class="cap">{E(S0)} SALES RESULT</div><h2>{E(S0)} 판매 결과</h2>
<div class="kv"><div><span>전체 판매율</span><b>{E(cat.get("st_cy"))}% <small class="note">{E(SE.get("ly"))} {E(cat.get("ly_close_st"))}%</small></b></div><div><span>판매 모델</span><b>{n0(cat.get("styles_cy"))}개</b></div></div>
{KP(g("s1", "insight"), "이긴 조합")}<div class="imgs">{ph([c for c, v in hits])}</div></div>
<div class="card fc"><div class="n"><b>02</b></div><div class="cap">{E(B)} ORDER RESULT · 확정</div><h2>{E(B)} 발주 결과</h2>
<div class="kv"><div><span>발주 모델</span><b>{n0(cat.get("styles_base"))}개</b></div><div><span>발주 물량</span><b>{n0(ord_tot)}pcs</b></div></div>
{KP((g("s2", "insight") or "").split(". ")[0] + ".", "27S가 바꾼 것")}<div class="imgs">{ph(ny[:3])}</div></div>
<div class="card fc"><div class="n"><b>03</b></div><div class="cap">TREND · 무신사 · 티몰 · SNS · BRAND</div><h2>시장이 가리키는 방향</h2>
<div class="kv"><div><span>한국 무신사 1위</span><b>{E(((P.get("musinsa") or {}).get("brands") or [{}])[0].get("brand"))}</b></div><div><span>티몰 MLB TR</span><b>최근 4주 +78.4%</b></div></div>
{KP(g("s3", "insight"), "시장 신호")}<div class="imgs">{"".join(img(x.get("img")) for x in ((P.get("musinsa") or {}).get("top") or [])[:3])}</div></div>
<div class="card fc on"><div class="n"><b>04</b></div><div class="cap">{E(PL)} GUIDE</div><h2>{E(PL)}는 {E(BR.get("end"))}개 · {n0(qty)}pcs</h2>
<div class="kv"><div><span>모델 ({E(B)} 발주 → {E(PL)})</span><b>{E(BR.get("start"))} → {E(BR.get("end"))}개</b></div><div><span>물량 {E(B)} 발주 대비</span><b>{chg:+.1f}%</b></div></div>
{KP(" · ".join(f"{r[0]} {r[4]} → {r[5]}개" for r in rows3), "28S가 바로잡는 것")}<div class="imgs">{"".join(img((ST.get((n.get("products") or [None])[0]) or {}).get("img")) for n in new[:3])}</div></div></div>
<div class="fl"><b>FLOW</b> ① {E(S0)} 판매에서 이긴 요인 → ② {E(B)} 발주가 이미 바꾼 것(확정) → ③ 시장이 같은 쪽을 가리키는지 → ④ {E(PL)}가 잇는 것 · 새로 넣는 것 · 잇지 않는 것</div>'''
    pages.append(page(0, head(0) + f'<div class="ag">{E(PL)} {E(ko)} · 한 장 요약</div><h1>{hl(LC.get("head"), ["Stand Neck"])}</h1>'
                      + f'<div class="body" style="flex-direction:column">{flow}</div>'
                      + f'<div class="kbar"><b>KEY INSIGHT</b><span>{E(g("s0", "insight"))}</span></div>'))

    # ── 01 판매 변화 (25S → 26S): 입고 효과 · 판매율 효과
    PK = json.loads((ROOT / "packs" / f"{stem}.json").read_text(encoding="utf-8"))
    SUM = (PK.get("internal") or {}).get("summary") or {}
    LY = SE.get("ly") or "25S"
    def dec(k):
        c, l = (SUM.get(k) or {}).get("cy") or {}, (SUM.get(k) or {}).get("ly_close") or {}
        cs, ls_, csl, lsl = c.get("stor") or 0, l.get("stor") or 0, c.get("sale") or 0, l.get("sale") or 0
        if not ls_:
            return None
        se = round((cs - ls_) * lsl / ls_)
        return dict(cs=cs, ls=ls_, csl=csl, lsl=lsl, cst=c.get("st"), lst=l.get("st"), d=csl - lsl, se=se, re=csl - lsl - se)
    RG = [("KOR", "한국", "#3182f6"), ("CHN", "중국", "#e8590c"), ("SEA", "기타 지역", "#1c7d58")]
    D = {k: dec(k) for k, _, _ in RG}
    T = dec("TTL")
    RT = (PK.get("internal") or {}).get("region_top") or {}
    def rtop(k):
        xs = (RT.get(k) or [])[:3]
        if not xs:
            return ""
        return ('<div class="rtp"><small>' + E(S0) + ' 판매량 상위 모델</small><div>' + "".join(
            f'<figure>{img((ST.get(x.get("part_cd")) or {}).get("img"))}<b>{n0(x.get("sale"))}pcs · {x.get("st")}%</b><span>{E(x.get("prdt_nm"))}</span></figure>' for x in xs) + '</div></div>')
    def rcard(k, nm, col):
        x = D.get(k)
        if not x:
            return ""
        pct = (x["csl"] / x["lsl"] - 1) * 100 if x["lsl"] else 0
        tot = abs(x["se"]) + abs(x["re"]) or 1
        main = "판매율 효과" if abs(x["re"]) >= abs(x["se"]) else "입고 효과"
        return (f'<div class="card rc" style="--k:{col}"><div class="rh"><b>{nm}</b><span class="note">{E(LY)} → {E(S0)} 마감</span></div>'
                f'<div class="rb"><b>{pct:+.1f}%</b><span>{"+" if x["d"] >= 0 else ""}{n0(x["d"])}pcs</span></div>'
                f'<div class="rt"><span>입고</span><b>{n0(x["ls"])} → {n0(x["cs"])}</b><span>판매</span><b>{n0(x["lsl"])} → {n0(x["csl"])}</b><span>판매율</span><b>{x["lst"]}% → {x["cst"]}%</b></div>'
                f'<div class="sp"><i style="width:{abs(x["se"]) / tot * 100:.1f}%;background:#adb5bd"></i><i style="width:{abs(x["re"]) / tot * 100:.1f}%;background:var(--k)"></i></div>'
                f'<div class="sl"><span>입고 효과 <b>{"+" if x["se"] >= 0 else ""}{n0(x["se"])}</b></span><span>판매율 효과 <b>{"+" if x["re"] >= 0 else ""}{n0(x["re"])}</b></span></div>'
                f'<p>{E(g("s01", "r", k) or "")}</p>{rtop(k)}</div>')
    _ef = sorted([(nm + " " + lab, v) for k, nm, _ in RG if D.get(k) for lab, v in (("판매율 효과", D[k]["re"]), ("입고 효과", D[k]["se"]))], key=lambda x: -x[1])
    _mx = max([abs(v) for _, v in _ef] + [1])
    ctb = "".join(f'<div class="cr"><span>{E(n)}</span><i><em class="{"p" if v >= 0 else "m"}" style="width:{abs(v) / _mx * 100:.1f}%"></em></i><b>{"+" if v >= 0 else ""}{n0(v)}</b></div>' for n, v in _ef)
    tl = (f'<div class="card tt1"><div class="rh"><b>전체</b><span class="note">한국 · 중국 · 기타 지역</span></div><div class="rb"><b>{(T["csl"] / T["lsl"] - 1) * 100:+.1f}%</b><span>{n0(T["lsl"])} → {n0(T["csl"])}pcs</span></div>'
          f'<div class="rt"><span>모델 수</span><b>{n0(((SUM.get("TTL") or {}).get("ly_close") or {}).get("styles"))} → {n0(((SUM.get("TTL") or {}).get("cy") or {}).get("styles"))}개</b><span>입고</span><b>{n0(T["ls"])} → {n0(T["cs"])}</b><span>판매율</span><b>{T["lst"]}% → {T["cst"]}%</b></div>'
          f'<div class="ctb"><small>늘어난 판매 {n0(T["d"])}pcs는 어디서 왔나</small>{ctb}</div>'
          f'<div class="sl"><span>입고 효과 <b>{"+" if T["se"] >= 0 else ""}{n0(T["se"])}</b></span><span>판매율 효과 <b>{"+" if T["re"] >= 0 else ""}{n0(T["re"])}</b></span></div>'
          f'{KP(g("s01", "kp"), "그래서 " + PL + "는")}</div>') if T else ""
    pages.append(page(1, head(1) + f'<div class="ag">01 · 판매 변화 — {E(LY)} → {E(S0)} 마감, 입고 때문인가 판매율 때문인가</div><h1>{hl(g("s01", "head") or "", [])}</h1>'
                      + f'<div class="sub">판매 증감을 입고량이 바뀐 몫(입고 효과 = 입고 증감 × {E(LY)} 판매율)과 판매율이 바뀐 몫(나머지)으로 나눴습니다. 회색 막대 = 입고 효과, 색 막대 = 판매율 효과입니다.</div>'
                      + f'<div class="body"><div class="g3r">{"".join(rcard(*r) for r in RG)}</div>{tl}</div>'
                      + f'<div class="kbar"><b>KEY INSIGHT</b><span>{E(g("s01", "insight"))}</span></div>'))

    # ── 01 판매 결과: 4 FACTOR
    avg = cat.get("st_cy") or 0
    axes = {a["key"]: a for a in (P.get("axes") or []) if isinstance(a, dict)}
    def bars(rows):
        m = max([r[1] or 0 for r in rows] + [1])
        return '<div class="bars">' + "".join(
            f'<div class="br"><span><b style="text-align:left">{E(r[0])}</b><br><small class="note">{E(S0)} 모델 {r[2]}개</small></span><div class="tr"><div class="fi {"hi" if (r[1] or 0) >= avg else "lo"}" style="width:{(r[1] or 0) / m * 100:.1f}%"></div><div class="av" style="left:{avg / m * 100:.1f}%"></div></div><b>{E(r[1])}%</b></div>' for r in rows) + "</div>"
    axr = lambda k, n=4: [(r["value"], r.get("cy_st"), r.get("cy_n")) for r in (axes.get(k) or {}).get("rows", []) if r.get("cy_n")][:n]
    fac = [("1", "라이프스타일", [(x["value"], x.get("st_cy"), x.get("styles_cy")) for x in lifes], g("s1", "kp", "life")),
           ("2", "넥 타입", axr("NECK_TYPE"), g("s1", "kp", "neck")),
           ("3", "핏", axr("FIT_INFO1"), g("s1", "kp", "fit")),
           ("4", "원단", axr("SLOT2_NM", 5), g("s1", "kp", "fab"))]
    cards = "".join(f'<div class="card f4"><h3><span class="no">{n}</span>{E(t)}</h3>{bars(r)}{KP(k)}</div>' for n, t, r, k in fac)
    fig = lambda c, v, lo=False: f'<figure>{img(v.get("img"))}<span class="st{" lo" if lo else ""}">{v["st"]}%</span><b>{E(v.get("nm"))}</b>{E(c)}</figure>'
    strip = "".join(fig(c, v) for c, v in sold[:4]) + "".join(fig(c, v, True) for c, v in sold[-2:])
    pages.append(page(2, head(2) + f'<div class="ag">02 · {E(S0)} 판매 결과 — 이긴 요인 · 진 요인 ({E(SE.get("sales_week"))} 마감)</div><h1>{hl(g("s1", "head") or "", [])}</h1>'
                      + f'<div class="sub">{E(g("s1", "sub"))} <span class="note">주황 선 = {E(ko)} 전체 {avg}% · 파랑 = 평균 이상</span></div>'
                      + f'<div class="body" style="flex-direction:column"><div class="g4">{cards}</div><div class="card strip"><h3>잘 팔린 모델 4 · 약했던 모델 2 <span class="note">{E(S0)} 판매율</span></h3><div class="pc6">{strip}</div></div></div>'
                      + f'<div class="kbar"><b>KEY INSIGHT</b><span>{E(g("s1", "insight"))}</span></div>'))

    # ── 02 27S 발주 결과: 26S → 27S → 28S 요인 이동
    def step(r):
        nm, kind, stv, a, b, c, note = r
        cl = lambda x, y: "up" if y > x else ("dn" if y < x else "eq")
        return (f'<div class="sr"><div class="sn"><span class="tag t-b">{E(kind)}</span><b>{E(nm)}</b><small>{E(S0)} 판매율 <b class="{"pos" if stv >= avg else "neg"}">{stv}%</b></small></div>'
                f'<div class="sx"><div class="bx"><small>{E(S0)} 판매</small><b>{a}</b></div><i class="{cl(a, b)}">→</i><div class="bx b27"><small>{E(B)} 발주 · 확정</small><b>{b}</b></div><i class="{cl(b, c)}">→</i><div class="bx b28"><small>{E(PL)} 가이드</small><b>{c}</b></div></div>'
                f'<div class="sm">{E(note)}</div></div>')
    thumbs = lambda lv: "".join("<figure>" + img((ST.get(c) or {}).get("img")) + "</figure>" for c in ny if (nylab.get(c) or {}).get("lifestyle") == lv)
    lsr = "".join(f'<div class="lc"><div class="lh"><b>{E(x["value"])}</b><span>{x.get("styles_cy")} → <b>{ord_ls.get(x["value"], [0, 0, 0])[2]}개</b></span></div><div class="note">{E(B)} 발주 {n0(sum(ord_ls.get(x["value"], [0, 0])[:2]))}pcs · 한국 {n0(ord_ls.get(x["value"], [0])[0])} · 중국 {n0(ord_ls.get(x["value"], [0, 0])[1])}</div><div class="th">{thumbs(x["value"])}</div></div>' for x in lifes)
    pages.append(page(3, head(3) + f'<div class="ag">03 · {E(B)} 발주 결과 — 확정된 결과, {E(PL)}의 출발점</div><h1>{hl(g("s2", "head") or "", [])}</h1>'
                      + f'<div class="sub">{E(g("s2", "sub"))} {E(B)} 발주 {n0(ord_tot)}pcs(한국 {n0(ot.get("kor"))} · 중국 {n0(ot.get("chn"))} · 기타 {n0(ot.get("sea"))}), {E(B)} 판매 자료는 2월 이후부터 붙입니다.</div>'
                      + f'<div class="body" style="flex-direction:column"><div class="card"><h3><span class="no">1</span>요인별 모델 수 — {E(S0)} 판매 → {E(B)} 발주 → {E(PL)} 가이드</h3><div class="srs">{"".join(step(r) for r in rows3)}</div></div>'
                      + f'<div class="g4l">{lsr}</div></div>'
                      + f'<div class="kbar"><b>KEY INSIGHT</b><span>{E(g("s2", "insight"))}</span></div>'))

    # ── 03 트렌드
    mus = P.get("musinsa") or {}
    cnk = [P["market"][k] for k in (P.get("market") or {}) if k.startswith("cn:")][:4]
    snt = ((P.get("sns") or {}).get("top") or [])[:4]
    cmp_s = [x for b in ((P.get("comp") or {}).get("brands") or []) for x in (b.get("samples") or [])[:1]][:4]
    mu_t = (A.get("market") or {}).get("korea", {}).get("text")
    cn_t = (A.get("market") or {}).get("china", {}).get("text")
    sn_t = (A.get("sns") or {}).get("text")
    comp = (A.get("market") or {}).get("competitors") or []
    br_t = " ".join(f"{c.get('brand')}: {c.get('number')}." for c in comp[:3])
    def tcard(k, key, srcn, ev, imgs):
        c = g("s3", "cards", key) or {}
        return f'<div class="card" style="--k:{k}"><div class="src">{srcn}</div><h2>{E(c.get("title"))}</h2><div class="g">{"".join(img(i) for i in imgs[:4])}</div><p>{E(ev)}</p>{KP(c.get("kp"))}</div>'
    tf = (tcard("#3182f6", "mu", "KOREA · 무신사 랭킹", first_sent(mu_t, 1), [x.get("img") for x in (mus.get("top") or [])])
          + tcard("#e8590c", "cn", "CHINA · 티몰", first_sent(cn_t, 1), [x.get("i") for x in cnk])
          + tcard("#7b61ff", "sns", "SNS · 인스타", first_sent(sn_t, 1), [x.get("media") for x in snt])
          + tcard("#1c7d58", "br", "BRAND · 경쟁사", br_t, [x.get("img") for x in cmp_s]))
    ln = V.get("latest_note") or ""
    now = f'<div class="now"><b class="l">지금 시장 흐름<br>9~12월 · F/W 자료 · 참고</b><span>{E(ln)}</span></div>' if ln else ""
    pages.append(page(4, head(4) + f'<div class="ag">04 · 트렌드 — {E(S0)} 시즌(2~8월) 근거 + 지금 시장 흐름(참고)</div><h1>{hl(g("s3", "head") or "", [])}</h1>'
                      + f'<div class="body" style="flex-direction:column"><div class="tf">{tf}</div>{now}</div>'
                      + f'<div class="kbar"><b>KEY INSIGHT</b><span>{E(g("s3", "insight"))}</span></div>'))

    # ── 04 라인업 매트릭스
    lsv = [x["value"] for x in lifes]
    by_cell = {}
    for c in ny:
        lb = nylab.get(c) or {}
        by_cell.setdefault((lb.get("lifestyle"), lb.get("FIT_INFO1")), []).append(c)
    new_by = {}
    for n in new:
        m = re.search(r"핏 ([A-Za-z &]+?)(?: ·|$)", n.get("labels") or "")
        new_by.setdefault((n.get("lifestyle"), (m.group(1).strip() if m else "")), []).append(n)
    cellmap = {(c["lifestyle"], c["fit"]): c for c in cells}
    fits = [f for f in dict.fromkeys([c["fit"] for c in cells] + [k[1] for k in by_cell]) if any(by_cell.get((v, f)) or (cellmap.get((v, f)) or {}).get("models_to") for v in lsv)]
    grid = '<div class="hd"></div>' + "".join(f'<div class="hd">{E(f)}</div>' for f in fits)
    import math
    fw = [max(1, math.ceil(max(len(by_cell.get((v, f), [])) + len(new_by.get((v, f), [])) for v in lsv) / 4)) for f in fits]
    for v in lsv:
        lt = next((x for x in (A.get("plan_top") or {}).get("lifestyles", []) if x["value"] == v), {})
        grid += f'<div class="rl"><b>{E(v)}</b><small>{E(B)} {lt.get("models_base", "–")}개 → {E(PL)} {lt.get("models_to", "–")}개</small></div>'
        for f in fits:
            cs, ns = by_cell.get((v, f), []), new_by.get((v, f), [])
            to = (cellmap.get((v, f)) or {}).get("models_to")
            if not cs and not ns and not to:
                grid += '<div class="mc empty"></div>'
                continue
            dlt = (to or 0) - len(cs)
            figs = "".join(f'<figure class="{"x" if c in removed else ""}">{img((ST.get(c) or {}).get("img"))}<span>{E(c)}</span></figure>' for c in cs)
            figs += "".join(f'<figure class="nw">{img((ST.get((n.get("products") or [None])[0]) or {}).get("img"))}<span>{E(n.get("name"))}</span></figure>' for n in ns)
            grid += f'<div class="mc"><div class="ct"><span>{E(B)} {len(cs)}개</span><b class="{"up" if dlt > 0 else ("dn" if dlt < 0 else "")}">{E(PL)} {to or 0}개</b></div><div class="ts">{figs}</div></div>'
    pages.append(page(5, head(5) + f'<div class="ag">05 · {E(PL)} 라인업 — {E(B)} 발주 모델을 잇는다 · 잇지 않는다 · 새로 넣는다</div><h1>{hl(g("s4", "head") or LC.get("head"), [])}</h1>'
                      + f'<div class="body" style="flex-direction:column"><div class="mx" style="grid-template-columns:150px {" ".join(f"{w}fr" for w in fw)};grid-template-rows:20px repeat({len(lsv)},1fr)">{grid}</div>'
                      + f'<div class="lgd"><span>사진 = {E(B)} 발주 모델</span><span><span class="tag t-r">잇지 않음</span> {E(B)} 발주 모델 중 {E(PL)}에 잇지 않는 것</span><span><span class="tag t-g">NEW</span> {E(PL)}에 새로 넣는 모델(사진은 근거가 된 {E(S0)} 판매 상품)</span><span>칸 오른쪽 위 = {E(PL)} 모델 수</span></div></div>'
                      + f'<div class="kbar"><b>KEY INSIGHT</b><span>{E(g("s4", "insight"))}</span></div>'))

    # ── 05 물량 · 결정
    vrows, vm = [], 1
    for v in lsv:
        al = alloc.get(v) or {}
        o = sum(ord_ls.get(v, [0, 0])[:2])
        t = (al.get("KOR") or 0) + (al.get("CHN") or 0)
        vrows.append((v, o, t, ord_ls.get(v, [0, 0]), al))
        vm = max(vm, o, t)
    vb = "".join(f'<b>{E(v)}</b><div class="two"><div class="ln"><i style="width:{o / vm * 72:.1f}%"></i><span class="note">{E(B)} 발주 {n0(o)}</span></div><div class="ln"><i class="n" style="width:{max(t / vm * 72, .4):.1f}%"></i><span><b>{E(PL)} {n0(t)}pcs</b> <span class="{"pos" if t > o else "neg"}">{((t / o - 1) * 100 if o else 0):+.1f}%</span></span></div><div class="note">한국 {n0(r[0])} → {n0(al.get("KOR"))} · 중국 {n0(r[1])} → {n0(al.get("CHN"))}</div></div>' for v, o, t, r, al in vrows)
    sc = "".join(f'<div class="scn{" on" if i == 1 else ""}"><small>{E(x[0])}</small><b>{E(x[1])}</b><p>{E(x[2])}</p><span class="note">{E(x[3])}</span></div>' for i, x in enumerate(g("s5", "scen") or []))
    decs = "".join(f'<div><b class="q">{E(d.get("id"))} · {E(d.get("question"))}</b><span class="r">{E(d.get("recommend"))}</span></div>' for d in (A.get("decisions") or [])[1:4])
    risks = "".join(f'<div><b>{E(r.get("check"))}</b><br>{E(r.get("then"))}</div>' for r in ((A.get("plan_top") or {}).get("risks") or [])[:3])
    pages.append(page(6, head(6) + f'<div class="ag">06 · {E(PL)} 물량과 지금 정할 것</div><h1>{hl(g("s5", "head") or "", [])}</h1>'
                      + f'<div class="sub">물량은 계산식 결과(라벨 조합별 {E(B)} 발주 × {E(S0)} 판매율 배수, 한국 · 중국)입니다. 기타 지역 {n0((alloc.get("_plan") or {}).get("ETC") or ot.get("sea"))}pcs는 별도입니다.</div>'
                      + f'<div class="body"><div class="card" style="flex:1.05"><h3><span class="no">1</span>라이프스타일별 물량 — {E(B)} 발주 → {E(PL)}</h3><div class="vb">{vb}<div class="vt"><span>한국 · 중국 합계</span><span>{E(B)} 발주 {n0(sum(x[1] for x in vrows))} → {E(PL)} {n0(sum(x[2] for x in vrows))}pcs</span></div></div></div>'
                      + f'<div class="card" style="flex:1.25"><h3><span class="no">2</span>모델 수 세 가지 안 — 결정 1</h3><div class="scs">{sc}</div><h3 style="margin-top:12px"><span class="no">3</span>나머지 결정 (권고)</h3><div class="dc">{decs}</div></div>'
                      + f'<div class="card" style="flex:.95"><h3><span class="no">4</span>{E(PL)} 확정 전 확인 — {E(B)} 판매(2월 이후)</h3><div class="ck">{risks}</div></div></div>'
                      + f'<div class="kbar"><b>NEXT</b><span>{E(g("s5", "insight"))}</span></div>'))

    doc = (f'<!DOCTYPE html><html lang="ko"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>{E(PL)} {E(ko)} 가이드 · 발표본</title>'
           f'<link rel="stylesheet" href="https://cdn.jsdelivr.net/gh/orioncactus/pretendard/dist/web/static/pretendard.css"><style>{CSS}</style></head><body>{"".join(pages)}{JS}</body></html>')
    (ROOT / out).mkdir(exist_ok=True)
    (ROOT / out / f"{stem}.html").write_text(doc, encoding="utf-8")
    print(f"[{stem}] {out}/{stem}.html · {len(pages)}장")


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("stems", nargs="+")
    ap.add_argument("--src", default="site_round")
    ap.add_argument("--out", default="site_deck")
    a = ap.parse_args()
    for s in a.stems:
        build(s, a.src, a.out)

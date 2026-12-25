"""품목 보고서 첫 화면(핵심 인사이트 바로 아래)에 사진 묶음을 넣는다 — 12/25 사용자: "이미지는 최대한 이용하면서 … 명확하게".

왜  핵심 인사이트는 "Semi Over 후드를 추가해 테스트해 봅니다"처럼 글로만 적혀 있고, 첫 화면 두 장 분량에 사진이 한 장도 없었다.
무엇  발표본(new/deck/<STEM>_deck.html)이 이미 고른 사진을 그대로 가져온다. 사진·문장·숫자를 새로 만들지 않는다.
  ① 시장 추가 모델  발표본 4쪽 — 묶음 이름, 경쟁사 상품 사진, MLB 참고 모델, 시장 비중과 MLB 비중, 시험 물량
  ② MLB 모델        발표본 1·2쪽 — 잘 팔린 조합의 모델, 발주 물량 상위 모델
  ③ 시장 사진        발표본 3쪽 — Instagram · RED · 경쟁 브랜드
순서  … ne_insight → ne_deck_v7 → ne_photo_strip → ne_pres_entry(여기서 site_round 로 복사)
  python -X utf8 scripts/ne_photo_strip.py HD_28S DK …      여러 번 돌려도 한 번만 들어간다.
"""
import html
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
E = html.escape
FIG = re.compile(r"<figure class='tl ([^']*)'[^>]*?>(.*?)</figure>", re.S)


def txt(s):
    return re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", " ", s))).strip()


def fig(m):
    b = m.group(2)
    im = re.search(r"<img[^>]*\bsrc='([^']*)'(?:[^>]*\bdata-alt='([^']*)')?", b)
    bd = re.search(r"<em class='bd[^']*'>(.*?)</em>", b, re.S)
    h4 = re.search(r"<h4>(.*?)</h4>", b, re.S)
    sm = re.search(r"<small>(.*?)</small>", b, re.S)
    return dict(img=html.unescape(im.group(1)) if im else "", alt=html.unescape(im.group(2) or "") if im else "",
                badge=txt(bd.group(1)) if bd else "", title=txt(h4.group(1)) if h4 else "", sub=txt(sm.group(1)) if sm else "")


def section(h, n):
    i = h.find(f"<section id=s{n}>")
    j = h.find(f"<section id=s{n + 1}>")
    if i < 0:
        return ""
    return h[i:j if j > 0 else len(h)]


def by_heading(sec, head_rx):
    """머리글 위치마다 그 뒤에 나오는 사진을 묶는다."""
    heads = [(m.start(), txt(m.group(1))) for m in re.finditer(head_rx, sec, re.S)]
    out = [dict(head=t, figs=[]) for _, t in heads]
    for m in FIG.finditer(sec):
        k = max((i for i, (p, _) in enumerate(heads) if p < m.start()), default=None)
        if k is not None:
            f = fig(m)
            if f["img"]:
                out[k]["figs"].append(f)
    return [g for g in out if g["figs"]]


def tile(f, cls=""):
    cap = "".join([f'<b>{E(f["title"])}</b>' if f["title"] else "", f'<small>{E(f["sub"])}</small>' if f["sub"] else ""])
    return (f'<figure class="pst {cls}"><div class="psi"><img loading="lazy" referrerpolicy="no-referrer" src="{E(f["img"])}" data-alt="{E(f["alt"])}" alt="{E(f["title"] or f["badge"])}" onerror="psFail(this)">'
            + (f'<em>{E(f["badge"])}</em>' if f["badge"] else "") + f"</div>{cap}</figure>")


def build(stem):
    h = (ROOT / f"new/deck/{stem}_deck.html").read_text(encoding="utf-8")
    plan = txt(re.search(r"<div class=logo>MLB<small>(.*?)</small>", h, re.S).group(1)).split(" ")[0]
    parts, n_img = [], 0

    # ① 시장 추가 모델(4쪽)
    s4 = section(h, 4)
    ads = []
    for a in re.split(r"(?=<div class=ad>)", s4)[1:]:
        hd = re.search(r"<div class=adh><b>(.*?)</b><em>(.*?)</em>", a, re.S)
        if not hd:
            continue
        figs = [fig(m) for m in FIG.finditer(a)]
        figs = [f for f in figs if f["img"]]
        g = lambda c: txt((re.search(rf"<div class={c}>(.*?)</div>", a, re.S) or [None, ""])[1])
        ads.append(dict(name=txt(hd.group(1)), n=txt(hd.group(2)), spec=g("ads"), gap=g("adg"), qty=g("adq"), figs=figs))
    if ads:
        eb = txt(re.search(r"<div class=eb>(.*?)</div>", s4, re.S).group(1))
        eb = re.sub(r"^\d+\s*", "", eb).split(" / ")[0].split(" — ")[0]
        cards = []
        for a in ads:
            n_img += len(a["figs"])
            cards.append(f'<div class="psad"><div class="psadh"><b>{E(a["name"])}</b><em>{E(a["n"])}</em></div>'
                         + (f'<div class="psads">{E(a["spec"])}</div>' if a["spec"] else "")
                         + f'<div class="psrow">{"".join(tile(f, "b") for f in a["figs"])}</div>'
                         + (f'<p class="psgap">{E(a["gap"])}</p>' if a["gap"] else "")
                         + (f'<p class="psqty">{E(a["qty"])}</p>' if a["qty"] else "") + "</div>")
        parts.append(f'<div class="psb"><h4><i>①</i>{E(eb)} <span>경쟁사 상품 사진과 MLB 참고 모델</span><a href="#neAdd">근거 보기 ↓</a></h4><div class="psads5">{"".join(cards)}</div></div>')

    # ② MLB 모델(1·2쪽)
    own = by_heading(section(h, 1), r"<div class=ey2[^>]*>(.*?)</div>") + by_heading(section(h, 2), r"<div class=ey2[^>]*>(.*?)</div>")
    own = [g for g in own if g["figs"]][:2]
    if own:
        rows = []
        for g in own:
            fs = g["figs"][:6]
            n_img += len(fs)
            rows.append(f'<div class="psg"><div class="psgh">{E(g["head"])}</div><div class="psrow">{"".join(tile(f) for f in fs)}</div></div>')
        parts.append(f'<div class="psb"><h4><i>②</i>MLB 모델 <span>{plan} 구성의 바탕이 되는 모델</span></h4><div class="ps2">{"".join(rows)}</div></div>')

    # ③ 시장 사진(3쪽)
    s3 = section(h, 3)
    mk = []
    for c in re.split(r"(?=<div class=chh>)", s3)[1:]:
        hd = re.search(r"<div class=chh><b[^>]*>(.*?)</b><span>(.*?)</span>", c, re.S)
        figs = [f for f in (fig(m) for m in FIG.finditer(c)) if f["img"]][:4]
        if hd and figs:
            mk.append((txt(hd.group(1)), txt(hd.group(2)), figs))
    if mk:
        rows = []
        for a, b, fs in mk:
            n_img += len(fs)
            rows.append(f'<div class="psg"><div class="psgh"><b>{E(a)}</b> {E(b)}</div><div class="psrow">{"".join(tile(f, "m") for f in fs)}</div></div>')
        parts.append(f'<div class="psb"><h4><i>③</i>시장 사진 <span>Instagram · RED · 경쟁 브랜드</span></h4><div class="ps3">{"".join(rows)}</div></div>')

    if not parts:
        return None, 0
    return f'<section id="nePs" aria-label="사진으로 보는 {plan} 구성"><div class="psk">사진으로 보는 {plan} 구성</div>{"".join(parts)}</section>', n_img


CSS = ("<style id=nePsCss>#nePs{margin:14px 0 18px;padding:16px 18px 6px;background:#fff;border:1px solid rgba(0,0,0,.07);border-radius:16px}"
       "#nePs .psk{font-size:13px;font-weight:800;letter-spacing:.04em;color:#1f2a5c;margin:0 0 10px}"
       "#nePs .psb{margin:0 0 14px}#nePs h4{display:flex;flex-wrap:wrap;align-items:baseline;gap:6px 8px;font-size:15px;margin:0 0 8px}"
       "#nePs h4 i{font-style:normal;color:#3b5bdb}#nePs h4 span{font-size:12.5px;font-weight:500;color:#6e6e73}#nePs h4 a{margin-left:auto;font-size:12.5px;font-weight:600;color:#3b5bdb;text-decoration:none}"
       "#nePs .psads5{display:grid;grid-template-columns:repeat(auto-fit,minmax(250px,1fr));gap:10px}"
       "#nePs .psad{border:1px dashed #3b5bdb;border-radius:12px;padding:10px 12px}"
       "#nePs .psadh{display:flex;justify-content:space-between;gap:8px;align-items:baseline}#nePs .psadh b{font-size:14px}#nePs .psadh em{font-style:normal;font-weight:800;color:#3b5bdb;font-size:13px;white-space:nowrap}"
       "#nePs .psads{font-size:12.5px;color:#515154;margin:2px 0 0}#nePs .psgap{margin:8px 0 0;font-size:12.5px;font-weight:700;color:#1d1d1f}#nePs .psqty{margin:2px 0 0;font-size:12.5px;color:#515154}"
       "#nePs .psrow{display:flex;gap:8px;margin:8px 0 0;overflow-x:auto;scrollbar-width:thin}"
       "#nePs .pst{flex:1 1 0;min-width:84px;max-width:150px;margin:0}#nePs .pst.b{max-width:none}"
       "#nePs .psi{position:relative;aspect-ratio:4/5;border-radius:10px;background:#f2f3f7;overflow:hidden}"
       "#nePs .psi img{width:100%;height:100%;object-fit:cover;display:block}#nePs .pst:not(.m) .psi img{object-fit:contain}"
       "#nePs .psi em{position:absolute;left:5px;bottom:5px;right:5px;font-style:normal;font-size:10.5px;font-weight:700;line-height:1.3;color:#fff;background:rgba(20,24,40,.72);border-radius:6px;padding:2px 6px;width:fit-content;max-width:calc(100% - 10px)}"
       "#nePs .pst b{display:block;font-size:12px;line-height:1.35;margin:5px 0 0;font-weight:700}#nePs .pst small{display:block;font-size:11.5px;color:#6e6e73;line-height:1.35}"
       "#nePs .ps2{display:grid;grid-template-columns:repeat(auto-fit,minmax(320px,1fr));gap:6px 18px}#nePs .ps3{display:grid;grid-template-columns:repeat(auto-fit,minmax(300px,1fr));gap:6px 18px}"
       "#nePs .psgh{font-size:12.5px;color:#515154}#nePs .psgh b{color:#1d1d1f}"
       "@media(max-width:560px){#nePs{padding:12px 12px 2px}#nePs .pst{min-width:96px}}</style>")


# 라이프스타일 줄: 첫 문장(근거 때문에, 결론)만 굵게 두고 뒤 설명은 보통 글씨 단락으로 나눈다.
# 화면이 그 줄을 늦게 채우거나 다시 그리므로 25초 동안 확인한다. 글자는 바꾸지 않는다.
LH = ("<style id=neLhCss>body.u47 #pt2 .life-head .lh2{display:block;font-size:14.5px;font-weight:400;line-height:1.72;"
      "color:#26314f;margin-top:7px}</style>"
      # 같은 줄 안에서 첫 문장 뒤를 span 으로 감싼다. 다른 화면 코드가 줄을 다시 쓰면(라벨 표기 바꾸기 등) span 이 사라지므로 다시 감싼다.
      "<script id=neLhJs>(function(){var n=0,t=setInterval(function(){if(++n>250)clearInterval(t);"
      "document.querySelectorAll('.life-head').forEach(function(e){if(e.children.length)return;var s=e.textContent;"
      "if(s.length<20)return;var i=s.indexOf('\ub2c8\ub2e4. ');if(i<0)return;"
      "var d=document.createElement('span');d.className='lh2';d.textContent=s.slice(i+4);"
      "e.textContent=s.slice(0,i+4);e.appendChild(d);});},100);})();</script>")


def main():
    for stem in sys.argv[1:]:
        f = ROOT / "new/r79" / f"{stem}_r84.html"
        t = f.read_text(encoding="utf-8")
        t = re.sub(r"<style id=nePsCss>.*?</style>", "", t, flags=re.S)
        t = re.sub(r"<script id=nePsJs>.*?</script>", "", t, flags=re.S)
        t = re.sub(r"<style id=neLhCss>.*?</style>", "", t, flags=re.S)
        t = re.sub(r"<script id=neLhJs>.*?</script>", "", t, flags=re.S)
        i = t.rfind("</body>")
        t = t[:i] + LH + t[i:]
        block, n = build(stem)
        if not block:
            f.write_text(t, encoding="utf-8")
            print("--", stem, "사진 없음(넣지 않음)")
            continue
        js = ("<script id=nePsJs>function psFail(i){var a=(i.getAttribute('data-alt')||'').split('|').filter(Boolean);if(a.length){i.setAttribute('data-alt',a.slice(1).join('|'));i.src=a[0];}"
              "else{var g=i.closest('figure');if(g)g.remove();}}"
              "(function(){var H=" + json.dumps(block, ensure_ascii=False).replace("</", "<\\/") + ";"
              # 다른 단계가 #ptH 뒤에 칸을 나중에 끼워 넣으므로, 20초 동안 자리가 밀리면 #ptH 바로 뒤로 다시 옮긴다
              "var n=0,t=setInterval(function(){var P=document.getElementById('ptH'),S=document.getElementById('nePs');if(++n>200)clearInterval(t);if(!P)return;"
              "if(!S){P.insertAdjacentHTML('afterend',H);}else if(S.previousElementSibling!==P){P.parentNode.insertBefore(S,P.nextSibling);}},100);})();</script>")
        i = t.rfind("</body>")
        t = t[:i] + CSS + js + t[i:]
        f.write_text(t, encoding="utf-8")
        print("ok", stem, "사진", n, "장")


if __name__ == "__main__":
    main()

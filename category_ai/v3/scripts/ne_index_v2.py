"""첫 화면(site_round/index.html)을 카드 목록으로 다시 그린다 — 12/25 사용자: "랜딩페이지도 더 보기 편하게".

바꾸는 이유
  표 화면은 '핵심 제안' 칸이 품목마다 같은 문장(RAW 모델 n개 유지 + 시장 추가 n개)이었고,
  F/W 는 선발주가 없어 물량·증감 칸이 0 과 +0.0% 로만 채워졌다. 64줄을 끝까지 내려야 품목을 찾을 수 있었다.
새 화면
  품목 카드에 그 품목 페이지의 핵심 인사이트 첫 줄(new/r79/<STEM>_insight.json 의 head)을 그대로 싣는다.
  위쪽에 시즌 탭 · 품목군 버튼 · 검색 칸을 두고, 물량과 증감은 값이 있을 때만 보여 준다.
숫자·이름·사진은 표 화면(build_site → ne_index_fix 결과)에서 읽는다. 새로 계산하는 숫자는 없다.

순서  build_site … → ne_index_fix.py … → ne_index_v2.py
  표 화면 원본은 new/r79/index_src.html 에 둔다. site_round/index.html 이 표 화면이면 원본을 새로 받아 두고,
  이미 카드 화면이면 원본에서 다시 그린다(여러 번 돌려도 결과가 같다).
  표 화면으로 되돌리기: python -X utf8 scripts/ne_index_v2.py --restore   (ne_index_fix 를 다시 돌리기 전에)
"""
import html
import json
import re
import sys
from pathlib import Path

V3 = Path(__file__).resolve().parents[1]
IDX = V3 / "site_round/index.html"
SRC = V3 / "new/r79/index_src.html"
MARK = "data-idx2"
E = html.escape
GROUP_PAGE = {"HEADWEAR": "GRP_HEADWEAR.html", "SHOES": "GRP_SHOES.html", "BAG": "GRP_BAG.html", "ACC ETC": "GRP_ETC_ACC.html"}


def text(s):
    return html.unescape(re.sub(r"<[^>]+>", "", s)).strip()


def rows(tbody):
    """표 한 개의 행 → 품목군 이름과 품목 자료."""
    out, grp = [], ""
    for tr in re.findall(r"<tr[^>]*>.*?</tr>", tbody, re.S):
        if 'class="grp"' in tr:
            grp = text(re.sub(r"<i>.*?</i>", "", tr))
            continue
        m = re.search(r"location\.href='([A-Za-z0-9_]+)\.html'", tr)
        if not m:
            raise SystemExit("행에서 품목 주소를 읽지 못함: " + tr[:160])
        stem = m.group(1)
        tds = re.findall(r"<td[^>]*>(.*?)</td>", tr, re.S)
        img = re.search(r'<img[^>]*\bsrc="([^"]+)"[^>]*\balt="([^"]*)"', tr)
        nm = re.search(r"<span><b>(.*?)</b><small>(.*?)</small></span>", tr, re.S)
        code = re.search(r'<td class="cd"><a[^>]*>(.*?)</a>', tr)
        mo = re.search(r'<td class="n mo">(.*?)</td>', tr, re.S)
        # 물량 칸: <b>수량</b><small>증감</small><small class="ref">기준</small>
        vol = re.search(r'<td class="n"><b>([\d,]+)</b><small>(.*?)</small><small class="ref">(.*?)</small></td>', tr, re.S)
        reg = re.findall(r'<td class="n"><span class="[^"]*">(.*?)</span></td>', tr, re.S)
        dt = re.search(r'<td class="n dt">(.*?)</td>', tr, re.S)
        if not (nm and mo and vol and dt and len(reg) == 2):
            raise SystemExit(f"{stem}: 행 형식이 달라 읽지 못함(이름 {bool(nm)} 모델 {bool(mo)} 물량 {bool(vol)} 지역 {len(reg)})")
        out.append(dict(stem=stem, grp=grp, code=text(code.group(1)) if code else "",
                        img=html.unescape(img.group(1)) if img else "", alt=html.unescape(img.group(2)) if img else "",
                        en=text(nm.group(1)), ko=text(nm.group(2)), models=text(mo.group(1)),
                        vol=text(vol.group(1)), vol_pct=text(vol.group(2)), vol_ref=text(vol.group(3)),
                        kor=text(reg[0]), chn=text(reg[1]), as_of=text(dt.group(1))))
    return out


def cls(p):
    return "up" if p.startswith("+") and p not in ("+0.0%",) else ("dn" if p.startswith("-") and p != "-" else "")


def card(r, se, common_dt):
    ins = json.loads((V3 / f"new/r79/{r['stem']}_insight.json").read_text(encoding="utf-8"))
    head = ins["head"].strip()
    if "때문에, " in head:
        a, b = head.split("때문에, ", 1)
        hl = f'<p class="why">{E(a.strip())} 때문에,</p><p class="dir">{E(b.strip())}</p>'
    else:
        hl = f'<p class="dir">{E(head)}</p>'
    a_, b_ = [x.strip() for x in r["models"].split("→")]
    st = [f'<span>모델 수 <b>{E(a_)}개 → {E(b_)}개</b></span>']
    if r["vol"] not in ("0", ""):
        v = f'<span>{se["plan"]} 제안 물량 <b>{E(r["vol"])}pcs</b>'
        moved = any(x not in ("-", "", "+0.0%") for x in (r["vol_pct"], r["kor"], r["chn"]))   # 셋 다 0% 면 비교 줄을 내지 않는다
        if moved and r["vol_pct"] not in ("-", ""):
            v += f' <em class="{cls(r["vol_pct"])}">{E(r["vol_ref"])} {E(r["vol_pct"])}</em>'
        st.append(v + "</span>")
        if moved and r["vol_pct"] not in ("-", ""):
            st.append(f'<span>한국 <em class="{cls(r["kor"])}">{E(r["kor"])}</em> · 중국 <em class="{cls(r["chn"])}">{E(r["chn"])}</em></span>')
    if r["as_of"] != common_dt:
        st.append(f'<span class="dt">판매 기준일 {E(r["as_of"])}</span>')
    im = (f'<img loading="lazy" referrerpolicy="no-referrer" src="{E(r["img"])}" alt="{E(r["alt"])}" title="{E(r["alt"])}" onerror="this.style.visibility=\'hidden\'">'
          if r["img"] else "")
    key = " ".join([r["code"], r["stem"], r["en"], r["ko"], head]).lower()
    return (f'<a class="cd2" href="{r["stem"]}.html" data-se="{se["key"]}" data-grp="{E(r["grp"])}" data-k="{E(key)}">'
            f'<div class="ph">{im}</div><div class="bd"><div class="nm2">'
            + (f'<b class="code">{E(r["code"])}</b>' if r["code"] else "")
            + f'<b>{E(r["en"])}</b><small>{E(r["ko"])}</small><span class="se">{se["plan"]}</span></div>'
            f'{hl}<div class="st">{"".join(st)}</div>' + "</div></a>")


CSS = """
.ctl{position:sticky;top:0;z-index:20;margin:18px -16px 0;padding:10px 16px;background:color-mix(in srgb,var(--bg,#f5f5f7) 90%,transparent);backdrop-filter:blur(14px);border-bottom:1px solid rgba(0,0,0,.08);display:flex;flex-wrap:wrap;gap:8px 10px;align-items:center}
.ctl .tabs,.ctl .chips{display:flex;gap:6px;flex-wrap:wrap}
.ctl button{font:inherit;font-size:13px;font-weight:700;border:1px solid rgba(0,0,0,.12);background:#fff;color:#1d1d1f;border-radius:999px;padding:7px 13px;cursor:pointer}
.ctl button small{font-weight:600;opacity:.55;margin-left:4px}
.ctl button.on{background:#1f2a5c;border-color:#1f2a5c;color:#fff}
.ctl .chips button{font-weight:600;font-size:12px;padding:6px 11px}
.ctl .chips button.on{background:#3b5bdb;border-color:#3b5bdb}
.ctl input{font:inherit;font-size:14px;flex:1 1 200px;min-width:160px;border:1px solid rgba(0,0,0,.14);border-radius:999px;padding:8px 14px;background:#fff}
.ctl .cnt{font-size:12px;color:#6e6e73;white-space:nowrap}
.sec2{margin:26px 0 0}.sec2 h2{font-size:22px;margin:0 0 4px}.sec2>p{margin:0;color:#6e6e73;font-size:13px}
.g2{margin:18px 0 0}.g2h{display:flex;align-items:baseline;gap:8px;font-size:12px;font-weight:800;letter-spacing:.12em;color:#3b5bdb;margin:0 0 8px}
.g2h i{font-style:normal;background:#3b5bdb;color:#fff;border-radius:999px;padding:1px 8px;letter-spacing:0}
.g2h a{margin-left:auto;font-weight:600;letter-spacing:0;color:#3b5bdb;text-decoration:none;font-size:12px}
.grid2{display:grid;grid-template-columns:repeat(auto-fill,minmax(400px,1fr));gap:12px}
.cd2{display:flex;gap:14px;background:#fff;border:1px solid rgba(0,0,0,.07);border-radius:16px;padding:14px;text-decoration:none;color:#1d1d1f;transition:box-shadow .15s,border-color .15s}
.cd2:hover{border-color:#3b5bdb;box-shadow:0 6px 18px rgba(59,91,219,.14)}
.cd2 .ph{flex:0 0 104px;height:124px;align-self:flex-start;border-radius:12px;background:#f2f3f7;overflow:hidden;display:flex;align-items:center;justify-content:center}
.cd2 .ph img{width:100%;height:100%;object-fit:contain}
.cd2 .bd{flex:1;min-width:0}
.cd2 .nm2{display:flex;flex-wrap:wrap;align-items:baseline;gap:4px 8px;margin:0 0 6px}
.cd2 .nm2 b{font-size:15px}.cd2 .nm2 .code{color:#3b5bdb}.cd2 .nm2 small{color:#86868b;font-size:12px}
.cd2 .nm2 .se{margin-left:auto;font-size:11px;font-weight:700;color:#1f2a5c;background:#e8eef9;border-radius:6px;padding:2px 7px}
.cd2 .why{margin:0;font-size:12.5px;line-height:1.55;color:#6e6e73}
.cd2 .dir{margin:2px 0 0;font-size:13.5px;line-height:1.6;font-weight:600}
.cd2 .st{display:flex;flex-wrap:wrap;gap:4px 14px;margin:9px 0 0;padding:8px 0 0;border-top:1px solid rgba(0,0,0,.07);font-size:12px;color:#515154}
.cd2 .st b{color:#1d1d1f}.cd2 .st em{font-style:normal}.cd2 .st em.up{color:#16803c}.cd2 .st em.dn{color:#b42318}.cd2 .st .dt{color:#86868b}
.cd2 .tg{margin:6px 0 0;font-size:11px;color:#86868b}.cd2 .tg i{font-style:normal;background:#f2f3f7;border-radius:6px;padding:2px 7px;margin-left:4px;color:#515154}
.none2{display:none;margin:30px 0;text-align:center;color:#6e6e73}
@media(max-width:560px){.grid2{grid-template-columns:1fr}.cd2{gap:10px;padding:12px}.cd2 .ph{flex-basis:76px;height:92px}.ctl .cnt{display:none}}
"""

JS = """<script>(function(){var S={se:'ALL',grp:'ALL',q:''};var C=[].slice.call(document.querySelectorAll('.cd2'));
function draw(){var n=0;C.forEach(function(c){var ok=(S.se==='ALL'||c.dataset.se===S.se)&&(S.grp==='ALL'||c.dataset.grp===S.grp)&&(!S.q||c.dataset.k.indexOf(S.q)>=0);c.style.display=ok?'':'none';if(ok)n++;});
[].forEach.call(document.querySelectorAll('.g2'),function(g){g.style.display=[].some.call(g.querySelectorAll('.cd2'),function(c){return c.style.display!=='none'})?'':'none';});
[].forEach.call(document.querySelectorAll('.sec2'),function(s){s.style.display=[].some.call(s.querySelectorAll('.cd2'),function(c){return c.style.display!=='none'})?'':'none';});
document.getElementById('idxCnt').textContent='품목 '+n+'개';document.getElementById('idxNone').style.display=n?'none':'block';
[].forEach.call(document.querySelectorAll('.ctl [data-se]'),function(b){b.classList.toggle('on',b.dataset.se===S.se)});
[].forEach.call(document.querySelectorAll('.ctl [data-grp]'),function(b){b.classList.toggle('on',b.dataset.grp===S.grp)});}
document.querySelector('.ctl').addEventListener('click',function(e){var b=e.target.closest('button');if(!b)return;if(b.dataset.se)S.se=b.dataset.se;if(b.dataset.grp)S.grp=(S.grp===b.dataset.grp?'ALL':b.dataset.grp);draw();});
document.getElementById('idxQ').addEventListener('input',function(e){S.q=e.target.value.trim().toLowerCase();draw();});draw();})();</script>"""


def main():
    if "--restore" in sys.argv:
        IDX.write_text(SRC.read_text(encoding="utf-8"), encoding="utf-8")
        print("표 화면으로 되돌림")
        return
    cur = IDX.read_text(encoding="utf-8")
    if MARK not in cur:
        SRC.write_text(cur, encoding="utf-8")
    h = SRC.read_text(encoding="utf-8")
    secs = re.findall(r'<section class="ss">.*?</section>', h, re.S)
    data = []
    for s in secs:
        tb = re.search(r"<tbody>(.*?)</tbody>", s, re.S)
        if not tb:
            continue
        ey = text(re.search(r'<div class="ey">(.*?)</div>', s, re.S).group(1))
        h2 = text(re.search(r"<h2>(.*?)</h2>", s, re.S).group(1))
        p = text(re.search(r"</h2>\s*<p>(.*?)</p>", s, re.S).group(1))
        rs = rows(tb.group(1))
        fw = not rs[0]["stem"].endswith("_28S")
        if any((not r["stem"].endswith("_28S")) != fw for r in rs):
            raise SystemExit("한 표에 F/W 와 S/S 품목이 섞여 있음")
        data.append(dict(se=dict(key="FW", plan="27FW", tab="F/W") if fw else dict(key="SS", plan="28S", tab="S/S"), ey=ey, h2=h2, p=p, rows=rs))
    total = sum(len(d["rows"]) for d in data)
    if total < 60 or len(data) != 2:
        raise SystemExit(f"표를 다 읽지 못함(표 {len(data)}개 · 품목 {total}개)")

    grps = []
    for d in data:
        for r in d["rows"]:
            if r["grp"] not in grps:
                grps.append(r["grp"])
    body = []
    for d in data:
        dts = [r["as_of"] for r in d["rows"]]
        common = max(set(dts), key=dts.count)
        body.append(f'<section class="sec2"><div class="ey">{E(d["ey"])}</div><h2>{E(d["h2"])}</h2><p>{E(d["p"])} 판매 기준일은 {common}입니다.</p>')
        seen = []
        for r in d["rows"]:
            if r["grp"] not in seen:
                seen.append(r["grp"])
        for g in seen:
            rs = [r for r in d["rows"] if r["grp"] == g]
            lk = f'<a href="{GROUP_PAGE[g]}">{E(g)} 그룹 개요 ↗</a>' if g in GROUP_PAGE else ""
            body.append(f'<div class="g2"><div class="g2h">{E(g)}<i>{len(rs)}</i>{lk}</div><div class="grid2">' + "".join(card(r, d["se"], common) for r in rs) + "</div></div>")
        body.append("</section>")
    tabs = (f'<button data-se="ALL">전체<small>{total}</small></button>'
            + "".join(f'<button data-se="{d["se"]["key"]}">{d["se"]["tab"]} · {d["se"]["plan"]}<small>{len(d["rows"])}</small></button>' for d in data))
    chips = "".join(f'<button data-grp="{E(g)}">{E(g)}</button>' for g in grps)
    ctl = (f'<div class="ctl"><div class="tabs">{tabs}</div><div class="chips">{chips}</div>'
           f'<input id="idxQ" type="search" placeholder="품목 이름이나 코드로 찾기 (예: 후드, TS, Sneaker)" aria-label="품목 찾기"><span class="cnt" id="idxCnt"></span></div>')

    a = h.index('<p class="foot" style="margin:14px 0 0"><b>ACC 그룹 개요</b>')
    b = h.index('<section class="ss">', h.rindex("</tbody>"))   # HOW IT WORKS 섹션 시작
    foot = re.search(r'<p class="foot">전체 제안 물량에는.*?</p>', h, re.S).group(0)
    new = (h[:a] + ctl + "".join(body) + '<p class="none2" id="idxNone">조건에 맞는 품목이 없습니다.</p>' + foot + "\n"
           + re.sub(r'<div class="num">\d+</div>', "", h[b:], count=1))
    new = new.replace("<p>품목별 <b>제안 물량</b>과 시장 근거를 확인하세요.</p>",
                      "<p>카드마다 그 품목의 <b>판매 근거와 다음 시즌 방향</b>을 한 문장으로 적었습니다. 카드를 누르면 품목 보고서가 열립니다.</p>")
    new = new.replace("</style>", CSS + "</style>", 1).replace("<body>", f"<body {MARK}>", 1).replace("</body>", JS + "</body>", 1)
    IDX.write_text(new, encoding="utf-8")
    print(f"site_round/index.html 카드 화면 · 품목 {total}개 · 품목군 {len(grps)}개")


if __name__ == "__main__":
    main()

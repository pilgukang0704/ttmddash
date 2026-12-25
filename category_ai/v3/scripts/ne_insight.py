"""28S 새 판 — Summary 맨 위 '핵심 인사이트' 블록(12/21 사용자 요청: 근거·물량 문단 위에 짧은 핵심 방향).
입력  new/r79/<STEM>_r84.html (ne_r84_fix.py 결과) · scripts/ne_assets/insight_spec.json(문장 틀) · new/r79/override/analysis/<STEM>.json(숫자 원천)
출력  new/r79/<STEM>_r84.html 을 고쳐 씀(다시 돌려도 한 번만 들어감). 이 뒤에 ne_pres_entry 가 site_round 로 복사한다.
숫자는 문장 틀에 적지 않는다. 틀의 {이름} 은 분석 JSON 에서 읽는다:
  ls   [라이프스타일, 필드]        plan_top.lifestyles 의 models_base·models_to·KOR.volume_base 같은 값
  rx   [정규식, 그룹]              분석 JSON 전체 문장에서 찾기(찾은 값이 모두 같아야 함)
  lsrx [라이프스타일, 정규식, 그룹] 그 라이프스타일의 why 문장에서만 찾기
  path [최상위 키, 정규식, 그룹]   그 키 아래 문장에서만 찾기
need 정규식은 문장이 기대는 사실이 분석 JSON 에 있는지 확인한다. 하나라도 어긋나면 멈춘다(문장을 넣지 않음).
  python scripts/ne_insight.py TS_28S MT_28S ...
"""
import os as _os, sys as _sys; _sys.path.insert(0, _os.path.dirname(_os.path.abspath(__file__)))
from ne_season import SN as _SN   # 12/21 A2 시즌 매핑(scripts/ne_season.py)
import html as H
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SPEC = json.loads((ROOT / "scripts/ne_assets/insight_spec.json").read_text(encoding="utf-8"))
# 12/22 용품 v2: 품목 에이전트가 쓴 인사이트(analysis/new/acc_v2/<STEM>_insight.json)가 있으면 그 품목 틀을 바꾼다(공유 파일 동시 수정 방지)
for _f in (ROOT / "analysis/new/acc_v2").glob("*_insight.json"):
    SPEC[_f.name[:-len("_insight.json")]] = json.loads(_f.read_text(encoding="utf-8"))


def strings(o):
    if isinstance(o, dict):
        for v in o.values():
            yield from strings(v)
    elif isinstance(o, list):
        for v in o:
            yield from strings(v)
    elif isinstance(o, str):
        yield o


def fmt_num(x):
    f = float(str(x).replace(",", ""))
    return f"{int(round(f)):,}"


def find(texts, pat, grp, what):
    vals = {m.group(grp) for t in texts for m in re.finditer(pat, t)}
    if len(vals) != 1:
        raise SystemExit(f"{what}: '{pat}' 값 {len(vals)}개 {sorted(vals)[:4]}")
    return vals.pop()


_ACCP = {}


def accp_val(stem, path, fmt):
    if stem not in _ACCP:
        _ACCP[stem] = json.loads((ROOT / "review/new" / f"{stem}_accp.json").read_text(encoding="utf-8"))
    o = _ACCP[stem]
    for seg in path.split("."):
        m = re.fullmatch(r"(\w+)\[(.+)\]", seg)
        if m:
            key, sel = m.group(1), m.group(2).split("|")
            arr = o[key]
            def hit(x):
                if key == "cells":
                    return x.get("lifestyle") == sel[0] and x.get("cell") == sel[1]
                if key == "lifestyles":
                    return x.get("lifestyle") == sel[0]
                if key == "styles":
                    return x.get("part_cd") == sel[0]
                if key == "weekly":
                    return str(x.get("n")) == sel[0]
                return False
            xs = [x for x in arr if hit(x)]
            if len(xs) != 1:
                raise SystemExit(f"{stem}: accp '{path}' {seg} 일치 {len(xs)}개")
            o = xs[0]
        else:
            o = o[seg]
    if o is None:
        raise SystemExit(f"{stem}: accp '{path}' 값 없음")
    if fmt == "f1":
        return f"{float(o):.1f}"
    if fmt == "pct":   # 증감 % — 부호 없이 절댓값(문장에서 많/적을 씀)
        return f"{abs(float(o)):.1f}"
    return fmt_num(o)


def resolve(stem, a, spec):
    lss = {l["value"]: l for l in a["plan_top"]["lifestyles"]}
    alls = list(strings(a))
    out_items = []
    for it in spec["items"]:
        for pat in it.get("need", []):
            if not any(re.search(pat, t) for t in alls):
                raise SystemExit(f"{stem}: 근거 문장 없음 — {pat}")
        if it.get("max_ls"):   # 그 라이프스타일의 26S 판매율이 모든 라이프스타일 중 가장 높은지 계산으로 확인
            st = {}
            for n, l in lss.items():
                m = re.search(fr"{_SN.sales} \S+ 전체 판매율은 ([\d.]+)%", l.get("why") or "")
                if m:
                    st[n] = float(m.group(1))
            if max(st, key=st.get) != it["max_ls"]:
                raise SystemExit(f"{stem}: {_SN.sales} 판매율 1위가 {it['max_ls']}가 아님 {st}")
        for ls, reg, op in it.get("check", []):   # "키운다·지킨다" 문장이 실제 물량 방향과 맞는지 계산으로 확인(화면에는 물량을 쓰지 않음)
            r = lss[ls]["regions"][reg]
            v0, v1 = float(r["volume_base"] or 0), float(r["volume_to"] or 0)
            ok = {"up": v1 > v0, "down": v1 < v0, "same": abs(v1 - v0) < 0.5}[op]
            if not ok:
                raise SystemExit(f"{stem}: {ls} {reg} 물량 방향 {op} 아님 ({v0:,.0f}→{v1:,.0f})")
        vals = {}
        for k, d in it["v"].items():
            kind = d[0]
            if kind == "ls":
                l = lss[d[1]]
                f = d[2]
                v = l["regions"][f.split(".")[0]][f.split(".")[1]] if "." in f else l[f]
                vals[k] = fmt_num(v)
            elif kind == "rx":
                vals[k] = find(alls, d[1], d[2], f"{stem}.{k}")
            elif kind == "lsrx":
                vals[k] = find([lss[d[1]].get("why") or ""], d[2], d[3], f"{stem}.{k}")
            elif kind == "path":
                vals[k] = find(list(strings(a[d[1]])), d[2], d[3], f"{stem}.{k}")
            elif kind == "accp":   # 12/22 용품 v2: ["accp", "regions.KOR.cells[Street|S Fit].cy.sale", "n0"|"f1"|"pct"] — review/new/<STEM>_accp.json 계산값
                vals[k] = accp_val(stem, d[1], d[2] if len(d) > 2 else "n0")
            else:
                raise SystemExit(f"{stem}.{k}: 모르는 종류 {kind}")
        miss = set(re.findall(r"\{(\w+)\}", it["t"])) - set(vals)
        if miss:
            raise SystemExit(f"{stem}: 값 없는 자리 {miss}")
        out_items.append(it["t"].format(**vals))
    return spec["main"], out_items


# R108(12/25): 시장 판매·컬러·지역 줄 — analysis/new/plus/<STEM>.json {"drop":[기존 줄 번호], "plus":[{"tag","t","v","need"}]}
#   값 종류  rx [정규식, 그룹] · mk [research/ne/mktlabel/<STEM>.json 경로] · pk [자료 묶음 경로]
#   mk 경로 예: tmall.cols.FIT_INFO1.Comfortable.pct (cols 아래는 값 이름으로 고름) · mlb.FIT_INFO1.Comfortable.st
def _walk(o, path, what):
    for seg in path.split("."):
        if isinstance(o, dict) and "values" in o and seg not in o:
            xs = [x for x in o["values"] if x["value"].strip() == seg]
            if len(xs) != 1:
                raise SystemExit(f"{what}: '{seg}' 값 {len(xs)}개")
            o = xs[0]
        else:
            if seg not in o:
                raise SystemExit(f"{what}: '{seg}' 없음")
            o = o[seg]
    if o is None:
        raise SystemExit(f"{what}: 값 없음")
    return o


def resolve_plus(stem, a):
    f = ROOT / "analysis/new/plus" / f"{stem}.json"
    if not f.exists():
        return [], []
    spec = json.loads(f.read_text(encoding="utf-8"))
    alls = list(strings(a))
    mk = json.loads((ROOT / "research/ne/mktlabel" / f"{stem}.json").read_text(encoding="utf-8"))
    pk = None
    out = []
    for it in spec.get("plus", []):
        for pat in it.get("need", []):
            if not any(re.search(pat, t) for t in alls):
                raise SystemExit(f"{stem}: 근거 문장 없음 — {pat}")
        vals = {}
        for k, d in it.get("v", {}).items():
            if d[0] == "rx":
                vals[k] = find(alls, d[1], d[2], f"{stem}.{k}")
            elif d[0] == "mk":
                x = _walk(mk, d[1], f"{stem}.{k}")
                vals[k] = f"{float(x):.1f}" if (len(d) < 3 or d[2] == "f1") else fmt_num(x)
            elif d[0] == "pk":
                if pk is None:
                    for base in ([ROOT / "packs"] if stem == "TS_28S" else []) + [ROOT / "new/r79/override/packs", ROOT / "packs"]:
                        if (base / f"{stem}.json").exists():
                            pk = json.loads((base / f"{stem}.json").read_text(encoding="utf-8")); break
                x = _walk(pk, d[1], f"{stem}.{k}")
                vals[k] = f"{float(x):.1f}" if (len(d) < 3 or d[2] == "f1") else fmt_num(x)
            else:
                raise SystemExit(f"{stem}.{k}: 모르는 종류 {d[0]}")
        for a_, op, b_ in it.get("cmp", []):   # 문장의 높다·낮다가 숫자와 맞는지
            x, y = float(vals[a_].replace(",", "")), float(vals[b_].replace(",", ""))
            if not {"gt": x > y, "lt": x < y}[op]:
                raise SystemExit(f"{stem}: {a_}={x} {op} {b_}={y} 아님")
        miss = set(re.findall(r"\{(\w+)\}", it["why"] + it["core"])) - set(vals)
        if miss:
            raise SystemExit(f"{stem}: 값 없는 자리 {miss}")
        if not it["core"].startswith("그래서 ") or len(it["why"]) > 130 or len(it["core"]) > 70 or "(" in it["why"] + it["core"]:
            raise SystemExit(f"{stem}: {it['tag']} 줄 형식 — core는 '그래서 '로 시작·70자 이하, why는 130자 이하, 괄호 없음 (why {len(it['why'])}자, core {len(it['core'])}자)")
        # R109: why = 쉬운 근거(숫자 2~3개까지), core = "그래서 …" 방향 한 문장(화면에서 굵게)
        out.append({"tag": it["tag"], "why": it["why"].format(**vals), "core": it["core"].format(**vals)})
    return spec.get("drop", []), out


CSS = ("<style id=neInsCss>#neIns{margin:0 0 16px;padding:18px 22px;border:1px solid #d6e0f5;border-left:5px solid #234896;border-radius:14px;background:#f7f9ff}"
       "#neIns .k{font-size:12px;font-weight:800;letter-spacing:.06em;color:#234896;margin-bottom:6px}"
       "#neIns .h{font-size:18px;font-weight:800;line-height:1.5;color:#111827;margin:0 0 10px;word-break:keep-all}"
       "#neIns ul{margin:0;padding-left:18px}#neIns li{font-size:14.5px;line-height:1.7;color:#1f2937;margin:4px 0;word-break:keep-all}"
       "@media(max-width:700px){#neIns{padding:14px 14px}#neIns .h{font-size:16px}#neIns li{font-size:13.5px}}</style>")


def main(stems):
    for stem in stems:
        if stem not in SPEC:
            print("skip", stem, "(문장 틀 없음)")
            continue
        a = json.loads((ROOT / "new/r79/override/analysis" / f"{stem}.json").read_text(encoding="utf-8"))
        spec0 = SPEC[stem]
        _pf = ROOT / "analysis/new/plus" / f"{stem}.json"
        if _pf.exists():   # R109: "short" = 기존 줄을 짧게 다시 쓴 틀({자리}는 기존 v 그대로) — {"0": "…근거. 그래서 …"}
            _sh = json.loads(_pf.read_text(encoding="utf-8")).get("short") or {}
            if _sh:
                spec0 = json.loads(json.dumps(spec0))
                for _k, _t in _sh.items():
                    _it = spec0["items"][int(_k)]
                    _un = set(re.findall(r"\{(\w+)\}", _t)) - set(_it["v"])
                    if _un:
                        raise SystemExit(f"{stem}: short[{_k}] 모르는 자리 {_un}")
                    if _t.count(" 그래서 ") != 1 or "(" in _t:
                        raise SystemExit(f"{stem}: short[{_k}] 는 '근거. 그래서 방향.' 한 번, 괄호 없음")
                    _it["t"] = _t
        head, items = resolve(stem, a, spec0)
        for _i, _x in enumerate(items):
            if _pf.exists() and str(_i) in (json.loads(_pf.read_text(encoding="utf-8")).get("short") or {}) and len(_x) > 150:
                raise SystemExit(f"{stem}: short[{_i}] 결과 {len(_x)}자 — 150자 이하로(근거는 한 문장)")
        drop, plus = resolve_plus(stem, a)
        items = [x for i, x in enumerate(items) if i not in drop]
        # 12/21 시장 라벨 밑줄 이름(fine_knit)은 화면 표기(Fine Knit)로 — r84 화면 정리 뒤에 붙는 칸이라 여기서 바꾼다(발표본도 이 파일을 읽음)
        _sk = lambda s: re.sub(r"(?<![A-Za-z0-9_])[a-z]+(?:_[a-z0-9]+)+(?![A-Za-z0-9_])", lambda m: " ".join(x[:1].upper() + x[1:] for x in m.group(0).split("_")), s) if isinstance(s, str) else s
        if _SN.fw:   # 12/22 FW 공통: 소문자 시장 라벨(track jacket)·경쟁사 라이프스타일(Sportive street)도 화면 표기(Title Case)로
            import ne_season as _nsn
            _mt = _nsn.market_titles(stem)
            def _sk2(x, _f=_sk):
                if not isinstance(x, str):
                    return x
                x = _f(x)
                for o_, n_ in _mt.items():
                    x = re.sub(r"(?<![A-Za-z-])" + re.escape(o_) + r"(?![A-Za-z-])", n_, x)
                return re.sub(r"\b(Sportive|Oldmoney|Wellness|Outdoor|Street) street\b", r"\1 Street", x)
            _sk = _sk2
        head = _sk(head)
        items = json.loads(_sk(json.dumps(items, ensure_ascii=False)))
        # 12/21 사용자: 따로 블록을 만들지 말고 "28S 상품 제안" 칸(#ptH)을 핵심 인사이트로 바꾼다.
        # plus 문장은 화면 표기로 직접 썼다(FW 시장 라벨 바꾸기를 거치면 beige만 Beige가 됨)
        D = {"label": f"{_SN.plan} 핵심 인사이트", "head": head, "items": items, "plus": plus}
        js = ("<script id=neInsJs>window.__NEINS=1;(function(){var D=" + json.dumps(D, ensure_ascii=False).replace("</", "<\\/") + ";"
              "var t=setInterval(function(){var b=document.body;if(!b||b.getAttribute('data-r84')!=='1')return;clearInterval(t);"
              "try{var P=document.getElementById('ptH'),L=P&&P.querySelector('.brief-label'),BL=P&&P.querySelector('.brief-lead');"
              "if(L&&BL&&!BL.getAttribute('data-ins')){L.textContent=D.label;BL.textContent='';"
              "var h=document.createElement('span');h.className='hl0';h.textContent=D.head;BL.appendChild(h);"
              "function two(s,why,core){var a=document.createElement('span');a.className='insW';a.textContent=why+' ';s.appendChild(a);var c=document.createElement('b');c.className='insC';c.textContent=core;s.appendChild(c);}"
              "D.items.forEach(function(x){var s=document.createElement('span');s.className='hl1';var i=x.lastIndexOf(' 그래서 ');if(i>0){two(s,x.slice(0,i),x.slice(i+1));}else{s.textContent=x;}BL.appendChild(s);});"
              "(D.plus||[]).forEach(function(x){var s=document.createElement('span');s.className='hl1 insP';var g=document.createElement('b');g.className='insTag';g.textContent=x.tag;s.appendChild(g);two(s,x.why,x.core);BL.appendChild(s);});BL.setAttribute('data-ins','1');}"
              "else if(!BL){console.error('neIns: #ptH .brief-lead 없음');}}catch(e){console.error(e);}"
              "b.setAttribute('data-ins','1');},20);})();</script>")
        f = ROOT / "new/r79" / f"{stem}_r84.html"
        t = f.read_text(encoding="utf-8")
        OUT = Path(_os.environ["NE_INS_OUT"]) if _os.environ.get("NE_INS_OUT") else None   # R108 시범: 게시본 원천(new/r79)을 건드리지 않고 다른 폴더에 씀
        if OUT:
            OUT.mkdir(parents=True, exist_ok=True); f = OUT / f"{stem}.html"
        t = re.sub(r"<style id=neInsCss>.*?</style>", "", t, flags=re.S)
        t = re.sub(r"<script id=neInsJs>.*?</script>", "", t, flags=re.S)
        assert t.count("</head>") >= 1 and t.count("</body>") >= 1
        i = t.rfind("</body>")
        css2 = "<style id=neInsCss>#ptH .insW{opacity:.8}#ptH .insC{font-weight:800}#ptH .insTag{display:inline-block;margin-right:8px;padding:1px 8px;border-radius:999px;background:#e8eefc;color:#234896;font-size:.82em;font-weight:800;vertical-align:1px;white-space:nowrap}</style>"
        t = t[:i] + css2 + js + t[i:]
        f.write_text(t, encoding="utf-8")
        rows = []
        for x in items:   # 발표본(ne_deck_v7)용: 근거 문장과 "그래서 …" 방향 문장을 나눠 저장
            reason, _, action = x.partition(" 그래서 ")
            m = re.search(r"^(\S+?) 라이프스타일", action)
            rows.append({"ls": m.group(1) if m else "", "reason": reason, "action": action})
        (OUT or ROOT / "new/r79").joinpath(f"{stem}_insight.json").write_text(json.dumps({"head": head, "items": rows, "plus": plus}, ensure_ascii=False, indent=1), encoding="utf-8")
        print("ok", stem, "인사이트", len(items), "줄")
        print("  ", head)
        for x in items:
            print("   -", x)
        for x in plus:
            print("   +", x["tag"], "|", x["why"], "▶", x["core"])


if __name__ == "__main__":
    main(sys.argv[1:])

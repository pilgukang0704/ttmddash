"""R114 — 라이프스타일 줄(화면 Lifestyle 칸의 굵은 문장)을 다시 쓸 때 필요한 자료만 한 번에 보여 준다.

  python -X utf8 scripts/ne_ls_ctx.py <STEM>            그 품목의 모든 라이프스타일
  python -X utf8 scripts/ne_ls_ctx.py <STEM> Street     한 라이프스타일만
지금 문장 · 계획 값 · 판매율(전체·한국·중국·전년) · 라이프스타일 안 라벨별 판매율 · 모델 · 시장 추가 묶음 · 핵심 인사이트 줄이 나온다.
"계산한 차이" 칸은 이 스크립트가 뺄셈한 값이다. 문장에 쓸 수 있는 숫자는 여기 나온 숫자뿐이다(ne_r114_ls.py 가 검사한다).
"""
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def J(p):
    f = ROOT / p
    return json.loads(f.read_text(encoding="utf-8")) if f.exists() else None


def r1(x):
    return None if x is None else round(float(x), 1)


def screen_life(stem):
    """게시 원본 화면(new/r79/<STEM>_r84.html)에 실제로 실린 라이프스타일 문장. 배치 파일과 다를 수 있다(뒤 단계가 화면 글자를 고친 경우)."""
    f = ROOT / "new/r79" / f"{stem}_r84.html"
    if not f.exists():
        return {}
    h = f.read_text(encoding="utf-8")
    dec = json.JSONDecoder()
    for m in re.finditer(r'"life":\s*(?=\{)', h):
        try:
            o, _ = dec.raw_decode(h, m.end())
        except ValueError:
            continue
        if isinstance(o, dict) and any(isinstance(v, dict) and "head" in v for v in o.values()):
            return {k: v["head"] for k, v in o.items() if isinstance(v, dict) and v.get("head")}
    return {}


def facts(stem):
    """라이프스타일 이름 → 자료(dict). 화면 배치 파일에 있는 라이프스타일만."""
    L = J(f"new/r79/override/layout/{stem}.json")
    A = J(f"new/r79/override/analysis/{stem}.json")
    P = J(f"new/r79/override/packs/{stem}.json") or {}
    C = J(f"review/new/{stem}_calc.json") or {}
    G = J(f"research/ne/gap_{stem}.json") or {}
    INS = J(f"new/r79/{stem}_insight.json") or {}
    I = P.get("internal") or {}
    avg = I.get("avg") or {}
    ax = next((a for a in (I.get("axes") or []) if a.get("key") == "lifestyle"), None)
    lc = ((I.get("label_cuts") or {}).get("lifestyle") or {})
    scale = ((I.get("scale") or {}).get("lifestyles") or {})
    out = {}
    SL = screen_life(stem)
    for ls, node in (L["ui"]["v47"].get("life") or {}).items():
        if not isinstance(node, dict) or not node.get("head"):
            continue
        d = {"지금 문장": SL.get(ls) or node["head"]}   # 화면에 실린 문장이 기준
        if SL.get(ls) and SL[ls] != node["head"]:
            d["배치 파일의 옛 문장(화면에는 안 나옴)"] = node["head"]
        row = next((x for x in A["plan_top"]["lifestyles"] if x.get("value") == ls), None)
        if row:
            d["계획"] = {k: v for k, v in row.items() if k not in ("evidence", "why")}
            d["계획 설명(원고)"] = row.get("why")
            d["원고가 든 근거"] = [[e.get("ref"), e.get("value")] for e in row.get("evidence") or []]
        arow = next((x for x in (ax or {}).get("rows", []) if x.get("value") == ls), None)
        if arow:
            d["판매(자료 묶음 axes.lifestyle)"] = arow
            diff = {}
            for name, a, b in (("전체 판매율 − 품목 전체 평균", arow.get("cy_st"), avg.get("cy_st_avg")),
                               ("한국 판매율 − 품목 한국 평균", arow.get("kor_st"), avg.get("kor_st_avg")),
                               ("중국 판매율 − 품목 중국 평균", arow.get("chn_st"), avg.get("chn_st_avg")),
                               ("전체 판매율 − 전년 마감 판매율", arow.get("cy_st"), arow.get("ly_cl_st")),
                               ("한국 판매율 − 전년 같은 시점 한국", arow.get("kor_st"), arow.get("kor_ly_sw_st")),
                               ("중국 판매율 − 전년 같은 시점 중국", arow.get("chn_st"), arow.get("chn_ly_sw_st")),
                               ("한국 판매율 − 중국 판매율", arow.get("kor_st"), arow.get("chn_st"))):
                if a is not None and b is not None:
                    diff[name + "(%p)"] = r1(a - b)
            d["계산한 차이"] = diff
        d["품목 평균(자료 묶음 avg)"] = avg
        if ls in lc:
            d["라이프스타일 안 라벨별 판매(label_cuts)"] = lc[ls]
        if ls in scale:
            d["물량 계산(scale)"] = scale[ls]
        cells = [c for c in (((C.get("plan") or {}).get("acc") or {}).get("cells") or []) if c.get("lifestyle") == ls]
        if cells:
            d["용품 칸(calc.plan.acc.cells)"] = cells
        ms = [m for m in C.get("models27") or [] if m.get("lifestyle") == ls]
        if ms:
            d["기준 시즌 모델(calc.models27)"] = [
                {k: m.get(k) for k in ("code", "name", "fit", "verdict", "ord_kor", "ord_chn", "change", "labels")}
                | {"KOR": {k: v for k, v in (m.get("KOR") or {}).items() if v not in ([], None)},
                   "CHN": {k: v for k, v in (m.get("CHN") or {}).items() if v not in ([], None)}} for m in ms]
        adds = [a for a in (G.get("adds") or G.get("adds_nosize") or []) if str(a.get("lifestyle", "")).startswith(ls)]
        if adds:
            d["시장 추가 묶음(gap)"] = adds
        hit = [x for x in ([INS.get("head")] + [f"{i.get('reason', '')} 그래서 {i.get('action', '')}" for i in INS.get("items") or []]
                           + [f"[{p.get('tag')}] {p.get('why')} {p.get('core')}" for p in INS.get("plus") or []]) if x and ls in x]
        if hit:
            d["핵심 인사이트에서 이 라이프스타일을 말한 줄"] = hit
        out[ls] = d
    return out


NUM = re.compile(r"(?<![A-Za-z0-9.])(\d[\d,]*\.?\d*)")


def numbers(o):
    """자료 안의 모든 숫자(문자열 속 숫자 포함) → float 집합."""
    s = set()

    def w(x):
        if isinstance(x, bool) or x is None:
            return
        if isinstance(x, (int, float)):
            x = abs(float(x))   # 차이는 '18.8%p 낮다'처럼 부호 없이 쓴다
            s.add(round(x, 4)); s.add(round(x, 1)); s.add(float(round(x)))
        elif isinstance(x, str):
            for m in NUM.findall(x):
                try:
                    s.add(round(float(m.replace(",", "").rstrip(".")), 4))
                except ValueError:
                    pass
        elif isinstance(x, dict):
            for v in x.values():
                w(v)
        elif isinstance(x, list):
            for v in x:
                w(v)
    w(o)
    return s


if __name__ == "__main__":
    stem = sys.argv[1]
    f = facts(stem)
    for ls, d in f.items():
        if len(sys.argv) > 2 and ls != sys.argv[2]:
            continue
        print(f"\n######## {stem} · {ls}")
        print(json.dumps(d, ensure_ascii=False, indent=1))

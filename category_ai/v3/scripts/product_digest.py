"""Product(3단계) 카드 재작성용 자료 묶음 (12/8 R43 교정 지시).

사용: python -X utf8 scripts/product_digest.py <STEM> [> review/product_src/<STEM>.md]
  plan_top.new(신규로 넣을 것)·plan_top.hero(주력)의 각 상품을 27F RAW(packs internal.styles.ny_all)·
  모델 수 변화표(analysis bridge: add·modify·remove)와 대조하고, 판단에 쓸 사실만 모은다.
  - 판정 제안: 신규 추가 / 사양 변경 / 유지 (bridge 가 1순위 근거, 이름·라벨 대조는 2순위)
  - 가까운 RAW 모델: 라이프스타일·성별·핏·넥·기장·소재·로고가 겹치는 수로 고름(차이 라벨 표시)
  - 26F 판매 모델(문장·products·like 에 나온 품번): 전체·한국·중국 판매율, 판매 pcs, 라벨
  - 시장 상품(cites): 브랜드·이름·가격·출처 — 어떤 사양을 받치는지 쓸 때 본다
"""
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CODE = re.compile(r"(?<![A-Za-z0-9])[0-9][A-Z]{4}[A-Z0-9]{4,5}(?![A-Za-z0-9])")
AX = [("lifestyle", "라이프스타일"), ("gender", "성별"), ("FIT_INFO1", "핏"), ("NECK_TYPE", "넥"), ("LENGTH_NM", "기장"), ("WEAVE", "조직"), ("SLOT2_NM", "소재"), ("GRAPHIC", "로고"), ("sub_sesn", "서브 시즌")]


def lab(x):
    lb = (x or {}).get("labels") or {}
    return {k: lb.get(k) for k, _ in AX if lb.get(k) not in (None, "", "TBA", "X")}


def labtxt(d):
    return " · ".join(f"{n} {d[k]}" for k, n in AX if k in d)


def main(st):
    a = json.loads((ROOT / f"analysis/{st}.json").read_text(encoding="utf-8"))
    p = json.loads((ROOT / f"packs/{st}.json").read_text(encoding="utf-8"))
    S = p.get("internal", {}).get("styles", {})
    ny = {x["part_cd"]: x for x in S.get("ny_all") or [] if isinstance(x, dict)}
    cy = {x["part_cd"]: x for x in (S.get("cy_all") or []) + (S.get("ly_all") or []) if isinstance(x, dict)}
    MI = p.get("market_items") or {}
    se = (p.get("meta") or {}).get("seasons") or {}
    SL, PL = se.get("sales", "26F"), se.get("plan", "27F")
    add, mod, rem, mod_how, rem_why = [], set(), set(), {}, {}
    for s in (a.get("bridge") or {}).get("steps") or []:
        add += s.get("add") or []
        mod |= set(s.get("modify") or []); mod_how.update(s.get("modify_how") or {})
        rem |= set(s.get("remove") or []); rem_why.update(s.get("remove_why") or {})
    T = a.get("plan_top") or {}
    out = [f"# {st} Product 자료 — {SL} 판매 → {PL} RAW {len(ny)}개 · 모델 수 변화표 추가 {len(add)}개 · 사양 변경 {len(mod)}개 · 제외 {len(rem)}개", ""]
    out.append("## 모델 수 변화표의 '추가'(= RAW에 새로 추가할 모델의 원본)")
    for x in add:
        lb = x.get('labels') if isinstance(x.get('labels'), dict) else {}
        out.append(f"- {x.get('name')} · like {x.get('like')} · {labtxt({k: lb.get(k) for k, _ in AX if lb.get(k)}) if lb else (x.get('labels') or '')}")
    if not add:
        out.append("- 없음 → 이 페이지에는 'RAW에 새로 추가'가 없어야 합니다. plan_top.new 의 묶음은 RAW 모델(유지·사양 변경)이거나 변화표와 어긋난 것입니다.")
    out.append("")

    def near(want, skip=()):
        sc = []
        for c, x in ny.items():
            if c in skip:
                continue
            l = lab(x); same = [k for k in want if l.get(k) == want[k]]
            if want.get("lifestyle") and l.get("lifestyle") != want.get("lifestyle"):
                continue
            sc.append((len(same), c, l))
        sc.sort(key=lambda z: -z[0])
        res = []
        for n, c, l in sc[:3]:
            diff = [f"{nm} {l.get(k, '–')}(제안 {want[k]})" for k, nm in AX if k in want and l.get(k) != want[k]]
            res.append(f"{c} {ny[c].get('prdt_nm', '')} — 같은 라벨 {n}개 · 다른 라벨: {', '.join(diff) or '없음'}{' · 변화표에서 제외' if c in rem else ''}{' · 변화표 사양 변경' if c in mod else ''}")
        return res

    def perf(c):
        x = cy.get(c)
        if not x:
            return f"{c} — {SL}·전년 판매 자료 없음" + (" (27F RAW 품번)" if c in ny else "")
        f = lambda v: "–" if v is None else f"{v}%"
        return f"{c} {x.get('prdt_nm', '')} — 전체 {f(x.get('st'))} · 한국 {f(x.get('kor_st'))} · 중국 {f(x.get('chn_st'))} · 판매 {int(x.get('sale') or 0):,}pcs · {labtxt(lab(x))}"

    def mk(i):
        m = MI.get(i) or {}
        pr = m.get("price_cny") if str(i).startswith("cn:") else m.get("price")
        return f"{i} {m.get('src', '')} · {m.get('brand', '')} {m.get('name', '')} · {int(pr):,}{'위안' if str(i).startswith('cn:') else '원'}" if pr else f"{i} {m.get('src', '')} · {m.get('brand', '')} {m.get('name', '')}"

    for kind, arr in (("new", T.get("new") or []), ("hero", T.get("hero") or [])):
        out.append(f"## plan_top.{kind} ({'신규로 넣을 것' if kind == 'new' else '주력으로 밀 것'})")
        for i, x in enumerate(arr):
            txt = (x.get("why") or "")
            codes = list(dict.fromkeys((x.get("products") or []) + ([x["like"]] if x.get("like") else []) + CODE.findall(txt)))
            if kind == "hero":
                c = x.get("part_cd")
                stt = "사양 변경" if c in mod else ("제외 품번 — 주력에서 빼야 함" if c in rem else ("유지" if c in ny else "RAW에 없음 — 확인"))
                out.append(f"### hero[{i}] {c} {ny.get(c, {}).get('prdt_nm', '')} · 판정 제안: **{stt}**")
                out.append(f"- RAW 라벨: {labtxt(lab(ny.get(c)))}")
                if c in mod_how:
                    out.append(f"- 변화표 사양 변경 내용: {mod_how[c]}")
            else:
                name = x.get("name", "")
                raw_in = [c for c in codes if c in ny]
                hit_add = [z for z in add if z.get("name", "").split(" — ")[0] == name.split(" — ")[0] or (x.get("like") and z.get("like") == x.get("like"))]
                stt = "신규 추가" if hit_add else ("RAW 모델 — 유지 또는 사양 변경" if raw_in else "변화표에 없음 — RAW 모델인지 이름으로 확인")
                out.append(f"### new[{i}] {name} ({x.get('count', 1)}개) · 판정 제안: **{stt}**")
                _lb = (hit_add[0].get("labels") if hit_add else {}) or {}
                want = {k: v for k, v in (_lb if isinstance(_lb, dict) else {}).items() if k in dict(AX)}
                if not want:
                    lb = x.get("labels") or ""
                    for k, nm in AX:
                        m = re.search(rf"{nm} ([A-Za-z&'’ ]+?)(?: ·|$)", lb)
                        if m:
                            want[k] = m.group(1).strip()
                    if x.get("lifestyle"):
                        want["lifestyle"] = x["lifestyle"]
                out.append(f"- 제안 라벨: {labtxt(want) or x.get('labels', '')}")
                out.append("- 가까운 RAW 모델(라벨 겹침 순):")
                out += [f"  - {r}" for r in near(want)]
                nm_hits = [f"{c} {v.get('prdt_nm')}" for c, v in ny.items() if any(w and len(w) >= 3 and w in v.get("prdt_nm", "") for w in re.split(r"[ ·/]", re.sub(r"(여성|UNISEX|Semi|Over|Wide|\d+개)", "", name)))]
                if nm_hits:
                    out.append(f"- 이름이 겹치는 RAW 모델: {'; '.join(nm_hits[:6])}")
            if x.get("regions"):
                out.append(f"- 지역(기존 값): {x['regions']}")
            out.append(f"- 지금 글(why): {txt}")
            out.append("- 문장·품번에 나온 상품 실적:")
            out += [f"  - {perf(c)}" for c in codes] or ["  - 없음"]
            if x.get("cites"):
                out.append("- 시장 상품(cites):")
                out += [f"  - {mk(i)}" for i in x["cites"]]
            out.append("")
    print("\n".join(out))


if __name__ == "__main__":
    for s in sys.argv[1:]:
        main(s)

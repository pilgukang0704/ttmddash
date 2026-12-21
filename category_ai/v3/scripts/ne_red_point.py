"""새 판 원고(new/r79/override/analysis/<STEM>.json)의 시장 상황에 RED 문장을 넣는다(여러 번 돌려도 하나).

12/21 사용자: "RED에 MT 컨텐츠가 104개나 있는데 왜 안 뜨는거야?"
원인: 공식 페이지는 원고 문장이 인용(cites)한 시장 사진만 보여 준다. TS 원고에만 RED 문장(사람이 손으로 씀)이 있었고
      MT·HD·TR·PT 원고에는 없어서, 검수한 RED 사진(plan/market_media.json → red_trend.py → 팩 red.images)이 있어도 안 보였다.
숫자는 모두 팩 red.season / red.latest 에서 읽는다. TS 는 손으로 쓴 문장을 그대로 둔다(건너뜀).
순서: red_trend.py <STEM>(팩 갱신) → 이 스크립트 → build_site → ne_run_tail.sh
  NE_PACKS=new/r79/override/packs python -X utf8 scripts/ne_red_point.py MT_28S HD_28S TR_28S PT_28S
"""
import os as _os, sys as _sys; _sys.path.insert(0, _os.path.dirname(_os.path.abspath(__file__)))
from ne_season import SN as _SN   # 12/21 A2 시즌 매핑(scripts/ne_season.py)
import json
import os
import sys
from pathlib import Path

V3 = Path(__file__).resolve().parents[1]
PACKS = Path(os.environ["NE_PACKS"]) if os.environ.get("NE_PACKS") else V3 / "new/r79/override/packs"
IKO = {"DJ": "다운 점퍼", "DV": "다운 베스트", "PD": "패딩 점퍼", "FD": "플리스 점퍼", "MT": "맨투맨", "HD": "후드티", "TR": "트레이닝 집업", "PT": "트레이닝 팬츠", "SWT": "스웨터", "TO": "탑", "PQ": "카라 티셔츠", "DR": "데님 셔츠", "OP": "원피스", "WS": "우븐 셔츠", "RS": "반팔 맨투맨", "WP": "우븐 팬츠", "SM": "우븐 반바지", "SP": "니트 반바지", "DP": "데님 팬츠", "SK": "스커트", "DS": "데님 스커트", "WJ": "바람막이", "JP": "점퍼", "DK": "데님 재킷"}


def top(block, k):
    d = ((block or {}).get(k) or {}).get("dist") or {}
    if not d:
        return None, None, None
    items = list(d.items())
    return items[0][0], items[0][1], (items[1] if len(items) > 1 else None)


def md(day):
    return f"{int(day[5:7])}/{int(day[8:10])}"


def main():
    for stem in sys.argv[1:]:
        item = stem.split("_")[0]
        if _SN.it28 == "TS":
            print("skip TS (손으로 쓴 RED 문장 유지)")
            continue
        af = V3 / "new/r79/override/analysis" / f"{stem}.json"
        a = json.loads(af.read_text(encoding="utf-8"))
        red = json.loads((PACKS / f"{stem}.json").read_text(encoding="utf-8")).get("red") or {}
        s, lt = red.get("season"), red.get("latest")
        imgs = [im["id"] for im in red.get("images") or [] if im.get("img")]
        pts = [p for p in a["situation"]["points"] if p.get("source") != "RED"]
        if not s or not s.get("posts"):
            a["situation"]["points"] = pts
            af.write_text(json.dumps(a, ensure_ascii=False, indent=1), encoding="utf-8")
            print(stem, "RED 시즌 게시물 없음 — 문장 넣지 않음")
            continue
        ko = IKO.get(item, item)
        p0, p1 = s["period"]
        dz, dp, d2 = top(s, "design")
        fz, fp, _ = top(s, "fit")
        lz, lp, _ = top(s, "len")
        if item in ("DS", "SK"):   # 12/21 DS·SK: RED 기장 라벨은 상의 기준(엉덩이·허벅지·무릎)이라 스커트 기장 비중으로 쓰지 않음. 다른 품목은 그대로
            lz = None
        sent = [f"RED {_SN.sales} 시즌 창({md(p0)}~{md(p1)})의 {ko} 착장 게시물 {s['posts']}건 중 디자인 라벨이 {dz}인 게시물이 {dp:.1f}%였습니다."]
        if fz:
            sent.append(f"핏 라벨이 붙은 게시물 중 {fz}인 게시물이 {fp:.1f}%" + (f", 기장 라벨이 붙은 게시물 중 {lz}인 게시물이 {lp:.1f}%였습니다." if lz else "였습니다."))
        n_late = (lt or {}).get("posts") or 0
        sent.append(f"RED 자료는 2026년 8월부터 쌓였기 때문에 {_SN.sales} 시즌 창 게시물은 {s['posts']}건입니다."
                    + (f" 9월 이후 게시물 {n_late}건은 가을·겨울에 올라온 게시물이라 {_SN.plan} 판단에 쓰지 않습니다." if n_late else ""))
        nums = [dict(label=f"{dz}(RED 시즌 창 {md(p0)}~{md(p1)})", value=f"{dp:.1f}%", compare=(f"{d2[0]} {d2[1]:.1f}%" if d2 else ""))]
        ev = [dict(src="pack", ref="red.season.posts", value=s["posts"]), dict(src="pack", ref="red.season.authors", value=s.get("authors")),
              dict(src="pack", ref=f"red.season.design.dist.{dz}", value=dp)]
        if fz:
            nums.append(dict(label=f"{fz}(RED 시즌 창)", value=f"{fp:.1f}%", compare=""))
            ev.append(dict(src="pack", ref=f"red.season.fit.dist.{fz}", value=fp))
        if lz:
            nums.append(dict(label=f"{lz}(RED 시즌 창)", value=f"{lp:.1f}%", compare=""))
            ev.append(dict(src="pack", ref=f"red.season.len.dist.{lz}", value=lp))
        if n_late:
            ev.append(dict(src="pack", ref="red.latest.posts", value=n_late))
        title = f"RED {ko} 착장 게시물에는 {dz}" + (f"·{fz}" if fz else "") + " 라벨이 많았습니다"
        pts.append(dict(source="RED", title=title, text=" ".join(sent),
                        why=f"사진은 사람이 검수해 상품이 보이는 {_SN.sales} 시즌 착장 {len(imgs)}장만 보여 드립니다.",
                        numbers=nums, cites=imgs, evidence=ev))
        a["situation"]["points"] = pts
        af.write_text(json.dumps(a, ensure_ascii=False, indent=1), encoding="utf-8")
        print(stem, "RED 문장", s["posts"], "건 · 사진", len(imgs), "|", " ".join(sent)[:120])


if __name__ == "__main__":
    main()

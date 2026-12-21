"""12/21 FW·용품·기존 28S 페이지(analysis/<STEM>.json)의 시장 상황에 RED(샤오훙수) 문장을 넣는다(여러 번 돌려도 하나).

사용자 12/21: "스웨터에 왜 샤홍슈 데이터 없는거지" → 전체 점검 결과 RED 는 새 판 28S 12품목에만 있었다(ne_red_point.py).
이 스크립트는 같은 틀을 FW(26F 시즌 창)·용품(착용·든 사진)·기존 28S 페이지에 쓴다. 새 판 원고(new/r79/override)는 ne_red_point.py 가 맡는다.
숫자는 모두 팩 red.season / red.latest 에서 읽는다(red_trend.py 가 먼저). 사진은 plan/market_media.json 의 검수 사진만.
  python -X utf8 scripts/red_trend.py DJ && python -X utf8 scripts/red_point.py DJ
"""
import json
import sys
from pathlib import Path

V3 = Path(__file__).resolve().parents[1]


def top(block, k):
    d = ((block or {}).get(k) or {}).get("dist") or {}
    if not d:
        return None, None, None
    items = list(d.items())
    return items[0][0], items[0][1], (items[1] if len(items) > 1 else None)


FIT_RAW = {"슬림": "Slim", "레귤러": "Regular", "여유(세미오버+)": "Semi Over 이상"}   # 라벨값은 RAW 영어로(화면 규칙)
LEN_TXT = {"크롭(허리선)": "허리선까지 오는 Crop 기장", "숏(엉덩이)": "엉덩이를 덮는 기장", "미드(허벅지)": "허벅지까지 오는 기장", "롱(무릎+)": "무릎을 넘는 기장"}


def md(day):
    return f"{int(day[5:7])}/{int(day[8:10])}"


def main():
    for stem in sys.argv[1:]:
        af = V3 / "analysis" / f"{stem}.json"
        pk = json.loads((V3 / "packs" / f"{stem}.json").read_text(encoding="utf-8"))
        a = json.loads(af.read_text(encoding="utf-8"))
        meta = pk.get("meta") or {}
        red = pk.get("red") or {}
        s, lt = red.get("season"), red.get("latest")
        imgs = [im["id"] for im in red.get("images") or [] if im.get("img")]
        pts = [p for p in a["situation"]["points"] if p.get("source") != "RED"]
        if not s or not s.get("posts") or not imgs:
            a["situation"]["points"] = pts
            af.write_text(json.dumps(a, ensure_ascii=False, indent=1), encoding="utf-8")
            print(stem, "RED 시즌 게시물 또는 검수 사진 없음 — 문장 넣지 않음", (s or {}).get("posts"), len(imgs))
            continue
        acc = bool(meta.get("acc")) or stem.split("_")[0] not in {"DJ", "DV", "PD", "FD", "JP", "WJ", "DK", "HD", "MT", "RS", "SWT", "TS", "TO", "PQ", "WS", "DR", "TR", "OP", "PT", "WP", "SM", "SP", "DP", "SK", "DS"}
        ko = str(meta.get("item_name") or stem).split(" (")[0]
        if stem.split("_")[0] == "WJ":   # build_site NAME_FIX: 화면 이름은 '바람막이' → 같은 대상 같은 이름
            ko = "바람막이"
        sea = (meta.get("seasons") or {}).get("sales") or meta.get("cy") or ""
        nxt = (meta.get("seasons") or {}).get("plan") or meta.get("ny") or ""
        kind = "게시물" if acc else "착장 게시물"
        p0, p1 = s["period"]
        dz, dp, d2 = top(s, "design")
        fz, fp, _ = (None, None, None) if acc else top(s, "fit")
        # 기장 묶음(labels.len_ext)은 상의 기준이라 무릎 위(미니)도 '롱(무릎+)'으로 센다 → 하의·원피스에는 쓰지 않는다(12/21 SK 100% 확인)
        lz, lp, _ = (None, None, None) if acc or stem.split("_")[0] in {"SK", "DS", "SM", "SP", "WP", "PT", "DP", "OP"} else top(s, "len")
        fr = FIT_RAW.get(fz, fz) if fz else None
        lt_ = LEN_TXT.get(lz, lz) if lz else None
        sent = [f"RED {sea} 시즌 창({md(p0)}~{md(p1)})의 {ko} {kind} {s['posts']}건" + (f"의 디자인 라벨은 모두 {dz}입니다." if dp >= 99.95 else f" 중 디자인 라벨이 {dz}인 게시물이 {dp:.1f}%로 가장 많았습니다.")]
        if fr:
            sent.append(f"핏은 {fr} 비율이 {fp:.1f}%" + (f", 기장은 {lt_} 비율이 {lp:.1f}%로 가장 높았습니다." if lt_ else "로 가장 높았습니다."))
        cz, cp_, _ = top(s, "color") if acc else (None, None, None)   # 용품은 핏·기장 대신 색(근거 숫자 2개 이상)
        if cz:
            sent.append(f"색은 {cz} 비율이 {cp_:.1f}%로 가장 높았습니다.")
        n_late = (lt or {}).get("posts") or 0
        if sea.endswith("S"):
            sent.append("RED 자료는 2026년 8월부터 쌓였기 때문에 시즌 끝 한 달치만 있습니다."
                        + (f" 9월 이후 게시물은 가을·겨울에 올라온 게시물이라 {nxt} 판단에 쓰지 않습니다." if n_late else ""))
        else:
            sent.append(f"{sea} 시즌이 끝나지 않아 지금까지 올라온 게시물만 셉니다.")
        if s["posts"] < 20:
            sent.append(f"게시물이 {s['posts']}건뿐이라 구성 방향을 정하는 근거로 쓰지 않고 참고로만 봅니다.")
        nums = [dict(label=f"{dz}(RED 시즌 창 {md(p0)}~{md(p1)})", value=f"{dp:.1f}%", compare=(f"{d2[0]} {d2[1]:.1f}%" if d2 else ""))]
        ev = [dict(src="pack", ref="red.season.posts", value=s["posts"]), dict(src="pack", ref="red.season.authors", value=s.get("authors")),
              dict(src="pack", ref=f"red.season.design.dist.{dz}", value=dp)]
        if d2:
            ev.append(dict(src="pack", ref=f"red.season.design.dist.{d2[0]}", value=d2[1]))
        if cz:
            nums.append(dict(label=f"색 {cz}(RED 시즌 창)", value=f"{cp_:.1f}%", compare=""))
            ev.append(dict(src="pack", ref=f"red.season.color.dist.{cz}", value=cp_))
        if fz:
            nums.append(dict(label=f"핏 {fr}(RED 시즌 창)", value=f"{fp:.1f}%", compare=""))
            ev.append(dict(src="pack", ref=f"red.season.fit.dist.{fz}", value=fp))
        if lz:
            nums.append(dict(label=f"{lt_}(RED 시즌 창)", value=f"{lp:.1f}%", compare=""))
            ev.append(dict(src="pack", ref=f"red.season.len.dist.{lz}", value=lp))
        if n_late and sea.endswith("S"):
            ev.append(dict(src="pack", ref="red.latest.posts", value=n_late))
        title = f"RED {ko} {kind}에는 {dz}" + (f"·{fr}" if fr else "") + " 라벨이 가장 많았습니다"
        pt = dict(source="RED", title=title, text=" ".join(sent),
                  why=f"사진은 사람이 검수해 상품이 보이는 {sea} 시즌 {kind}만 골라 보여 드립니다.",
                  numbers=nums, cites=imgs, evidence=ev)
        # 맨 뒤에 붙인다: layout 의 market 칸이 근거를 번호(i)로 찾으므로 중간에 넣으면 번호가 밀린다. 화면은 출처 순서(SNS 다음 RED)로 다시 정렬한다.
        if any(p.get("source") == "RED" for p in a["situation"]["points"][:-1]):
            raise SystemExit(f"{stem}: RED 근거가 맨 뒤가 아님 — 번호가 밀릴 수 있어 멈춤")
        pts.append(pt)
        a["situation"]["points"] = pts
        af.write_text(json.dumps(a, ensure_ascii=False, indent=1), encoding="utf-8")
        print(stem, "RED 문장", s["posts"], "건 · 사진", len(imgs), "|", " ".join(sent)[:160])


if __name__ == "__main__":
    main()

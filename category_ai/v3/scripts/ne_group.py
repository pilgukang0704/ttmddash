"""12/22 용품 그룹 개요 4페이지(GRP_*) 새 판 — 하위 품목 새 판 결과만 모아 보여 준다.

입력(읽기만)
  review/new/<STEM>_calc.json            물량(alloc.total = 품목 페이지 물량 · alloc.region_F = 지역 물량 계산값 · alloc.stor_cy = 판매 시즌 입고)
  new/r79/override/analysis/<STEM>.json  모델 수(plan_top.category: 기준 · 제안 · 시장 추가, 지역별 제안 모델 수)
  analysis/new/<STEM>.json               핵심 결론 한 줄(headline 첫 줄) · 판정 수(counts)
  review/new/<STEM>_fulltext.txt         품목 페이지 PART 05 결정(질문 · AI 제안) — 게시 화면에서 뽑은 글
  history/GRP_<G>.html.bak_1222_grp      화면 껍데기(사이드바 · 공용 CSS · 스크립트). <main> 만 바꾼다
출력  site_round/GRP_<G>.html  (하위 품목 페이지는 건드리지 않는다)
새로 분석하지 않는다. 합계는 하위 값의 단순 합, 비율은 합계끼리 나눈 값.
  python -X utf8 scripts/ne_group.py [GRP_HEADWEAR ...]
"""
import html
import json
import os
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
E = html.escape
GROUPS = {
    "GRP_HEADWEAR": ("모자", "HEADWEAR", "Headwear", ["UBC_28S", "SBC_28S", "HAT_28S", "UBC", "SBC", "BNE"]),
    "GRP_SHOES": ("신발", "SHOES", "Shoes", ["LNR_28S", "SNK_28S", "RUN_28S", "SMS_28S", "CHK_28S", "LNR", "SNK"]),
    "GRP_BAG": ("가방", "BAG", "Bag", ["CRB_28S", "HOB_28S", "TOB_28S", "CRB", "HOB", "TOB", "BGX"]),
    "GRP_ETC_ACC": ("기타 ACC", "ACC ETC", "Etc Acc", ["SOX_28S", "POU_28S", "ETC_28S", "SOX", "ETC"]),
}
RG = (("KOR", "한국"), ("CHN", "중국"), ("SEA", "동남아 등"))


def J(p):
    return json.loads((ROOT / p).read_text(encoding="utf-8"))


def side_names(shell):
    """사이드바의 한글 이름(기존 사이트 표기) — 28S 와 FW 스템이 따로 있다."""
    return {m.group(1): m.group(2) for m in re.finditer(r'<a class="sitm[^"]*" href="([A-Z_0-9]+)\.html"><b>[^<]*</b><small>([^<]*)</small>', shell)}


def season(stem):
    if stem.endswith("_28S"):
        return dict(key="SS", plan="28S", base="27S 발주", sales="26S")
    return dict(key="FW", plan="27FW", base="27F RAW", sales="26F")


def decisions(stem):
    t = (ROOT / f"review/new/{stem}_fulltext.txt").read_text(encoding="utf-8")
    q = {m.group(1): m.group(2).strip() for m in re.finditer(r"^결정 (\d+)\. (.+)$", t, re.M)}
    p = {m.group(1): m.group(2).strip() for m in re.finditer(r"^결정 (\d+) 미선택 — AI 제안: (.+)$", t, re.M)}
    if not q or set(q) != set(p):
        raise SystemExit(f"{stem}: PART 05 결정 글을 읽지 못함(질문 {len(q)} · 제안 {len(p)})")
    return [dict(n=int(k), q=q[k], rec=p[k]) for k in sorted(q, key=int)]


def dkind(q):
    if "리드타임" in q:
        return "리드타임"
    if "다시 넣" in q or "업그레이드" in q or "이어서 구성" in q:
        return "다시 넣기·업그레이드"
    if "컬러" in q:
        return "컬러"
    if "시험" in q or "시장" in q:
        return "시장 추가 시험"
    return "사양·자료 확인"


# 품목 헤드라인을 그룹 화면에 옮길 때 문장 명확성 검사(clarity_check)에 걸리는 말만 고친다(뜻·숫자는 그대로). 품목 페이지는 고치지 않는다.
QUOTE_FIX = {"같은 칸 판매 이력이 없는 새 칸 모델": "같은 라벨 조합의 판매 이력이 없는 모델"}


def quote_fix(s):
    for a, b in QUOTE_FIX.items():
        s = s.replace(a, b)
    return s


def load(stem, names):
    c = J(f"review/new/{stem}_calc.json")
    o = J(f"new/r79/override/analysis/{stem}.json")
    a = J(f"analysis/new/{stem}.json")
    al = c["plan"]["acc"]["alloc"]
    pc = o["plan_top"]["category"]
    tot = {k: int(al["total"][k]) for k in ("KOR", "CHN", "SEA", "total")}
    sto = {k: int(round(al["stor_cy"][k] or 0)) for k in ("KOR", "CHN", "SEA", "total")}
    # 품목 페이지 숫자와 같은지 확인(다르면 멈춘다)
    assert pc["volume_to"] == tot["total"], (stem, "물량 합계가 품목 페이지와 다름")
    assert int(round(pc["volume_base"])) == sto["total"], (stem, "판매 시즌 입고가 품목 페이지와 다름")
    assert sum(tot[k] for k in ("KOR", "CHN", "SEA")) == tot["total"], (stem, "지역 합 ≠ 합계")
    F = {k: int((al.get("region_F") or {}).get(k, {}).get("F") or 0) for k in ("KOR", "CHN", "SEA")}
    return dict(stem=stem, name=names[stem], se=season(stem), as_of=o.get("as_of") or a.get("as_of"),
                mb=int(pc["models_base"]), mt=int(pc["models_to"]), add=int(pc.get("models_vs_base") or 0),
                mk=int(pc["regions"]["KOR"].get("models_to") or 0), mc=int(pc["regions"]["CHN"].get("models_to") or 0),
                cut=int(a["counts"].get("cut") or 0), up=int(a["counts"].get("up") or 0),
                tot=tot, sto=sto, vs=al.get("vs_stor_pct") or {}, F=F, lead=c["plan"]["acc"].get("lead_weeks"),
                head=quote_fix(a["headline"]["text"].split("\n")[0].strip()), dec=decisions(stem),
                lead_tba=bool(re.search(r"리드타임은 아직 정해지지 않아|리드타임이 정해질 때까지", (ROOT / f"review/new/{stem}_fulltext.txt").read_text(encoding="utf-8"))))


def pct(v, s):
    return None if not s else round((v / s - 1) * 100, 1)


def fp(p):
    return '<span class="na">–</span>' if p is None else f'<span class="{"up" if p > 0 else "dn" if p < 0 else ""}">{p:+.1f}%</span>'


def more_less(p):
    return f"{abs(p):.1f}% {'적습니다' if p < 0 else '많습니다'}." if p else "같습니다."


def iga(w):
    """이/가 — 마지막 글자 받침 기준(영문은 읽는 소리: L·M·N·R 로 끝나면 받침)"""
    c = w.strip()[-1]
    if "가" <= c <= "힣":
        return w + ("이" if (ord(c) - 0xAC00) % 28 else "가")
    return w + ("이" if c.upper() in "LMNR" else "가")


def sums(rows):
    s = dict(mb=0, mt=0, add=0, mk=0, mc=0, cut=0, up=0, tot={k: 0 for k in ("KOR", "CHN", "SEA", "total")}, sto={k: 0 for k in ("KOR", "CHN", "SEA", "total")}, F={k: 0 for k in ("KOR", "CHN", "SEA")}, dec=0)
    for r in rows:
        for k in ("mb", "mt", "add", "mk", "mc", "cut", "up"):
            s[k] += r[k]
        for k in s["tot"]:
            s["tot"][k] += r["tot"][k]
            s["sto"][k] += r["sto"][k]
        for k in s["F"]:
            s["F"][k] += r["F"][k]
        s["dec"] += len(r["dec"])
    s["vs"] = {k: pct(s["tot"][k], s["sto"][k]) for k in s["tot"]}
    return s


# 12/25 R118 사용자 결정: SMS_28S Street 중국(3ASDJS173) 1,676 → 1,400pcs. 지역 계산값은 그대로라 276pcs 차이가 남는다
HAND = {("SMS_28S", "CHN", -276): "28S 썸머 슈즈 중국은 Street 모델 1개의 물량을 계산값 1,676pcs 대신 1,400pcs로 정했기 때문에, 모델 배분 합이 계산값보다 276pcs 적습니다."}


def build(gstem):
    gko, gside, gen, stems = GROUPS[gstem]
    shell = (ROOT / f"history/{gstem}.html.bak_1222_grp").read_text(encoding="utf-8")
    names = side_names(shell)
    rows = [load(s, names) for s in stems]
    ss = [r for r in rows if r["se"]["key"] == "SS"]
    fw = [r for r in rows if r["se"]["key"] == "FW"]
    S, W, A = sums(ss), sums(fw), sums(rows)
    n_dec = A["dec"]
    kinds = {}
    for r in rows:
        for d in r["dec"]:
            kinds[dkind(d["q"])] = kinds.get(dkind(d["q"]), 0) + 1
    as_ss = sorted({r["as_of"] for r in ss})
    as_fw = sorted({r["as_of"] for r in fw})

    # ---------- 헤드라인(근거 때문에 결론) · 인사이트 ----------
    cut_all = A["cut"]
    head = (f"{gko} 하위 {len(rows)}페이지 모두에서 제외 후보가 {cut_all}개로 계산됐기 때문에, {gko} 그룹은 28S에 27S 발주 모델 {S['mb']}개와 "
            f"27FW에 27F RAW 모델 {W['mb']}개를 모두 유지하고, 시장 추가 모델 {A['add']}개는 시험 물량으로 따로 더합니다.") if cut_all == 0 else (
            f"{gko} 하위 {len(rows)}페이지에서 제외 후보가 {cut_all}개 나왔기 때문에, {gko} 그룹은 제외 후보를 품목 페이지에서 확인합니다.")
    lines = [
        ("구성", f"28S 모델 수는 27S 발주 {S['mb']}개에서 {S['mt']}개로, 27FW 모델 수는 27F RAW {W['mb']}개에서 {W['mt']}개로 바뀝니다. 늘어난 모델은 모두 시장 추가 모델입니다."),
        ("결정", f"품목 페이지 PART 05에서 아직 고르지 않은 결정이 {n_dec}건 있습니다. 위 모델 수와 물량은 이 결정을 고르기 전 계산값입니다."),
    ]
    assert S["mt"] - S["mb"] == S["add"] and W["mt"] - W["mb"] == W["add"], "모델 증감 ≠ 시장 추가"
    ins = []
    for blk, se, sl in ((ss, S, "26S"), (fw, W, "26F")):
        if not blk:
            continue
        pl = blk[0]["se"]["plan"]
        t = f"{pl} {gko} 물량 합계 {se['tot']['total']:,}pcs는 {sl} 시즌 전체 입고 {se['sto']['total']:,}pcs보다 {more_less(se['vs']['total'])}"
        vs = [(r["vs"].get("total"), r["name"]) for r in blk if r["vs"].get("total") is not None]
        if len(vs) >= 2:
            lo, hi = min(vs), max(vs)
            t += f" 입고 대비 증감은 {iga(lo[1])} {lo[0]:+.1f}%로 가장 낮고, {iga(hi[1])} {hi[0]:+.1f}%로 가장 높습니다."
        ins.append(t)
    ups = sorted([(r["up"], r["se"]["plan"] + " " + r["name"]) for r in rows if r["up"]], reverse=True)
    if ups:
        ins.append(f"호조 칸에 든 확대 후보 모델은 {gko} 전체 {A['up']}개이고, 가장 많은 품목은 {ups[0][1]}({ups[0][0]}개)입니다. 확대 후보 물량은 품목 페이지 계산식에 이미 들어 있습니다.")
    else:
        ins.append(f"{gko} 하위 페이지에는 호조 칸에 든 확대 후보 모델이 없습니다.")
    ins.append("PART 05 결정은 " + ", ".join(f"{k} {v}건" for k, v in sorted(kinds.items(), key=lambda x: -x[1])) + "입니다. 결정마다 고를 곳은 아래 PART 03에서 품목 페이지로 바로 갑니다.")
    lead_tba = [r for r in rows if r["lead_tba"]]
    if lead_tba:
        ins.append(f"{', '.join(r['se']['plan'] + ' ' + r['name'] for r in lead_tba)}의 리드타임은 아직 정해지지 않아, 품목 페이지는 {lead_tba[0]['lead']}주로 가정해 물량을 계산했습니다.")

    # R109: 품목별 다음 시즌 방향 — 품목 페이지 핵심 인사이트 첫 줄("…때문에, <방향>")의 방향 부분을 그대로 가져온다
    dirs = []
    for r in rows:
        hd = J(f"new/r79/{r['stem']}_insight.json")["head"]
        if "때문에, " not in hd:
            raise SystemExit(f"{gstem}: {r['stem']} 첫 줄에 '때문에, '가 없음")
        a_, b_ = hd.split("때문에, ", 1)
        dirs.append((r, (a_.strip() + " 때문에,", b_.strip())))

    # ---------- 화면 ----------
    def link(r, anchor="", label=None):
        return f'<a href="{E(r["stem"])}.html{anchor}">{E(label or r["name"])} ↗</a>'

    def season_rows(blk, se, label):
        if not blk:
            return ""
        out = []
        for r in blk:
            out.append(f'<tr><td class="nm"><a href="{E(r["stem"])}.html">{E(r["name"])}</a><small>{E(r["se"]["plan"])}</small></td>'
                       f'<td>{r["mb"]}</td><td>{r["mb"] - r["cut"]}</td><td>{r["cut"]}</td><td>{r["up"]}</td><td>{r["add"]}</td><td><b>{r["mt"]}</b></td><td>{r["mk"]} · {r["mc"]}</td>'
                       + "".join(f'<td class="{"sep" if k == "KOR" else ""}">{r["tot"][k]:,}</td>' for k, _ in RG)
                       + f'<td><b>{r["tot"]["total"]:,}</b></td><td class="sep">{r["sto"]["total"]:,}</td><td>{fp(r["vs"].get("total"))}</td></tr>')
        out.append(f'<tr class="tot"><td class="nm">{E(label)} 합계<small>{len(blk)}페이지</small></td><td>{se["mb"]}</td><td>{se["mb"] - se["cut"]}</td><td>{se["cut"]}</td><td>{se["up"]}</td><td>{se["add"]}</td><td>{se["mt"]}</td><td>{se["mk"]} · {se["mc"]}</td>'
                   + "".join(f'<td class="{"sep" if k == "KOR" else ""}">{se["tot"][k]:,}</td>' for k, _ in RG)
                   + f'<td>{se["tot"]["total"]:,}</td><td class="sep">{se["sto"]["total"]:,}</td><td>{fp(se["vs"]["total"])}</td></tr>')
        return "".join(out)

    head_tr = ('<tr><th rowspan="2">품목</th><th colspan="7">모델 수</th><th class="sep" colspan="4">물량(pcs) — 품목 페이지 계산식</th><th class="sep" colspan="2">판매 시즌 입고 대비</th></tr>'
               '<tr><th>기준<small>27S 발주 · 27F RAW</small></th><th>유지</th><th>제외</th><th>확대 후보<small>유지 안에 포함</small></th><th>시장 추가</th><th>제안</th><th>한국 · 중국<small>제안 모델 수</small></th>'
               '<th class="sep">한국</th><th>중국</th><th>동남아 등</th><th>합계</th><th class="sep">시즌 전체 입고<small>28S=26S · 27FW=26F</small></th><th>증감</th></tr>')
    tbl = (f'<div class="gx-tw"><table class="gx-t"><thead>{head_tr}</thead><tbody>'
           f'<tr><td colspan="14" class="ng-sg">28S — 26S 판매 · 27S 발주(결과) → 28S 가이드</td></tr>{season_rows(ss, S, "28S")}'
           f'<tr><td colspan="14" class="ng-sg">27FW — 26F 판매 · 27F RAW → 27FW 제안</td></tr>{season_rows(fw, W, "27FW")}'
           f'<tr class="tot ng-all"><td class="nm">두 시즌 합계<small>{len(rows)}페이지</small></td><td>{A["mb"]}</td><td>{A["mb"] - A["cut"]}</td><td>{A["cut"]}</td><td>{A["up"]}</td><td>{A["add"]}</td><td>{A["mt"]}</td><td>{A["mk"]} · {A["mc"]}</td>'
           + "".join(f'<td class="{"sep" if k == "KOR" else ""}">{A["tot"][k]:,}</td>' for k, _ in RG)
           + f'<td>{A["tot"]["total"]:,}</td><td class="sep">{A["sto"]["total"]:,}</td><td>{fp(A["vs"]["total"])}</td></tr></tbody></table></div>')
    reg = "".join(f'<tr><td class="nm">{lab}</td>' + "".join(f'<td class="{"sep" if i == 0 else ""}">{se["tot"][k]:,}</td><td>{se["sto"][k]:,}</td><td>{fp(se["vs"][k])}</td>' for i, se in enumerate((S, W))) + "</tr>" for k, lab in RG)
    reg_tbl = ('<div class="gx-tw"><table class="gx-t"><thead><tr><th rowspan="2">지역</th><th class="sep" colspan="3">28S</th><th class="sep" colspan="3">27FW</th></tr>'
               '<tr><th class="sep">물량</th><th>26S 시즌 전체 입고</th><th>증감</th><th class="sep">물량</th><th>26F 시즌 전체 입고</th><th>증감</th></tr></thead>'
               f'<tbody>{reg}</tbody></table></div>')
    p1 = (tbl + '<p class="gx-lg">유지 = 기준 모델 − 제외 후보. 확대 후보는 유지 모델 가운데 호조 칸에 든 모델 수입니다. 제안 = 유지 + 시장 추가. 시장 추가 모델의 시험 물량은 물량 합계에 넣지 않았습니다. '
          '합계 줄은 위 품목 줄을 더한 값이고, 증감은 물량 합계를 시즌 전체 입고 합계로 나눈 값입니다.</p>'
          f'<h3 class="gx-h3">지역별 물량 합계 — 판매 시즌 입고 대비</h3>{reg_tbl}')

    cards = []
    for r in rows:
        cards.append(f'<div class="gx-card"><h3>{E(r["name"])}<small>{E(r["se"]["plan"])} · {E(r["se"]["sales"])} 판매 → {E(r["se"]["base"])}</small></h3>'
                     f'<p>{E(r["head"])}</p>'
                     f'<q>모델 {E(r["se"]["base"])} {r["mb"]}개 → {E(r["se"]["plan"])} {r["mt"]}개(유지 {r["mb"] - r["cut"]}개 · 시장 추가 {r["add"]}개) · 물량 {r["tot"]["total"]:,}pcs({E(r["se"]["sales"])} 시즌 전체 입고 대비 {r["vs"].get("total") if r["vs"].get("total") is not None else 0:+.1f}%)</q>'
                     f'<div class="gx-lk">{link(r, "", "품목 페이지")}{link(r, "#c7", "PART 05 결정 " + str(len(r["dec"])) + "건")}</div></div>')
    p2 = f'<div class="gx-cards">{"".join(cards)}</div>'

    dec_html = []
    for r in rows:
        li = "".join(f'<tr><td>결정 {d["n"]}</td><td class="wr">{E(d["q"])}</td><td class="wr">{E(d["rec"])}</td><td>{E(dkind(d["q"]))}</td></tr>' for d in r["dec"])
        dec_html.append(f'<details class="fold" open><summary><span>{E(r["se"]["plan"])}</span>{E(r["name"])} · 결정 {len(r["dec"])}건</summary>'
                        f'<div class="gx-tw" style="box-shadow:none"><table class="gx-t"><thead><tr><th>번호</th><th style="text-align:left">결정할 것</th><th style="text-align:left">AI 제안</th><th>종류</th></tr></thead><tbody>{li}</tbody></table></div>'
                        f'<div class="gx-lk" style="margin:6px 0 4px">{link(r, "#c7", "품목 페이지에서 고르기")}</div></details>')
    kind_line = ", ".join(f"{k} {v}건" for k, v in sorted(kinds.items(), key=lambda x: -x[1]))
    p3 = (f'<p class="ng-p">{E(gko)} 하위 {len(rows)}페이지에 고르기 전인 결정이 모두 {n_dec}건 있습니다({E(kind_line)}). 결정은 품목 페이지에서 고릅니다. 품목 페이지 PART 05의 선택 조합 결과는 고르지 않은 결정을 AI 제안으로 계산한 값이라, 이 페이지의 결정 전 합계와 다를 수 있습니다.</p>'
          + "".join(dec_html))

    # 부록: 지역 물량 계산값 vs 모델 배분 합
    fr, zero, big, cap, hand = [], [], [], [], []
    for r in rows:
        cells = ""
        for k, lab in RG:
            d = r["tot"][k] - r["F"][k]
            if r["tot"][k] == 0 and r["F"][k] > 0:
                zero.append(f"{r['se']['plan']} {r['name']} {lab}({r['F'][k]:,}pcs)")
            elif d < -3 and r["stem"].endswith("_28S") and os.environ.get("NE_ACC_ORDERCAP") == "1":   # 12/27 R120: 발주 상한 스위치를 켠 계산에서만 배분 합이 작은 것을 허용한다. 꺼져 있으면 아래 줄에서 멈춘다
                cap.append(f"{r['se']['plan']} {r['name']} {lab}")
            elif (r["stem"], k, d) in HAND:   # 사용자 결정으로 손으로 넣은 물량(차이가 이 값과 똑같을 때만)
                hand.append(HAND[r["stem"], k, d])
            elif abs(d) > 3:
                big.append(f"{r['stem']} {k} {d}")
            cells += f'<td class="{"sep" if k == "KOR" else ""}">{r["F"][k]:,}</td><td>{r["tot"][k]:,}</td><td>{d:+,}</td>'
        fr.append(f'<tr><td class="nm">{E(r["name"])}<small>{E(r["se"]["plan"])}</small></td>{cells}</tr>')
    if big:
        raise SystemExit(f"{gstem}: 지역 물량 계산값과 모델 배분 합 차이가 3pcs보다 큼 {big}")
    f_note = "차이 1~3pcs는 모델마다 물량을 반올림해 생긴 차이입니다."
    if zero:
        f_note += f" {', '.join(zero)}은 기준 발주에 그 지역 모델이 없어 모델 배분 합이 0pcs이고, 계산값은 품목 페이지 PART 05의 다시 넣기 결정을 고를 때 쓰는 물량입니다."
    if hand:
        f_note += " " + " ".join(hand)
    if cap:
        f_note += f" {', '.join(cap)}에서는 같은 칸 판매 이력이 없는 모델의 물량을 27S 발주까지만 두고 남는 물량을 다른 모델에 옮기지 않아, 모델 배분 합이 계산값보다 작습니다."
    f_tbl = ('<div class="gx-tw" style="box-shadow:none"><table class="gx-t"><thead><tr><th rowspan="2">품목</th>' + "".join(f'<th class="sep" colspan="3">{lab}</th>' for _, lab in RG) + "</tr><tr>"
             + "".join('<th class="sep">지역 물량 계산값</th><th>모델 배분 합</th><th>차이</th>' for _ in RG) + f'</tr></thead><tbody>{"".join(fr)}</tbody></table></div><p class="gx-lg">{E(f_note)}</p>')
    rule = ("지역 물량(용품 물량 규칙 v3) = 품목 기간 판매 예상 + 리드타임 주수 × 품목 시즌 말 4주 평균 판매 − 다음 시즌에 이어지는 같은 품번의 지금 재고 + 호조 칸 품절 손실. "
            "이 물량을 칸 계산값과 품목 모델당 평균 물량의 비중으로 모델에 나눕니다. 시장 추가 모델의 시험 물량은 이 합계 밖에 둡니다.")
    leads = sorted({(r["lead"], r["name"]) for r in rows})
    lead_line = " · ".join(f"{n} {w}주" for w, n in leads)

    css = ("<style id=neGrpCss>"
           "#neIns{margin:0 0 16px;padding:18px 22px;border:1px solid #d6e0f5;border-left:5px solid #234896;border-radius:14px;background:#f7f9ff}"
           "#neIns .k{font-size:12px;font-weight:800;letter-spacing:.06em;color:#234896;margin-bottom:6px}"
           "#neIns .h{font-size:18px;font-weight:800;line-height:1.5;color:#111827;margin:0 0 10px;word-break:keep-all}"
           "#neIns ul{margin:0;padding-left:18px}#neIns li{font-size:14.5px;line-height:1.7;color:#1f2937;margin:4px 0;word-break:keep-all}"
           "#neIns .ng-dk{font-size:12.5px;font-weight:800;color:#234896;margin:12px 0 4px}#neIns ul.ng-dir{list-style:none;padding:0;margin:0 0 10px}"
           "#neIns ul.ng-dir li{display:grid;grid-template-columns:150px 1fr;gap:10px;padding:7px 0;border-top:1px solid #e3e9fb;margin:0}#neIns ul.ng-dir a{color:#51607c;font-weight:700;text-decoration:none;font-size:13.5px}"
           "#neIns ul.ng-dir span{font-size:14.5px;line-height:1.65;word-break:keep-all}#neIns ul.ng-dir i{font-style:normal;color:#4e5968}#neIns ul.ng-dir b{font-weight:800;color:#111827}@media(max-width:640px){#neIns ul.ng-dir li{grid-template-columns:1fr;gap:2px}}"
           ".ng-sum{display:grid;grid-template-columns:repeat(auto-fit,minmax(190px,1fr));gap:10px;margin:0 0 14px}"
           ".ng-sum div{background:#fff;border-radius:14px;box-shadow:0 1px 2px rgba(0,0,0,.05);padding:12px 14px}.ng-sum b{display:block;font-size:12px;color:#51607c;font-weight:700}"
           ".ng-sum strong{display:block;font-size:22px;color:#192649;margin:2px 0}.ng-sum small{font-size:12.5px;color:#4e5968;line-height:1.5;display:block}"
           ".ng-lines{margin:0 0 6px;padding:0;list-style:none}.ng-lines li{background:#fff;border-radius:12px;padding:9px 14px;margin:0 0 6px;font-size:14.5px;line-height:1.65}"
           ".ng-lines li b{color:#234896;margin-right:6px}.ng-sg{text-align:left!important;font-weight:800;background:#eef2ff;color:#1d2a5b}"
           ".gx-t tr.ng-all td{background:#e3e9fb}.ng-p{font-size:14.5px;line-height:1.7;margin:0 0 10px}.ng-src{font-size:12.5px;color:#6b6660;line-height:1.6;margin:10px 0 0}"
           ".gx-t td.nm a{color:#1d2a5b;text-decoration:none}.gx-t td.nm a:hover{text-decoration:underline}"
           "</style>")
    ins_data = {"label": f"{gko} 그룹 핵심 인사이트", "head": head, "items": ins, "dirs": [{"stem": r["stem"], "why": d[0], "t": d[1]} for r, d in dirs]}
    ins_js = "<script id=neInsJs type=\"application/json\">" + json.dumps(ins_data, ensure_ascii=False).replace("</", "<\\/") + "</script>"
    as_line = f"기준 28S {' · '.join(as_ss)} · 27FW {' · '.join(as_fw)}"
    main = f"""<main>
<nav class="cnav" aria-label="바로가기"><a class="ch" href="#top">결론</a><a class="ch" href="#c1">1 모델 수·물량</a><a class="ch" href="#c2">2 품목별 결론</a><a class="ch" href="#c3">3 결정 대기</a><a class="ch" href="#apx">부록</a></nav>
<div class="mt mtr">하위 품목 새 판 {len(rows)}페이지의 계산 결과 모음 · {E(as_line)} · 그룹 개요</div>
<div class="rhead"><div class="bc">ACC / {E(gside)} / 그룹 개요 · 28S(26S 판매 → 27S 발주) · 27FW(26F 판매 → 27F RAW)</div>
<h1><span class="cd">[GRP]</span> {E(gen)}<small>{E(gko)} 그룹 개요</small></h1></div>
<section class="rsec" id="top" style="margin-top:0"><div class="sh"><span class="n">STRATEGY</span><h2 class="sx">28S · 27FW</h2></div>
<div id="neIns"><div class="k">{E(ins_data["label"])}</div><p class="h">{E(head)}</p><div class="ng-dk">품목별 다음 시즌 방향</div><ul class="ng-dir">{"".join(f'<li><a href="{E(r["stem"])}.html">{E(r["se"]["plan"])} {E(r["name"])}</a><span><i>{E(d[0])}</i> <b>{E(d[1])}</b></span></li>' for r, d in dirs)}</ul><details class="fold"><summary><span>물량</span>물량 합계와 결정 대기 요약</summary><ul>{"".join(f"<li>{E(x)}</li>" for x in ins)}</ul></details></div>
<div class="ng-sum">
<div><b>28S 모델 수</b><strong>{S["mb"]} → {S["mt"]}개</strong><small>27S 발주 {S["mb"]}개 유지 · 시장 추가 {S["add"]}개</small></div>
<div><b>28S 물량</b><strong>{S["tot"]["total"]:,}pcs</strong><small>26S 시즌 전체 입고 {S["sto"]["total"]:,}pcs 대비 {S["vs"]["total"]:+.1f}%</small></div>
<div><b>27FW 모델 수</b><strong>{W["mb"]} → {W["mt"]}개</strong><small>27F RAW {W["mb"]}개 유지 · 시장 추가 {W["add"]}개</small></div>
<div><b>27FW 물량</b><strong>{W["tot"]["total"]:,}pcs</strong><small>26F 시즌 전체 입고 {W["sto"]["total"]:,}pcs 대비 {W["vs"]["total"]:+.1f}%</small></div>
<div><b>결정 대기</b><strong>{n_dec}건</strong><small>품목 페이지 PART 05에서 고르기 전</small></div>
</div>
<ul class="ng-lines">{"".join(f"<li><b>{E(k)}</b>{E(v)}</li>" for k, v in lines)}</ul>
<details class="fold"><summary><span>근거</span>숫자를 가져온 곳</summary><p class="ng-src">모델 수와 물량은 하위 품목 페이지 {len(rows)}개의 새 판 계산 결과를 그대로 더했습니다. 이 페이지에서 새로 분석한 숫자는 없습니다. 품목마다의 계산식과 판정 근거는 품목 페이지 PART 04에 있습니다.</p></details>
</section>
<section class="rsec part" id="c1"><div class="ph"><span class="pn">PART 01</span><h2>품목별 모델 수와 물량</h2><p class="pq">{E(gko)} 품목마다 모델을 몇 개 두고, 물량은 판매 시즌 입고보다 얼마나 다른가</p></div>{p1}</section>
<section class="rsec part" id="c2"><div class="ph"><span class="pn">PART 02</span><h2>품목별 핵심 결론</h2><p class="pq">품목 페이지 맨 위 결론 한 줄 · 세부 구성과 근거는 품목 페이지에서</p></div>{p2}</section>
<section class="rsec part" id="c3"><div class="ph"><span class="pn">PART 03</span><h2>사용자 결정 대기</h2><p class="pq">품목 페이지 PART 05에서 아직 고르지 않은 결정 · AI 제안은 고르기 전 기본값</p></div>{p3}</section>
<section class="rsec apx" id="apx"><div class="sh"><span class="n">APPENDIX</span><h2>계산 규칙 · 지역 물량 대조 · 출처</h2></div>
<ul class="gx-txt"><li>{E(rule)}</li><li>리드타임(목표 재고 주수): {E(lead_line)}.</li></ul>
<details class="fold" open><summary><span>대조</span>지역 물량 계산값과 모델 배분 합</summary>{f_tbl}</details>
<p class="note">출처: 하위 품목 새 판 계산 결과(물량 계산식 · 모델 판정 · 판매 시즌 입고)와 품목 페이지 PART 05 결정 글. 판매 {E(as_line)}. 화면 생성 12/22.</p></section>
</main>"""
    h = shell
    h = re.sub(r"<title>.*?</title>", f"<title>{E(gstem)} 카테고리 AI 시트 — {E(gko)} 그룹 개요(새 판)</title>", h, count=1, flags=re.S)
    h = h.replace("</head>", css + "</head>", 1)
    i, j = h.index("<main>"), h.index("</main>") + len("</main>")
    h = h[:i] + main + h[j:]
    h = re.sub(r"<body ", '<body data-r84="1" data-ins="1" ', h, count=1)
    k = h.rfind("</body>")
    h = h[:k] + ins_js + h[k:]
    (ROOT / "site_round" / f"{gstem}.html").write_text(h, encoding="utf-8")
    # 대조표(검수용)
    chk = {"group": gstem, "stems": stems,
           "rows": [{"stem": r["stem"], "models_base": r["mb"], "models_to": r["mt"], "add": r["add"], "cut": r["cut"], "up": r["up"], "total": r["tot"], "stor": r["sto"], "F": r["F"], "decisions": len(r["dec"])} for r in rows],
           "sum_28S": {k: S[k] for k in ("mb", "mt", "add", "tot", "sto", "F", "dec")}, "sum_27FW": {k: W[k] for k in ("mb", "mt", "add", "tot", "sto", "F", "dec")},
           "sum_all": {k: A[k] for k in ("mb", "mt", "add", "tot", "sto", "F", "dec")}, "pct": {"28S": S["vs"], "27FW": W["vs"]}}
    (ROOT / "review/new" / f"{gstem}_sum.json").write_text(json.dumps(chk, ensure_ascii=False, indent=1), encoding="utf-8")
    print("ok", gstem, f"28S {S['mb']}→{S['mt']} {S['tot']['total']:,}pcs · 27FW {W['mb']}→{W['mt']} {W['tot']['total']:,}pcs · 결정 {n_dec}건")


if __name__ == "__main__":
    for g in sys.argv[1:] or list(GROUPS):
        build(g)

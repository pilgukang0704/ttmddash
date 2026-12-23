"""12/22 용품 새 판 v2 — 용품 DNA(회장님 주간회의 원문 중 용품 구간만). 사용자 12/22: "DNA도 의류를 언급 자꾸 한다 → DNA snowflake 테이블 참고해서 용품만 따로 빼서".

FNF.ORG_MLB_AX.MLB_DNA(SELECT 만)에서
  · CATEGORY_CODES 에 그 그룹(HEADWEAR·SHOES·BAG·ACC_ETC)이 있는 구간만
  · 주제(DOMAIN_CODE) = 상품·실적·상품 운영·시장 동향·브랜드 전략(데이터·AI·마케팅·매장·기타는 뺀다: AX 에이전트 개발 이야기)
  · 의류 그룹(OUTER·INNER·BOTTOM)이 같이 붙은 구간은 품목 낱말이 든 줄만 쓴다
  · 품목 낱말(acc_groups.json dna_kw)이 든 구간을 앞에, 그다음 그룹 전체 상품 구간. 최근 순.
→ cache/dna_acc/<STEM>.json  { stem, group, rows:[{dt, meeting, section, domain, lines[], hit, cats}] }
  python -X utf8 scripts/ne_acc_dna.py UBC UBC_28S ...
"""
import json
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(ROOT.parents[1] / "hub"))
import acc_source as AS  # noqa: E402

GROUP_CAT = {"HEADWEAR": "HEADWEAR", "SHOES": "SHOES", "BAG": "BAG", "ETC_ACC": "ACC_ETC"}
KEEP_DOMAIN = ("PRODUCT", "PERFORMANCE", "PRODUCT_OPERATIONS", "MARKET_TREND", "BRAND_STRATEGY")
APPAREL = {"OUTER", "INNER", "BOTTOM"}
# 품목 낱말(acc_groups dna_kw 보다 이 표가 먼저). 같은 그룹 다른 품목 낱말만 든 구간은 뺀다(볼캡 페이지에 Mesh Cap·Beanie 구간이 섞이지 않게).
KW = {
    "UBC": ["Unstructured", "언스트럭", "볼캡", "Ball Cap", "Ballcap"],
    "SBC": ["Structured Cap", "스트럭처", "스트럭쳐"],
    "HAT": ["Hat", "햇", "버킷", "Bucket", "사파리", "Safari", "Mesh Cap", "매쉬", "메쉬", "Sun Cap", "썬캡", "선캡"],
    "BNE": ["Beanie", "비니", "Knit Cap", "니트캡", "방한"],
    "SNK": ["Sneaker", "스니커즈", "Low Profile", "Cupsole", "컵솔"],
    "CHK": ["Chunky", "청키", "Wedge", "웨지"],
    "RUN": ["Runner", "러너", "러닝", "Running", "Outdoor", "아웃도어"],
    "LNR": ["Liner", "라이너"],
    "SMS": ["샌들", "슬리퍼", "뮬", "Sandal", "Slipper", "Mule", "메리제인", "Mary Jane", "젤리", "썸머", "Summer"],
    "CRB": ["Cross", "크로스", "메신저", "슬링"],
    "HOB": ["Hobo", "호보", "Soft Bag"],
    "TOB": ["Tote", "토트", "쇼퍼"],
    "BGX": ["Backpack", "백팩", "Bucket Bag", "버킷백"],
    "POU": ["Pouch", "파우치"],
    "SOX": ["양말", "삭스", "Socks", "Sock"],
    "ETC": ["키링", "Keyring", "Key Ring", "백참", "Bag Charm", "헤어 액세서리", "헤어핀", "아이웨어", "Eyewear", "선글라스", "Sunglass", "머플러", "Muffler"],
}
CACHE = ROOT / "cache/dna_acc"


def group_of(item):
    g = json.loads((ROOT / "plan/acc_groups.json").read_text(encoding="utf-8"))
    return next(p["group"] for p in g["pages"] if p["item"] == item)


def fetch_all():
    f = CACHE / "dna_acc_raw.json"
    if f.exists():
        return json.loads(f.read_text(encoding="utf-8"))
    import sf
    cur = sf.connect().cursor()
    cur.execute("""SELECT END_DT::string, ARRAY_TO_STRING(CATEGORY_CODES,','), ARRAY_TO_STRING(SUBCATEGORY_CODES,','), DOMAIN_CODE, SECTION_TITLE, SECTION_TEXT, SECTION_ID
                   FROM FNF.ORG_MLB_AX.MLB_DNA WHERE ARRAYS_OVERLAP(CATEGORY_CODES, ARRAY_CONSTRUCT('HEADWEAR','BAG','ACC_ETC','SHOES')) ORDER BY END_DT DESC""")
    rows = [dict(zip(["dt", "cats", "subs", "domain", "title", "text", "id"], r)) for r in cur.fetchall()]
    CACHE.mkdir(parents=True, exist_ok=True)
    f.write_text(json.dumps(rows, ensure_ascii=False, indent=1), encoding="utf-8")
    return rows


def kw_hit(kws, s):
    return any((re.search(rf"(^|[^A-Za-z]){re.escape(k)}([^A-Za-z]|$)", s, re.I) if k.isascii() else k in s) for k in kws)


def build(stem, rows=None, limit=14):
    item = stem.split("_")[0]
    grp = group_of(item)
    cat = GROUP_CAT[grp]
    cfg = AS.sub_cfg(item)
    kws = KW.get(item) or cfg.get("dna_kw") or [item]
    if stem == "ETC_28S":   # 28S 기타 용품 = ETC ACC(선글라스·머플러 제외) + 키링 → 아이웨어·머플러 낱말 빼기
        kws = [k for k in kws if k not in ("아이웨어", "Eyewear", "선글라스", "Sunglass", "머플러", "Muffler")]
    others = [k for it, ks in KW.items() if it != item and group_of(it) == grp for k in ks if k not in kws]
    drop = re.compile(cfg["dna_drop"]) if cfg.get("dna_drop") else None
    rows = rows if rows is not None else fetch_all()
    out = []
    for r in rows:
        cats = set((r["cats"] or "").split(","))
        if cat not in cats or r["domain"] not in KEEP_DOMAIN:
            continue
        title = (r["title"] or "").strip()
        meeting, _, section = title.partition(" / ")
        lines = [ln.strip().lstrip("-•·").strip() for ln in (r["text"] or "").splitlines() if ln.strip()]
        lines = [ln for ln in lines if not re.match(r"^[①-⑳\d]+[.)]?\s*" + re.escape(section or "§§"), ln)]   # 제목 줄 반복 제거
        if drop:
            lines = [ln for ln in lines if not drop.search(ln)]
        hit = kw_hit(kws, title) or any(kw_hit(kws, ln) for ln in lines)
        oth = kw_hit(others, title) or any(kw_hit(others, ln) for ln in lines)
        if oth and not hit:     # 같은 그룹 다른 품목 구간
            continue
        if cats & APPAREL:      # 의류와 함께 붙은 구간: 이 품목 낱말이 든 줄만
            lines = [ln for ln in lines if kw_hit(kws, ln)]
            if not lines:
                continue
        elif hit:               # 품목 구간: 품목 낱말이 든 줄을 앞에
            lines = sorted(lines, key=lambda ln: 0 if kw_hit(kws, ln) else 1)
        if not lines:
            continue
        out.append(dict(dt=r["dt"], meeting=meeting.strip(), section=section.strip(), domain=r["domain"], cats=sorted(cats),
                        hit=bool(hit), lines=lines[:6], id=r["id"]))
    out.sort(key=lambda x: (not x["hit"], x["dt"]), reverse=False)
    out = sorted([x for x in out if x["hit"]], key=lambda x: x["dt"], reverse=True) + sorted([x for x in out if not x["hit"]], key=lambda x: x["dt"], reverse=True)[:(0 if grp == "ETC_ACC" else 3)]   # 그룹 공통 구간은 3개까지(기타 용품은 품목이 서로 달라 공통 구간 없음)
    res = dict(stem=stem, item=item, group=grp, category_code=cat, keywords=kws,
               rule="MLB_DNA 중 CATEGORY_CODES 에 이 그룹이 있는 구간, 주제 = 상품·실적·상품 운영·시장 동향·브랜드 전략. 품목 낱말이 든 구간이 앞",
               n_all=len(out), n_hit=sum(1 for x in out if x["hit"]), rows=out[:limit])
    CACHE.mkdir(parents=True, exist_ok=True)
    (CACHE / f"{stem}.json").write_text(json.dumps(res, ensure_ascii=False, indent=1), encoding="utf-8")
    return res


if __name__ == "__main__":
    rows = fetch_all()
    for s in sys.argv[1:]:
        r = build(s, rows)
        print(f"{s} {r['group']} 구간 {r['n_all']}(품목 낱말 {r['n_hit']}) → " + " | ".join(f"{x['dt']} {x['meeting'][:18]}/{x['section'][:18]}" for x in r["rows"][:4]))

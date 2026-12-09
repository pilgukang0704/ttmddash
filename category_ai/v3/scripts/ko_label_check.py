"""본문 전체 한글 라벨 검사 (12/8 사용자: "평직과 트윌을 Plain과 Twill로 하라고 했는데 다 한글로").

라벨값은 RAW 영어 그대로, 번역은 중국어만. 상품명(MLB·시장)·인용(기사 제목·VOC·검색어)·아이템 이름은 뺀다.
  python -X utf8 scripts/ko_label_check.py [--show] <STEM…>     ← 페이지별 남은 수(0이어야 함)
  validate_analysis 가 hits(an, pack, item) 를 불러 오류로 잡는다.
"""
import json
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
sys.path.insert(0, str(HERE))
import label_raw_fix as L  # noqa: E402

TERMS = re.compile(L.TERMS.pattern + r"|립스탑|헤링본|플리스|나일론|곡선형|스트레치|코튼 ?트윌|데님 ?트윌|애슬레저|애슬레져")
SKIP_LAST = {"name", "nm", "prdt_nm", "n", "title", "label", "ko", "orig", "original", "cn", "text_cn", "quote", "quotes",
             "kw", "keyword", "keywords", "query", "goods_name", "product_name", "src", "source", "url", "img"}
SKIP_PATH = re.compile(r"(^|\.)(news|articles|web|sources|voc|reviews|search)(\.|\[|$)")
CODE_NAME = re.compile(r"[가-힣A-Za-z0-9&'’ ·\-/]{0,40}\(\d[A-Z]{4}[A-Z0-9]{4,5}[^)]*\)")   # 상품명(품번)
GENERAL = re.compile(r"[·/ ]?(?:스포츠)?[·/ ]?(?:브랜드|업계|시장|웨어|룩|활동|캠핑|용품|스포츠|의류|기능)")
KEEP = re.compile(r"market\.competitors\[\d+\]\.(move|product|name|items)|evidence\[\d+\]\.label$")   # 경쟁사 상품 설명·근거 이름은 원문
QUOTED = re.compile(r"[‘'\"“「][^’'\"”」]{1,40}[’'\"”」]")


def _names(*objs):
    s = set()

    def w(o):
        if isinstance(o, dict):
            for k, v in o.items():
                if k in ("name", "nm", "prdt_nm", "n", "goods_name", "GOODS_NAME", "product_name", "label", "title", "item_name", "sub_name") and isinstance(v, str) and len(v) >= 3:
                    s.add(v.split(" (")[0])
                w(v)
        elif isinstance(o, list):
            for v in o:
                w(v)
    for o in objs:
        w(o)
    return sorted((x for x in s if TERMS.search(x)), key=len, reverse=True)


def hits(an, pack, item=""):
    NM = _names(pack, an)
    meta = pack.get("meta") or {}
    item_words = " ".join([str(meta.get("item_name") or ""), str((meta.get("acc_group") or {}).get("sub_name") or "")])   # 아이템 이름(플리스 점퍼 등)은 라벨이 아님
    out = []
    for path, s in L.walk(an):
        last = re.findall(r"[^.\[\]]+", path)[-1] if path else ""
        if last in SKIP_LAST or last in ("value", "values") or SKIP_PATH.search(path) or path.startswith("glossary") or KEEP.search(path):
            continue
        t = CODE_NAME.sub(" ", s)
        t = QUOTED.sub(" ", t)
        for nm in NM:
            if nm in t:
                t = t.replace(nm, " ")
        for m in TERMS.finditer(t):
            if m.group() in item_words:
                continue
            if m.group() == "아웃도어" and GENERAL.match(t, m.end()):   # 아웃도어 브랜드·시장 = 일반 명사
                continue
            out.append((path, m.group(), t[max(0, m.start() - 20):m.end() + 12].strip()))
    return out


def load(st):
    an = json.loads((ROOT / f"analysis/{st}.json").read_text(encoding="utf-8"))
    lf = ROOT / f"analysis/layout/{st}.json"
    if lf.exists():
        an["layout"] = json.loads(lf.read_text(encoding="utf-8"))
    pack = json.loads((ROOT / f"packs/{st}.json").read_text(encoding="utf-8"))
    return an, pack


if __name__ == "__main__":
    show = "--show" in sys.argv
    tot = 0
    for st in [x for x in sys.argv[1:] if not x.startswith("--")]:
        an, pack = load(st)
        h = hits(an, pack, st)
        tot += len(h)
        from collections import Counter
        print(f"{st:9} {len(h):4}  {dict(Counter(x[1] for x in h).most_common(5))}")
        if show:
            for p, w, c in h[:40]:
                print(f"    {p}: …{c}…")
    print("합계", tot)

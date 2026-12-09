"""본문 한글 라벨 → RAW 라벨값 일괄 치환 (12/8, 12/7 에이전트 정리가 21페이지 누락).

  python -X utf8 scripts/ko_label_raw.py [--dry] <STEM…>
  - 바꾸는 것: 1:1로 정해지는 라벨(라이프스타일·성별·로고 유형·조직·소재·핏 이름)만.
  - 뜻이 여럿인 말(기모·스트레치·여유/넉넉한 핏·루즈핏·애슬레저)은 그 페이지 RAW 값에 있을 때만, 없으면 남겨 보고.
  - 상품명(품번 앞 이름·팩 상품명)·인용(따옴표)·기사·VOC·검색어·아이템 이름·glossary 는 그대로.
  - 원본: plan/backup_1208_ko/<STEM>.json (+ layout/<STEM>.json)
"""
import json
import re
import shutil
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
sys.path.insert(0, str(HERE))
import ko_label_check as K  # noqa: E402
import label_raw_fix as L  # noqa: E402

# (한글 정규식, [후보 RAW 값…], 페이지 값 필수 여부, 한글 끝 받침 여부, 영어 읽기 끝 받침 여부)
MAP = [
    (r"스트리트|스트릿", ["Street"], False), (r"웰니스", ["Wellness"], False), (r"올드머니", ["Oldmoney"], False),
    (r"스포티브", ["Sportive"], False), (r"아웃도어(?![·/ ]?(?:스포츠)?[·/ ]?(?:브랜드|업계|시장|웨어|룩|활동|캠핑|용품|스포츠|의류|기능))", ["Outdoor"], False),
    (r"페미닌", ["Feminine"], False), (r"컴포터블", ["Comfortable"], False), (r"공용", ["UNISEX"], False),
    (r"큰\s?로고|빅\s?로고", ["Big&Mega Logo", "Big Logo"], False), (r"작은\s?로고|스몰\s?로고", ["Small & Medium Logo", "Small Logo"], False),
    (r"평직", ["Plain"], False), (r"트윌", ["Twill"], False), (r"자카드", ["Jacquard"], False), (r"와플", ["Waffle"], False),
    (r"코듀로이", ["Corduroy"], False), (r"립스탑", ["Ripstop"], False), (r"나일론", ["Nylon"], False), (r"헤링본", ["Herringbone"], False),
    (r"곡선\s?와이드|곡선형", ["Curved Wide"], False), (r"세미\s?와이드", ["Semi Wide"], False), (r"세미\s?오버", ["Semi Over"], False),
    (r"오버\s?핏", ["Over 핏"], False), (r"슬림\s?핏", ["Slim 핏"], False), (r"레귤러\s?핏", ["Regular 핏"], False),
    (r"쭈리", ["French Terry"], True), (r"플리스", ["Fleece"], True), (r"기모", ["Brushed", "Fleece Brushed"], True),
    (r"스트레치", ["Stretch"], True), (r"애슬레[져저]", ["Athleisure"], True), (r"루즈\s?핏", ["Loose 핏"], True),
]
VOWEL_END = {"Street", "Wellness", "Oldmoney", "Sportive", "Outdoor", "UNISEX", "Big&Mega Logo", "Big Logo", "Small & Medium Logo", "Small Logo",
             "Jacquard", "Waffle", "Corduroy", "Curved Wide", "Semi Wide", "Semi Over", "French Terry", "Fleece", "Brushed", "Fleece Brushed", "Athleisure"}
PART = [("을", "를"), ("은", "는"), ("과", "와"), ("으로", "로"), ("이", "가")]   # 받침 있음 → 없음
PART_R = [(b, a) for a, b in PART]
KEEP = re.compile(r"(\.|^)(value|values)$|market\.competitors\[\d+\]\.(move|product|name|items)|evidence\[\d+\]\.label$")   # 근거 값·경쟁사 상품 설명은 원문 그대로


def jong(ch):
    return (ord(ch) - 0xAC00) % 28 if "가" <= ch <= "힣" else 0


def page_values(st):
    pk = json.loads((ROOT / f"packs/{st}.json").read_text(encoding="utf-8"))
    v = set()
    for ax in (pk.get("internal") or {}).get("axes") or []:
        for r in ax.get("rows") or []:
            v.add(str(r.get("value")).strip().lower())
    return v


def fix_string(s, NM, item_words, vals):
    masks = []
    for rx in (K.CODE_NAME, K.QUOTED):
        masks += [m.span() for m in rx.finditer(s)]
    for nm in NM:
        i = s.find(nm)
        while i >= 0:
            masks.append((i, i + len(nm)))
            i = s.find(nm, i + 1)
    inmask = lambda a, b: any(x <= a < y or x < b <= y for x, y in masks)
    out, last, n, left = [], 0, 0, []
    pat = re.compile("|".join(f"(?P<g{i}>{p})" for i, (p, _, _) in enumerate(MAP)))
    for m in pat.finditer(s):
        a, b = m.span()
        if inmask(a, b) or m.group() in item_words:
            continue
        i = int(m.lastgroup[1:])
        cands, need = MAP[i][1], MAP[i][2]
        tgt = next((c for c in cands if c.replace(" 핏", "").lower() in vals), None)
        if tgt is None:
            if need:
                left.append(m.group())
                continue
            tgt = cands[0]
        # 조사: 한글 끝 받침과 영어 읽기 끝 받침이 다르면 바로 뒤 조사를 바꾼다
        src_cons = jong(m.group()[-1]) > 0
        tgt_cons = not (tgt in VOWEL_END)
        rest = s[b:b + 2]
        rep_part = ""
        if src_cons != tgt_cons:
            for x, y in (PART if src_cons else PART_R):
                if rest.startswith(x) and (len(rest) == len(x) or not ("가" <= s[b + len(x):b + len(x) + 1] <= "힣") or x in ("으로",)):
                    rep_part = (x, y)
                    break
        out.append(s[last:a] + tgt)
        last = b
        if rep_part:
            out.append(rep_part[1])
            last = b + len(rep_part[0])
        n += 1
    out.append(s[last:])
    return "".join(out), n, left


def run(st, dry=False):
    targets = [ROOT / f"analysis/{st}.json"]
    lf = ROOT / f"analysis/layout/{st}.json"
    if lf.exists():
        targets.append(lf)
    pack = json.loads((ROOT / f"packs/{st}.json").read_text(encoding="utf-8"))
    meta = pack.get("meta") or {}
    item_words = " ".join([str(meta.get("item_name") or ""), str((meta.get("acc_group") or {}).get("sub_name") or "")])
    vals = page_values(st)
    tot, lefts = 0, []
    for f in targets:
        a = json.loads(f.read_text(encoding="utf-8"))
        NM = K._names(pack, a)
        changed = 0
        for path, s in list(L.walk(a)):
            last = re.findall(r"[^.\[\]]+", path)[-1] if path else ""
            if last in K.SKIP_LAST or K.SKIP_PATH.search(path) or path.startswith("glossary") or KEEP.search(path):
                continue
            t, n, left = fix_string(s, NM, item_words, vals)
            lefts += [(path, w) for w in left]
            if n and t != s:
                if L.nums_in(t) != L.nums_in(s) if hasattr(L, "nums_in") else False:
                    continue
                o, k = L.resolve(a, path)
                o[k] = t
                changed += n
        tot += changed
        if not dry and changed:
            bk = ROOT / "plan" / "backup_1208_ko" / f.relative_to(ROOT / "analysis")
            bk.parent.mkdir(parents=True, exist_ok=True)
            if not bk.exists():
                shutil.copy2(f, bk)
            f.write_text(json.dumps(a, ensure_ascii=False, indent=1), encoding="utf-8")
    from collections import Counter
    print(f"{st:9} 바꿈 {tot:4}  남김 {len(lefts):3} {dict(Counter(w for _, w in lefts).most_common(4))}")
    return tot, lefts


if __name__ == "__main__":
    dry = "--dry" in sys.argv
    for s in [x for x in sys.argv[1:] if not x.startswith("--")]:
        run(s, dry)

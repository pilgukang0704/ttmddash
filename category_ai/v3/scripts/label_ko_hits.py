"""라벨값 번역어 찾기 (12/7) — 라벨값(RAW 표기)을 한국어로 옮겨 쓴 곳을 STEM 별로 뽑는다. 읽기만 한다.

사용자 규칙: 라벨값은 RAW 표기 그대로(Plain·Curved·Fall), 뜻이 필요하면 한국어 일반 명사만 붙인다('Plain 조직'). 번역은 중국어만.

python -X utf8 scripts/label_ko_hits.py [STEM ...]   → review/label_ko/<STEM>.md · 요약 출력
  사전 = 모든 분석 파일의 용어 풀이 {value, ko} 쌍(value 가 pack 라벨값인 것만) + 아래 EXTRA.
  일반어(계절·보통·중간 …)는 사전에서 빼고 지시서에서 판단하게 한다.
"""
import glob
import json
import re
import sys
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SKIP_STEMS = {"WP", "TR_codex", "HD_A", "HD_B"}
EXTRA = {"평직": "Plain", "능직": "Twill", "곡선": "Curved", "커브드": "Curved", "기모": "Brushed", "골지": "Rib", "쭈리": "French Terry",
         "생지": "RAW DENIM", "연청": "LIGHT BLUE", "중청": "MID INDIGO", "흑청": "DARK GREY", "유광": "Glossy", "무광": "Matt", "반광": "Semi Glossy"}
GENERIC = {"가을", "가을용", "봄", "여름", "한여름", "한여름용", "초여름", "겨울", "늦겨울", "보통", "중간", "기본 기장", "기본 중량", "공용", "남녀 공용",
           "여성", "반팔", "긴팔", "후드", "카라", "워싱", "자수", "경량", "가벼움", "두꺼움", "나시", "크롭", "그래픽", "롱", "숏", "미니", "미디",
           "체크 조직", "패널", "박스", "라운드", "하이넥", "반집업", "점퍼형", "가디건", "풀오버", "데일리", "트렌드", "아웃도어", "레터링", "메쉬",
           "홑겹", "안감 있음", "발수", "냉감", "자외선 차단", "덕", "구스", "작은 로고", "큰 로고", "빅로고", "정가", "27S 발주", "27F 물량"}


def walk(o, path=""):
    if isinstance(o, dict):
        for k, v in o.items():
            yield from walk(v, f"{path}.{k}")
    elif isinstance(o, list):
        for i, v in enumerate(o):
            yield from walk(v, f"{path}[{i}]")
    elif isinstance(o, str):
        yield path, o


def pairs(o):
    if isinstance(o, dict):
        v, k = o.get("value"), o.get("ko")
        if isinstance(v, str) and isinstance(k, str) and re.search("[A-Za-z]", v) and re.search("[가-힣]", k):
            yield v, k
        for x in o.values():
            yield from pairs(x)
    elif isinstance(o, list):
        for x in o:
            yield from pairs(x)


def pack_values():
    vals = set()
    for f in glob.glob(str(ROOT / "packs/*.json")):
        try:
            p = json.load(open(f, encoding="utf-8"))
        except Exception:
            continue
        for _, s in walk((p.get("internal") or {}).get("axes")):
            vals.add(s.strip().upper())
        for _, s in walk(p.get("common_axes")):
            vals.add(s.strip().upper())
    return vals


def main(stems):
    an = {Path(f).stem: json.load(open(f, encoding="utf-8")) for f in glob.glob(str(ROOT / "analysis/*.json"))
          if Path(f).stem not in SKIP_STEMS and not Path(f).stem.startswith("GRP_")} | \
         {Path(f).stem: json.load(open(f, encoding="utf-8")) for f in glob.glob(str(ROOT / "analysis/GRP_*.json"))}
    pv = pack_values()
    D = dict(EXTRA)
    for a in an.values():
        for v, k in pairs(a):
            if v.strip().upper() in pv and k not in GENERIC and len(k) >= 2 and k.upper() != v.upper():
                D.setdefault(k, v)
    terms = sorted(D, key=len, reverse=True)
    rx = re.compile("|".join(re.escape(t) for t in terms))
    out = ROOT / "review/label_ko"
    out.mkdir(parents=True, exist_ok=True)
    tot = {}
    for st in stems or sorted(an):
        a = an.get(st)
        if a is None:
            continue
        hits = defaultdict(list)
        for path, s in walk(a):
            if not re.search("[가-힣]", s):
                continue
            for m in rx.finditer(s):
                t = m.group(0)
                v = D[t]
                # 바로 앞뒤에 라벨값 원문이 붙어 있으면(예: '평직(Plain)', 'Plain 평직') 이미 원문 병기 — 그래도 번역어는 뺄 대상이라 남긴다
                hits[path].append((t, v))
        if not hits:
            continue
        L = [f"# {st} — 라벨값 번역어 {sum(len(v) for v in hits.values())}곳 ({len(hits)}필드)", "",
             "고칠 방향: 번역어 → RAW 라벨값(필요하면 한국어 일반 명사만: 'Plain 조직', 'Curved 핏'). 중국어 번역·인용은 그대로.", ""]
        for path, hs in hits.items():
            s = None
            for p_, s_ in walk(a):
                if p_ == path:
                    s = s_
                    break
            L.append(f"- `{path}` — " + ", ".join(sorted({f'{t}→{v}' for t, v in hs})) + f"\n  > {s[:400]}")
        (out / f"{st}.md").write_text("\n".join(L) + "\n", encoding="utf-8")
        tot[st] = sum(len(v) for v in hits.values())
    print(f"사전 {len(D)}개 · 페이지 {len(tot)}개 · 합계 {sum(tot.values())}곳")
    print(" ".join(f"{k}:{v}" for k, v in sorted(tot.items(), key=lambda x: -x[1])))


if __name__ == "__main__":
    main(sys.argv[1:])

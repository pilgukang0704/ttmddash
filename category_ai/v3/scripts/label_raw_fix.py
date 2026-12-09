"""기존 분석 글의 한글로 옮긴 라벨값 → RAW 영어 라벨값 정리 (사용자 12/7: "기존 글 한글 라벨도 같이 RAW로 정리").

사용
  python -X utf8 scripts/label_raw_fix.py scan  DJ DK ...   → review/label_fix/<STEM>.scan.json (자리·문맥 목록)
  python -X utf8 scripts/label_raw_fix.py values DJ          → 이 페이지의 RAW 라벨값(축별)
  python -X utf8 scripts/label_raw_fix.py apply DJ DK ...   → review/label_fix/<STEM>.fix.json 의 바꿈을 analysis/<STEM>.json 에 적용
                                                               (처음 적용 전 plan/backup_1207_labels/<STEM>.json 에 원본 보관)
fix.json 모양: [{"path": "situation.points[2].text", "old": "문맥 속 고유한 조각", "new": "바꾼 조각"}, ...]
  old 는 그 문자열 안에서 한 번만 나와야 한다(안 맞으면 건너뛰고 알린다). 숫자는 바꾸지 않는다.
"""
import json
import re
import shutil
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
TERMS = re.compile(
    r"공용|큰\s?로고|작은\s?로고|스몰\s?로고|빅\s?로고|여유\s?핏|넉넉한\s?핏|몸에 맞는\s?핏|루즈\s?핏"
    r"|스트리트|스트릿|웰니스|올드머니|스포티브|아웃도어|페미닌|컴포터블"
    r"|평직|트윌|자카드|기모|와플|쭈리|코듀로이|곡선\s?와이드|세미\s?와이드|세미\s?오버|오버\s?핏|슬림\s?핏|레귤러\s?핏")
SKIP = {"url", "img", "src", "u", "i", "id", "key", "ref", "links", "plan_ids", "media_url", "thumb"}


def walk(o, p=""):
    if isinstance(o, dict):
        for k, v in o.items():
            if k in SKIP:
                continue
            yield from walk(v, f"{p}.{k}" if p else k)
    elif isinstance(o, list):
        for i, v in enumerate(o):
            yield from walk(v, f"{p}[{i}]")
    elif isinstance(o, str):
        yield p, o


def resolve(o, path):
    parts = re.findall(r"[^.\[\]]+|\[\d+\]", path)
    for t in parts[:-1]:
        o = o[int(t[1:-1])] if t.startswith("[") else o[t]
    last = parts[-1]
    return o, (int(last[1:-1]) if last.startswith("[") else last)


def scan(st):
    a = json.loads((ROOT / f"analysis/{st}.json").read_text(encoding="utf-8"))
    out = []
    for p, s in walk(a):
        for m in TERMS.finditer(s):
            out.append({"path": p, "term": m.group(), "ctx": s[max(0, m.start() - 40):m.end() + 40]})
    od = ROOT / "review" / "label_fix"
    od.mkdir(parents=True, exist_ok=True)
    (od / f"{st}.scan.json").write_text(json.dumps(out, ensure_ascii=False, indent=0), encoding="utf-8")
    print(f"{st}: {len(out)}곳 → review/label_fix/{st}.scan.json")


def values(st):
    """이 페이지의 RAW 라벨값(축별) — 바꿀 영어 값을 고를 때 본다."""
    pk = json.loads((ROOT / f"packs/{st}.json").read_text(encoding="utf-8"))
    for ax in (pk.get("internal") or {}).get("axes") or []:
        print(f"{ax.get('name')}({ax.get('key')}): " + " · ".join(str(r.get("value")) for r in ax.get("rows") or []))


def apply(st):
    f = ROOT / "review" / "label_fix" / f"{st}.fix.json"
    if not f.exists():
        print(f"{st}: fix.json 없음")
        return
    af = ROOT / f"analysis/{st}.json"
    bk = ROOT / "plan" / "backup_1207_labels" / f"{st}.json"
    bk.parent.mkdir(parents=True, exist_ok=True)
    if not bk.exists():
        shutil.copy2(af, bk)
    a = json.loads(af.read_text(encoding="utf-8"))
    ok = miss = 0
    for d in json.loads(f.read_text(encoding="utf-8")):
        try:
            par, k = resolve(a, d["path"])
            s = par[k]
        except (KeyError, IndexError, TypeError):
            print(f"  ✗ 경로 없음 {d['path']}")
            miss += 1
            continue
        if s.count(d["old"]) != 1:
            print(f"  ✗ old 가 {s.count(d['old'])}번 — {d['path']}: {d['old'][:40]}")
            miss += 1
            continue
        if re.findall(r"\d+(?:[.,]\d+)?", d["old"]) != re.findall(r"\d+(?:[.,]\d+)?", d["new"]):
            print(f"  ✗ 숫자가 바뀜 — {d['path']}: {d['old'][:40]}")
            miss += 1
            continue
        par[k] = s.replace(d["old"], d["new"])
        ok += 1
    af.write_text(json.dumps(a, ensure_ascii=False, indent=1), encoding="utf-8")
    left = sum(1 for _, s in walk(a) for _ in TERMS.finditer(s))
    print(f"{st}: 바꿈 {ok} · 실패 {miss} · 남은 후보 {left}(상품명·설명 괄호 등 그대로 둔 것 포함)")


if __name__ == "__main__":
    mode, stems = sys.argv[1], sys.argv[2:]
    for st in stems:
        {"scan": scan, "apply": apply, "values": values}[mode](st)

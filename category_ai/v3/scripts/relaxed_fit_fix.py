"""공통 핏 묶음 '여유 핏'(외부 라벨 relaxed = Semi Over 이상 묶음) → 'Semi Over 이상 핏' (사용자 12/7: '여유 핏은 어떤 핏인지 알 수 없다').
사용: python -X utf8 scripts/relaxed_fit_fix.py <STEM...>   (원본은 plan/backup_1207_labels/<STEM>.json 이 이미 있으면 그대로 둔다)
근거 ref(common_axes/핏/…여유(세미오버+))는 자료 경로라 바꾸지 않는다."""
import json, re, shutil, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
import label_raw_fix as L
ROOT = Path(__file__).resolve().parents[1]
SUBS = [
    (re.compile(r"여유\s?핏\s?\((?:Semi Over 이상|세미오버 이상|Semi Over\+|세미오버\+)\)"), "Semi Over 이상 핏"),
    (re.compile(r"여유\s?\((?:Semi Over 이상|세미오버 이상|Semi Over\+|세미오버\+)\)"), "Semi Over 이상"),
    (re.compile(r"슬림·레귤러·여유"), "Slim·Regular·Semi Over 이상"),
    (re.compile(r"레귤러·여유\s?핏"), "Regular·Semi Over 이상 핏"),
    (re.compile(r"(?<!relaxed\()여유\s?핏"), "Semi Over 이상 핏"),
]
def fix(st):
    f = ROOT / f"analysis/{st}.json"
    bk = ROOT / "plan" / "backup_1207_labels" / f"{st}.json"
    bk.parent.mkdir(parents=True, exist_ok=True)
    if not bk.exists():
        shutil.copy2(f, bk)
    a = json.loads(f.read_text(encoding="utf-8")); n = 0
    for p, s in list(L.walk(a)):
        t = s
        for r, v in SUBS:
            t = r.sub(v, t)
        if t != s:
            o, k = L.resolve(a, p); o[k] = t; n += 1
    f.write_text(json.dumps(a, ensure_ascii=False, indent=1), encoding="utf-8")
    print(f"{st}: {n}개 문자열")
if __name__ == "__main__":
    for st in sys.argv[1:]:
        fix(st)

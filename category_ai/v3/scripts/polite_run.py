"""polite_fix 전체 실행기: 원본(backup_1207_polite)에서 다시 적용 → 검사 → 글자 수 제한에 걸린 칸만 명사형(늘림·입니다 대신 끝맺음 생략)으로 다시.
사용: python -X utf8 scripts/polite_run.py <STEM…>"""
import json, re, shutil, subprocess, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
import label_raw_fix as L, polite_fix as P
ROOT = Path(__file__).resolve().parents[1]
def val(st):
    r = subprocess.run([sys.executable, "-X", "utf8", "scripts/validate_analysis.py", st], cwd=ROOT, capture_output=True, text=True, encoding="utf-8")
    out = r.stdout + r.stderr
    m = re.search(r"오류 (\d+)", out)
    return (int(m.group(1)) if m else -1), [l.strip() for l in out.splitlines() if "✗" in l]
def norm(tok):
    return re.sub(r"\['([^']+)'\]", r".\1", tok).lstrip(".")
for st in sys.argv[1:]:
    f = ROOT / f"analysis/{st}.json"; bk = ROOT / "plan/backup_1207_polite" / f"{st}.json"
    if bk.exists():
        shutil.copy2(bk, f)
    e0, _ = val(st)
    P.run(st)
    e1, errs = val(st)
    if e1 > e0:
        orig = json.loads(bk.read_text(encoding="utf-8")) if bk.exists() else None
        a = json.loads(f.read_text(encoding="utf-8")); paths = [p for p, _ in L.walk(a)]
        hit = set()
        for l in errs:
            if not re.search(r"\d+자|≤", l):
                continue
            tok = norm(l.replace("✗", "").strip().split(" ")[0])
            for p in paths:
                if p.endswith(tok) or p.startswith(tok + ".") or p.endswith("." + tok.split(".")[-1]) and tok.count(".") == 0:
                    hit.add(p)
        for p in hit:
            try:
                so, sk = L.resolve(orig, p); t, _ = P.fix_text(so[sk], short=True)
                o, k = L.resolve(a, p); o[k] = t
            except Exception:
                pass
        f.write_text(json.dumps(a, ensure_ascii=False, indent=1), encoding="utf-8")
        e1, errs = val(st)
    print(f"[{st}] 오류 전 {e0} → 후 {e1}" + ("" if e1 <= e0 else " ⚠ " + " | ".join(errs[:4])[:400]), flush=True)

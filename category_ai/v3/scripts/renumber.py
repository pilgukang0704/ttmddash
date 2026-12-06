"""R18: 계산식(scale.py)이 바뀐 뒤 analysis/<STEM>.json 의 물량 숫자를 새 계산값으로 맞춘다.
  1) 검증기가 알려 주는 plan_top 필드(계산식 값)를 그대로 넣는다(반복).
  2) 옛 계산(SINGLE_RULE=False)과 새 계산의 칸·라이프스타일·지역·전체 물량을 짝지어 문장 속 'N장'을 바꾼다.
  3) 'A장에서 B장(±x%)'·'A장 → B장(±x%)' 꼴은 %를 다시 계산한다.
  4) 바뀐 문장 가운데 %·배가 남은 문장은 사람이 확인하도록 목록으로 낸다(review/<STEM>_renumber.txt).
사용: python -X utf8 scripts/renumber.py DJ TR ...   (--dry 이면 저장하지 않음)"""
import io, json, re, subprocess, sys, contextlib
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
import scale as sm  # noqa: E402

FIELD = re.compile(r"✗ (plan_top\.[^\s]+) (-?[\d.]+) — 계산식 값 (-?[\d.]+)")
FIELD2 = re.compile(r"✗ (plan_top\.[^\s]+\.volume_pct) (-?[\d.]+) — [^\n]*?대비 (-?[\d.]+)\(3-T ①\)")


def run_alloc(stem, rule, depth=True, strong=True):
    sm.SINGLE_RULE = rule
    sm.NEW_DEPTH_RULE = depth   # R26: --depth 이면 옛 = 깊이 규칙 없음(R25 계산)
    sm.STRONG_START_RULE = strong   # R27: --strong 이면 옛 = 출발 물량 규칙 전(R26 계산)
    with contextlib.redirect_stdout(io.StringIO()):
        out = sm.alloc_cli(stem)
    sm.SINGLE_RULE = True
    sm.NEW_DEPTH_RULE = True
    sm.STRONG_START_RULE = True
    return out


def flat(out):
    """(이름, 값) — 칸·라이프스타일·지역·전체 물량."""
    d = {}
    for v, o in out.items():
        if v == "_plan":
            for k in ("KOR", "CHN", "ETC", "total"):
                d[("plan", k)] = o.get(k)
            continue
        for r in ("KOR", "CHN"):
            d[("life", v, r)] = o.get(r)
        d[("life", v, "KC")] = (o.get("KOR") or 0) + (o.get("CHN") or 0)
        for fit, cr in (o.get("cells") or {}).items():
            for r in ("KOR", "CHN"):
                if cr.get(r) is not None:
                    d[("cell", v, fit, r)] = cr.get(r)
            d[("cell", v, fit, "KC")] = (cr.get("KOR") or 0) + (cr.get("CHN") or 0)
    return d


def set_path(obj, path, val):
    toks = re.findall(r"([^.\[\]]+)(?:\[(\d+)\](?:\([^)]*\))?)?", path)
    cur = obj
    keys = []
    for name, idx in toks:
        keys.append(name)
        if idx:
            keys.append(int(idx))
    keys = keys[1:]  # 'plan_top' 은 obj 자체
    for k in keys[:-1]:
        cur = cur[k]
    old = cur[keys[-1]] if (isinstance(cur, dict) and keys[-1] in cur) or isinstance(cur, list) else None
    cur[keys[-1]] = val if not float(val).is_integer() or "pct" in str(keys[-1]) or "share" in str(keys[-1]) else float(val)
    return old


def fix_fields(stem, an):
    """검증기 메시지의 '계산식 값'을 plan_top 에 넣는다(최대 4번 반복)."""
    pt = an["plan_top"]
    done = []
    for _ in range(4):
        (ROOT / f"analysis/{stem}.json").write_text(json.dumps(an, ensure_ascii=False, indent=1), encoding="utf-8")
        r = subprocess.run([sys.executable, "-X", "utf8", str(ROOT / "scripts/validate_analysis.py"), stem], capture_output=True, text=True, encoding="utf-8", cwd=ROOT)
        hits = FIELD.findall(r.stdout + r.stderr) + FIELD2.findall(r.stdout + r.stderr)
        if not hits:
            break
        for path, old, new in hits:
            try:
                set_path(pt, path, float(new))
                done.append((path, old, new))
            except Exception as e:  # 경로를 못 찾으면 사람에게
                done.append((path, old, f"실패 {e}"))
    return done


def walk(o, fn, path=""):
    if isinstance(o, dict):
        for k, v in o.items():
            if k in ("evidence", "cites", "ref"):
                continue
            if isinstance(v, str):
                nv = fn(v, f"{path}.{k}")
                if nv != v:
                    o[k] = nv
            else:
                walk(v, fn, f"{path}.{k}")
    elif isinstance(o, list):
        for i, v in enumerate(o):
            if isinstance(v, str):
                nv = fn(v, f"{path}[{i}]")
                if nv != v:
                    o[i] = nv
            else:
                walk(v, fn, f"{path}[{i}]")


def fmt(n):
    return f"{round(n):,}"


PCT = re.compile(r"(\d[\d,]*)(\s?(?:장|pcs))(\s*에서\s*|\s*→\s*)(\d[\d,]*)(\s?(?:장|pcs))(\s*\(\s*)([+−-]?)(\d+(?:\.\d)?)%")   # R27: pcs 도


def base_flat(pack):
    """기준 구성(발주) 물량 — 자료 갱신(12/5)으로 27S 발주가 바뀐 경우."""
    sc = pack["internal"]["scale"]
    d = {("base", "total"): sc["category"].get("vol_base")}
    for r, x in (sc["category"].get("regions") or {}).items():
        d[("base", r)] = x.get("vol_base")
    for x in sc.get("lifestyles") or []:
        d[("lbase", x["value"])] = x.get("vol_base")
        for r, y in (x.get("regions") or {}).items():
            d[("lbase", x["value"], r)] = y.get("vol_base")
    for row in ((sc["category"].get("cells") or {}).get("rows") or []):
        for r, y in (row.get("reg") or {}).items():
            d[("cbase", row.get("lifestyle"), row.get("fit"), r)] = y.get("ord")
    return d


def renumber(stem, dry=False, old_pack=None):
    an_f = ROOT / f"analysis/{stem}.json"
    an = json.loads(an_f.read_text(encoding="utf-8"))
    if old_pack:  # 12/5: 같은 계산식, 옛 자료 vs 새 자료
        pf = ROOT / f"packs/{stem}.json"
        cur = pf.read_bytes()
        try:
            pf.write_bytes(Path(old_pack).read_bytes())
            old = flat(run_alloc(stem, True))
        finally:
            pf.write_bytes(cur)
        new = flat(run_alloc(stem, True))
        old.update(base_flat(json.loads(Path(old_pack).read_text(encoding="utf-8"))))
        new.update(base_flat(json.loads(cur.decode("utf-8"))))
    else:
        old, new = (flat(run_alloc(stem, True, True, False)) if STRONG else flat(run_alloc(stem, True, False)) if DEPTH else flat(run_alloc(stem, False))), flat(run_alloc(stem, True))
    mp = {}
    for k, ov in old.items():
        nv = new.get(k)
        if ov is None or nv is None or round(ov) == round(nv) or round(ov) < 100:
            continue
        s = fmt(ov)
        if s in mp and mp[s] != fmt(nv):
            mp[s] = None  # 같은 옛 숫자가 둘로 갈리면 자동으로 바꾸지 않는다
        else:
            mp.setdefault(s, fmt(nv))
    log, review = [], []

    def fn(text, path):
        t = text
        for o_, n_ in mp.items():
            if n_ is None:
                if re.search(rf"(?<![\d,]){re.escape(o_)}\s?(?:장|pcs)", t):
                    review.append(f"{path}: 옛 {o_}장이 둘 이상의 새 값으로 갈림 — 손으로 — {t[:160]}")
                continue
            t = re.sub(rf"(?<![\d,]){re.escape(o_)}(?=\s?(?:장|pcs))", n_, t)
        if t != text:
            def pct(m):
                a, b = float(m.group(1).replace(",", "")), float(m.group(4).replace(",", ""))
                if not a:
                    return m.group(0)
                p = (b / a - 1) * 100
                sg = "+" if p > 0 else ("−" if m.group(7) == "−" else "-") if p < 0 else ""
                return f"{m.group(1)}{m.group(2)}{m.group(3)}{m.group(4)}{m.group(5)}{m.group(6)}{sg}{abs(p):.1f}%"
            t = PCT.sub(pct, t)
            log.append(f"{path}\n  - {text}\n  + {t}")
            rest = PCT.sub("", t)
            if re.search(r"\d%|\d배", rest):
                review.append(f"{path}: %·배 확인 — {t}")
        return t

    walk(an, fn)
    if not dry:
        an_f.write_text(json.dumps(an, ensure_ascii=False, indent=1), encoding="utf-8")
        fields = fix_fields(stem, an)
        # 필드 % 가 바뀌었으면, 물량 숫자를 바꾼 문장 안의 같은 %만 바꾼다(다른 문장은 건드리지 않는다)
        pm = {}
        for p_, o_, n_ in fields:
            if p_.endswith("volume_pct") and not str(n_).startswith("실패"):
                pm.setdefault(f"{abs(float(o_)):.1f}%", set()).add(f"{abs(float(n_)):.1f}%")
        pm = {k: next(iter(v)) for k, v in pm.items() if len(v) == 1 and k != next(iter(v))}
        changed = {l.split("\n")[0] for l in log}

        def fp(text, path):
            if path not in changed:
                return text
            t = text
            for o_, n_ in pm.items():
                t = re.sub(rf"(?<![\d.]){re.escape(o_)}", n_, t)
            if t != text:
                log.append(f"{path} (% 맞춤)\n  - {text}\n  + {t}")
            return t
        walk(an, fp)
        an_f.write_text(json.dumps(an, ensure_ascii=False, indent=1), encoding="utf-8")
        fields += fix_fields(stem, an)
    else:
        fields = []
    rep = ROOT / f"review/{stem}_renumber.txt"
    rep.write_text("\n".join([f"# {stem} 숫자 맞추기(R18{'·R26 깊이' if DEPTH else ''})", "## 필드"] + [f"{p}: {o} → {n}" for p, o, n in fields]
                             + ["## 문장 바꿈"] + log + ["## 사람 확인"] + review), encoding="utf-8")
    print(f"[{stem}] 옛→새 숫자 {sum(1 for v in mp.values() if v)}개 · 문장 {len(log)}곳 · 필드 {len(fields)}개 · 확인 {len(review)}건 → {rep.name}")


STRONG = "--strong" in sys.argv   # R27: 출발 물량 규칙(scale.STRONG_START_RULE) 전후 비교
DEPTH = "--depth" in sys.argv   # R26: 깊이 규칙(scale.NEW_DEPTH_RULE) 전후 비교

if __name__ == "__main__":
    a = [x for x in sys.argv[1:] if not x.startswith("--") and not x.endswith(".json")]
    for s in a:
        renumber(s, dry="--dry" in sys.argv, old_pack=sys.argv[sys.argv.index("--old-pack") + 1] if "--old-pack" in sys.argv else None)

"""WJ 기준 확대 실행기 — 단계 순서를 코드로 고정하고 페이지×단계 상태표를 남긴다(12/9, agent/WJ_ROLLOUT_PLAN.md).

왜: 12/9 재부팅 뒤 빌드 옵션을 빠뜨려 옛 구조를 검수했고(--ui47 누락), 구성 판을 작성보다 먼저 계산해 페이지와 어긋났고,
    × 교정이 공식 화면 빌드보다 늦게 들어가 화면에 안 실렸다. 사람이 순서를 기억하지 않게 이 파일이 순서를 쥔다.

사용 (cwd 상관없음):
  python -X utf8 scripts/wj_pipeline.py pre  ST…   작성 전 코드 단계: 0 기준선 → 1 중국 API → 3 × 자동 교정
  python -X utf8 scripts/wj_pipeline.py post ST…   작성 뒤 코드 단계: 5 합치기 → 2 구성 판 → 6 검사 → 7 공식 빌드·3폭 검수 → 최종 관문
  python -X utf8 scripts/wj_pipeline.py status     상태표만 다시 쓴다(review/wj_rollout/_status.md)
  한 페이지씩 차례로 돌린다(공용 스크립트 동시 실행 금지). 한 단계라도 실패하면 그 페이지는 거기서 멈추고 다음 페이지로 간다.

통과 기준: 상태표의 '최종'이 ✓ = wj_standard_check --strict(공식 화면 포함) + qa_round 3폭 ✓ + validate 오류가 기준선보다 늘지 않음.
"""
import json
import re
import shutil
import subprocess
import sys
import time
from pathlib import Path

V3 = Path(__file__).resolve().parents[1]
V2S = V3.parent / "v2" / "scripts"
PY = sys.executable
RV = V3 / "review" / "wj_rollout"
ST_FILE = RV / "_status.json"
TXT = RV / "txt"
ACC = re.compile(r"^(BGX|BNE|CRB|CHK|ETC|HAT|HOB|LNR|POU|RUN|SBC|SNK|TOB|UBC)(_|$)")   # DS = 데님 스커트(의류) — 12/9 용품에서 뺌
BOARD_SKIP = {"SOX"}
STEPS = ["0 기준선", "1 중국 API", "3 × 교정", "4 작성", "5 합치기", "2 구성 판", "6 검사", "7 빌드·3폭", "최종"]


def kind(st):
    return "용품" if ACC.match(st) else ("S/S 의류" if st.endswith("_28S") else "F/W 의류")


def board_target(st):
    return kind(st) == "F/W 의류" and st not in BOARD_SKIP


def run(args, cwd=V3, timeout=1800):
    t = time.time()
    p = subprocess.run([PY, "-X", "utf8", *map(str, args)], cwd=cwd, capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=timeout)
    out = (p.stdout or "") + (p.stderr or "")
    return p.returncode, out, round(time.time() - t)


def load():
    return json.loads(ST_FILE.read_text(encoding="utf-8")) if ST_FILE.exists() else {}


def save(S):
    RV.mkdir(parents=True, exist_ok=True)
    ST_FILE.write_text(json.dumps(S, ensure_ascii=False, indent=1), encoding="utf-8")
    write_md(S)


def mark(S, st, step, ok, note=""):
    S.setdefault(st, {})[step] = dict(ok=ok, note=note[:300], at=time.strftime("%m/%d %H:%M"))
    save(S)
    print(f"  {'✓' if ok else '✗'} {st} {step}" + (f" — {note[:160]}" if note else ""))
    return ok


def val_errors(out, st):
    m = re.search(rf"\[{re.escape(st)}\][^\n]*오류 (\d+)", out)
    return int(m.group(1)) if m else None


def pre(st, S):
    print(f"[pre] {st}")
    rc, out, _ = run(["scripts/validate_analysis.py", st])
    n = val_errors(out, st)
    base = (S.get(st, {}).get("0 기준선") or {}).get("errors")
    if base is None:
        S.setdefault(st, {})["0 기준선"] = dict(ok=n is not None, errors=n, note=f"validate 오류 {n}", at=time.strftime("%m/%d %H:%M"))
        save(S)
        print(f"  ✓ {st} 0 기준선 — validate 오류 {n}")
    if (S.get(st, {}).get("1 중국 API") or {}).get("ok"):
        print(f"  · {st} 1 중국 API — 이미 통과, 다시 돌리지 않음(12/9 TR: 다시 돌리면 근거 위치를 다른 상품으로 옮기는 일이 있었음)")
    elif kind(st) == "F/W 의류":
        rc, out, _ = run(["scripts/china_api_attach.py", st])
        rc2, out2, _ = run(["scripts/china_api_refs.py", st]) if rc == 0 else (1, "", 0)
        if not mark(S, st, "1 중국 API", rc == 0 and rc2 == 0, (out + out2).strip().splitlines()[-1] if (out + out2).strip() else ""):
            return
    else:
        mark(S, st, "1 중국 API", True, "대상 아님(F/W 의류만)")
    rc, out, _ = run(["scripts/combo_fix.py", st])
    left = re.findall(r"남김[^\n]*", out)
    mark(S, st, "3 × 교정", rc == 0, (left[-1] if left else "남김 0"))


def post(st, S):
    print(f"[post] {st}")
    base = (S.get(st, {}).get("0 기준선") or {}).get("errors")
    if base is None:
        print(f"  ✗ {st}: 기준선 없음 — pre 먼저")
        return
    # 5 합치기: r55(PART 01 왜?·그래서) → 공식 빌드 → 화면 글 → r56(Summary·Lifestyle·Product …)
    notes = []
    if (V3 / f"plan/r55/{st}.json").exists():
        rc, out, _ = run(["plan/r55_seed.py", st])
        if rc:
            return mark(S, st, "5 합치기", False, "r55_seed 실패: " + out.strip()[-200:])
        notes.append("r55")
    if (V3 / f"plan/r56/{st}.json").exists():
        rc, out, _ = run(["scripts/build_site.py", st, "--ui47", "--out", "site_round"])
        if rc:
            return mark(S, st, "5 합치기", False, "빌드 실패: " + out.strip()[-200:])
        TXT.mkdir(parents=True, exist_ok=True)
        rc, out, _ = run(["scripts/page_text.py", st, "--site", str(V3 / "site_round"), "--out", str(TXT)])   # 기본 site/(옛 구조) 금지
        if rc:
            return mark(S, st, "5 합치기", False, "화면 글 실패: " + out.strip()[-200:])
        rc, out, _ = run(["plan/r56_seed.py", st, "--txt", str(TXT)])
        if rc:
            return mark(S, st, "5 합치기", False, "r56_seed 실패: " + out.strip()[-300:])
        notes.append("r56")
    mark(S, st, "5 합치기", True, "+".join(notes) or "합칠 작성본 없음")
    # 2 구성 판: 작성·합치기 뒤에 페이지 권고(plan_top·bridge) 기준으로 계산
    if board_target(st):
        rc, out, _ = run(["plan.py", st], cwd=V2S, timeout=1800)
        warn = [l for l in out.splitlines() if "!" in l]
        if rc or warn:
            return mark(S, st, "2 구성 판", False, (" / ".join(warn) or out.strip()[-200:]))
        shutil.copyfile(V2S.parent / f"plan/{st}.json", V3 / f"plan/{st}.json")
        pl = json.loads((V3 / f"plan/{st}.json").read_text(encoding="utf-8"))
        mark(S, st, "2 구성 판", True, f"권고 {pl['total']} · 빼기 {pl['summary']['out']} · 신규 {pl['summary']['new']} · {pl.get('fit_mode')}")
    else:
        mark(S, st, "2 구성 판", True, "대상 아님(" + ("SOX: RAW 없음" if st in BOARD_SKIP else kind(st)) + ")")
    # 6 검사: validate(기준선보다 늘지 않음) + 원본 완비(--no-round)
    rc, out, _ = run(["scripts/validate_analysis.py", st])
    n = val_errors(out, st)
    rc2, out2, _ = run(["scripts/wj_standard_check.py", "--strict", "--no-round", st])
    line = next((l for l in out2.splitlines() if l.startswith(st)), "")
    ok6 = n is not None and n <= base and rc2 == 0
    if not mark(S, st, "6 검사", ok6, f"validate 오류 {n}(기준 {base}) · {line.strip()}"):
        return
    # 7 공식 빌드 + 3폭 검수
    rc, out, _ = run(["scripts/build_site.py", st, "--ui47", "--out", "site_round"])
    if rc:
        return mark(S, st, "7 빌드·3폭", False, "빌드 실패: " + out.strip()[-200:])
    rc, out, _ = run(["scripts/qa_round.py", st, "--shot"], timeout=1800)
    if not mark(S, st, "7 빌드·3폭", rc == 0, next((l for l in out.splitlines() if l.startswith(("✓", "✗"))), out.strip()[-200:])):
        return
    rc, out, _ = run(["scripts/wj_standard_check.py", "--strict", st])
    line = next((l for l in out.splitlines() if l.startswith(st)), "").strip()
    rc3, out3, _ = run(["scripts/wj_conform.py", st], timeout=600)   # 12/9 WJ 화면 틀 대조(큰 제목·PART 번호·Product 주력·구성 판·빈 칸)
    line3 = next((l for l in out3.splitlines() if l.startswith(("✓", "✗"))), out3.strip()[-200:])
    mark(S, st, "최종", rc == 0 and rc3 == 0, f"{line} · WJ 틀 {line3}")


def write_md(S):
    rows = ["# WJ 기준 확대 — 페이지×단계 상태표 (wj_pipeline.py 가 자동으로 씀)", "",
            "공식 화면 = site_round (build_site 기본) · 로컬 확인 http://127.0.0.1:8765/<ST>.html (site_round 폴더를 띄웠을 때)", "",
            "| 묶음 | 페이지 | " + " | ".join(STEPS) + " |", "|" + "---|" * (len(STEPS) + 2)]
    order = {"F/W 의류": 0, "S/S 의류": 1, "용품": 2}
    for st in sorted(S, key=lambda s: (order[kind(s)], s)):
        cells = []
        for k in STEPS:
            v = S[st].get(k)
            cells.append("·" if not v else ("✓" if v.get("ok") else "✗"))
        rows.append(f"| {kind(st)} | {st} | " + " | ".join(cells) + " |")
    done = sum(1 for st in S if (S[st].get("최종") or {}).get("ok"))
    rows += ["", f"최종 통과 {done} / {len(S)}", "", "## ✗ 사유"]
    for st in sorted(S):
        for k in STEPS:
            v = S[st].get(k)
            if v and not v.get("ok"):
                rows.append(f"- {st} {k}: {v.get('note')}")
    (RV / "_status.md").write_text("\n".join(rows) + "\n", encoding="utf-8")


def trial(st, S):
    """작성 에이전트용 시험 합치기(12/9): 원본을 잠시 합쳐 validate·완비 검사를 보고 원본을 되돌린다. 상태표는 쓰지 않는다.
    r56 --check 는 문장 기준(숫자 수·품번·지역)을 보지 않아 묶음 ① 에서 합친 뒤에야 오류가 났다 → 이 명령으로 작성 단계에서 잡는다."""
    import tempfile
    base = (S.get(st, {}).get("0 기준선") or {}).get("errors")
    keep = {}
    for p in (V3 / f"analysis/{st}.json", V3 / f"analysis/layout/{st}.json"):
        if p.exists():
            keep[p] = p.read_bytes()
    out_all = []
    try:
        if (V3 / f"plan/r55/{st}.json").exists():
            rc, out, _ = run(["plan/r55_seed.py", st]); out_all.append(("r55", rc, out))
        if (V3 / f"plan/r56/{st}.json").exists():
            run(["scripts/build_site.py", st, "--ui47", "--out", "site_round"])
            TXT.mkdir(parents=True, exist_ok=True)
            run(["scripts/page_text.py", st, "--site", str(V3 / "site_round"), "--out", str(TXT)])
            rc, out, _ = run(["plan/r56_seed.py", st, "--txt", str(TXT)]); out_all.append(("r56", rc, out))
        rc, out, _ = run(["scripts/validate_analysis.py", st])
        n = val_errors(out, st)
        errs = [l.strip() for l in out.splitlines() if l.strip().startswith("✗")]
        rc2, out2, _ = run(["scripts/wj_standard_check.py", "--no-round", st])
        line = next((l for l in out2.splitlines() if l.startswith(st)), "").strip()
    finally:
        for p, b in keep.items():
            p.write_bytes(b)
    bad_seed = [f"{k} 실패: {o.strip()[-200:]}" for k, rc, o in out_all if rc]
    ok = not bad_seed and n is not None and base is not None and n <= base
    print(f"[trial] {st} {'✓' if ok else '✗'} validate 오류 {n}(기준 {base}) · {line}")
    for e in bad_seed + errs[:15]:
        print("   ", e)
    print("    (원본은 되돌렸습니다 — 구성 판 빠짐은 총괄 단계 몫)")
    return ok


def main(argv):
    if not argv:
        print(__doc__)
        return 1
    cmd, sts = argv[0], [a for a in argv[1:] if not a.startswith("--")]
    S = load()
    if cmd == "status":
        write_md(S)
        print((RV / "_status.md").read_text(encoding="utf-8"))
        return 0
    if cmd == "written":   # 작성 에이전트 산출물 확인 기록(사람이 확인 뒤)
        for st in sts:
            mark(S, st, "4 작성", True, "작성본 확인")
        return 0
    if cmd == "trial":
        oks = [trial(st, S) for st in sts]
        return 0 if all(oks) else 1
    for st in sts:
        (pre if cmd == "pre" else post)(st, S)
    write_md(S)
    bad = [st for st in sts if not all((S.get(st, {}).get(k) or {}).get("ok") for k in (STEPS[:3] if cmd == "pre" else STEPS[4:]))]
    print(f"\n{cmd}: {len(sts) - len(bad)} / {len(sts)} 통과" + (f" — ✗ {' '.join(bad)}" if bad else ""))
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))

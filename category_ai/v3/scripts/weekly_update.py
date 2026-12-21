"""카테고리 AI 주간 갱신 실행기 (12/7) — plan/WEEKLY_UPDATE_DESIGN.md 의 ①~⑧ 을 한 번에 돌린다(토큰 0, 파이썬만).

python -X utf8 scripts/weekly_update.py                 # 게시 목록(publish.py)의 전 페이지
python -X utf8 scripts/weekly_update.py --stems DJ,UBC  # 일부만
  --from STEP   : 그 단계부터 다시(snap build check diff auto page report) — 중간에 멈췄을 때
  --jobs N      : 새 pack 만들기 동시 실행 수(기본 3)
  --no-auto     : A 자동 교체를 하지 않고 등급·묶음까지만
  --prev DATE   : 지난주 판매 주를 직접 지정(기본: 진행 중 pack 의 가장 이른 판매 주, 같은 주 안에서는 review/weekly/_state.json 을 이어 씀)
  --close       : 게시까지 끝난 주를 닫음(다음 실행이 새 주로 시작)

① snap   지난주 pack·분석·화면 글을 history/<지난주 판매 주>/ 에 복사(이미 있으면 덮지 않음)
② build  build_pack → china_trend → scale(augment) · 그룹 개요 pack
③ check  이상 검사(F/W 판매 주가 넘어갔나 · RAW 모델 수 · 판매·입고 합계 급감) → 이상이면 그 STEM 은 지난주 pack 으로 되돌리고 멈춤
④ diff   pack_diff(지난주 ↔ 이번 주) → impact_map(문장 등급 A/B/C/D · 변경 묶음)
⑤ auto   A 숫자 교체(apply_edits) → 근거 값(sync_numbers) → 물량 필드(renumber) → 검증 오류가 늘면 되돌림
⑥ page   validate → build_site → check_page → page_text → 지난주 화면 글과 비교(바뀐 줄)
⑦ report review/weekly/<이번 주>/REPORT.md — 페이지별 등급 수·묶음 토큰·검사 결과·멈춘 STEM

결과물(분석·팩·리뷰)은 내부 판매 숫자를 담으므로 git 에 올리지 않는다. 게시(publish.py)는 사람이 보고서를 본 뒤.
"""
import hashlib
import json
import re
import shutil
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor
from datetime import date, timedelta
from pathlib import Path

V3 = Path(__file__).resolve().parents[1]
S = V3 / "scripts"
ROUND = V3 / "site_round"   # 12/9 R54: 새 라운드 화면(--ui47). 검사·화면 글·전주 비교는 이 폴더를 읽는다. 라운드 이름은 site_round/_ROUND.txt
sys.path.insert(0, str(S))
import acc_source as AS  # noqa: E402
import fetch_season as FS  # noqa: E402

PY = [sys.executable, "-X", "utf8"]
STEPS = ["snap", "build", "check", "diff", "auto", "page", "report"]
GROUPS = {"GRP_HEADWEAR": "HEADWEAR"}          # 그룹 개요(새 그룹 개요가 생기면 여기에)


def run(args, log=None, timeout=3600):
    r = subprocess.run(PY + [str(a) for a in args], cwd=V3, capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=timeout)
    out = (r.stdout or "") + (r.stderr or "")
    if log:
        with open(log, "a", encoding="utf-8") as f:
            f.write(f"\n$ {' '.join(map(str, args))}\n{out}")
    return r.returncode, out


def pages():
    """게시 대상 페이지 = 분석 파일과 팩이 함께 있는 STEM(시험본·그룹 개요 제외). 12/7: publish.py 의 고정 목록이 없어져 파일 기준으로."""
    skip = {"HD_A", "HD_B", "TR_codex"}
    return sorted(p.stem for p in (V3 / "analysis").glob("*.json")
                  if p.stem not in skip and not p.stem.startswith("GRP_") and not p.stem.endswith("_codex") and (V3 / "packs" / p.name).exists())


def jload(p):
    try:
        return json.loads(Path(p).read_text(encoding="utf-8"))
    except Exception:
        return None


def build_args(stem, meta):
    """지난주 pack 의 시즌으로 build_pack 인자를 다시 만든다(시즌을 코드에 박지 않음)."""
    item = stem.split("_")[0]
    m = re.search(r"_(\d\d[SF])$", stem)
    cy, base = meta["cy"], (meta.get("seasons") or {}).get("base")
    plan = m.group(1) if m else FS.shift_season(cy, 1)
    a = ["--items", ("ACC:" + item) if AS.is_acc(item) else item, "--sales", cy, "--plan", plan]
    if base and base != plan:
        a += ["--base", base]
    return a


def parse_validate(out):
    m = re.search(r"오류 (\d+) · 경고 (\d+)", out)
    return (int(m.group(1)), int(m.group(2))) if m else (None, None)


def parse_check(out):
    m = re.search(r"문제 (\d+) · 경고 (\d+)", out)
    return (int(m.group(1)), int(m.group(2))) if m else (None, None)


def get_path(obj, path):
    """'.a[0].b' 형식 경로의 값(없으면 None)"""
    for k, i in re.findall(r"\.([^.\[]+)|\[(\d+)\]", path):
        try:
            obj = obj[k] if k else obj[int(i)]
        except Exception:
            return None
    return obj


def add_checks_to_bundle(s, W, log):
    """검사가 잡은 것(자동 교체 뒤 남은 검증 오류·화면 오류)과 A?(값은 바뀌었는데 글 숫자와 1:1 로 안 맞는 문장)을 변경 묶음 끝에 붙인다."""
    bf = W / f"{s}_change_bundle.md"
    if not bf.exists():
        return
    t = bf.read_text(encoding="utf-8").split("\n## 검사가 잡은 것")[0].rstrip()
    v = [ln.strip() for ln in run([S / "validate_analysis.py", s])[1].splitlines() if ln.strip().startswith("✗")]
    c = [ln.strip() for ln in run([S / "check_page.py", s, "--site", ROUND, "--txt", W / "page_round"])[1].splitlines() if ln.strip().startswith("✗")]
    wk = jload(W / f"{s}_weekly.json") or {}
    an = jload(V3 / f"analysis/{s}.json") or {}
    aq = [p for p, o in (wk.get("keys") or {}).items() if o.get("grade") == "A?"]
    L = [t, "", f"## 검사가 잡은 것 — 반드시 고친다 (검증 {len(v)} · 화면 {len(c)})", ""]
    L += [f"- {x[:400]}" for x in v + c] or ["- 없음"]
    L += ["", f"## A? 한 번 보기 — 기대는 자료 값이 바뀌었지만 글 숫자와 1:1 로 안 맞는 문장 {len(aq)}개(맞으면 그대로 둔다)", ""]
    for p in aq[:80]:
        txt = get_path(an, p)
        L.append(f"- `{p}`: {str(txt)[:220] if txt is not None else '(경로 없음)'}")
    bf.write_text("\n".join(L) + "\n", encoding="utf-8")


def save_state(p, state):
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(json.dumps(state, ensure_ascii=False, indent=1), encoding="utf-8")


def main():
    a = sys.argv[1:]
    if any(x in ("-h", "--help") for x in a) or any(x.startswith("-") and x not in ("--stems", "--from", "--jobs", "--no-auto", "--prev", "--close") for x in a):
        return print(__doc__)
    opt = lambda k, d=None: a[a.index(k) + 1] if k in a else d  # noqa: E731
    stems = opt("--stems", "").split(",") if "--stems" in a else pages()
    stems = [s for s in stems if s]
    page_stems = [s for s in stems if s not in GROUPS]
    grp_stems = [s for s in stems if s in GROUPS]
    start = STEPS.index(opt("--from", "snap"))
    jobs = int(opt("--jobs", "3"))
    do = lambda st: STEPS.index(st) >= start  # noqa: E731

    # 지난주 = 지금 packs 의 F/W 판매 주(가장 늦은 sales_week)
    state_p = V3 / "review/weekly/_state.json"
    state = jload(state_p) or {}
    if "--close" in a:                                  # 게시까지 끝난 주를 닫는다 → 다음 실행은 새 주로 시작
        state["closed"] = True
        save_state(state_p, state)
        return print(f"{state.get('prev')} 다음 주 갱신을 닫음")
    if opt("--prev"):
        state = {"prev": opt("--prev"), "held": {}, "rows": {}}
    elif not state.get("prev") or state.get("closed"):
        # 지난주 = 판매가 진행 중인 pack 들 가운데 가장 이른 판매 주(일부만 갱신된 상태에서 다시 돌려도 같은 주를 잡음)
        weeks = []
        for s in page_stems:
            m = (jload(V3 / f"packs/{s}.json") or {}).get("meta", {})
            if (m.get("seasons") or {}).get("sales_closed") is False and m.get("sales_week"):
                weeks.append(m["sales_week"])
        state = {"prev": min(weeks), "held": {}, "rows": {}}
    prev = state["prev"]
    H = V3 / "history" / prev
    new_wk = (date.fromisoformat(prev) + timedelta(days=7)).isoformat()
    W = V3 / "review/weekly" / new_wk
    W.mkdir(parents=True, exist_ok=True)
    log = W / "run.log"
    held, rows = state["held"], state["rows"]
    save = lambda: save_state(state_p, state)  # noqa: E731
    print(f"지난주 {prev} → 이번 주 {new_wk} · 페이지 {len(page_stems)} · 그룹 {len(grp_stems)} · 기록 {W}")

    # ① 사본
    if do("snap"):
        n = 0
        for s in stems:
            for src, dst in ((f"packs/{s}.json", f"packs/{s}.json"), (f"packs/{s}.md", f"packs/{s}.md"),
                             (f"analysis/{s}.json", f"analysis/{s}.json"), (f"site/{s}.html", f"site/{s}.html")):
                sp, dp = V3 / src, H / dst
                if sp.exists() and not dp.exists():
                    dp.parent.mkdir(parents=True, exist_ok=True)
                    shutil.copy2(sp, dp)
                    n += 1
        # R54: 지난주 새 라운드 화면도 사본으로 — 전주 비교는 같은 화면 구조끼리
        for s in page_stems:
            sp, dp = ROUND / f"{s}.html", H / f"site_round/{s}.html"
            if sp.exists() and not dp.exists():
                dp.parent.mkdir(parents=True, exist_ok=True); shutil.copy2(sp, dp); n += 1
        if (ROUND / "_ROUND.txt").exists() and not (H / "site_round/_ROUND.txt").exists():
            shutil.copy2(ROUND / "_ROUND.txt", H / "site_round/_ROUND.txt")
        need_r = [s for s in page_stems if (H / f"site_round/{s}.html").exists() and not (H / f"page_round/{s}_page.txt").exists()]
        if need_r:
            import page_text
            page_text.dump(need_r, site_dir=H / "site_round", out_dir=H / "page_round")
        # 지난주 화면 글은 지난주 화면(사본 html)에서 바로 뽑는다(review/_page.txt 는 렌더러가 바뀐 뒤 안 다시 뽑았을 수 있음)
        need = [s for s in page_stems if (H / f"site/{s}.html").exists() and not (H / f"page/{s}_page.txt").exists()]
        if need:
            import page_text
            page_text.dump(need, site_dir=H / "site", out_dir=H / "page")
        miss = [s for s in page_stems if not (H / f"packs/{s}.json").exists()]
        if miss:
            sys.exit(f"사본 없는 STEM {miss} — 사본 없이는 진행하지 않는다")
        print(f"① 사본 {n}개 → {H}")
        save()

    # ② 새 pack
    if do("build"):
        def one(s):
            meta = jload(H / f"packs/{s}.json")["meta"]
            rc, out = run([S / "build_pack.py"] + build_args(s, meta), timeout=5400)
            ok = rc == 0 and (V3 / f"packs/{s}.json").exists()
            if ok:
                rc2, out2 = run([S / "china_trend.py", s])
                rc3, out3 = run([S / "scale.py", s])
                out += out2 + out3
                ok = rc2 == 0 and rc3 == 0
                # 12/18 R78: 분석이 RED·이너 라벨 확인표를 인용하는 페이지는 새 팩에도 다시 넣는다(빠지면 근거 경로가 깨짐)
                atxt = (V3 / f"analysis/{s}.json").read_text(encoding="utf-8") if (V3 / f"analysis/{s}.json").exists() else ""
                if ok and '"red.' in atxt:
                    rc4, out4 = run([S / "red_trend.py", s]); out += out4; ok = ok and rc4 == 0
                if ok and "inner_check" in atxt:
                    rc5, out5 = run([S / "inner_check.py", s]); out += out5; ok = ok and rc5 == 0
                if ok and "inner_combo" in atxt:
                    rc6, out6 = run([S / "inner_combo.py", s]); out += out6; ok = ok and rc6 == 0
            with open(log, "a", encoding="utf-8") as f:
                f.write(f"\n===== build {s} rc={rc}\n{out[-4000:]}")
            return s, ok, out.strip().splitlines()[-1:] if out.strip() else []
        with ThreadPoolExecutor(jobs) as ex:
            for s, ok, tail in ex.map(one, page_stems):
                print(f"② {s} {'OK' if ok else '실패'} {tail}")
                if not ok:
                    held[s] = "새 pack 만들기 실패 — run.log"
                    shutil.copy2(H / f"packs/{s}.json", V3 / f"packs/{s}.json")
        for g in grp_stems:
            rc, out = run([S / "build_group_pack.py", GROUPS[g]], log)
            print(f"② {g} {'OK' if rc == 0 else '실패'}")
            if rc != 0:
                held[g] = "그룹 pack 실패"
        save()

    # ③ 이상 검사
    if do("check"):
        for s in page_stems:
            if s in held:
                continue
            o, n = jload(H / f"packs/{s}.json"), jload(V3 / f"packs/{s}.json")
            om, nm = o["meta"], n["meta"]
            why = []
            closed = (om.get("seasons") or {}).get("sales_closed")
            if closed is False and nm.get("sales_week") <= om.get("sales_week"):
                why.append(f"판매 주가 그대로({nm.get('sales_week')})")
            ny_o = len(o["internal"].get("styles", {}).get("ny_all") or [])
            ny_n = len(n["internal"].get("styles", {}).get("ny_all") or [])
            if ny_n == 0 or (ny_o and ny_n < ny_o * 0.5):
                why.append(f"RAW 모델 {ny_o}→{ny_n}")
            for k in ("sale", "stor"):
                ov = (((o["internal"].get("summary") or {}).get("TTL") or {}).get("cy") or {}).get(k) or 0
                nv = (((n["internal"].get("summary") or {}).get("TTL") or {}).get("cy") or {}).get(k) or 0
                if ov and nv < ov * 0.7:
                    why.append(f"{k} {ov:,.0f}→{nv:,.0f}")
            if why:
                held[s] = "이상: " + " · ".join(why)
                shutil.copy2(H / f"packs/{s}.json", V3 / f"packs/{s}.json")
            rows.setdefault(s, {})["sales_week"] = f"{om.get('sales_week')}→{nm.get('sales_week')}"
            rows[s]["raw"] = f"{ny_o}→{ny_n}"
        print(f"③ 이상 {len([s for s in held if s in page_stems])}개: {held}")
        save()

    live = [s for s in page_stems if s not in held]

    # ④ 무엇이 바뀌었나 · 어느 문장이 닿나
    if do("diff"):
        for s in live:
            run([S / "pack_diff.py", s, "--old", H / f"packs/{s}.json", "--out", W / f"{s}_packdiff"], log)
            rc, out = run([S / "impact_map.py", s, "--diff", W / f"{s}_packdiff.json", "--outdir", W], log)
            wk = jload(W / f"{s}_weekly.json") or {}
            r = rows.setdefault(s, {})
            r.update(grades=wk.get("grades"), auto=wk.get("auto_numbers"), C=len(wk.get("C") or []), D=len(wk.get("D") or []),
                     bundle=wk.get("bundle_tokens"), diff_ok=rc == 0)
            pd = jload(W / f"{s}_packdiff.json") or {}
            r["changes"] = pd.get("n_changes")
            print(f"④ {s} 바뀐 값 {r['changes']} · 등급 {r['grades']} · D {r['D']} · 묶음 {r['bundle']}토큰")
        save()

    # ⑤ A 자동 반영
    if do("auto") and "--no-auto" not in a:
        for s in live:
            r = rows.setdefault(s, {})
            if r.get("D"):
                r["auto_note"] = "D 신호 — 자동 교체 안 함(전면 재분석 줄)"
                continue
            pre = V3 / f"analysis/{s}.json"
            bak = W / f"{s}_analysis_preA.json"
            shutil.copy2(pre, bak)
            e0, _ = parse_validate(run([S / "validate_analysis.py", s], log)[1])
            ef = W / f"{s}_weekly_auto_edits.json"
            if ef.exists() and (jload(ef) or {}).get("edits"):
                run([S / "apply_edits.py", s, ef], log)
            run([S / "sync_numbers.py", s], log)
            run([S / "renumber.py", s], log)
            e1, _ = parse_validate(run([S / "validate_analysis.py", s], log)[1])
            if e0 is not None and e1 is not None and e1 > e0:
                shutil.copy2(bak, pre)
                r["auto_note"] = f"자동 교체 뒤 검증 오류 {e0}→{e1} — 되돌림"
            else:
                r["auto_note"] = f"자동 반영(검증 오류 {e0}→{e1})"
            print(f"⑤ {s} {r['auto_note']}")
        save()

    # ⑥ 검사·화면
    if do("page"):
        rc, _ = run([S / "market_signals.py", "--pull"], log)
        if rc:
            raise SystemExit("시장 자료 갱신 실패. 이전 화면을 보존합니다. run.log를 확인하세요.")
        for s in live:
            r = rows.setdefault(s, {})
            r["validate"] = parse_validate(run([S / "validate_analysis.py", s], log)[1])
            rc, _ = run([S / "build_site.py", s, "--legacy"], log)   # 기존 site/ (공식본 사본 경로는 그대로 유지)
            # R54: 새 라운드 화면 — 이전 파일로 검사가 통과하지 않게 먼저 지우고 빌드, 성공·실패를 보고에 남긴다
            nh = ROUND / f"{s}.html"
            if nh.exists():
                nh.unlink()
            rc2, _ = run([S / "build_site.py", s, "--ui47", "--out", ROUND], log)
            ok2 = rc2 == 0 and nh.exists()
            r["round_build"] = "성공" if ok2 else f"실패(rc {rc2})"
            r["round_site"] = str(nh.relative_to(V3))
            PT = W / "page_round"
            if ok2:
                r["round_sha"] = hashlib.sha256(nh.read_bytes()).hexdigest()[:10]   # R55: 빌드한 파일 = 검사한 파일 = 게시할 파일인지 보고서에서 확인
                r["check"] = parse_check(run([S / "check_page.py", s, "--site", ROUND, "--txt", PT], log)[1])
                if hashlib.sha256(nh.read_bytes()).hexdigest()[:10] != r["round_sha"]:
                    r["round_build"] = "성공(검사 중 파일 바뀜 — 다시 실행)"
            else:
                r["check"] = ("새 라운드 build 실패", None)
            base = H / f"page_round/{s}_page.txt"
            if base.exists():
                bn = (H / "site_round/_ROUND.txt").read_text(encoding="utf-8").strip() if (H / "site_round/_ROUND.txt").exists() else "새 라운드"
                r["page_base"] = f"{bn} 화면(history/{prev}/site_round)"
            else:
                base = H / f"page/{s}_page.txt"
                r["page_base"] = f"기존 site/ 화면(history/{prev}/site — 화면 구조 다름, 첫 실행)"
            if ok2 and base.exists() and (PT / f"{s}_page.txt").exists():
                run([S / "impact_map.py", "--page-diff", base, PT / f"{s}_page.txt", "--out", W / f"{s}_page_diff.md"], log)
                t = (W / f"{s}_page_diff.md").read_text(encoding="utf-8") if (W / f"{s}_page_diff.md").exists() else ""
                r["page_lines"] = sum(1 for ln in t.splitlines() if ln.startswith(("+", "-")) and not ln.startswith(("+++", "---")))
            else:
                r["page_lines"] = "비교 안 함(새 화면 없음)" if not ok2 else "비교 안 함(전주 화면 글 없음)"
            add_checks_to_bundle(s, W, log)
            print(f"⑥ {s} 검증 {r['validate']} · 새 라운드 build {r['round_build']} · 화면 {r['check']} · 바뀐 줄 {r.get('page_lines')} · 비교 기준 {r.get('page_base')}")
        for g in grp_stems:
            if g in held:
                continue
            rc, out = run([S / "validate_group.py", g], log)
            rows.setdefault(g, {})["validate"] = parse_validate(out)
            run([S / "build_group_site.py", g], log)
        save()

    # ⑦ 보고서
    if do("report"):
        L = [f"# 카테고리 AI 주간 갱신 {new_wk} (지난주 {prev})", "",
             "등급: A 숫자 자동 교체 · B 문장 일부 수정 · C 새 근거 판단 · D 전면 재분석 신호. "
             "B·C 는 페이지마다 `<STEM>_change_bundle.md` 하나만 에이전트에게 준다. D 페이지는 이번 주 지난주 화면 유지 후보.", "",
             "| 페이지 | 판매 주 | RAW | 바뀐 값 | A | A? | B | C | D | 묶음 토큰 | 자동 반영 | 검증 오류·경고 | 새 라운드 build | 화면 문제·경고 | 바뀐 화면 줄 | 비교 기준 | 멈춤 |",
             "|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|"]
        tot = 0
        same, diff_ = 0, []
        for s in stems:
            r = rows.get(s, {})
            if r.get("round_sha"):
                now = ROUND / f"{s}.html"
                if now.exists() and hashlib.sha256(now.read_bytes()).hexdigest()[:10] == r["round_sha"]:
                    same += 1
                else:
                    diff_.append(s)
            g = r.get("grades") or {}
            tot += r.get("bundle") or 0
            L.append("| " + " | ".join(str(x) for x in (
                s, r.get("sales_week", ""), r.get("raw", ""), r.get("changes", ""), g.get("A", 0), g.get("A?", 0), g.get("B", 0),
                r.get("C", ""), r.get("D", ""), r.get("bundle", ""), r.get("auto_note", ""),
                "/".join(map(str, r.get("validate") or ())), (r.get("round_build", "") + (f" · {r['round_sha']}" if r.get("round_sha") else "")), "/".join(map(str, r.get("check") or ())), r.get("page_lines", ""),
                r.get("page_base", ""), held.get(s, ""))) + " |")
        # 12/8 기준 기록(analysis/ledger/<STEM>.json)이 있는 페이지: 바뀐 근거 → 연결된 제안·결정·첫 화면 판단만, 판단 뒤집힘·근거 없음은 보류
        lg = [s for s in stems if (V3 / f"analysis/ledger/{s}.json").exists() and (V3 / f"history/{prev}/packs/{s}.json").exists()]
        if lg:
            L += ["", "## 기준 기록(ledger) 영향 — agent/LEDGER_STANDARD.md", "", "| 페이지 | 상태 | 근거 바뀐 제안 | 판단 뒤집힘 | 보류 | 다시 볼 결정 | 첫 화면 핵심 판단 | 이전 판단 잔존 후보 |", "|---|---|---|---|---|---|---|---|"]
            for s in lg:
                rc, out = run([S / "ledger.py", "impact", s, "--old", V3 / f"history/{prev}/packs/{s}.json", "--bundle", W / f"{s}_weekly.json", "--apply"], log)
                try:
                    j = jload(V3 / f"review/ledger/{s}_impact.json")
                    L.append(f"| {s} | {j['status']} | {len(j['changed'])} | {len(j['flipped'])} | {len(j['hold'])} | {', '.join(j['decisions'])} | {', '.join(map(str, j['keys']))} | {len(j['residual'])} |")
                except Exception as ex:  # noqa: BLE001
                    L.append(f"| {s} | 보류(기록 계산 실패: {ex}) | | | | | | |")
        L += ["", f"- 변경 묶음 합계 약 {tot:,}토큰(에이전트 읽기 기준, 생각·쓰기·검토 별도).",
              f"- 사본: `history/{prev}/` · 기록: `review/weekly/{new_wk}/run.log`",
              f"- 화면 검사 입력: `{ROUND.relative_to(V3)}/<STEM>.html` → 화면 글 `review/weekly/{new_wk}/page_round/<STEM>_page.txt` → 전주 비교 `<STEM>_page_diff.md` (기준은 표의 '비교 기준')",
              f"- 같은 라운드 파일: 빌드 출력(`build_site.py --ui47 --out {ROUND.relative_to(V3)}`) = 화면 검사(`check_page.py --site {ROUND.relative_to(V3)}`) = 전주 비교 글 = 게시 폴더(`publish.py --site {ROUND.relative_to(V3)}`). "
              f"빌드 때 해시와 지금 파일 해시가 같은 페이지 {same}개" + (f", 다른 페이지 {', '.join(diff_)} — 보고서 뒤에 다시 빌드됨, 게시 전에 다시 실행" if diff_ else "") + ".",
              f"- 다음: B·C·D 처리(사람 확인) → 바뀐 화면 줄만 독립 검토 → 게시 `python -X utf8 scripts/publish.py --site {ROUND.relative_to(V3)} --rid Rnn --label \"…\" --note \"…\"` "
              f"(현재 페이지 v3/ 와 rounds/Rnn/ 에 같은 {ROUND.relative_to(V3)} 파일이 올라감 · publish.py 기본 폴더도 site_round)"]
        (W / "REPORT.md").write_text("\n".join(L) + "\n", encoding="utf-8")
        print(f"⑦ 보고서 {W / 'REPORT.md'}")


if __name__ == "__main__":
    main()

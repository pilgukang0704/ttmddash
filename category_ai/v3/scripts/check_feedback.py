# -*- coding: utf-8 -*-
"""사용자 지적 재발 점검 (12/15). 게시 전에 돌린다. 읽기 전용.

  python -X utf8 scripts/check_feedback.py            # 전 페이지
  python -X utf8 scripts/check_feedback.py SBC CRB    # 일부
  python -X utf8 scripts/check_feedback.py --public   # 공개 메인이 site_round 와 같은지도 확인

점검 항목(지적 → 검사)
 1. 헤드라인 근거→결론 (12/14): layout.category.head 가 있고, 이유 연결어가 있고 '니다 — ' 꼴이 아님
 2. 맨 위 결론 = 헤드라인 (12/15 R74): category.head 가 없으면 옛 짧은 focus.decision 이 뜸 → 오류
 3. 기준일 통일 (12/14): analysis as_of 가 페이지마다 다르면 경고
 4. 시험 물량 상한 (12/14 R72·R73): 판매 이력 없는 새 칸에 물량이 실렸는데 trial 상한이 없으면 목록으로 경고
    (시험이라 부르는 칸이면 plan_top.cells[].trial 에 직전 같은/비슷한 모델 판매 근거를 넣는다)
 5. 화면 옛 숫자: site_round/<STEM>.html 의 전체 권고 물량이 계산식 합계와 같은지
 6. (--public) 공개 index·페이지가 site_round 와 같은지 = 최신 라운드가 메인에 떠 있는지
"""
import ast, collections, glob, hashlib, json, os, re, subprocess, sys, urllib.request

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PY = sys.executable
REASON = re.compile(r"때문에|라서|여서|해서|아서|어서|려서|져서|워서|와서|돼서|므로|으니|기에|이라|았고|었고|였고|만큼|인데|는데|은데|지만|면서")
PUBLIC = "https://static-dashff.fnf.co.kr/mlb_ax/category_ai/v3/"


def load(p):
    with open(p, encoding="utf-8") as f:
        return json.load(f)


def layout_of(st):
    p = os.path.join(ROOT, "analysis", "layout", f"{st}.json")
    if os.path.exists(p):
        return load(p)
    return load(os.path.join(ROOT, "analysis", f"{st}.json")).get("layout") or {}


def alloc_cells(st):
    out = subprocess.run([PY, "-X", "utf8", os.path.join(ROOT, "scripts", "scale.py"), "--alloc", st],
                         capture_output=True, text=True, encoding="utf-8", cwd=ROOT,
                         env={**os.environ, "PYTHONIOENCODING": "utf-8"}).stdout
    cells, total = [], None
    for line in out.splitlines():
        m = re.match(r"\s*칸 (.+?): .*?계산 (\{.*\})\s*$", line)
        if m:
            try:
                cells.append((m.group(1), ast.literal_eval(m.group(2))))
            except Exception:
                pass
        m = re.search(r"전체 ([0-9.]+)장", line)
        if m:
            total = round(float(m.group(1)))
    return cells, total


def main():
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    pub = "--public" in sys.argv
    stems = args or sorted(os.path.basename(f)[:-5] for f in glob.glob(os.path.join(ROOT, "site_round", "*.html"))
                           if not os.path.basename(f).startswith(("GRP_", "index")))
    errs, warns = [], []
    asof = collections.Counter()
    for st in stems:
        A = load(os.path.join(ROOT, "analysis", f"{st}.json"))
        L = layout_of(st)
        head = ((L.get("category") or {}).get("head") or "").strip()
        if not head:
            errs.append(f"{st}: layout.category.head 없음 → 맨 위에 옛 짧은 결론이 뜸")
        elif "니다 — " in head or not REASON.search(head):
            errs.append(f"{st}: 맨 위 헤드라인이 근거→결론 순서 아님: {head[:60]}")
        asof[A.get("as_of")] += 1
        cells, total = alloc_cells(st)
        for name, calc in cells:
            for reg, c in calc.items():
                if not isinstance(c, dict) or not c.get("vol"):
                    continue
                if (c.get("n") or 0) == 0 and not c.get("trial_cap") and "④" in (c.get("how") or ""):
                    warns.append(f"{st}: 판매 이력 없는 라벨 조합 {name} {reg} {c['vol']:,.0f}pcs — 시험이면 trial 상한 근거 필요")
        html = os.path.join(ROOT, "site_round", f"{st}.html")
        if total and os.path.exists(html):
            s = open(html, encoding="utf-8").read()
            if f"{total:,}" not in s:
                warns.append(f"{st}: 화면에 계산식 전체 물량 {total:,}pcs 가 없음(옛 숫자 의심)")
    if len(asof) > 1:
        warns.append(f"기준일(as_of)이 페이지마다 다름: {dict(asof)}")
    if pub:
        for p in ["index"] + stems[:3]:
            loc = hashlib.md5(open(os.path.join(ROOT, "site_round", f"{p}.html"), "rb").read()).hexdigest()
            try:
                rem = hashlib.md5(urllib.request.urlopen(f"{PUBLIC}{p}.html?nocache={loc[:6]}", timeout=15).read()).hexdigest()
            except Exception as e:
                rem = f"오류 {e}"
            if rem != loc:
                errs.append(f"공개 {p}.html 이 site_round 와 다름 → 게시 안 됐거나 캐시")
    for w in warns:
        print("  △", w)
    for e in errs:
        print("  ✗", e)
    # 7. 문장 명확성 (12/16, agent/WRITING_STANDARD.md): 금지 표현 · 화면 코드 고정 문구
    import clarity_check as CC
    ccn = 0
    for st in stems:
        e, _ = CC.check_stem(st, "site_round")
        ccn += len(e)
        errs += [f"[문장] {x[:160]}" for x in e[:5]]
    code = CC.check_code()
    errs += [f"[문장·화면 코드] {x}" for x in code]
    if ccn > 5 * len(stems):
        warns.append(f"[문장] 금지 표현 총 {ccn}건 — scripts/clarity_check.py --stem 으로 전체 목록")
    print(f"[check_feedback] {len(stems)}페이지 · 오류 {len(errs)} · 경고 {len(warns)}")
    sys.exit(1 if errs else 0)


if __name__ == "__main__":
    main()

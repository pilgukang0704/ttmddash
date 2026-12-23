"""12/22 용품 v2 검사 — 사용: python -X utf8 scripts/ne_qa/acc_check.py UBC [UBC_28S ...]
agent/NE_ACC_V2_PLAN.md 기준. 화면(접힘 전부 펼친 글)과 원고(analysis/new/acc_v2/<STEM>.json)를 본다.
  오류: 의류 비교 문장 · '소진율' · 기간 표기 없음 · acc_v2 원고 없음/빈 칸 · 원고 숫자가 계산값(accp·calc·DNA 캐시)에 없음 · DNA 표 출처가 용품 구간이 아님 · 판정 문장이 계산 등급과 다름
  경고: 판매율 문장 비율(판매율이 주어인 문장 ÷ 판매 문장) 30% 넘음 · 100% 넘는 값에 이름(이니셜 대비 판매)이 없음
결과는 review/new/<STEM>_acccheck.md
"""
import json
import re
import sys
from pathlib import Path

from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "scripts"))


KEYS = ["s1", "s2", "s3", "s4", "s5"]
APP = re.compile(r"의류(처럼| 공통| 전체 아이템| DNA| 축| 전용| 기준|와 같은|와 달리|보다)")
CITE = re.compile(r"\[\d+\]")   # 시장 기사 인용 줄(의류·신발·모자 소매액 같은 기사 원문)은 제외
NUM = re.compile(r"(?<![\w.])[-+]?\d[\d,]*(?:\.\d+)?")


def nums_of(o, out):
    if isinstance(o, dict):
        for v in o.values():
            nums_of(v, out)
    elif isinstance(o, list):
        for v in o:
            nums_of(v, out)
    elif isinstance(o, bool) or o is None:
        return
    elif isinstance(o, (int, float)):
        f = float(o)
        out.update({round(f, 1), round(abs(f), 1), float(round(f)), float(round(abs(f)))})
    elif isinstance(o, str):
        for m in NUM.finditer(o):
            try:
                f = float(m.group(0).replace(",", ""))
                out.update({round(f, 1), round(abs(f), 1)})
            except ValueError:
                pass
    return out


def page_text(stem):
    with sync_playwright() as p:
        b = p.chromium.launch()
        pg = b.new_page(viewport={"width": 1440, "height": 1000})
        pg.goto((ROOT / "site_round" / f"{stem}.html").resolve().as_uri())
        try:
            pg.wait_for_function("document.body.getAttribute('data-accv2')==='1'", timeout=30000)
        except Exception:
            pass
        pg.wait_for_timeout(1200)
        pg.evaluate("document.querySelectorAll('details').forEach(d=>d.open=true)")
        pg.wait_for_timeout(600)
        t = pg.evaluate("document.body.innerText")
        ok = pg.evaluate("document.body.getAttribute('data-accv2')")
        b.close()
    return t, ok


def check(stem):
    err, warn = [], []
    A = json.loads((ROOT / "review/new" / f"{stem}_accp.json").read_text(encoding="utf-8"))
    C = json.loads((ROOT / "review/new" / f"{stem}_calc.json").read_text(encoding="utf-8"))
    df = ROOT / "cache/dna_acc" / f"{stem}.json"
    D = json.loads(df.read_text(encoding="utf-8")) if df.exists() else {"rows": []}
    vf = ROOT / "analysis/new/acc_v2" / f"{stem}.json"
    T = json.loads(vf.read_text(encoding="utf-8")) if vf.exists() else None
    pool = set()
    nums_of(A, pool), nums_of(C.get("plan", {}).get("acc", {}), pool), nums_of(D, pool)
    pool.update(float(x) for x in range(0, 61))   # 주 수·개수·날짜 같은 작은 정수
    if T is None:
        err.append("원고 analysis/new/acc_v2/<STEM>.json 없음")
    else:
        for k in KEYS:
            if not ((T.get(k) or {}).get("head") and (T.get(k) or {}).get("note")):
                err.append(f"원고 {k} head·note 빈 칸")
        for k in ("end", "dna_head"):
            if not T.get(k):
                err.append(f"원고 {k} 빈 칸")
        txt = json.dumps(T, ensure_ascii=False)
        bad = []
        for m in NUM.finditer(re.sub(r"\d{1,2}/\d{1,2}|\d{4}-\d\d-\d\d|\b\d\d[SF]\b|\d\dSS|\d\dFW|\d\d[SF]\b", " ", txt)):
            s = m.group(0)
            f = float(s.replace(",", ""))
            if round(f, 1) not in pool and round(abs(f), 1) not in pool:
                bad.append(s)
        if bad:
            err.append(f"원고 숫자 {len(bad)}개가 계산값(accp·calc·DNA)에 없음: {sorted(set(bad))[:12]}")
        srcs = {(r["dt"]) for r in D.get("rows") or []}
        for r in T.get("dna") or []:
            if not any(d in (r.get("src") or "") for d in srcs):
                err.append(f"DNA 표 출처가 용품 구간 날짜와 안 맞음: {r.get('src')}")
        if D.get("rows") and not T.get("dna"):
            err.append("용품 회의 구간이 있는데 DNA 대조 표(dna)가 비어 있음")
        # 판정 문장 — '<칸> … 호조/부진' 이 계산 등급과 같은지(한국·중국 이름이 같은 문장에 있을 때)
        cls = {}
        for r in ("KOR", "CHN"):
            for o in A["regions"][r]["cells"]:
                if o.get("cy"):
                    cls[(r, f'{o["lifestyle"]} × {o["cell"]}')] = o["cy"].get("class")
        for sent in re.split(r"(?<=[.다])\s", txt):
            for (r, nm), c in cls.items():
                rk = {"KOR": "한국", "CHN": "중국"}[r]
                if rk in sent and nm in sent:
                    for w in ("호조", "부진"):
                        if re.search(re.escape(nm) + r"[^.]{0,40}" + w, sent) and c != w and sent.count(rk) == 1 and not re.search(r"(한국|중국)", sent.replace(rk, "", 1)):
                            err.append(f"판정 다름: {rk} {nm} 는 계산 {c}인데 원고 '{w}' — {sent[:80]}")
    t, ok = page_text(stem)
    if ok != "1":
        err.append("화면에 용품 v2 블록이 붙지 않음(data-accv2)")
    lines = [x for x in t.split("\n") if x.strip()]
    for x in lines:
        if APP.search(x) and not CITE.search(x):
            err.append(f"의류 비교 문장: {x[:100]}")
        if "소진율" in x or "소진 속도" in x:
            err.append(f"'소진율' 남음: {x[:100]}")
    sn = "FW" if not stem.endswith("_28S") else "28S"
    if "같은 기간" not in t or "기간 판매" not in t:
        err.append("기간 판매·같은 기간 표기 없음")
    sales = [x for x in lines if re.search(r"판매", x) and len(x) > 30]
    st_lead = [x for x in sales if re.match(r"^[^.,]{0,40}판매율(은|이|도)", x)]
    ratio = len(st_lead) / len(sales) * 100 if sales else 0
    if ratio > 30:
        warn.append(f"판매율이 주어인 줄 {len(st_lead)}/{len(sales)}({ratio:.0f}%) — 기간 판매를 앞에")
    for x in lines:
        if "\t" in x:   # 표 줄은 머리글에 이름이 있다
            continue
        for m in re.finditer(r"(?<![\d.,])(\d{3,}\.\d)%", x):
            if float(m.group(1)) > 100 and "이니셜 대비" not in x and "증감" not in x and not re.search(r"[+−-]\s*" + re.escape(m.group(1)), x):
                warn.append(f"100% 넘는 값 이름 없음: {x[:90]}")
                break
    n_st = t.count("판매율")
    rep = [f"# {stem} 용품 v2 검사", "", f"- 오류 {len(err)} · 경고 {len(warn)} · 화면 '판매율' {n_st}회 · '기간 판매' {t.count('기간 판매')}회 · 시즌 {sn}", ""]
    rep += [f"- 오류: {e}" for e in err] + [f"- 경고: {w}" for w in warn[:30]]
    (ROOT / "review/new" / f"{stem}_acccheck.md").write_text("\n".join(rep), encoding="utf-8")
    return err, warn


if __name__ == "__main__":
    bad = 0
    for s in sys.argv[1:]:
        e, w = check(s)
        bad += len(e)
        print(s, "오류", len(e), "경고", len(w))
        for x in e[:15]:
            print("  E", x)
        for x in w[:6]:
            print("  W", x)
    sys.exit(1 if bad else 0)

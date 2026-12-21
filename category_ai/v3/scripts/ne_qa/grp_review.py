"""12/22 그룹 개요 새 판(GRP_*) 검토 — review.py 는 품목 페이지(r84·발표본) 전용이라 그룹 페이지는 이 스크립트로 본다.
  python -X utf8 scripts/ne_qa/grp_review.py [GRP_HEADWEAR ...]
검사: 화면 오류 · 접힘 모두 펼친 전체 글(review/new/<G>_fulltext.txt) · clarity_check.scan_text 오류 · 화면 필드 이름/snake_case
      · 합계 대조(calc 파일에서 따로 다시 더한 값이 화면 합계 줄과 같은지) · 하위 페이지 링크(파일 · #c7 자리) · 첫 화면 캡처
결과 review/new/<G>_review.md ('## 문제 없음' 이면 status.py 검토 ○)
"""
import json
import re
import sys
from pathlib import Path

from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "scripts"))
import clarity_check as cc  # noqa: E402
from ne_group import GROUPS  # noqa: E402

SNAKE = re.compile(r"(?<![A-Za-z0-9_/.:=-])[a-z]+(?:_[a-z0-9]+)+(?![A-Za-z0-9_])")
CODE = re.compile(r"\b(region_F|alloc|stor_cy|models_to|models_base|plan_top|calc|undefined|NaN|None)\b")


def recompute(stems):
    """ne_group 과 별개로 calc 원본만 다시 더한다."""
    out = {}
    for key, cond in (("28S", lambda s: s.endswith("_28S")), ("27FW", lambda s: not s.endswith("_28S")), ("all", lambda s: True)):
        t = {"KOR": 0, "CHN": 0, "SEA": 0, "total": 0}
        st = {"KOR": 0, "CHN": 0, "SEA": 0, "total": 0}
        for s in stems:
            if not cond(s):
                continue
            al = json.loads((ROOT / f"review/new/{s}_calc.json").read_text(encoding="utf-8"))["plan"]["acc"]["alloc"]
            for k in t:
                t[k] += int(al["total"][k])
                st[k] += int(round(al["stor_cy"][k] or 0))
        out[key] = (t, st)
    return out


def main(gs):
    with sync_playwright() as p:
        b = p.chromium.launch()
        for g in gs:
            stems = GROUPS[g][3]
            page = ROOT / "site_round" / f"{g}.html"
            rep, bad = [], []
            pg = b.new_page(viewport={"width": 1440, "height": 1000})
            errs = []
            pg.on("pageerror", lambda e: errs.append(str(e)))
            pg.on("console", lambda m: errs.append(m.text) if m.type == "error" else None)
            pg.goto(page.as_uri())
            pg.wait_for_timeout(1200)
            shot = ROOT / "review/new" / f"{g}_first.png"
            pg.screenshot(path=str(shot))
            pg.evaluate("document.querySelectorAll('details').forEach(d=>d.open=true)")
            pg.wait_for_timeout(300)
            pg.screenshot(path=str(ROOT / "review/new" / f"{g}_full.png"), full_page=True)
            txt = pg.evaluate("document.querySelector('main').innerText")
            (ROOT / "review/new" / f"{g}_fulltext.txt").write_text(txt, encoding="utf-8")
            rep.append(f"- 화면 오류: {len(errs)}건" + (f" {errs[:3]}" if errs else ""))
            if errs:
                bad.append("화면 오류")
            ce, cw = [], []
            cc.scan_text("화면", "", txt, ce, cw)
            rep.append(f"- clarity_check.scan_text: 오류 {len(ce)} · 경고 {len(cw)}")
            rep += [f"  - {x}" for x in ce + cw]
            if ce:
                bad.append(f"clarity 오류 {len(ce)}")
            sn = sorted(set(SNAKE.findall(txt)) | set(m.group(0) for m in CODE.finditer(txt)))
            rep.append(f"- 필드 이름·snake_case: {sn or '없음'}")
            if sn:
                bad.append("필드 이름")
            # 합계 대조: 화면 합계 줄 숫자 = calc 원본 합
            rc = recompute(stems)
            for key, lab in (("28S", "28S 합계"), ("27FW", "27FW 합계"), ("all", "두 시즌 합계")):
                t, st = rc[key]
                m = re.search(re.escape(lab) + r"\s*\n?\s*\d+페이지\s*(.+)", txt)
                line = m.group(1) if m else ""
                nums = [int(x.replace(",", "")) for x in re.findall(r"\d[\d,]{3,}", line)]
                want = [t["KOR"], t["CHN"], t["SEA"], t["total"], st["total"]]
                ok = all(w in nums for w in want if w >= 1000)
                rep.append(f"- 합계 대조 {lab}: calc 원본 합 한국 {t['KOR']:,} · 중국 {t['CHN']:,} · 동남아 등 {t['SEA']:,} · 합계 {t['total']:,} · 입고 {st['total']:,} → 화면 {'같음' if ok else '다름'}")
                if not ok:
                    bad.append(f"합계 다름 {lab}")
            # 링크
            hrefs = pg.evaluate("[...document.querySelectorAll('main a[href]')].map(a=>a.getAttribute('href'))")
            files = sorted({h.split("#")[0] for h in hrefs if h and not h.startswith("#") and h.split("#")[0].endswith(".html")})
            miss = [f for f in files if not (ROOT / "site_round" / f).exists()]
            rep.append(f"- 하위 페이지 링크: 파일 {len(files)}개 · 없는 파일 {miss or '없음'}")
            if miss:
                bad.append("링크 파일 없음")
            if set(f[:-5] for f in files) != set(stems):
                bad.append(f"링크 대상이 그룹 품목과 다름 {sorted(set(f[:-5] for f in files) ^ set(stems))}")
            anc = []
            for s in stems:
                q = b.new_page(viewport={"width": 1440, "height": 1000})
                q.goto((ROOT / "site_round" / f"{s}.html").as_uri() + "#c7")
                try:
                    q.wait_for_function("document.body.getAttribute('data-r84')==='1'", timeout=20000)
                    t7 = q.evaluate("(()=>{const e=document.getElementById('c7');return e?e.textContent.replace(/\s+/g,' ').slice(0,60):''})()")
                except Exception as e:
                    t7 = f"오류 {e}"
                if "PART 05" not in t7 or "결정" not in t7:
                    anc.append(f"{s}:{t7[:20]}")
                q.close()
            rep.append(f"- 품목 페이지 #c7(PART 05 결정) 자리: {len(stems) - len(anc)}/{len(stems)} 확인" + (f" 문제 {anc}" if anc else ""))
            if anc:
                bad.append("결정 자리 링크")
            rep.append(f"- 첫 화면 캡처: review/new/{g}_first.png · 전체(접힘 펼침): review/new/{g}_full.png")
            out = [f"# {g} 검토(자동) — 12/22 그룹 개요 새 판", ""] + rep + [""] + (["## 문제 없음"] if not bad else ["## 문제"] + [f"- {x}" for x in bad])
            (ROOT / "review/new" / f"{g}_review.md").write_text("\n".join(out) + "\n", encoding="utf-8")
            print(g, "문제 없음" if not bad else bad)
            pg.close()
        b.close()


if __name__ == "__main__":
    main(sys.argv[1:] or list(GROUPS))

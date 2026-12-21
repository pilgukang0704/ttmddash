"""빌드된 화면 텍스트 전체(접힘 포함)를 review/clarity/<STEM>_page.txt 로 뽑는다 — 사람 읽기 단계용(WRITING_STANDARD §3).
usage: python scripts/page_text.py <STEM> [--src site_round]"""
import sys
from pathlib import Path
from playwright.sync_api import sync_playwright
ROOT = Path(__file__).resolve().parents[1]
def main():
    a = sys.argv[1:]; src = "site_round"; out = ROOT / "review/clarity"
    for f in ("--src", "--site"):                    # 12/18: check_page.py 가 --site <폴더> --out <폴더> 로 부른다
        if f in a:
            i = a.index(f); src = a[i + 1]; del a[i:i + 2]
    if "--out" in a:
        i = a.index("--out"); out = Path(a[i + 1]); del a[i:i + 2]
    out.mkdir(parents=True, exist_ok=True)
    with sync_playwright() as p:
        b = p.chromium.launch()
        for st in a:
            pg = b.new_page(viewport={"width": 1440, "height": 1000}); errs = []
            pg.on("pageerror", lambda e: errs.append(str(e)))
            pg.goto((ROOT / src / f"{st}.html").as_uri()); pg.wait_for_timeout(2500)
            pg.evaluate("document.querySelectorAll('details').forEach(d=>d.open=true)")
            t = pg.inner_text("body"); (out / f"{st}_page.txt").write_text(t, encoding="utf-8")
            print(f"[{st}] {len(t.splitlines())}줄 · 스크립트 오류 {len(errs)}" + (f" {errs[:2]}" if errs else "")); pg.close()
        b.close()

# 12/21: weekly_update.py 가 부르는 옛 dump(파트별 글, 전주 비교 형식) — 12/16 개편 때 빠져 주간 갱신이 멈췄음
JS = """(()=>{document.querySelectorAll('details').forEach(d=>d.open=true);
 const out=[]; const secs=[...document.querySelectorAll('main section, main .part, main [id^=c], main #top, main #ov')];
 const seen=new Set();
 for(const s of secs){ if(seen.has(s)) continue; let p=s.parentElement, inner=false; while(p){ if(seen.has(p)){inner=true;break} p=p.parentElement } if(inner) continue; seen.add(s);
   const t=(s.innerText||'').replace(/\\n{3,}/g,'\\n\\n').trim(); if(t) out.push('### ['+(s.id||s.className||'')+']\\n'+t); }
 return out.length?out.join('\\n\\n'):document.querySelector('main').innerText;})()"""


def dump(stems, site_dir=None, out_dir=None):
    out = Path(out_dir) if out_dir else ROOT / "review"
    site = Path(site_dir).resolve() if site_dir else ROOT / "site"
    out.mkdir(parents=True, exist_ok=True)
    with sync_playwright() as p:
        b = p.chromium.launch()
        for st in stems:
            pg = b.new_page(viewport={"width": 1400, "height": 900})
            pg.goto((site / f"{st}.html").as_uri(), wait_until="networkidle")
            pg.wait_for_timeout(1200)
            txt = pg.evaluate(JS)
            (out / f"{st}_page.txt").write_text(txt, encoding="utf-8")
            print(f"[{st}] {out.name}/{st}_page.txt {len(txt):,}자")
        b.close()



if __name__ == "__main__":
    main()

"""독자 검토용 — 만든 화면(site/<STEM>.html)을 브라우저로 열어, 접힌 내용까지 펼친 본문 글을 파트별로 뽑는다 (규칙서 3-T ⑤).

결과: v3/review/<STEM>_page.txt  (READER_REVIEW.md 의 검토자가 이 파일을 읽는다)
실행: python -X utf8 v3/scripts/page_text.py TR_28S DJ ...
"""
import sys
from pathlib import Path

from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parents[1]
CHROME = r"C:/Program Files/Google/Chrome/Application/chrome.exe"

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
        b = p.chromium.launch(executable_path=CHROME)
        for st in stems:
            pg = b.new_page(viewport={"width": 1400, "height": 900})
            pg.goto((site / f"{st}.html").as_uri(), wait_until="networkidle")
            pg.wait_for_timeout(1200)
            txt = pg.evaluate(JS)
            (out / f"{st}_page.txt").write_text(txt, encoding="utf-8")
            print(f"[{st}] {out.name}/{st}_page.txt {len(txt):,}자")
        b.close()


if __name__ == "__main__":
    a = sys.argv[1:]; kw = {}
    for flag, key in (("--site", "site_dir"), ("--out", "out_dir")):   # 12/9 R54: 새 라운드 화면 폴더·글 폴더
        if flag in a:
            j = a.index(flag); kw[key] = a[j + 1]; del a[j:j + 2]
    dump(a or ["DJ"], **kw)

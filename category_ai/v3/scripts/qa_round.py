"""공식 화면(site_round) 3폭 자동 검수 — 12/9 (1100·1900을 사람이 브라우저로 보다가 옛 구조를 검수한 실수 재발 방지).

사용: python -X utf8 scripts/qa_round.py DJ WJ ... [--shot] [--widths 1100,1440,1900]
  폭마다 페이지를 열고 접힘(details)을 모두 펼친 뒤 잰다. 종료코드 1 = ✗ 있음.
  --shot : review/qa_round/<ST>/<폭>_<번호>.png 로 파트별 캡처(사람 눈 검수용)
결과: review/qa_round/<ST>.json (폭별 결과) — wj_pipeline.py 상태표가 읽는다.

점검(✗)
  WJ 틀     : window.__U47 없음(옵션 없이 옛 구조로 빌드한 화면)
  JS 오류   : 페이지 스크립트 오류(pageerror)
  가로 넘침 : 문서가 화면 폭보다 넓음 · 스크롤 상자 밖으로 나간 요소
  쉼표 없음 : 표 칸 숫자가 1,000 이상인데 쉼표 없이 나옴(예: 186939.0)
  구성 판   : plan/<ST>.json 이 있는데 #grid3 칸이 안 그려짐 · 판 합계 ≠ 판 자료 total
  사진      : 다 읽힌 뒤 깨진 사진(naturalWidth 0) — 한 번 더 받아도 깨질 때만
"""
import json
import sys
from pathlib import Path
from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parents[1]
SITE = ROOT / "site_round"

JS = r"""async()=>{
 document.querySelectorAll('details').forEach(d=>d.open=true);
 await new Promise(r=>setTimeout(r,700));
 const de=document.documentElement, vw=de.clientWidth, out={};
 out.u47=!!window.__U47;
 out.hscroll=de.scrollWidth>vw+1;
 const scrollable=e=>{let p=e.parentElement; while(p){const o=getComputedStyle(p).overflowX; if(o==='auto'||o==='scroll'||o==='hidden') return true; p=p.parentElement;} return false;};
 out.wide=[...document.querySelectorAll('body *')].filter(e=>{const r=e.getBoundingClientRect(); return r.width>0&&r.right>vw+2&&getComputedStyle(e).position!=='fixed'&&!scrollable(e);}).slice(0,6).map(e=>(e.id||String(e.className).split(' ')[0]||e.tagName)+':'+Math.round(e.getBoundingClientRect().right));
 out.noComma=[...document.querySelectorAll('td')].filter(t=>/^-?\d{4,}(\.\d+)?$/.test(t.innerText.trim())&&!/^(19|20)\d\d$/.test(t.innerText.trim())).slice(0,6).map(t=>(t.previousElementSibling?t.previousElementSibling.innerText.slice(0,24)+' = ':'')+t.innerText.trim());
 const g=document.getElementById('grid3');
 out.grid3=g?[...g.querySelectorAll('[data-c3]')].length:-1;
 let tot=0; if(g) g.querySelectorAll('[data-c3] .n').forEach(n=>{const m=n.innerText.match(/→\s*(\d+)/); if(m) tot+=+m[1];});
 out.grid3_total=tot;
 out.plan_total=(window.P&&P.plan3)?P.plan3.total:null;
 let br=[...document.images].filter(i=>i.complete&&i.naturalWidth===0&&i.src&&!i.src.startsWith('data:'));
 if(br.length){ br.forEach(i=>{const s=i.src; i.src=''; i.src=s;}); await new Promise(r=>setTimeout(r,4000)); br=br.filter(i=>i.complete&&i.naturalWidth===0); }   // 외부 사진 서버 일시 실패는 한 번 더 받아 본다
 out.brokenImg=br.slice(0,4).map(i=>i.src.split('/').slice(-2).join('/'));
 out.height=de.scrollHeight;
 return out;}"""


def judge(st, r):
    bad = []
    if not r["u47"]:
        bad.append("WJ 틀 아님(__U47 없음)")
    if r["errors"]:
        bad.append(f"JS 오류 {len(r['errors'])}")
    if r["hscroll"] or r["wide"]:
        bad.append("가로 넘침 " + " ".join(r["wide"][:3]))
    if r["noComma"]:
        bad.append(f"쉼표 없음 {len(r['noComma'])} 예: {r['noComma'][0]}")
    if (ROOT / f"plan/{st}.json").exists():
        if r["grid3"] <= 0:
            bad.append("구성 판 안 그려짐")
        elif r["plan_total"] is not None and r["grid3_total"] != r["plan_total"]:
            bad.append(f"구성 판 합계 {r['grid3_total']} ≠ 자료 {r['plan_total']}")
    if r["brokenImg"]:
        bad.append(f"깨진 사진 {len(r['brokenImg'])}")
    return bad


def main(argv):
    stems = [a for a in argv if not a.startswith("--")]
    widths = [1100, 1440, 1900]
    if "--widths" in argv:
        v = argv[argv.index("--widths") + 1]
        widths = [int(x) for x in v.split(",")]
        stems = [s for s in stems if s != v]
    shot = "--shot" in argv
    od = ROOT / "review" / "qa_round"
    od.mkdir(parents=True, exist_ok=True)
    nbad = 0
    with sync_playwright() as p:
        br = p.chromium.launch()
        for st in stems:
            f = SITE / f"{st}.html"
            if not f.exists():
                print(f"✗ {st}: site_round/{st}.html 없음 — build_site.py {st} 먼저")
                nbad += 1
                continue
            res = {}
            for w in widths:
                pg = br.new_page(viewport={"width": w, "height": 900})
                errs = []
                pg.on("pageerror", lambda e, errs=errs: errs.append(str(e)[:160]))
                pg.goto(f.as_uri(), wait_until="networkidle", timeout=120000)
                pg.wait_for_function("document.readyState==='complete'", timeout=60000)
                pg.wait_for_timeout(1200)
                r = pg.evaluate(JS)
                r["errors"] = errs
                r["bad"] = judge(st, r)
                res[w] = r
                if shot:
                    sd = od / st
                    sd.mkdir(exist_ok=True)
                    for i, h in enumerate(pg.query_selector_all("main section.rsec.part, #grid3")):
                        try:
                            h.screenshot(path=str(sd / f"{w}_{i:02d}.png"))
                        except Exception:
                            pass
                pg.close()
            bad = {w: r["bad"] for w, r in res.items() if r["bad"]}
            nbad += bool(bad)
            print(f"{'✗' if bad else '✓'} {st}: " + (" | ".join(f"{w}px " + " · ".join(b) for w, b in bad.items()) or "3폭 문제 0 (" + ", ".join(f"{w}px 구성판 {res[w]['grid3']}칸" if res[w]['grid3'] >= 0 else f"{w}px" for w in widths) + ")"))
            (od / f"{st}.json").write_text(json.dumps(res, ensure_ascii=False, indent=1), encoding="utf-8")
        br.close()
    return 1 if nbad else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))

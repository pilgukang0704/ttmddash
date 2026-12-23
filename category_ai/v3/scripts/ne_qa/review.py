"""12/21 새 판 카테고리 검토(자동 부분) — 사용: python -X utf8 scripts/ne_qa/review.py SM_28S
NE_FULL_ROLLOUT_PLAN.md 4절 검사표 1~8·10 중 자동으로 볼 수 있는 것을 한 번에 돌리고 review/new/<STEM>_review.md 에 남긴다.
9번(펼친 전체 글 읽기)은 사람이 review/new/<STEM>_fulltext.txt 를 읽는다.
"""
import json
import re
import subprocess
import sys
from pathlib import Path

from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parents[2]
PY = sys.executable
QA = ROOT / "scripts/ne_qa"
SNAKE = re.compile(r"(?<![A-Za-z0-9_/.:=-])[a-z]+(?:_[a-z0-9]+)+(?![A-Za-z0-9_])")
CODE = re.compile(r"\b(FUNCTION_G|DENIER_YARN|FABRIC_BLEND|FIBER_CONTENT|SLOT\d_NM|LENGTH_NM|FIT_INFO1|GRAPHIC_DETAIL|PRDT_WEIGHT|NECK_TYPE|FB_WEIGHT|undefined|NaN)\b")


def run(args):
    r = subprocess.run([PY, "-X", "utf8"] + args, capture_output=True, text=True, encoding="utf-8", cwd=ROOT)
    return (r.stdout or "") + (r.stderr or "")


def main(stem):
    page = ROOT / "site_round" / f"{stem}.html"
    r84 = ROOT / "new/r79" / f"{stem}_r84.html"
    r80 = ROOT / "new/r79" / f"{stem}_r80.html"
    deck = ROOT / "site_round/presentations" / f"{stem}_summary.html"
    rep, bad = [], []
    same = page.read_bytes() == r84.read_bytes()
    rep.append(f"- 게시 폴더 = 새 판 최종(r84): {'같음' if same else '다름'}")
    if not same:
        bad.append("site_round 가 r84 와 다름")
    with sync_playwright() as p:
        b = p.chromium.launch()
        # 화면(1440): 오류·처음 접힘·사진·전체 글·다이제스트 수치
        pg = b.new_page(viewport={"width": 1440, "height": 1000}); errs = []
        pg.on("pageerror", lambda e: errs.append(str(e)))
        pg.goto(page.as_uri()); pg.wait_for_function("document.body.getAttribute('data-r84')==='1'", timeout=20000); pg.wait_for_timeout(800)
        opened = pg.evaluate("document.querySelectorAll('details[open]').length")
        dig = pg.evaluate((QA / "dig.js").read_text(encoding="utf-8"))
        imgs = pg.evaluate("[...document.images].filter(i=>i.src&&!i.src.startsWith('data:')).length")
        broken = pg.evaluate("[...document.images].filter(i=>i.complete&&i.naturalWidth===0&&i.src&&!i.src.startsWith('data:')).map(i=>i.src)")
        ins = pg.evaluate("(()=>{const e=document.querySelector('#ptH');return e?e.innerText:''})()")
        pg.evaluate("document.querySelectorAll('details').forEach(d=>d.open=true)")
        psrc = pg.evaluate("(()=>{const c={IG:0,RED:0};document.querySelectorAll('img').forEach(i=>{const s=i.getAttribute('src')||'';if(s.includes('rednote'))c.RED++;else if(s.includes('trend_dashboard'))c.IG++});return c})()")
        txt = pg.evaluate("document.body.innerText")
        (ROOT / "review/new" / f"{stem}_fulltext.txt").write_text(txt, encoding="utf-8")
        # 원본(r80) 사진 수
        p0 = b.new_page(viewport={"width": 1440, "height": 1000})
        p0.goto(r80.as_uri()); p0.wait_for_timeout(6000)
        img0 = p0.evaluate("[...document.images].filter(i=>i.src&&!i.src.startsWith('data:')).length")
        # 모바일 390
        pm = b.new_page(viewport={"width": 390, "height": 844})
        pm.goto(page.as_uri()); pm.wait_for_timeout(6000)
        sw = pm.evaluate("document.documentElement.scrollWidth")
        # 클릭: 스타일 카드
        clk = []
        for sel in ["#c2r .r82pc", "#sit-0 .pc, #sit-0 button", "#sit-6 button.pc", "#c5 #mx img"]:
            el = pg.locator(sel).first
            try:
                pg.evaluate("document.querySelectorAll('details').forEach(d=>d.open=true)")
                el.scroll_into_view_if_needed(timeout=3000); el.click(timeout=3000); pg.wait_for_timeout(600)
                t = pg.evaluate("(()=>{const m=document.getElementById('mdl'); return m? getComputedStyle(m).display+' '+m.innerText.replace(/\\s+/g,' ').slice(0,80):'no mdl'})()")
                clk.append(f"{sel} → {t}")
                pg.keyboard.press("Escape"); pg.evaluate("(()=>{const m=document.getElementById('mdl'); if(m) m.style.display='none';})()")
            except Exception as e:
                clk.append(f"{sel} → 없음({str(e)[:40]})")
        # 발표본
        pd = b.new_page(viewport={"width": 1600, "height": 900}); de = []
        pd.on("pageerror", lambda e: de.append(str(e)))
        pd.goto(deck.as_uri()); pd.wait_for_timeout(2500)
        slides = pd.evaluate("document.querySelectorAll('section[id^=s]').length")
        dbroken = pd.evaluate("[...document.images].filter(i=>i.complete&&i.naturalWidth===0).length")
        over = pd.evaluate("[...document.querySelectorAll('section[id^=s] .pg')].filter(s=>s.scrollHeight>s.clientHeight+4||s.scrollWidth>s.clientWidth+4).length")
        dtxt = pd.evaluate("document.body.innerText")
        # 12/21 쪽별 사진: 3쪽 출처 칸마다 사진 수·눌린 사진(높이 40px 미만), 4쪽 카드마다 사진 수 — SK 발표본 경쟁사 0장·RED 높이 0 재발 방지
        pd.evaluate("document.querySelectorAll('img').forEach(i=>i.loading='eager')"); pd.wait_for_timeout(2500)
        dimg = pd.evaluate("""(()=>{const r={};document.querySelectorAll('section[id^=s]').forEach(s=>{s.style.display='flex'});
          const s3=document.getElementById('s3'); if(s3){r.s3=[...s3.querySelectorAll('.ch')].map(c=>{const im=[...c.querySelectorAll('.g3m img')];return [c.querySelector('.chh b')?.textContent||'',im.length,im.filter(i=>i.getBoundingClientRect().height<40).length, c.querySelector('.g3m .nored')?1:0]})}
          const s4=document.getElementById('s4'); if(s4){r.s4=[...s4.querySelectorAll('.ad')].map(c=>c.querySelectorAll('.adi img').length+(c.querySelector('.adi .adn')?3:0))}
          return r})()""")
        b.close()
    # 1 다이제스트
    rep.append(f"- 1 사진 지키기: 최종 {imgs}장 / 원본 r80 {img0}장 = {imgs / max(img0, 1) * 100:.0f}% (기준 40%)")
    if imgs < img0 * 0.4:
        bad.append("사진 40% 미만")
    rep.append(f"- 1 블록별(글자·사진·28S 언급): {str(dig)[:600]}")
    # 5 화면
    rep.append(f"- 5 화면 오류 {len(errs)} · 처음 열린 접힘 {opened} · 깨진 사진 {len(broken)} · 모바일 scrollWidth {sw}")
    if errs: bad.append(f"화면 오류 {errs[:2]}")
    if sw > 392: bad.append(f"모바일 가로 넘침 scrollWidth {sw}")
    if broken: bad.append(f"깨진 사진 {broken[:3]}")
    sn = sorted(set(SNAKE.findall(txt)) - {"x_x"})
    sn = [w for w in sn if not re.search(r"https?://\S*" + re.escape(w), txt)]
    cd = sorted(set(CODE.findall(txt)))
    rep.append(f"- 5 밑줄 이름 {sn[:10]} · 칸 이름·코드 {cd}")
    if sn: bad.append(f"밑줄 이름 {sn[:5]}")
    if cd: bad.append(f"칸 이름·코드 {cd}")
    cp = run(["scripts/check_page.py", "--site", "site_round", "--txt", "review/new/pt", stem])
    xs = [l for l in cp.splitlines() if "✗" in l]
    rep.append(f"- 5 check_page: {cp.strip().splitlines()[0] if cp.strip() else ''}")
    bad += [f"check_page {l.strip()[:120]}" for l in xs]
    # 3·2 인용 사진·시장 출처
    cf = run(["scripts/check_feedback.py", stem])
    l8 = [l for l in cf.splitlines() if stem in l and ("✗" in l or "△" in l) and "[문장]" not in l]
    rep.append(f"- 2·3 check_feedback({stem}) ✗·△ {len(l8)}: " + " | ".join(x.strip()[:110] for x in l8[:6]))
    bad += [f"check_feedback {l.strip()[:120]}" for l in l8 if "✗" in l]
    src = {k: txt.count(k) for k in ("Instagram", "인스타", "RED", "티몰", "무신사", "경쟁사", "VOC", "후기")}
    rep.append(f"- 2 출처 낱말 등장 수: {src}")
    # 6 클릭
    rep.append("- 6 클릭: " + " / ".join(clk))
    # 7 인사이트
    rep.append(f"- 7 인사이트 칸: {ins[:300]!r}")
    if not re.search(r"\d{2}(?:S|FW) 핵심 인사이트", ins): bad.append("인사이트 칸 없음")   # 12/21 FW 줄기(DJ 등)는 "27FW 핵심 인사이트"
    for w in ("MLB는", "pcs", "모델 수"):
        if w in ins: bad.append(f"인사이트에 '{w}'")
    # 8 발표본
    dsn = sorted(set(SNAKE.findall(dtxt)))
    rep.append(f"- 8 발표본: 쪽 {slides} · 넘침 {over} · 깨진 사진 {dbroken} · 오류 {len(de)} · 밑줄 {dsn[:5]} · 'MLB는' {dtxt.count('MLB는')}")
    if over or dbroken or de or dsn: bad.append("발표본 문제")
    rep.append(f"- 8 보고서 사진 IG·RED {psrc}")
    rep.append(f"- 8 발표본 사진: 3쪽 출처별 [이름, 사진, 눌린 사진, 없음 안내] {dimg.get('s3')} · 4쪽 카드별 사진 {dimg.get('s4')}")
    for nm_, n_, sq_, no_ in dimg.get("s3") or []:
        if sq_: bad.append(f"발표본 3쪽 {nm_} 사진 {sq_}장이 눌림(높이 40px 미만)")
        rk = {"Instagram": "IG", "RED": "RED"}.get(nm_)
        if n_ == 0 and not (no_ and rk and psrc.get(rk, 0) == 0):  # 보고서에도 그 출처 사진이 없고 발표본에 '없음' 안내가 있으면 통과
            bad.append(f"발표본 3쪽 {nm_} 사진 0장(보고서 {psrc.get(rk, '?') if rk else '?'}장)")
    for i_, n_ in enumerate(dimg.get("s4") or []):
        if n_ < 3: bad.append(f"발표본 4쪽 카드 {i_ + 1} 사진 {n_}장(경쟁사 2장 + MLB 참고 1장 기대)")
    # 결과
    out = [f"# {stem} 새 판 검토(자동)", "", *rep, "", "## 문제" if bad else "## 문제 없음", *[f"- {x}" for x in bad]]
    f = ROOT / "review/new" / f"{stem}_review.md"
    f.write_text("\n".join(out) + "\n", encoding="utf-8")
    print("\n".join(out))


if __name__ == "__main__":
    for s in sys.argv[1:]:
        main(s)

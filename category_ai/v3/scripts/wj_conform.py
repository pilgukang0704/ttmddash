"""WJ 기준 틀 대조(12/9) — 공식 화면(site_round)을 브라우저로 열어 WJ.html 과 구조가 같은지 본다.
대조: 큰 제목(H2) 순서 · PART 마다 ①~⑤ 번호 · Summary 문장 수 · Product 제안 · 지역 카드 · (F/W 의류) 구성 판 · 빈 칸(제목만 있고 내용 없음).
사용: python -X utf8 scripts/wj_conform.py ST… [--base http://127.0.0.1:8765]  → review/wj_rollout/conform/<ST>.json, 틀리면 exit 1
"""
import json, re, sys
from pathlib import Path
from playwright.sync_api import sync_playwright
V3 = Path(__file__).resolve().parents[1]
LEAK_OK = {"CHK_28S": "CHK 는 F/W 페이지가 없어 S/S 페이지가 27F RAW 17모델 확대 점검을 함께 다룬다(설계)"}
OUT = V3 / "review/wj_rollout/conform"; OUT.mkdir(parents=True, exist_ok=True)
JS = r"""()=>{
 const vis=e=>e&&e.offsetParent!==null;
 document.querySelectorAll('details').forEach(d=>d.open=true);
 const H2=[...document.querySelectorAll('h2')].filter(vis).map(e=>(e.innerText||'').trim().split('\n')[0]);
 const parts={}; let cur=null;
 document.querySelectorAll('h2,h3').forEach(e=>{ if(!vis(e)) return; const t=(e.innerText||'').trim();
   if(e.tagName==='H2'){cur=t.split('\n')[0].slice(0,12); parts[cur]=parts[cur]||[]; return}
   const m=t.match(/^([①②③④⑤⑥⑦⑧])/); if(m&&cur&&!/(담당자 대시보드|전략서|회의 결정|RAW)[와과] 대조 —/.test(t)) parts[cur].push(m[1]); });   // 담당자 대시보드·전략서·회의 결정과 대조 = 그 자료가 있는 아이템만 붙는 추가 블록(허용)
 const txt=document.body.innerText;
 const sum=document.querySelector('#sum47,.sum47,[data-sec=summary]');
 const empty=[...document.querySelectorAll('h3')].filter(vis).filter(h=>{const t=(h.innerText||'').trim(); if(!/^[①②③④⑤]/.test(t)) return false; let n=h.nextElementSibling, s=''; let k=0; while(n&&k<3&&!/^H[23]$/.test(n.tagName)){s+=(n.innerText||'');n=n.nextElementSibling;k++} return s.trim().length<20}).map(h=>(h.innerText||'').slice(0,30));
 return {H2, parts, product: /Product\s*—\s*\d+[FS] 모델 제안/.test(txt), mainProd: /주력 선정 기준/.test((document.querySelector('#c5prod')||{}).innerText||''), region: /한국|중국/.test(txt)&&!!document.querySelector('[data-src="지역"],.region-card')||/지역/.test(txt),
   seasonLeak: (()=>{const L=[]; const main=[...document.querySelectorAll('section,.sec')].map(e=>e.innerText).join('\n');   // 머리 줄 시즌 바꾸기 링크(26FW 판매 → 27FW 구성)는 빼고 본문만
     for(const re of [/27F(?!W)[^\n]{0,25}/g,/26F(?!W)[^\n]{0,25}/g,/28S RAW[^\n]{0,20}/g]){(main.match(re)||[]).forEach(x=>{ if(!/^26F 중국 매장 조사|^26F ?\(?(가을|F\/W)|^26F[^\n]{0,15}(응답|조사)|^26F\) 상품 응답|^27F RAW \d+개[^\n]{0,15}참고/.test(x)) L.push(x)})} return L})(),   // 26FW NEW = 경쟁사 상품 이름 · 26F 중국 매장 조사 = 조사 시점(출처)
   grid3: (document.querySelectorAll('#grid3 [data-c3]')||[]).length, u47: !!window.__U47, empty};
}"""
def grab(pg, base, st):
    for k in range(3):   # 12/9: 다른 작업이 서버를 바쁘게 쓰면 제목이 비어 읽히는 일 → 다시 읽는다
        pg.goto(f"{base}/{st}.html?nc={st}{k}", wait_until="networkidle"); pg.wait_for_timeout(1500 + 2000 * k)
        r = pg.evaluate(JS)
        if sum(1 for h in r["H2"] if h.strip()) >= 4:
            return r
    return r
def main():
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    base = "http://127.0.0.1:8765"
    if "--base" in sys.argv: base = sys.argv[sys.argv.index("--base") + 1]; args = [a for a in args if a != base]
    sys.path.insert(0, str(V3 / "scripts")); import wj_pipeline as W
    bad_all = []
    with sync_playwright() as p:
        b = p.chromium.launch(); pg = b.new_page(viewport={"width": 1440, "height": 900})
        ref = grab(pg, base, "WJ")
        for st in args:
            r = grab(pg, base, st); bad = []
            if not r["u47"]: bad.append("공식 화면(__U47) 아님")
            if [h[:6] for h in r["H2"]][:len(ref["H2"])] != [h[:6] for h in ref["H2"]] and [h.split(' ')[0][:4] for h in r["H2"]] != [h.split(' ')[0][:4] for h in ref["H2"]]:
                # 시즌 글자(27F/27S)를 빼고 비교
                norm = lambda L: [re.sub(r"\d\d[FS]", "##", h)[:8] for h in L]
                if norm(r["H2"]) != norm(ref["H2"]): bad.append(f"큰 제목이 WJ와 다름 {norm(r['H2'])} ≠ {norm(ref['H2'])}")
            for k, v in ref["parts"].items():
                kk = next((x for x in r["parts"] if re.sub(r"\d\d[FS]", "", x)[:6] == re.sub(r"\d\d[FS]", "", k)[:6]), None)
                if v and kk is None: bad.append(f"PART '{k}' 없음"); continue
                if v and kk and sorted(set(r["parts"][kk])) != sorted(set(v)): bad.append(f"'{k}' 번호 {''.join(sorted(set(r['parts'][kk])))} ≠ WJ {''.join(sorted(set(v)))}")
            if not r["product"]: bad.append("Product 제안 없음")
            if not r["mainProd"]: bad.append("Product 주력 선정 기준·주력 카드 없음(v47.prod 미반영)")
            if W.board_target(st) and r["grid3"] == 0: bad.append("구성 판 안 그려짐")
            if st.endswith("_28S") and r["seasonLeak"] and st not in LEAK_OK:   # 12/9 S/S 화면에 F/W 시즌 글자(27F·26F)나 '28S RAW'가 남으면 틀림
                bad.append(f"S/S 화면에 F/W 시즌·28S RAW 글자 {len(r['seasonLeak'])}곳 {r['seasonLeak'][:4]}")
            if r["empty"]: bad.append(f"빈 칸 {len(r['empty'])}곳 {r['empty'][:3]}")
            (OUT / f"{st}.json").write_text(json.dumps(dict(r, bad=bad), ensure_ascii=False, indent=1), encoding="utf-8")
            print(f"{'✓' if not bad else '✗'} {st}  {' | '.join(bad)}")
            if bad: bad_all.append(st)
        b.close()
    print(f"WJ 틀 대조 {len(args)-len(bad_all)} / {len(args)} 같음" + (f" — ✗ {' '.join(bad_all)}" if bad_all else ""))
    sys.exit(1 if bad_all else 0)
if __name__ == "__main__":
    main()

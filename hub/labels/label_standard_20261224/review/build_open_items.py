"""남은 라벨 항목 사용자 확인 화면 — 무신사 핏 3조합, Trend 17행, Brand 폐기 속성 34조합·보류 62건·Snow Puffer 2행.
실행: python review/build_open_items.py  (FNF_DATA 아래 세 폴더의 검토 JSON과 사진을 읽어 review/label_open_items.html 을 만든다)"""
import json, shutil, html
from pathlib import Path
HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[4]
SRC = {"musinsa": ROOT / "Musinsa_rank/handoff/2026-12-24_mlb-label-load", "brand": ROOT / "Brand_crawling/handoff/2026-12-24_label-standard", "trend": ROOT / "Trend_dashboard/handoff/2026-12-24_label-standard-v8"}
e = lambda s: html.escape(str(s if s is not None else ""))
def img(kind, rel):
    if not rel: return "<div class=noimg>사진 없음</div>"
    src = SRC[kind] / rel; dst = HERE / "img_open" / kind / Path(rel).name
    dst.parent.mkdir(parents=True, exist_ok=True)
    if src.exists(): shutil.copyfile(src, dst)
    else: return "<div class=noimg>사진 없음</div>"
    return f"<img loading=lazy src='img_open/{kind}/{e(Path(rel).name)}'>"
def radios(qid, opts, pre=None, multi=False):
    t = "checkbox" if multi else "radio"
    return "".join(f"<label><input type={t} name='{e(qid)}' value='{e(o)}'{' checked' if o == pre else ''}> {e(o)}</label>" for o in opts)
out = []
m = json.loads((SRC["musinsa"] / "fit_remaining_review.json").read_text(encoding="utf-8"))
out.append("<h2>1. 무신사 핏 — 기획표에 Semi Over가 없는 3품목</h2><p class=note>공통 라벨 <code>fit.relaxed</code> 상품입니다. 이 품목의 MLB 기획표 핏 값은 Comfortable과 Over 둘뿐입니다. 품목마다 하나를 고르거나 비워 둡니다.</p>")
for x in m:
    ctx = " · ".join(f"{k} → " + (", ".join(f"{v['mlb_value']} {v['count']}개" for v in c["values"]) or "값 없음") for k, c in (x.get("context") or {}).items())
    out.append(f"<section class=q data-q='musinsa|{e(x['item'])}|fit.relaxed'><h3>{e(x['item'])} · fit.relaxed {x['count']}상품</h3><p class=note>같은 품목의 다른 핏: {e(ctx)}</p><div class=strip>" + "".join(f"<figure>{img('musinsa', s['img'])}<figcaption>{e(s['brand'])}<br>{e(s['name'])}</figcaption></figure>" for s in x["samples"]) + f"</div><div class=opts>{radios('m_'+x['item'], x['candidates'] + ['비워 둠'])}</div></section>")
t = json.loads((SRC["trend"] / "open_items_review.json").read_text(encoding="utf-8"))
out.append("<h2>2. Trend — 폐기 속성 baggy 12행, 거래 보류 5행</h2><p class=note>Codex가 사진으로 확인한 행은 제안 값을 미리 골라 두었습니다. 맞지 않으면 바꿉니다.</p><div class=grid>")
for x in t:
    pre = x["proposal"] if x["proposal"] in x["candidates"] else None
    out.append(f"<section class='q card' data-q='trend|{e(x['id'])}'>{img('trend', x['img'])}<h3>{e(x['item'])} · {e(x['design_type'].split('.')[-1])}</h3><p class=cur>지금 값 <code>{e(x['current'])}</code>{' · 제안 <b>'+e(x['proposal'])+'</b>' if pre else ' · 제안 없음'}</p><p class=note>{e(x['reason'])}</p><div class=opts>{radios('t_'+x['id'], x['candidates'] + ['그대로 둠'], pre)}</div></section>")
out.append("</div>")
b = json.loads((SRC["brand"] / "open_items_review.json").read_text(encoding="utf-8"))
out.append("<h2>3. Brand — 폐기 속성 34조합 157행</h2><p class=note>착용 사진이 없어 다시 판정하지 못한 행입니다. 폐기된 값 하나가 새 기준에서는 여러 속성으로 나뉘어, 해당하는 값을 모두 고를 수 있습니다. 조합 안의 모든 행에 같은 값을 넣습니다.</p>")
for x in b["retired_attr"]:
    out.append(f"<section class=q data-q='brand_attr|{e(x['attr'])}.{e(x['value'])}|{e(x['item'])}'><h3>{e(x['item'])} · {e(x['attr'])}.{e(x['value'])} · {x['rows']}행</h3><div class=strip>" + "".join(f"<figure>{img('brand', s.get('img'))}<figcaption>{e(s['brand'])}<br>{e(s['name'])}</figcaption></figure>" for s in x["samples"]) + f"</div><div class=opts>{radios('b_'+x['attr']+x['value']+x['item'], x['candidates'], multi=True)}<label><input type=checkbox name='b_{e(x['attr']+x['value']+x['item'])}' value='그대로 둠'> 그대로 둠</label></div></section>")
out.append("<h2>4. Brand — 판정 보류 62건</h2><p class=note>후보가 없는 건은 패션 품목이 아니거나 사진만으로 정할 수 없는 상품입니다.</p><div class=grid>")
for x in b["pending"]:
    out.append(f"<section class='q card' data-q='brand_pending|{e(x['id'])}'>{img('brand', x.get('img'))}<h3>{e(x['brand'])}</h3><p class=cur>{e(x['name'])}</p><p class=note>{e(x['reason'])}</p><div class=opts>{radios('p_'+x['id'], list(x.get('candidates') or []) + ['보류 유지', '라벨 대상에서 뺌'])}</div></section>")
out.append("</div><h2>5. Brand — Snow Puffer 2행</h2><div class=grid>")
for x in b["snow_puffer"]:
    out.append(f"<section class='q card' data-q='brand_snow|{e(x['id'])}'>{img('brand', x.get('img'))}<h3>{e(x['brand'])}</h3><p class=cur>{e(x['name'])}</p><p class=note>{e(x['reason'])}</p><div class=opts>{radios('s_'+x['id'], list(x.get('candidates') or []) + ['보류 유지'])}</div></section>")
out.append("</div>")
CSS = """body{font:15px/1.55 'Malgun Gothic',sans-serif;margin:0;background:#f5f5f3;color:#1c1c1a}main{max-width:1280px;margin:0 auto;padding:24px 20px 120px}
h1{font-size:24px;margin:0 0 6px}h2{font-size:19px;margin:38px 0 6px;padding-top:14px;border-top:2px solid #1c1c1a}h3{font-size:15px;margin:8px 0 2px}
.note{color:#55554f;font-size:13.5px;margin:2px 0 8px}.cur{font-size:13.5px;margin:0 0 4px}code{background:#e9e9e4;padding:1px 5px;border-radius:4px;font-size:12.5px}
.q{background:#fff;border:1px solid #deded8;border-radius:10px;padding:12px 14px;margin:10px 0}.q.done{border-color:#2f6f4f;box-shadow:inset 4px 0 0 #2f6f4f}
.grid{display:grid;grid-template-columns:repeat(auto-fill,minmax(280px,1fr));gap:12px}.grid .q{margin:0}
.strip{display:flex;gap:8px;overflow-x:auto;padding-bottom:6px}.strip figure{margin:0;flex:0 0 150px;font-size:12px;color:#55554f}
img{width:100%;height:200px;object-fit:contain;background:#eee;border-radius:6px}.card img{height:260px}.noimg{height:200px;display:grid;place-items:center;background:#eee;border-radius:6px;color:#888;font-size:13px}
.opts{display:flex;flex-wrap:wrap;gap:6px;margin-top:8px}.opts label{border:1px solid #c9c9c2;border-radius:16px;padding:4px 11px;font-size:13.5px;cursor:pointer;background:#fafaf8}
.opts label:has(input:checked){background:#1c1c1a;color:#fff;border-color:#1c1c1a}.opts input{display:none}
.bar{position:fixed;left:0;right:0;bottom:0;background:#1c1c1a;color:#fff;padding:12px 20px;display:flex;gap:14px;align-items:center;justify-content:center;font-size:14px}
.bar button{font:inherit;padding:7px 16px;border-radius:8px;border:0;background:#fff;color:#1c1c1a;cursor:pointer;font-weight:700}
@media(max-width:600px){.card img{height:220px}}"""
JS = """const K='label_open_items_1225';const saved=JSON.parse(localStorage.getItem(K)||'{}');
function collect(){const r={};document.querySelectorAll('section.q').forEach(s=>{const v=[...s.querySelectorAll('input:checked')].map(i=>i.value);s.classList.toggle('done',v.length>0);if(v.length)r[s.dataset.q]=v;});return r}
document.querySelectorAll('section.q').forEach(s=>{const v=saved[s.dataset.q];if(v)s.querySelectorAll('input').forEach(i=>{i.checked=v.includes(i.value)})});
function upd(){const r=collect();localStorage.setItem(K,JSON.stringify(r));document.getElementById('cnt').textContent=Object.keys(r).length+' / '+document.querySelectorAll('section.q').length+'개 정함'}
document.addEventListener('change',upd);upd();
document.getElementById('copy').onclick=()=>{const txt=JSON.stringify({title:'남은 라벨 항목 결정',decisions:collect()},null,1);navigator.clipboard.writeText(txt).then(()=>{document.getElementById('copy').textContent='복사했습니다'})};"""
page = f"<!doctype html><html lang=ko><meta charset=utf-8><meta name=viewport content='width=device-width,initial-scale=1'><title>남은 라벨 항목 확인</title><style>{CSS}</style><main><h1>남은 라벨 항목 확인</h1><p class=note>정한 항목은 초록 줄이 생기고 이 브라우저에 저장됩니다. 정하지 않은 항목은 지금 값 그대로 둡니다. 끝나면 아래 버튼으로 결정을 복사해 Claude에게 붙여 넣습니다.</p>{''.join(out)}</main><div class=bar><span id=cnt></span><button id=copy>결정 복사</button></div><script>{JS}</script></html>"
(HERE / "label_open_items.html").write_text(page, encoding="utf-8")
print("ok", len(page), "bytes", sum(1 for _ in (HERE / "img_open").rglob("*.jpg")), "images")

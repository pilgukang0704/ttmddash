"""R109 작성 도우미 — 한 페이지의 핵심 인사이트를 다시 쓸 때 필요한 자료만 뽑아 보여 준다(읽기 전용).
사용  python -X utf8 scripts/ne_plus_ctx.py <STEM>
"""
import json, os, re, sys
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
stem = sys.argv[1]
os.environ.setdefault("NE_PACKS", str(ROOT / "new/r79/override/packs")) if stem != "TS_28S" else None
sys.argv = [sys.argv[0], stem]
sys.path.insert(0, str(ROOT / "scripts"))
import ne_insight as NI  # noqa: E402
a = json.loads((ROOT / "new/r79/override/analysis" / f"{stem}.json").read_text(encoding="utf-8"))
spec = NI.SPEC[stem]
head, items = NI.resolve(stem, a, spec)
print("## 지금 첫 줄\n", head)
print("## 지금 줄(번호 · 틀 · 자리 이름 · 지금 화면 문장)")
for i, (it, x) in enumerate(zip(spec["items"], items)):
    print(f"[{i}] 틀: {it['t']}\n    자리: {sorted(it['v'])}\n    화면({len(x)}자): {x}")
pf = ROOT / "analysis/new/plus" / f"{stem}.json"
print("## 이미 있는 plus 파일:", pf.read_text(encoding="utf-8") if pf.exists() else "없음")
mk = json.loads((ROOT / "research/ne/mktlabel" / f"{stem}.json").read_text(encoding="utf-8"))
print("## 시장 판매 근거 research/ne/mktlabel/%s.json" % stem)
print(" 티몰 코드", mk["tmall"].get("codes"), "달", mk["tmall"]["months"], "상품", mk["tmall"]["goods"], "| 무신사 주", mk["musinsa"]["weeks"], "상품", mk["musinsa"]["goods"])
for src in ("tmall", "musinsa"):
    for col, o in mk[src]["cols"].items():
        print(f"  {src}.cols.{col} (값이 확인된 상품 {o['goods']}개): " + " / ".join(f"{x['value'].strip()} {x['pct'] if x['pct'] is not None else x['goods_pct']}%({x['goods']}개)" for x in o["values"][:6]))
print(" 무신사 순위 요약(pk market.musinsa.*):", mk.get("musinsa_rank"))
print(" MLB 평균 판매율(pk internal.avg.*):", mk.get("mlb_avg"))
print("## MLB 같은 칼럼(mk mlb.<칼럼>.<값>.n|sale_pct|st) — n=모델 수, sale_pct=판매 수량 비중, st=판매율")
for col, o in (mk.get("mlb") or {}).items():
    if isinstance(o, dict):
        print(f"  mlb.{col} [{o.get('name')}]: " + " / ".join(f"{k} n{v.get('n')}·비중{v.get('sale_pct')}·판매율{v.get('st')}" for k, v in o.items() if isinstance(v, dict)))
S = sorted({s for s in NI.strings(a) if 30 < len(s) < 240}, key=len)
for name, pat in (("컬러", r"컬러|색상|black|white|grey|navy|beige"), ("지역", r"한국.{0,40}중국|중국.{0,40}한국")):
    hs = [s for s in S if re.search(pat, s) and re.search(r"\d", s) and "http" not in s]
    print(f"## 분석 원고의 {name} 문장 {len(hs)}개 중 짧은 순 12개(rx 값은 여기 문장에서 정규식으로 읽는다)")
    for s in hs[:12]:
        print("  >", s)
print("## 결정 칸 제목")
for d in a.get("decisions") or []:
    if isinstance(d, dict):
        print("  -", (d.get("q") or d.get("title") or d.get("question") or "")[:120])

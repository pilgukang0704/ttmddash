"""S/S 페이지용 '지금 시장 흐름' 자료 — 9/1~오늘 무신사 랭킹·인스타를 따로 묶는다 (12/15 사용자 지시).

S/S 비교 근거(무신사·인스타)는 12/3 규칙대로 26S 판매 기간(2~8월)만 쓴다. 이 파일은 그와 섞지 않고
'지금 시장 흐름 — F/W 시즌 자료, 참고' 칸에만 쓰는 별도 자료다. 티몰 주간(china_weekly)·Brand 카탈로그(competitors)는
원래 지금 자료라 pack 에 있는 것을 화면이 그대로 읽는다.

결과: packs/<STEM>.latest.json
실행: python -X utf8 scripts/latest_trend.py TR_28S WJ_28S ...   (인자 없으면 packs/*_28S.json 전부)
"""
import datetime as dt, json, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(Path(__file__).resolve().parent))
import build_pack as BP  # noqa: E402

FROM = "2026-09-01"


def summarize_mu(m, n=8):
    if not m:
        return None
    keep = {k: m.get(k) for k in ("weeks", "period", "mlb_in_ranking", "vlm_dist", "category_share", "price_q")}
    keep["brands"] = (m.get("brands") or [])[:n]
    keep["top_goods"] = [{k: g.get(k) for k in ("goods", "name", "brand", "img", "best_rank", "weeks", "points", "price", "first", "last")} for g in (m.get("top_goods") or [])[:n]]
    return keep


def summarize_ig(s):
    if not s:
        return None
    return dict(period=[BP.IG_SEASON_FROM, BP.IG_SEASON_TO], posts=s.get("season_posts"), dist=s.get("season"), top_posts=(s.get("top_posts") or [])[:6])


def main(stems):
    BP.set_seasons("26S", "25S", "28S")
    today = dt.date.today().isoformat()
    BP.MKT_FROM, BP.MKT_TO, BP.IG_SEASON_FROM, BP.IG_SEASON_TO = FROM, today, FROM, today
    BP.MKT_MODE = "지금 시장 흐름(9/1~)"
    import sf
    conn = sf.connect()
    try:
        for st in stems:
            pk = json.loads((ROOT / "packs" / f"{st}.json").read_text(encoding="utf-8"))
            item = pk["meta"]["item"]
            mu = BP.market_musinsa(conn, item)
            ig = BP.sns_ig(conn, item)
            out = dict(stem=st, item=item, built_at=dt.datetime.now().strftime("%Y-%m-%d %H:%M"), window=[FROM, today],
                       note="F/W 시즌(9월~) 자료 — S/S 판매 근거와 섞지 않고 '지금 시장 흐름' 참고 칸에만 쓴다",
                       musinsa=summarize_mu(mu), instagram=summarize_ig(ig))
            (ROOT / "packs" / f"{st}.latest.json").write_text(json.dumps(out, ensure_ascii=False, indent=1, default=str), encoding="utf-8")
            print(f"[{st}] 무신사 {((out['musinsa'] or {}).get('weeks'))}주 · 인스타 {((out['instagram'] or {}).get('posts'))}건")
    finally:
        conn.close()


if __name__ == "__main__":
    args = sys.argv[1:] or sorted(p.stem for p in (ROOT / "packs").glob("*_28S.json"))
    main(args)

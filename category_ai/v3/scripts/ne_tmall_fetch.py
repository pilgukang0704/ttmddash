"""12/21 새 판 품목의 티몰 26S 신상 판매 상위 상품(丰潮 get_cn_mkt_sales) → research/ne/tmall_<ITEM>_26S_products.json.
MT·PT 때와 같은 조건(2026-03-01~08-31 · 신상 · 판매량 순 1,000개). 호출은 차례로(동시 호출 금지).
  python -X utf8 scripts/ne_tmall_fetch.py SWT TO PQ ...
"""
import os as _os, sys as _sys; _sys.path.insert(0, _os.path.dirname(_os.path.abspath(__file__)))
from ne_season import SN as _SN   # 12/21 A2 시즌 매핑(scripts/ne_season.py)
import json, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import china_api as CA  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]
CODES = {"SWT": ["KC", "KP"]}
for it in sys.argv[1:]:
    f = ROOT / "research/ne" / f"tmall_{it}_{_SN.sales}_products.json"
    if f.exists():
        print(it, "있음"); continue
    # 12/21 A2: 창 28S 2026-03-01~08-31 · FW 2026-09-01~판매 기준 주
    _flt = {"is_new": "Y", "item_cd": CODES.get(it, [it])}
    if _SN.acc:   # 12/22 ACC: 용품은 아이템코드가 아니라 TYPE1(type_cd)·볼캡 크라운(crown_cd)으로 고른다(china_api_season.TYPE 과 같은 표)
        import china_api_season as _CAS
        _t = _CAS.TYPE.get(_SN.type1)
        if not _t:
            print(it, "티몰 API 에 이 TYPE1 없음", _SN.type1); continue
        _flt = {"is_new": "Y", "type_cd": _t[0], **({"crown_cd": _t[1]} if _t[1] else {})}
    p = dict(start_date=_SN.tmall_win[0], end_date=_SN.tmall_win[1], group_by="prdt_id", metrics="sale_qty,sale_amt", order_by="sale_qty", order="desc",
             page_size=1000, filters=json.dumps(_flt))
    body, code = CA.fc("/metrics/cn/mkt/sales", f"{_SN.sales} 티몰 {it} 신상 판매 상위 상품", **p)
    n = len((body.get("data") or []) if isinstance(body, dict) else [])
    if code // 100 == 2 and n:
        f.write_text(json.dumps(dict(params=p, http=code, body=body), ensure_ascii=False, indent=1), encoding="utf-8")
    print(it, code, "상품", n, "" if n else str(body)[:200])

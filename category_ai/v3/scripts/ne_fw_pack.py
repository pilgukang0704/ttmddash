"""12/21 FW 새 판 — 팩의 물량 비교 기준을 '26F 입고'에서 '27F 선발주'로 바꾼다(FW 전용, 28S 팩은 건드리지 않음).

build_pack 은 FW에서 27F 발주가 일부 모델만 들어와 물량을 26F 입고와 비교하도록 팩을 만든다(scale.category.compare.volume = "26F 입고").
새 판 FW는 27F 선발주를 출발 구성으로 쓰고(28S의 27S 발주 자리), 선발주가 없는 RAW 모델의 물량은 본발주 때 정한다.
그래서 화면의 '출발 물량'을 27F 선발주 합으로 바꿔, 선발주가 없는 칸이 "26F 입고 → 0pcs(-100%)"로 보이지 않게 한다. 26F 입고는 참고 줄로 남는다.
  python scripts/ne_fw_pack.py DJ   (NE_PACKS 또는 new/r79/override/packs/<IT>.json 을 고쳐 씀)
"""
import json
import os
import sys
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def main(stem):
    if stem.endswith("_28S"):
        raise SystemExit("FW 스템만 받습니다")
    d = Path(os.environ["NE_PACKS"]) if os.environ.get("NE_PACKS") else ROOT / "new/r79/override/packs"
    f = d / f"{stem}.json"
    P = json.loads(f.read_text(encoding="utf-8"))
    ss = P["meta"]["seasons"]
    base = ss.get("base", "27F")
    ny = P["internal"]["styles"]["ny_all"]
    lab = lambda s: ((s.get("labels") or {}).get("lifestyle") or "TBA")
    by = defaultdict(lambda: {"KOR": 0.0, "CHN": 0.0})
    for s in ny:
        by[lab(s)]["KOR"] += float(s.get("ord_kor") or 0)
        by[lab(s)]["CHN"] += float(s.get("ord_chn") or 0)
    tot = ss.get("order_src", {}).get("totals") or {}
    k, c, e = float(tot.get("kor") or 0), float(tot.get("chn") or 0), float(tot.get("sea") or 0)
    n_pre = sum(1 for s in ny if (s.get("ord_kor") or 0) + (s.get("ord_chn") or 0) > 0)
    sc = P["internal"]["scale"]
    cat = sc["category"]
    cat["compare"] = {"models": f"{base} RAW", "volume": f"{base} 선발주",
                      "note": f"{base} RAW {len(ny)}개 중 선발주가 있는 모델은 {n_pre}개라, 물량은 {base} 선발주와 비교하고 {ss.get('sales')} 입고는 참고로 둡니다. 선발주가 없는 모델의 물량은 본발주 때 정합니다."}
    cat["vol_base"] = k + c + e
    ss["pre_total"] = k + c + e   # 12/22 FW 공통: 27F 선발주 합계·선발주 모델 수(ne_season.SN.nopre 가 읽음 — 품목 목록 대신 이 값으로 '선발주 0' 판단)
    ss["pre_models"] = n_pre
    cat["regions"]["KOR"]["vol_base"] = k
    cat["regions"]["CHN"]["vol_base"] = c
    if isinstance(cat.get("etc"), dict):
        cat["etc"]["vol_base"] = e
    for x in sc.get("lifestyles") or []:
        for r in ("KOR", "CHN"):
            x["regions"][r]["vol_base"] = by[x["value"]][r]
    f.write_text(json.dumps(P, ensure_ascii=False, indent=1), encoding="utf-8")
    print("ok", f, "선발주", k, c, e, "모델", n_pre, {ls: dict(v) for ls, v in by.items()})


if __name__ == "__main__":
    main(sys.argv[1])

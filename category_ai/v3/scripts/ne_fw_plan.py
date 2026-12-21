"""12/22 FW 공통 — 화면 '라벨 조합별 구성' 판(plan/<IT>.json)을 새 판 계획으로 다시 쓴다(FW 전용, 28S는 plan 파일을 쓰지 않음).

옛 plan/<IT>.json 은 12/9~12/14 점수 구성안(옛 RAW·제외 n개·추가 n개)이라, 새 판(RAW 유지·제외 후보만 뺌 + 시장 추가)과 숫자가 어긋난다.
DV·PD·FD·TR 원고 생성기가 하던 방법을 공통 단계로 옮겼다.
  now  = 지금 27F RAW 모델 수(review/new/<IT>_calc.json models27, 팩 ny_all 라벨로 칸을 정함)
  rec  = now - 제외 후보(verdict '제외 후보') + 시장 추가(research/ne/gap_<IT>.json adds)
  칸   = 라이프스타일 × 핏 묶음(fit_mode group) · RAW 핏(fit_mode raw) · 중량 묶음(DJ)
  판매 이력 칸 값(share26·rel26·ref26 등)은 옛 plan 칸에서 그대로 가져온다(같은 칸이 없으면 '판매 이력 없음').
원본은 history/plan_<IT>.json.bak_1222_fwc(DV·PD·FD·TR은 12/21 원본 bak_1221_FW_<IT>를 먼저 씀).
  python scripts/ne_fw_plan.py DJ
"""
import json
import os
import sys
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
FIT_G = {"Slim": "슬림", "Comfortable": "레귤러", "Regular": "레귤러", "Semi Over": "여유(세미오버+)", "Over": "여유(세미오버+)",
         "Loose": "여유(세미오버+)", "Oversized": "여유(세미오버+)", "Mega Over": "여유(세미오버+)"}
WEIGHT_G = {"Super Light": "경량", "Light": "경량", "Mid Light": "경량", "Standard": "스탠다드", "Heavy": "헤비"}
NO_FIT, NO_W, NO_LS, ADD_W = "핏 TBA", "중량 TBA", "라이프스타일 TBA", "중량 미정(시장 추가)"


def main(stem):
    if stem.endswith("_28S") or "_" in stem:
        raise SystemExit("FW 스템만 받습니다")
    pf = ROOT / "plan" / f"{stem}.json"
    if not pf.exists():   # 12/22 용품(ACC) FW 시범: 용품은 라벨 조합 구성 판(plan 파일)이 없고 칸 계산식(acc_v2)으로 그린다 → 건너뜀(의류 그대로)
        sys.path.insert(0, str(ROOT / "scripts")); os.environ.setdefault("NE_STEM", stem)
        from ne_season import SN as _S
        if _S.acc:
            print(f"skip {stem}: 용품은 plan 파일 없음(칸 계산식)")
            return
    bak = ROOT / "history" / f"plan_{stem}.json.bak_1222_fwc"
    if not bak.exists():
        bak.write_bytes(pf.read_bytes())
    src = ROOT / "history" / f"plan_{stem}.json.bak_1221_FW_{stem}"
    pl = json.loads((src if src.exists() else bak).read_text(encoding="utf-8"))
    calc = json.loads((ROOT / "review/new" / f"{stem}_calc.json").read_text(encoding="utf-8"))
    gap = json.loads((ROOT / "research/ne" / f"gap_{stem}.json").read_text(encoding="utf-8"))
    pk = Path(os.environ["NE_PACKS"]) if os.environ.get("NE_PACKS") else ROOT / "new/r79/override/packs"
    ny = {s["part_cd"]: (s.get("labels") or {}) for s in json.loads((pk / f"{stem}.json").read_text(encoding="utf-8"))["internal"]["styles"]["ny_all"]}
    weight = any(c.get("fit") in ("경량", "스탠다드", "헤비") for c in pl["cells"])
    mode = "weight" if weight else pl.get("fit_mode", "group")

    def ls_of(v):
        v = (v or "").split("(")[0].strip()
        return v if v and v != "TBA" else NO_LS

    def fit_of(code, m):
        lb = ny.get(code) or {}
        if mode == "weight":
            return WEIGHT_G.get(lb.get("PRDT_WEIGHT"), NO_W)
        f = lb.get("FIT_INFO1") or m.get("fit")
        f = None if f in (None, "", "TBA") else f
        if mode == "group":
            return FIT_G.get(f, NO_FIT) if f else NO_FIT
        return f or NO_FIT

    M = calc["models27"]
    now = Counter((ls_of((ny.get(m["code"]) or {}).get("lifestyle") or m.get("lifestyle")), fit_of(m["code"], m)) for m in M)
    cut = Counter((ls_of((ny.get(m["code"]) or {}).get("lifestyle") or m.get("lifestyle")), fit_of(m["code"], m)) for m in M if m.get("verdict") == "제외 후보")
    add = Counter()
    for a in gap.get("adds") or []:
        f = ADD_W if mode == "weight" else (a.get("fit_market") if mode == "group" else a.get("fit")) or NO_FIT
        add[(ls_of(a["lifestyle"]), f)] += a["n"]
    old = {}
    for c in pl["cells"]:
        if c.get("market") and not c.get("judged"):   # 12/21 원고 생성기가 덧붙인 시장 추가 칸은 다시 계산한다
            continue
        k = (ls_of(c["lifestyle"]), c["fit"] or NO_FIT)
        old[k] = c
    keys = list(old) + [k for k in list(now) + list(add) if k not in old]
    blank = {k: None for k in pl["cells"][0]}
    cells = []
    for k in keys:
        n, r = now.get(k, 0), now.get(k, 0) - cut.get(k, 0) + add.get(k, 0)
        o = old.get(k)
        if o is None and not n and not r:
            continue
        c = dict(o) if o else dict(blank, judged=False, n26=0, target=r)
        c.update(lifestyle=k[0], fit=k[1], now=n, rec=r)
        if add.get(k):
            c["market"] = True
        cells.append(c)
    pl["cells"] = cells
    pl["raw_n"] = len(M)
    pl["total"] = sum(c["rec"] for c in cells)
    pl["basis"] = "page"
    pl["summary"] = dict(keep=len(M) - sum(cut.values()), out=sum(cut.values()), new=sum(add.values()),
                         mod=sum(1 for m in M if m.get("verdict") == "사양 변경"))
    pl["fw_new_edition"] = "1222"
    pf.write_text(json.dumps(pl, ensure_ascii=False, indent=1), encoding="utf-8")
    assert pl["total"] == pl["summary"]["keep"] + pl["summary"]["new"], (pl["total"], pl["summary"])
    print("plan", stem, "RAW", pl["raw_n"], "→ 제안", pl["total"], pl["summary"],
          [(c["lifestyle"], c["fit"], c["now"], c["rec"]) for c in cells if c["now"] or c["rec"]])


if __name__ == "__main__":
    for s in sys.argv[1:]:
        main(s)

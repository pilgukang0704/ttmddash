"""분석 근거 ref 를 옛 HTML comp_top5 위치 → 丰潮 API 카드로 옮긴다(12/9, china_api_attach.py 다음에 돌린다).

옛 ref 'china_weekly.comp_top5.<브랜드 번호>.products.<번호>.<칸>' 은 위치 번호라 카드 순서가 바뀌면 다른 상품을 가리킨다.
  · 같은 상품 ID 가 새 comp_top5 에 있으면 그 위치로, 없으면 'market_items.cn:<ID>.<칸>'(분석 인용 재조회 카드)로 바꾸고 값도 새 값으로 적는다.
  · tags 는 market_items 의 labels.tags 로 간다. 브랜드 합계(units)·찾을 수 없는 상품은 근거에서 빼고 출력한다(문장은 따로 고친다).
문장 안 숫자는 바꾸지 않는다 — 바뀐 값을 출력하니 문장은 사람이 고친다(검사기 validate_analysis 로 확인).

사용: python -X utf8 scripts/china_api_refs.py DJ WJ [--dry]
"""
import argparse, json, re, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))
from china_api_attach import old_comp, old_prod, REF_RE

FIELD = {"price_cny": "price_cny", "qty": "qty", "tags": "labels.tags", "name": "name", "qty_1w": "qty_1w"}


def fmt(v):
    if isinstance(v, list):
        return " · ".join(map(str, v))
    if isinstance(v, float) and v.is_integer():
        v = int(v)
    return str(v)


def remap(st, dry):
    pack = json.loads((ROOT / f"packs/{st}.json").read_text(encoding="utf-8"))
    cw = pack.get("china_weekly") or {}
    if not cw.get("comp_meta"):
        return f"{st}: API 카드가 붙지 않음 — 건너뜀"
    oc, nc, mi = old_comp(st), cw.get("comp_top5") or [], pack.get("market_items") or {}
    where = {}
    for bi, b in enumerate(nc):
        for pi, p in enumerate(b["products"]):
            for i in p.get("ids") or [p["id"][3:]]:
                where["cn:" + i] = (bi, pi)
    ap = ROOT / f"analysis/{st}.json"
    an = json.loads(ap.read_text(encoding="utf-8"))
    log, drop = [], []

    def walk(o, path=""):
        if isinstance(o, dict):
            if isinstance(o.get("evidence"), list):
                keep = []
                for j, e in enumerate(o["evidence"]):
                    r = e.get("ref") if isinstance(e, dict) else None
                    m = re.fullmatch(REF_RE.pattern, r) if isinstance(r, str) else None
                    mm = re.fullmatch(r"market_items[./](cn:\d+)[./](price_cny|qty|price|qty_1w)", r) if isinstance(r, str) else None
                    if mm and mm.group(1) in mi:
                        nv = mi[mm.group(1)].get(mm.group(2))
                        if nv is not None and fmt(nv) != str(e.get("value")):
                            log.append(f"{path}.evidence[{j}] {r}={e.get('value')} → {fmt(nv)} (같은 상품 · API 같은 기간)")
                            e = dict(e, value=fmt(nv))
                        keep.append(e)
                        continue
                    if r and re.fullmatch(r"china_weekly[./]comp_top5[./](?!.*products).+[./](units|brand)", r):
                        nr = "china_weekly.comp_top5_html." + re.split(r"[./]", r, 2)[2]
                        log.append(f"{path}.evidence[{j}] {r} → {nr} (브랜드 합계 = HTML 정의, 비교 출처로 유지)")
                        keep.append(dict(e, ref=nr))
                        continue
                    if m:
                        b, i, fld = m.groups()
                        pr = old_prod(oc, b, i)
                        cid = pr and pr.get("id")
                        if not cid or fld not in FIELD:
                            drop.append(f"{path}.evidence[{j}] {r} = {e.get('value')} (옛 상품 찾을 수 없음)")
                            continue
                        if cid in where and fld != "tags":
                            bi, pi = where[cid]
                            nr = f"china_weekly.comp_top5.{bi}.products.{pi}.{fld}"
                            nv = nc[bi]["products"][pi].get(fld)
                        elif cid in mi:
                            nr = f"market_items.{cid}.{FIELD[fld]}"
                            nv = mi[cid].get(fld) if fld != "tags" else (mi[cid].get("labels") or {}).get("tags")
                        else:
                            drop.append(f"{path}.evidence[{j}] {r} = {e.get('value')} ({cid} 이 새 카드·인용 재조회에 없음)")
                            continue
                        if fld == "tags" and e.get("value") and isinstance(nv, list) and e["value"] in nv:
                            nvs = e["value"]
                        else:
                            nvs = fmt(nv) if nv is not None else ""
                        if nr != r or nvs != str(e.get("value")):
                            log.append(f"{path}.evidence[{j}] {r}={e.get('value')} → {nr}={nvs}")
                        e = dict(e, ref=nr, value=nvs)
                    keep.append(e)
                o["evidence"] = keep
            for k, v in o.items():
                if k != "evidence":
                    walk(v, f"{path}.{k}")
        elif isinstance(o, list):
            for i, v in enumerate(o):
                walk(v, f"{path}[{i}]")

    walk(an)
    if not dry:
        ap.write_text(json.dumps(an, ensure_ascii=False, indent=1), encoding="utf-8")
    return f"{st}: 바꿈 {len(log)} · 뺌 {len(drop)}\n  " + "\n  ".join(log + ["뺌 " + d for d in drop])


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("st", nargs="+")
    ap.add_argument("--dry", action="store_true")
    a = ap.parse_args()
    for st in a.st:
        print(remap(st, a.dry))


if __name__ == "__main__":
    main()

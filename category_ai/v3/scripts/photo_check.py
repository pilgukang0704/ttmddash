"""R19 사진 확인 준비 — 분석에 인용된 시장 상품·인스타 사진을 내려받아, 눈으로 볼 목록을 만든다.

python -X utf8 scripts/photo_check.py WP [--out <폴더>]
  → <폴더>/<STEM>/NN_<id>.jpg (긴 변 512px) + manifest.json [{id, file, src, name, labels, claim(인용한 문장), paths}]
사람·비전 모델이 사진을 보고 review/<STEM>_photo_check.json 에 적는다:
  {"items":[{"id":"ig:…","ok":true|false,"why":"바지가 안 보임 / 카고 아님 …"}]}
ok=false 가 남아 있으면 check_quality(validate_analysis)가 오류를 낸다.
판정 기준: ① 이 카테고리 상품(예: 우븐 팬츠)이 사진에서 또렷이 보이는가 ② 문장이 말하는 모양(카고·와이드·소재·컬러)이 사진에서 보이는가.
"""
import io
import json
import re
import sys
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
from check_quality import _walk, _text_of  # noqa: E402


def main(stem, out):
    an = json.loads((ROOT / f"analysis/{stem}.json").read_text(encoding="utf-8"))
    mi = json.loads((ROOT / f"packs/{stem}.json").read_text(encoding="utf-8")).get("market_items") or {}
    use = {}
    for path, d in _walk(an):
        for k in ("cites", "ref_market", "images"):
            for cid in d.get(k) or []:
                if isinstance(cid, str) and re.match(r"^(ig|mu|ct|cn):", cid):
                    u = use.setdefault(cid, {"paths": [], "claim": []})
                    u["paths"].append(path)
                    t = _text_of(d)
                    if t and t[:300] not in u["claim"]:
                        u["claim"].append(t[:300])
    od = Path(out) / stem
    od.mkdir(parents=True, exist_ok=True)
    from PIL import Image
    man = []
    for i, (cid, u) in enumerate(sorted(use.items())):
        m = mi.get(cid) or {}
        f = od / f"{i:02d}_{re.sub(r'[^A-Za-z0-9]', '_', cid)}.jpg"
        ok = False
        if m.get("img"):
            try:
                req = urllib.request.Request(m["img"], headers={"User-Agent": "Mozilla/5.0"})
                im = Image.open(io.BytesIO(urllib.request.urlopen(req, timeout=20).read())).convert("RGB")
                im.thumbnail((512, 512))
                im.save(f, quality=80)
                ok = True
            except Exception as e:  # noqa: BLE001
                print("  사진 못 받음", cid, e)
        man.append(dict(id=cid, file=str(f) if ok else None, src=m.get("src"), name=m.get("name"), labels=m.get("labels"), claim=u["claim"][:3], paths=u["paths"][:5]))
    (od / "manifest.json").write_text(json.dumps(man, ensure_ascii=False, indent=1), encoding="utf-8")
    print(f"[{stem}] 인용 {len(man)}개 · 사진 {sum(1 for x in man if x['file'])}장 → {od}")


if __name__ == "__main__":
    a = sys.argv[1:]
    out = a[a.index("--out") + 1] if "--out" in a else str(ROOT / "cache/photo_check")
    main(a[0], out)

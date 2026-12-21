"""메인 목록(site_round/index.html)의 28S 새 판 줄을 새 판 숫자로 바꾼다(ne_pres_entry 다음 단계).

12/21 사용자: 메인 페이지에 이전 라운드 화면이 떴다가 바뀐다.
원인: build_site 가 만든 index 의 28S 줄은 옛 분석(R78) 제안·물량이라, 눌러서 들어간 새 판 페이지와 숫자가 달랐다.
build_site 를 다시 돌리면 옛 줄로 돌아가므로 이 스크립트를 다시 돌린다(여러 번 돌려도 결과 같음).
  python -X utf8 scripts/ne_index_fix.py TS_28S MT_28S HD_28S TR_28S PT_28S
"""
import os as _os, sys as _sys; _sys.path.insert(0, _os.path.dirname(_os.path.abspath(__file__)))
from ne_season import SN as _SN   # 12/21 A2 시즌 매핑(scripts/ne_season.py)
import json
import re
import sys
from pathlib import Path

V3 = Path(__file__).resolve().parents[1]
IDX = V3 / "site_round/index.html"


def pct(v):
    if v is None:
        return '<span class="ref">-</span>'
    cls = "up" if v > 0 else ("dn" if v < 0 else "")
    return f'<span class="{cls}">{v:+.1f}%</span>'


def main():
    h = IDX.read_text(encoding="utf-8")
    for stem in sys.argv[1:]:
        a = json.load(open(V3 / f"new/r79/override/analysis/{stem}.json", encoding="utf-8"))
        cat = a["plan_top"]["category"]
        rg = cat.get("regions") or {}
        m = re.search(fr"{_SN.base_ord} 모델 (\d+)개 중 (\d+)개를 유지하고 시장 추가 모델 (\d+)개를 더해 (\d+)개", a["r79_headline"][0])
        if m:
            base, keep, add, to = (int(x) for x in m.groups())
        elif cat.get("models_base") is not None and cat.get("models_to") is not None:   # 12/21 짧은 판(RS): 헤드라인 틀이 달라 구성 칸 값으로
            base, to = int(cat["models_base"]), int(cat["models_to"])
            keep, add = min(base, to), max(to - base, 0)
        else:
            sys.exit(f"{stem}: 헤드라인에서 모델 수를 읽지 못했습니다")
        _mw = f"{_SN.base} RAW" if _SN.fw else _SN.base_ord   # 12/21 FW: 27F 모델은 RAW(선발주는 일부 모델만)
        hl = (f"{_mw} 모델 {base}개를 모두 유지하고 시장 추가 모델 {add}개를 시험 물량으로 더합니다" if (add and _SN.fw and keep == base)   # 12/21 FW: 같은 수면 "n개 중 n개" 대신 "모두"
              else f"{_mw} 모델 {base}개 중 {keep}개를 유지하고 시장 추가 모델 {add}개를 시험 물량으로 더합니다" if add
              else f"{_mw} 모델 {base}개를 그대로 유지합니다")
        i = h.find(f"location.href='{stem}.html'")
        if i < 0:
            sys.exit(f"{stem}: 메인 목록에 줄이 없습니다")
        s = h.rfind("<tr", 0, i)
        e = h.index("</tr>", i) + 5
        row = h[s:e]
        new = re.sub(r'<td class="hl">.*?</td>', f'<td class="hl">{hl}</td>', row, count=1, flags=re.S)
        new = re.sub(r'<td class="n mo">.*?</td>', f'<td class="n mo">{base} → <b>{to}</b></td>', new, count=1, flags=re.S)
        new = re.sub(r'(<td class="n mo">.*?</td>)<td class="n">.*?</td><td class="n">.*?</td><td class="n">.*?</td>',
                     lambda mm: mm.group(1)
                     + f'<td class="n"><b>{int(cat["volume_to"]):,}</b><small>{pct(cat.get("volume_pct"))}</small><small class="ref">{(_SN.sales + " 시즌 입고") if getattr(_SN, "acc", False) else _SN.base_ord} 대비</small></td>'
                     + f'<td class="n">{pct((rg.get("KOR") or {}).get("volume_pct"))}</td>'
                     + f'<td class="n">{pct((rg.get("CHN") or {}).get("volume_pct"))}</td>',
                     new, count=1, flags=re.S)
        h = h[:s] + new + h[e:]
        if _SN.fw:   # 12/21 FW: 이 줄이 든 표(FW 표)의 머리 "27F 제안 물량" → "27FW 제안 물량"(28S 표는 건드리지 않음)
            ts = h.rfind("<table", 0, s)
            hd = h[ts:s]
            if ts >= 0 and f"{_SN.base} 제안 물량" in hd:
                h = h[:ts] + hd.replace(f"{_SN.base} 제안 물량", f"{_SN.plan} 제안 물량") + h[s:]
        print("ok", stem, base, "→", to, f'{int(cat["volume_to"]):,}', cat.get("volume_pct"))
    IDX.write_text(h, encoding="utf-8")


if __name__ == "__main__":
    main()

"""R115 — "물량은 … 발주와 같습니다" 틀 문장이 계획 물량과 다른 곳을 바로잡는다(글자 바꾸기만, 숫자는 새로 쓰지 않는다).

배경  agent/R114_FINDINGS.md [라]. 원고(plan_top.lifestyles[].why, parts.*.strategy 등)의 틀 문장이
      - 용품: 28S 물량을 칸 계산식(기간 판매 + 목표 재고 주수)으로 정하는데 "27S 발주와 같습니다"라고 적었고,
              "판매율이 두 해 모두 높았던 사양"은 실제로는 판매 등급이 호조인 칸을 뜻했다.
      - 의류: 시험 모델을 더해 물량이 발주보다 많은 줄에도 "발주와 같습니다"라고 적었고, 선발주가 없는 줄에도 같았다.
      - "모델 0개는 늘릴 후보로 두되" 같은 빈 문장이 있었다.
대상  new/r79/override/analysis|layout/<STEM>.json, new/r79/<STEM>_r84.html, new/r79/<STEM>.html (같은 글자를 함께 바꾼다)
  python -X utf8 scripts/ne_r115_fix.py [--apply] STEM...
적용 뒤 ne_pres_entry 로 site_round 에 복사한다. 여러 번 돌려도 같다.
"""
import json, re, sys
from pathlib import Path
ROOT = Path(__file__).resolve().parent.parent
A = re.compile(r"판매율이 두 해 모두 (높았던|높은) 사양의 모델 (\d+)개는 늘릴 후보로 두되, 옮겨 올 물량이 없어 (\S+) 물량은 \S+ (?:선발주|발주)와 같습니다\.")
B = re.compile(r"제외 모델이 없어 옮겨 올 물량이 없으므로, 이 모델들의 (\S+) 물량은 \S+ (?:선발주|발주)와 같습니다\.")


def is_acc(stem):
    f = ROOT / "review/new" / f"{stem}_calc.json"
    return f.exists() and bool((json.loads(f.read_text(encoding="utf-8")).get("plan") or {}).get("acc"))


def no_base(stem):
    """의류인데 기준 발주 물량이 비어 있는 품목(같다고 말할 기준이 없다)."""
    a = json.loads((ROOT / "new/r79/override/analysis" / f"{stem}.json").read_text(encoding="utf-8"))
    for L in (a.get("plan_top") or {}).get("lifestyles") or []:
        for r in ("KOR", "CHN"):
            x = (L.get("regions") or {}).get(r) or {}
            if x.get("volume_to") and x.get("volume_base") is None:
                return True
    return False


def fix(stem, t):
    acc, nb = is_acc(stem), no_base(stem)

    def a(m):
        tense, n, plan = m.group(1), int(m.group(2)), m.group(3)
        if acc:
            if n == 0:
                return f"판매 등급이 호조인 칸의 모델이 없어 늘릴 후보가 없고, {plan} 물량은 칸 계산식으로 정합니다."
            return f"판매 등급이 호조인 칸의 모델 {n}개는 늘릴 후보로 두고, {plan} 물량은 칸 계산식으로 정합니다."
        if n == 0:
            return f"판매율이 두 해 모두 {tense} 사양에 해당하는 모델이 없어 늘릴 후보가 없습니다."
        return f"판매율이 두 해 모두 {tense} 사양의 모델 {n}개는 늘릴 후보로 두되, 다른 모델에서 옮겨 올 물량은 없습니다."

    def b(m):
        if acc:
            return f"제외 모델이 없어 옮겨 올 물량은 없고, 이 모델들의 {m.group(1)} 물량은 칸 계산식으로 정합니다."
        if nb:
            return "제외 모델이 없어 다른 모델에서 옮겨 올 물량은 없습니다."
        return m.group(0)   # 의류: 유지하는 모델의 물량이 발주와 같다는 말이라 그대로 둔다

    t, na = A.subn(a, t)
    t, n_b = B.subn(b, t)
    return t, na, n_b


def main():
    apply = "--apply" in sys.argv
    for stem in [x for x in sys.argv[1:] if x != "--apply"]:
        if is_acc(stem):
            continue   # 용품은 화면 단계(ne_acc_r84)가 이미 "칸 계산식으로 정합니다"로 바꿔 보여 준다. 그 치환 표를 깨지 않게 건드리지 않는다.
        tot = []
        for f in (ROOT / "new/r79/override/analysis" / f"{stem}.json", ROOT / "new/r79/override/layout" / f"{stem}.json",
                  ROOT / "new/r79" / f"{stem}_r84.html", ROOT / "new/r79" / f"{stem}.html"):
            if not f.exists():
                continue
            t = f.read_text(encoding="utf-8")
            u, na, nb = fix(stem, t)
            tot.append(na + nb)
            if apply and u != t:
                if f.suffix == ".json":
                    json.loads(u)
                f.write_text(u, encoding="utf-8")
        if any(tot):
            print(("적용" if apply else "대상"), stem, "용품" if is_acc(stem) else "의류", "원고·배치·화면원본·기본화면 =", tot)


if __name__ == "__main__":
    main()

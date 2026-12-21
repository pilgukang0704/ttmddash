"""12/21 새 품목 시작 전 점검 — 품목별 사전(발표본 상품 단어 ITEMW, 품목 이름 IKO, 계산 칸 COLS 등)에 그 품목이 있는지.
없으면 생성기가 티셔츠 값으로 대신 쓰거나 코드를 그대로 보여 준다(12/21 SK 발표본 경쟁사 사진 0장).
사용: python -X utf8 scripts/ne_qa/item_dicts.py WJ JP DK   → 빠진 곳이 있으면 exit 1
"""
import re, sys
from pathlib import Path
S = Path(__file__).resolve().parents[1]
CHECK = [("ne_deck_v7.py", "ITEMW"), ("ne_deck_v7.py", "IKO"), ("ne_r79_override.py", "IKO"), ("ne_pres_entry.py", "IKO")]  # ne_calc COLS는 실행 때 ne_label_pick로 채움
items = sys.argv[1:]
bad = 0
for f, name in CHECK:
    t = (S / f).read_text(encoding="utf-8")
    keys = set()
    for m in re.finditer(rf"^{name}(?:\.update\(| = )\{{", t, re.M):   # 사전 정의·update 블록의 최상위 키
        depth, i = 0, m.end() - 1
        j = i
        while True:
            c = t[j]
            depth += c in "{([" ; depth -= c in "})]"
            j += 1
            if depth == 0: break
        body = t[i:j]
        keys |= set(re.findall(r'(?:^|[{,\n]\s*)"([A-Z0-9_]{2,8})"\s*:', body))
    miss = [x for x in items if x not in keys]
    print(f"{'✗' if miss else 'ok'} {f} {name}: " + (f"빠짐 {miss}" if miss else f"{len(keys)}개 품목"))
    bad += bool(miss)
sys.exit(1 if bad else 0)

"""분석 본문의 반말 문장 끝('~한다·~이다·~했다') → 존댓말('~합니다·~입니다·~했습니다') + '숫자장' → '숫자pcs' (사용자 12/7: HD에 '적용한다'가 그대로).

사용: python -X utf8 scripts/polite_fix.py [--dry] <STEM…>
  원본: plan/backup_1207_polite/<STEM>.json (처음 한 번만)
  바꾸지 않는 것: 판정어 키(move 등)·공백 없는 낱말 값, 인용(따옴표 바로 앞 '다'), 기사 제목, VOC 원문·검색어, 근거 경로.
"""
import json
import re
import shutil
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
import label_raw_fix as L  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]
SKIP_KEYS = {"value", "values", "move", "quote", "quotes", "orig", "original", "raw", "cn", "kw", "keyword", "keywords", "query", "src", "ref", "url", "img", "value_raw"}
END = re.compile(r"(\S*?)([가-힣A-Za-z0-9%)\]·]?)다(?=\.|$|\s—|\s·|\s\||\n|\)|;)")
ADJ_V = set("이크쁘프싸짜르느쓰")   # 받침 없이 '다'로 끝나는 형용사·서술격(나머지는 명사+이다 줄임)
NOUN_DA = {"과다", "최다", "바다"}   # 명사로 끝나는 '다'
NOUN_I = set("차사길하깊넓")   # '이'로 끝나는 명사(차이·사이·길이·하이·깊이·넓이) — '높이다'는 동사라 뺌
QUOTE_AFTER = set("”\"'’」』")
JONG_N, JONG_B, JONG_L = 4, 17, 8


def comp(ch, jong):
    b = ord(ch) - 0xAC00
    return chr(0xAC00 + (b // 28) * 28 + jong)


def jong(ch):
    return (ord(ch) - 0xAC00) % 28 if "가" <= ch <= "힣" else -1


def polite_end(prev2, c):
    """c = '다' 바로 앞 글자, prev2 = 그 앞 글자. 돌려줌: (c 를 대신할 글자열 + '니다' 등) 또는 None(이미 존댓말)."""
    if c == "니" and prev2 and jong(prev2) == JONG_B:
        return None                                   # ~습니다·~입니다·~합니다
    if not ("가" <= c <= "힣"):
        return c + "입니다"                             # 39.0%다 → 39.0%입니다
    if c == "는" and prev2 and jong(prev2) > 0:
        return "__NEUN__"                              # 넣는다 → 넣습니다
    j = jong(c)
    if j == JONG_N:
        return comp(c, JONG_B) + "니다"                 # 한다→합니다 · 줄인다→줄입니다
    if j == 0:
        if c == "하" and prev2 != "이":
            return "합니다"                              # 12/8: 약하다→약합니다 (전엔 '약하입니다'로 깨짐) · '이하다'는 명사+이다
        if c == "이" and prev2 in NOUN_I:
            return "이입니다"                            # 12/8: 차이다→차이입니다 · 하이다→하이입니다 (전엔 '차입니다'로 깨짐)
        if c in ADJ_V or (c == "니" and prev2 == "아"):
            return comp(c, JONG_B) + "니다"             # 이다→입니다 · 크다→큽니다 · 아니다→아닙니다
        return c + "입니다"                            # 8개다→8개입니다 · 자리다→자리입니다 (명사+이다 줄임)
    if j == JONG_L:
        return comp(c, JONG_B) + "니다"                 # 길다→깁니다
    return c + "습니다"                                 # 했다→했습니다 · 있다→있습니다


def noun_end(prev2, c):
    """짧은 칸(글자 수 제한)용 명사형: 늘린다→늘림 · 넣는다→넣음 · 이상이다→이상 · 했다→했음."""
    if c == "니" and prev2 and jong(prev2) == JONG_B:
        return None
    if not ("가" <= c <= "힣"):
        return c
    if c == "니" and prev2 == "아":
        return "님"
    if c == "하" and prev2 != "이":
        return "함"                 # 12/8: 약하다→약함
    if c == "이" and prev2 in NOUN_I:
        return "이"                 # 12/8: 차이다→차이
    if c == "이" or (jong(c) == 0 and c not in ADJ_V):
        return c if c != "이" else ""
    if c == "는" and prev2 and jong(prev2) > 0:
        return "__NEUN_N__"
    j = jong(c)
    if j in (JONG_N, 0, JONG_L):
        return comp(c, 16)          # ㅁ
    return c + "음"


SPACED = re.compile(r"(적용|유지|확대|축소|추가|배정|배분|점검|확인|운영|집중|보완|검토|제안|투입|조정|입고|출고|판매|기획|구성|전개|발주|감축|증량|제외|반영|대응|관리|이동|교체|변경) 한다")


def fix_text(t, short=False):
    t, n0 = SPACED.subn(lambda m: m.group(1) + "한다", t)
    out, i, n = [], 0, n0
    for m in re.finditer(r"다(?=\.|\s*$|\s—|\s·|\s\||\n|\)|;|\s*\[|\s\(|\t|,\s|\s*→)", t):
        k = m.start()
        if k == 0:
            continue
        nxt = t[k + 1:k + 2]
        if nxt in QUOTE_AFTER:
            continue
        c, p2 = t[k - 1], (t[k - 2] if k >= 2 else "")
        if c in " \t" or (t[k - 1:k + 1] in ("보다", "마다") and k >= 2 and not t[k - 2].isspace()) or (t[k - 1:k + 1] in NOUN_DA and (k < 2 or not ("가" <= t[k - 2] <= "힣"))):
            continue
        r = (noun_end if short else polite_end)(p2, c)
        if r is None:
            continue
        if r == "__NEUN__":
            out.append(t[i:k - 1] + "습니다")
        elif r == "__NEUN_N__":
            out.append(t[i:k - 1] + "음")
        else:
            out.append(t[i:k - 1] + r)
        i = k + 1
        n += 1
    out.append(t[i:])
    s = "".join(out)
    s2, m2 = re.subn(r"(\d)\s?장(으로|은|을|과|의|입|이|에서|에|도|만|씩|보다|까지|당|(?![가-힣]))",
                     lambda m: m.group(1) + "pcs" + {"으로": "로", "은": "는", "을": "를", "과": "와"}.get(m.group(2), m.group(2)), s)
    return s2, n + m2


def skip(path, s):
    last = re.findall(r"[^.\[\]]+", path)[-1] if path else ""
    if last in SKIP_KEYS or " " not in s.strip():
        return True
    if re.search(r"(^|\.)(news|articles|sources|web)\[\d+\]\.title$", path):
        return True
    if re.search(r"voc\.\w+\[\d+\]\.(text_cn|cn|orig)", path):
        return True
    return False


def run(st, dry=False):
    f = ROOT / f"analysis/{st}.json"
    a = json.loads(f.read_text(encoding="utf-8"))
    tot = strs = 0
    for p, s in list(L.walk(a)):
        if skip(p, s):
            continue
        t, n = fix_text(s)
        if n and t != s:
            tot += n
            strs += 1
            if not dry:
                o, k = L.resolve(a, p)
                o[k] = t
    if not dry:
        bk = ROOT / "plan" / "backup_1207_polite" / f"{st}.json"
        bk.parent.mkdir(parents=True, exist_ok=True)
        if not bk.exists():
            shutil.copy2(f, bk)
        f.write_text(json.dumps(a, ensure_ascii=False, indent=1), encoding="utf-8")
    print(f"{st}: 문장 끝·단위 {tot}곳 · 문자열 {strs}개")


if __name__ == "__main__":
    dry = "--dry" in sys.argv
    for st in [x for x in sys.argv[1:] if not x.startswith("--")]:
        run(st, dry)

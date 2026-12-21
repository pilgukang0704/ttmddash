"""문장 명확성 점검 (12/16, 기준 = agent/WRITING_STANDARD.md). 읽기 전용.
  python -X utf8 scripts/clarity_check.py --stem TR_28S            # 원천(분석·layout·발표본 JSON) + 화면 코드 + 빌드 결과
  python -X utf8 scripts/clarity_check.py --stem TR_28S --site site_round
  python -X utf8 scripts/clarity_check.py --all                    # 전 페이지 건수 표
오류 = 기준서 1번 표의 '쓰지 않는 말'. 경고 = 비교 기준 없는 n배 · 숫자 없는 헤드라인 · 숫자 앞 대상 이름 없음(12/18, 'A·B%로'·'n개에서 m개로').
"""
import argparse, glob, html, json, os, re, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BAN = [
    (r"(?<![고있])잇[고는다지습되을]|이어\s?[가갑]|이어감|이을까|이은 모델|되살리|되살립", "28S 유지 / 28S 구성에서 제외"),
    (r"이긴 (조합|요인|라벨)|(?<![부가붙사])진 (요인|원단|라벨)|(?<![편것])이긴 |진 Hood", "판매율 TR 평균 이상/이하 라벨"),
    (r"자리를 바꾸|자리에 (넣|두|들어)", "무엇을 제외하고 무엇을 신규 추가(개수)"),
    (r"바로잡", "사양 변경(무엇 → 무엇)"),
    (r"같은 방향(?!':)", "무엇과 일치/무엇 대비 같은 증감(숫자)"),
    (r"대응합니다|대응한다", "무엇을 몇 개/몇 pcs 합니다"),
    (r"(판매|착장|흐름)를? 따릅니다|흐름을 따", "기준이 되는 숫자와 결정을 직접"),
    (r"넓히|넓힙|키웁|키우고|키워(?!드)", "n개에서 m개로 늘립니다"),
    (r"구성이 판매를 늘", "판매 증가 중 판매율 상승분 n pcs"),
    (r"그대로 잇기|잇지 않기|새로 넣기", "28S 유지 / 제외 / 신규 추가"),
    (r"강했|약했|약한 (?!거)|강한 |가장 약|가장 강", "판매율 TR 평균(66.3%) 이상/이하 · n%p 차이"),
    (r"이어갈|이어지는 곳|정리\s?\d", "근거가 된 26S 실적 / 제외 n개"),
    (r"겨루|강자|옮겨 가|받는 것으로|빈자리", "몇 pcs가 어디로 가는지 숫자"),
    (r"칸별|잘 팔린 칸| 칸에는|새 칸", "라벨 조합"),
    (r"살리는|살립", "무엇을 어떤 사양으로"),
]
BAN = [(re.compile(p), r) for p, r in BAN]
TIMES = re.compile(r"\d+(\.\d+)?배")
# 12/18 R78: 숫자 앞에 대상 이름이 없는 문장(빠진 말) — 경고만
PAIR = re.compile(r"(보면|에서는?|만)\s+\d[\d.,]*%·\d[\d.,]*%")
CNT = re.compile(r"\d[\d,]*개에서 \d[\d,]*개로")
CNT_NOUN = re.compile(r"모델|품번|스타일|SKU|게시물|건|컬러|라벨|조합|브랜드|상품|발주")
HANGUL = re.compile(r"[가-힣]")


def strings(o, path=""):
    if isinstance(o, dict):
        for k, v in o.items():
            if str(k).startswith("_") or k in ("sign", "move", "verdict", "kind", "ref", "value", "raw", "k"):
                continue
            yield from strings(v, f"{path}.{k}")
    elif isinstance(o, list):
        for i, v in enumerate(o):
            yield from strings(v, f"{path}[{i}]")
    elif isinstance(o, str) and HANGUL.search(o):
        yield path, o


def scan_text(src, path, t, errs, warns):
    for rx, rep in BAN:
        for m in rx.finditer(t):
            if m.start() > 0 and t[m.start() - 1] == "요" and m.group(0).startswith("약"):
                continue  # 12/21 '요약했습니다'·'요약한' 오탐
            if t[max(0, m.start() - 4):m.end() + 3].find("Lv3 약한 텍스처") >= 0:
                continue  # 12/21 DJ: RA_BAND 라벨값 'Lv3 약한 텍스처'(RAW 라벨값은 그대로 쓴다 — 라벨값 규칙)
            a = max(0, m.start() - 25)
            errs.append(f"{src}{path}: '{m.group(0)}' → {rep} | …{t[a:m.end() + 25]}…")
    for m in PAIR.finditer(t):
        warns.append(f"{src}{path}: '{m.group(0)}' 두 숫자가 각각 무엇의 수치인지 없음(빠진 말) | …{t[max(0, m.start() - 30):m.end() + 10]}…")
    for m in CNT.finditer(t):
        if not CNT_NOUN.search(t[max(0, m.start() - 30):m.start()]):
            warns.append(f"{src}{path}: '{m.group(0)}' 무엇의 개수인지 없음(빠진 말) | …{t[max(0, m.start() - 30):m.end() + 10]}…")
    for m in TIMES.finditer(t):
        if "대비" not in t[max(0, m.start() - 40):m.end() + 5]:
            warns.append(f"{src}{path}: '{m.group(0)}' 무엇 대비인지 없음 | …{t[max(0, m.start() - 30):m.end() + 10]}…")


def check_stem(st, site):
    errs, warns = [], []
    files = [f"analysis/{st}.json", f"analysis/layout/{st}.json", f"analysis/deck/{st}_v2.json"]
    for f in files:
        p = os.path.join(ROOT, f)
        if not os.path.exists(p):
            continue
        d = json.load(open(p, encoding="utf-8"))
        for path, t in strings(d):
            scan_text(f, path, t, errs, warns)
        if f.endswith("_v2.json"):
            heads = [(k, v) for k, v in strings(d) if k.endswith(".head")]
            for k, v in heads:
                if not re.search(r"\d", v):
                    warns.append(f"{f}{k}: 헤드라인에 숫자 없음 | {v[:60]}")
    # 빌드 결과(화면 코드가 넣는 고정 문구 포함)
    for f in (f"{site}/{st}.html", f"{site}/presentations/{st}.html"):
        p = os.path.join(ROOT, f)
        if os.path.exists(p):
            t = html.unescape(open(p, encoding="utf-8").read())
            t = re.sub(r'"D\d\d": "(?:[^"\\]|\\.)*"', "", t)   # DNA 문서 제목 인용
            t = re.sub(r'"[^"]{1,30}": "[A-Z0-9_]+"', "", t)   # 라벨값 → 축 코드 표
            t = re.sub(r'"(sign|move|verdict|kind|t|value|ref|key|axis_value)": "(?:[^"\\]|\\.)*"', "", t)   # 선택지 코드값 · 외부 기사 제목(인용)
            n0 = len(errs)
            scan_text(f, "", t, errs, [])
            # 원천에서 이미 센 것과 겹치므로 화면 파일은 건수만 남긴다
            extra = errs[n0:]
            del errs[n0:]
            if extra:
                errs.append(f"{f}: 화면에 남은 금지 표현 {len(extra)}건(원천 수정 후 재빌드 필요) 예: {extra[0][:140]}")
    return errs, warns


def check_code():
    errs = []
    for f in ("scripts/build_site.py", "scripts/deck_v2.py"):
        for i, line in enumerate(open(os.path.join(ROOT, f), encoding="utf-8"), 1):
            if line.lstrip().startswith("#"):
                continue
            for rx, rep in BAN:
                m = rx.search(line)
                if m and "BAN" not in line:
                    errs.append(f"{f}:{i}: 고정 문구 '{m.group(0)}' → {rep}")
    return errs


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--stem", action="append")
    ap.add_argument("--site", default="site_round")
    ap.add_argument("--all", action="store_true")
    a = ap.parse_args()
    if a.all:
        rows = []
        for p in sorted(glob.glob(os.path.join(ROOT, "analysis", "*.json"))):
            st = os.path.basename(p)[:-5]
            e, w = check_stem(st, a.site)
            rows.append((len(e), st))
        for n, st in sorted(rows, reverse=True):
            print(f"{st:14s} {n}")
        print(f"[clarity] 전체 {sum(n for n, _ in rows)}건 · 페이지 {sum(1 for n, _ in rows if n)}개")
        return
    code = check_code()
    tot = 0
    for st in a.stem or []:
        e, w = check_stem(st, a.site)
        for x in e:
            print("오류", x)
        for x in w:
            print("경고", x)
        tot += len(e)
        print(f"[clarity] {st} · 오류 {len(e)} · 경고 {len(w)}")
    for x in code:
        print("오류", x)
    print(f"[clarity] 화면 코드 고정 문구 오류 {len(code)}")
    sys.exit(1 if (tot or code) else 0)


if __name__ == "__main__":
    main()

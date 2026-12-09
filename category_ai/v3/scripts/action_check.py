"""행동 문장 검토기 (12/8 사용자 R43 교정 지시) — 통과/실패 판정기가 아니라 '사람이 읽어 볼 문장'을 찾는 도구.

사용: python -X utf8 scripts/action_check.py [STEM …] [--md review/action_check]
  STEM 없으면 analysis/ 의 카테고리 페이지 전부. --md 를 주면 페이지별 검토 목록을 <폴더>/<STEM>.md 로 쓴다.

찾는 것
  고정문형   : 넓히·고쳐 (다시) 키·다시 키·키웁니다/키우고/키운다·되돌·보강·강화·집중·재편·최적화·효율화·모읍
  칸         : 두 라벨을 '칸'으로 부름 → '라벨 조합'이나 실제 조합명
  기준 없는 증감: 늘리/줄이 문장에 비교 시즌·대상(26F·27F RAW·25F·현재 구성·대비·n개에서 m개로)이 없음
  행동 없음  : Category grow/fix 항목에 act(행동 종류)가 없거나 정해진 말 밖
  Product    : card 없음 · status 가 RAW 대조와 어긋남(RAW에 있는 품번을 '신규 추가', RAW에 없는 품번을 '유지·사양 변경')
               · 카드 문장 수(필드마다 1문장, 합 2~4문장) · 시장 인용(cites)이 있는데 card.market 없음
  헤드라인   : head 2문장 이상·80자 초과 · desc 3문장 이상 · 상단 요약과 같은 문장 반복
  PART 01    : text 200자·why 90자 미만(보강 검토 신호) · text 420자·why 260자 초과 또는 120자 넘는 문장(덜기 검토 신호)
"""
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
ACTS = ["모델 추가", "모델 유지", "모델 제외", "컬러 추가", "사양 변경", "대상 지역 확대", "발주 증가", "발주 감소"]
STATUS = ["신규 추가", "사양 변경", "유지"]
FIXED = re.compile(r"넓히|넓힙|고쳐\s*(?:다시\s*)?키|다시\s*키|키웁니다|키우고|키우며|키운다|키울|되돌|보강|강화|집중|재편|최적화|효율화|모읍|모으")
KAN = re.compile(r"(?<![가-힣])칸(?![가-힣])|(?<![가-힣])칸[은이을에의과와]")
CHG = re.compile(r"늘리|늘립|늘려|늘어나게|줄이|줄입|줄여")
BASE = re.compile(r"2[4-9][SF]|RAW|현재 구성|대비|보다|\d+개에서|\d+개로|\d+(?:,\d{3})*pcs에서|전년|같은 주|마감")
CODE = re.compile(r"(?<![A-Za-z0-9])[0-9][A-Z]{4}[A-Z0-9]{4,5}(?![A-Za-z0-9])")


def sents(t):
    return [s.strip() for s in re.split(r"(?<=[다요])\.\s*|(?<=[.?!])\s+(?=[가-힣A-Z0-9])", str(t or "")) if s.strip()]


def layout_of(st, a):
    if a.get("layout"):
        return a["layout"]
    f = ROOT / f"analysis/layout/{st}.json"
    return json.loads(f.read_text(encoding="utf-8")) if f.exists() else {}


def raw_codes(p):
    return {x.get("part_cd") for x in ((p.get("internal") or {}).get("styles") or {}).get("ny_all") or [] if isinstance(x, dict)}


def bridge_sets(a):
    add, mod, rem = 0, set(), set()
    for s in (a.get("bridge") or {}).get("steps") or []:
        add += len(s.get("add") or [])
        mod |= set(s.get("modify") or [])
        rem |= set(s.get("remove") or [])
    return add, mod, rem


def check(st):
    a = json.loads((ROOT / f"analysis/{st}.json").read_text(encoding="utf-8"))
    pf = ROOT / f"packs/{st}.json"
    p = json.loads(pf.read_text(encoding="utf-8")) if pf.exists() else {}
    L, out = layout_of(st, a), []
    def hit(kind, where, text):
        out.append((kind, where, str(text)[:220]))
    C = L.get("category") or {}
    texts = [("category.head", C.get("head")), ("category.desc", C.get("desc")), ("category.path", C.get("path"))]
    for i, g in enumerate(C.get("grow") or []):
        texts += [(f"grow[{i}].cell", g.get("cell")), (f"grow[{i}].how", g.get("how"))]
        if not g.get("act") or any(x not in ACTS for x in g.get("act") or []):
            hit("행동 없음", f"grow[{i}] {g.get('cell')}", g.get("act"))
    for i, f in enumerate(C.get("fix") or []):
        texts += [(f"fix[{i}].cell", f.get("cell")), (f"fix[{i}].fix", f.get("fix")), (f"fix[{i}].then", f.get("then"))]
        if not f.get("act") or any(x not in ACTS for x in f.get("act") or []):
            hit("행동 없음", f"fix[{i}] {f.get('cell')}", f.get("act"))
    T = a.get("plan_top") or {}
    RAW = raw_codes(p)
    n_add, MOD, REM = bridge_sets(a)
    n_new_status = 0
    for kind, arr in (("new", T.get("new") or []), ("hero", T.get("hero") or [])):
        for i, x in enumerate(arr):
            w = f"{kind}[{i}] {x.get('name') or x.get('part_cd')}"
            cd = x.get("card")
            texts.append((w + ".why", x.get("why")))
            if not cd:
                hit("Product 카드 없음", w, "card(status·carry·gap·change) 없음")
                if kind == "new":
                    rc = [c for c in (x.get("products") or []) + CODE.findall(x.get("why") or "") if c in RAW]
                    if rc:
                        hit("Product RAW 대조", w, f"'신규'인데 문장·품번에 27F RAW 품번 {rc}")
                continue
            for k in ("carry", "gap", "change", "market"):
                if cd.get(k):
                    texts.append((f"{w}.card.{k}", cd.get(k)))
            stt, raw = cd.get("raw_status"), [c for c in (cd.get("raw") or []) if c]
            if stt not in STATUS:
                hit("Product RAW 대조", w, f"raw_status '{stt}' — {STATUS} 중 하나")
            if stt in ("사양 변경", "유지") and (not raw or any(c not in RAW for c in raw)):
                hit("Product RAW 대조", w, f"'{stt}'인데 raw {raw}가 27F RAW 목록에 없음")
            if stt in ("사양 변경", "유지") and any(c in REM for c in raw):
                hit("Product RAW 대조", w, f"raw {raw}는 모델 수 변화표에서 빼는 품번")
            if stt == "신규 추가":
                n_new_status += x.get("count") or 1
                if kind == "hero" and x.get("part_cd") in RAW:
                    hit("Product RAW 대조", w, f"'신규 추가'인데 {x.get('part_cd')}는 27F RAW에 있음")
            for k in ("carry", "gap", "change"):
                if not cd.get(k):
                    hit("Product 카드 비어 있음", w, k)
                elif len(sents(cd[k])) > 1:
                    hit("Product 문장 수", w, f"{k} {len(sents(cd[k]))}문장 — 한 문장에 판단 하나")
            if (x.get("cites") or []) and not cd.get("market"):
                hit("Product 시장 근거", w, "시장 상품을 붙였는데 어떤 사양을 뒷받침하는지(card.market) 없음")
    if (T.get("new") or []) and any((x.get("card") or {}).get("raw_status") for x in T.get("new")):
        if n_new_status != n_add:
            hit("Product RAW 대조", "new 전체", f"'신규 추가' {n_new_status}개 ≠ 모델 수 변화표 추가 {n_add}개")
    elif T.get("new"):
        n_new = sum(x.get("count") or 1 for x in T["new"])
        if n_new != n_add:
            hit("Product RAW 대조", "new 전체", f"'신규로 넣을 것' {n_new}개 ≠ 모델 수 변화표 추가 {n_add}개 — RAW에 이미 있는 모델이 섞였는지 확인")
    for w, t in texts:
        for s in sents(t):
            if FIXED.search(s):
                hit("고정문형", w, s)
            if KAN.search(s):
                hit("칸", w, s)
            if CHG.search(s) and not BASE.search(s):
                hit("기준 없는 증감", w, s)
    hd = C.get("head") or ""
    if hd:
        if len(sents(hd)) > 1 or len(hd) > 80:
            hit("헤드라인 길이", "category.head", f"{len(hd)}자 {len(sents(hd))}문장 — 핵심 결정 한 문장")
        if len(sents(C.get("desc"))) > 2:
            hit("헤드라인 길이", "category.desc", f"{len(sents(C.get('desc')))}문장 — 판단을 바꾼 근거·조건 1~2문장")
        for k, v in (("situation.headline", (a.get("situation") or {}).get("headline")), ("verdict.do", (a.get("verdict") or {}).get("do")), ("plan_top.brief_headline", T.get("brief_headline"))):
            if v and v.strip() == hd.strip():
                hit("요약 반복", k, "category.head 와 같은 문장")
    for i, pt in enumerate((a.get("situation") or {}).get("points") or []):
        t, w = pt.get("text") or "", pt.get("why") or ""
        if len(t) < 200:
            hit("PART 01 짧음(신호)", f"points[{i}] {pt.get('title','')[:24]}", f"text {len(t)}자 — 비교 기준·대표 품번·행동이 빠졌나")
        if w and len(w) < 90:
            hit("PART 01 짧음(신호)", f"points[{i}] {pt.get('title','')[:24]}", f"why {len(w)}자 — 판단 근거가 빠졌나")
        if len(t) > 420 or len(w) > 260:
            hit("PART 01 김(신호)", f"points[{i}] {pt.get('title','')[:24]}", f"text {len(t)}자 · why {len(w)}자 — 중복·보조 근거를 근거 보기로")
        for s in sents(t) + sents(w):
            if len(s) > 120:
                hit("PART 01 긴 문장(신호)", f"points[{i}]", f"{len(s)}자: {s}")
            if FIXED.search(s):
                hit("고정문형", f"points[{i}]", s)
            if KAN.search(s):
                hit("칸", f"points[{i}]", s)
    return out


def main(argv):
    md = None
    if "--md" in argv:
        i = argv.index("--md"); md = ROOT / argv[i + 1]; del argv[i:i + 2]
        md.mkdir(parents=True, exist_ok=True)
    stems = argv or [f.stem for f in sorted((ROOT / "analysis").glob("*.json")) if (ROOT / f"packs/{f.stem}.json").exists() and not f.stem.startswith("GRP_") and f.stem not in ("HD_A", "HD_B", "TR_codex")]
    kinds = ["고정문형", "칸", "기준 없는 증감", "행동 없음", "Product 카드 없음", "Product RAW 대조", "Product 카드 비어 있음", "Product 문장 수", "Product 시장 근거", "헤드라인 길이", "요약 반복", "PART 01 짧음(신호)", "PART 01 김(신호)", "PART 01 긴 문장(신호)"]
    short = ["고정", "칸", "기준X", "행동X", "카드X", "RAW", "카드빈", "문장수", "시장", "헤드", "반복", "P1짧", "P1김", "P1긴문"]
    print("STEM       " + " ".join(f"{s:>5}" for s in short))
    tot = {k: 0 for k in kinds}
    for st in stems:
        res = check(st)
        cnt = {k: sum(1 for r in res if r[0] == k) for k in kinds}
        for k in kinds:
            tot[k] += cnt[k]
        print(f"{st:10} " + " ".join(f"{cnt[k]:>5}" for k in kinds))
        if md:
            lines = [f"# {st} 검토 목록 (action_check)", ""] + [f"- **{k}** · {w} — {t}" for k, w, t in res]
            (md / f"{st}.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
    print(f"{'합계':10} " + " ".join(f"{tot[k]:>5}" for k in kinds))


if __name__ == "__main__":
    main(sys.argv[1:])

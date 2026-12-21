"""분석 결과 검증 — 숫자 지어내기·근거 오류·품번 오류를 잡는다.

사용: python -X utf8 validate_analysis.py DJ [TR ...]
종료코드 1 = 오류 있음.
"""
MKT_SCARCE = 6   # 12/6: 팩 market_items 가 이보다 적으면 시장 인용 최소 수를 있는 만큼으로
import collections, json, re, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
ENUM = {
    "strength": {"강", "중", "약"}, "certainty": {"확실", "조건부", "신호"}, "status": {"정합", "점검", "입력 보완"},
    "type": {"시장 공백", "과잉 구성", "전략-RAW 불일치", "품질·VOC", "입력 공백"}, "severity": {"상", "중", "하"},
    "action": {"확대", "유지", "축소", "신규", "점검"}, "tone": {"neg", "pos", "neu"},
}
TEXT_KEYS = {"volume", "note", "dna_says", "sales_shows", "plan_27f", "how", "now", "spec", "price", "timing", "fact", "reason", "basis", "both", "korea", "china", "weak", "growth", "means", "drops", "sales_at_risk", "fallback", "한국", "중국", "headline", "text", "finding", "why", "risk", "move", "number", "so_what", "title", "question", "recommend", "sub", "value", "name", "plain", "do", "because", "watch", "compare", "observe", "interpret", "counter", "conclusion", "confidence_why", "what", "upside", "labels", "mlb", "market", "note", "so_what", "giveup"}
NUM_RE = re.compile(r"(?<![A-Za-z])[-+]?\d[\d,]*(?:\.\d+)?")
IGNORE_RE = re.compile(r"(?<![A-Za-z0-9])2[0-9][FS](?![A-Za-z0-9])|\b20\d\d[-./]\d{1,2}(?:[-./]\d{1,2})?|\b\d{1,2}/\d{1,2}\b|Lv\s?\d+|\b\d+D\b|\bW\d{1,2}\b|\bG\d+\b|\bP\d+\b|\bD\d+\b|\[\d+\]|\b\d+\s?(?:FW|SS)\b|(?<![A-Za-z0-9])\d[A-Z]{3,4}[A-Z0-9]{4,6}(?![A-Za-z0-9])|(?<![A-Za-z0-9])M\d\d[FS][A-Z0-9]+")


def nums_in(s):
    s = IGNORE_RE.sub(" ", str(s))
    out = []
    for m in NUM_RE.findall(s):
        try:
            out.append(float(m.replace(",", "")))
        except ValueError:
            pass
    return out


def all_numbers(obj, acc):
    if isinstance(obj, dict):
        for k, v in obj.items():
            for n in nums_in(k):
                acc.add(n)
            all_numbers(v, acc)
    elif isinstance(obj, list):
        for v in obj:
            all_numbers(v, acc)
    elif isinstance(obj, (int, float)) and not isinstance(obj, bool):
        acc.add(float(obj))
    elif isinstance(obj, str):
        for n in nums_in(obj):
            acc.add(n)
    return acc


def known(n, pool):
    a = abs(n)
    if a <= 3 and float(a).is_integer():           # 1~3 같은 아주 작은 정수만 예외
        return True
    for p in pool:
        q = abs(p)
        if abs(a - q) <= 0.051 or (q and abs(a - q) / q <= 0.005):
            return True
        # 반올림 표기(만원·천명·%)
        for div in (1e3, 1e4, 1e6, 1e8, 1e9, 1e12):
            if q >= div and abs(a - q / div) <= 0.051 + 0.005 * a:
                return True
        if abs(a - round(q)) < 1e-9 or abs(a - round(q, 1)) < 1e-9:
            return True
    return False


ID_FIELDS = ("key", "value", "brand", "region", "axis", "dimension", "part_cd", "goods", "theme", "name", "b")


def resolve(obj, s):
    if s == "":
        return True, obj
    if isinstance(obj, dict):
        for k in sorted(obj.keys(), key=lambda x: -len(str(x))):
            k = str(k)
            if s == k:
                return True, obj[k]
            if s.startswith(k + ".") or s.startswith(k + "/"):
                ok, v = resolve(obj[k], s[len(k) + 1:])
                if ok:
                    return ok, v
        if isinstance(obj.get("rows"), list):
            return resolve(obj["rows"], s)
        return False, None
    if isinstance(obj, list):
        head = re.split(r"[./]", s, 1)
        if head[0].isdigit() and int(head[0]) < len(obj):
            return resolve(obj[int(head[0])], s[len(head[0]) + 1:] if len(head) > 1 else "")
        for el in obj:
            if not isinstance(el, dict):
                continue
            for f in ID_FIELDS:
                v = el.get(f)
                if v is None:
                    continue
                v = str(v)
                if s == v:
                    return True, el
                if s.startswith(v + "/") or s.startswith(v + "."):
                    ok, r = resolve(el, s[len(v) + 1:])
                    if ok:
                        return ok, r
        return False, None
    return False, None


def match_value(claim, actual):
    if claim in (None, ""):
        return True
    cn = nums_in(claim)
    an = list(all_numbers(actual, set()))
    if not cn:
        return str(claim).strip().lower() in json.dumps(actual, ensure_ascii=False).lower()
    return all(any(abs(c - a) <= 0.051 or (a and abs(c - a) / abs(a) <= 0.005) or abs(c - round(a)) < 1e-9 for a in an) for c in cn)


def walk_texts(obj, path=""):
    if isinstance(obj, dict):
        for k, v in obj.items():
            if k in ("evidence", "refs", "derived", "styles", "styles_27f", "options", "gap_ids", "plan_ids", "winners", "losers"):
                continue
            if k in TEXT_KEYS and isinstance(v, (str, int, float)):
                yield f"{path}.{k}", str(v)
            else:
                yield from walk_texts(v, f"{path}.{k}")
    elif isinstance(obj, list):
        for i, v in enumerate(obj):
            yield from walk_texts(v, f"{path}[{i}]")


def walk_evidence(obj, path=""):
    if isinstance(obj, dict):
        for k, v in obj.items():
            if k == "evidence" and isinstance(v, list):
                for i, e in enumerate(v):
                    yield f"{path}.evidence[{i}]", e
            else:
                yield from walk_evidence(v, f"{path}.{k}")
    elif isinstance(obj, list):
        for i, v in enumerate(obj):
            yield from walk_evidence(v, f"{path}[{i}]")


def walk_enums(obj, path=""):
    if isinstance(obj, dict):
        for k, v in obj.items():
            if k in ENUM and isinstance(v, str):
                yield f"{path}.{k}", k, v
            yield from walk_enums(v, f"{path}.{k}")
    elif isinstance(obj, list):
        for i, v in enumerate(obj):
            yield from walk_enums(v, f"{path}[{i}]")


def safe_eval(expr):
    if not re.fullmatch(r"[\d\s.+\-*/()%]+", expr or ""):
        raise ValueError("허용되지 않는 식")
    return eval(expr, {"__builtins__": {}}, {})  # noqa: S307 — 숫자·연산자만 허용


PROP_TYPES = {"new_color": "잘 팔리는 상품에 새 컬러", "market_add": "우리 구성에 없는 마켓 상품 추가", "upgrade": "잘 팔리는 상품 업그레이드"}
PROP_COMMON = ("type", "title", "target", "what", "why", "region", "models", "sku", "cites", "products", "evidence", "priority")
PROP_NUMKEYS = ("target", "region", "models", "sku", "color_now", "gap_check", "cell", "colors", "plc", "ref_pattern")
PROP_RG = (("한국", "KOR"), ("중국", "CHN"), ("동남아", "SEA"))
COLOR_ALIAS = {"gray": "grey", "ivory": "white", "cream": "white", "off white": "white", "sand": "brown", "camel": "brown", "khaki": "green"}   # TEXT_KEYS 밖 글자 — 숫자 출처를 따로 본다


def _proposal_checks(an, pack, pool, errs, warns):
    """12/7 사용자 지시: ACC v2 페이지의 핵심 결과물 = 차기 시즌 상품 제안(proposals).
    new_color(호조 품번 + 새 컬러) · market_add(우리 구성에 없는 마켓 상품) · upgrade(호조 품번 업그레이드) 각 1개 이상."""
    v2 = ((((pack.get("internal") or {}).get("scale") or {}).get("category") or {}).get("acc_v2")) or {}
    props = an.get("proposals")
    if not (v2.get("alloc") or props):
        return   # 의류·v2 아닌 ACC 페이지: 검사 없음
    if not isinstance(props, list) or not props:
        errs.append("proposals 없음 — ACC v2 페이지는 차기 시즌 제안(new_color·market_add·upgrade 각 1개 이상)이 핵심 결과물(12/7)")
        return
    have = collections.Counter(p.get("type") for p in props if isinstance(p, dict))
    for t, nm in PROP_TYPES.items():
        if not have.get(t):
            errs.append(f"proposals: '{t}'({nm}) 제안이 없음 — 세 유형 각 1개 이상(12/7)")
    styles = {s.get("part_cd"): s for s in v2.get("styles") or []}
    cy = {s["part_cd"]: s for s in (pack.get("internal") or {}).get("styles", {}).get("cy_all") or []}
    ny = {s["part_cd"] for s in (pack.get("internal") or {}).get("styles", {}).get("ny_all") or []}
    mi = pack.get("market_items") or {}
    prem = {x.get("id") for x in (((pack.get("market") or {}).get("premium_ref") or {}).get("items") or []) if x.get("id")}
    SCD = (pack.get("internal") or {}).get("style_color") or {}   # 12/7 스타일 × 컬러 × 지역 판매(scripts/style_color_sales.py)
    style_color = bool(SCD.get("styles")) or any(("colors" in s or "color_sales" in s) for s in cy.values())   # 스타일별 컬러 판매표가 팩에 있나
    cells = (an.get("plan_top") or {}).get("cells") or []
    RG = {"KOR": "한국", "CHN": "중국", "SEA": "동남아"}
    def _f1(v):
        return None if v is None else f"{float(v):.1f}"
    for i, p in enumerate(props):
        path = f"proposals[{i}]"
        if not isinstance(p, dict):
            errs.append(f"{path}: 객체가 아님")
            continue
        t = p.get("type")
        if t not in PROP_TYPES:
            errs.append(f"{path}.type '{t}' 허용값 아님 {sorted(PROP_TYPES)}")
        for k in PROP_COMMON:
            v = p.get(k)
            if v in (None, "", []) and k not in ("cites", "products"):
                errs.append(f"{path}: '{k}' 없음 — 공통 필드 {', '.join(PROP_COMMON)}")
        if p.get("priority") not in (1, 2, 3):
            errs.append(f"{path}.priority {p.get('priority')!r} — 1~3 정수")
        for c in p.get("cites") or []:
            if c not in mi and c not in prem:
                errs.append(f"{path}.cites: {c} 는 pack market_items·market.premium_ref.items 에 없음")
        for c in p.get("products") or []:
            if c not in cy and c not in ny:
                errs.append(f"{path}.products: {c} 는 pack 품번이 아님")
        mk = [c for c in p.get("cites") or [] if str(c).split(":")[0] in ("mu", "ig", "pr", "ct", "cn")]
        why = p.get("why") or ""
        if not re.search(r"\d", why):
            errs.append(f"{path}.why: 숫자 근거가 없음 — 기간 판매율·재고 주수·시장 순위 등 숫자를 문장에")
        if t in ("new_color", "upgrade"):
            tg = p.get("target")
            s = styles.get(tg)
            if not s:
                errs.append(f"{path}.target '{tg}' 는 acc_v2 스타일 품번이 아님 — {t} 는 호조 스타일 품번이 대상")
            else:
                hot = {r: g for r, g in (s.get("regions") or {}).items() if g and g.get("class") == "호조"}
                if not hot:
                    errs.append(f"{path}.target {tg}({s.get('prdt_nm')}) 는 어느 지역에서도 호조가 아님 — {t} 대상은 호조 스타일")
                else:
                    sts = [_f1(g.get("st")) for g in hot.values()]
                    if not any(x and x in why for x in sts):
                        _hs = ", ".join(RG.get(r, r) + " " + str(_f1(g.get("st"))) + "%" for r, g in hot.items())
                        errs.append(f"{path}.why: 대상 {tg} 의 호조 지역 기간 판매율({_hs}) 중 하나를 팩 값 그대로 적기")
                    if t == "new_color":
                        wocs = [_f1(g.get("woc")) for g in hot.values() if g.get("woc") is not None]
                        if wocs and not any(x in why for x in wocs):
                            errs.append(f"{path}.why: 대상 {tg} 의 호조 지역 재고 주수({', '.join(wocs)}주) 중 하나를 팩 값 그대로 적기")
                if tg not in (p.get("products") or []):
                    errs.append(f"{path}.products 에 대상 품번 {tg} 가 없음 — 우리 상품 사진 카드")
        if t == "new_color":
            if not p.get("colors"):
                errs.append(f"{path}.colors 없음 — 제안 컬러(RAW 영어 컬러값) 목록")
            cn = p.get("color_now") or ""
            s0 = cy.get(p.get("target")) or {}
            if not cn:
                errs.append(f"{path}.color_now 없음 — 지금 컬러 수와 컬러별 판매(없으면 '컬러별 자료 없음')")
            else:
                nc = s0.get("n_colors")
                if nc is not None and f"{int(nc)}" not in cn:
                    errs.append(f"{path}.color_now: 대상의 지금 컬러 수 {int(nc)}(internal.styles n_colors)가 없음")
                if not style_color and "컬러별 자료 없음" not in cn:
                    errs.append(f"{path}.color_now: 팩에 스타일별 컬러 판매가 없으니 '컬러별 자료 없음'을 적기")
                if SCD.get("styles") and "컬러별 자료 없음" in cn:
                    errs.append(f"{path}.color_now: 팩에 스타일 × 컬러 판매(internal.style_color)가 있으니 '컬러별 자료 없음' 대신 대상 품번의 컬러별 판매를 적기(12/7)")
            if SCD.get("styles"):
                # 12/7 사용자 지적("러너는 이미 그레이·베이지를 출시했었는데 못 찾는 것 아닐까?"): 같은 STYLE_CD 계열에서 이미 입고된 컬러를 새 컬러로 제안 금지.
                #   단 다른 지역에서만 팔린 컬러를 이 지역으로 넓히는 것(지역 확대)은 허용 — 그때는 '확대'라고 밝힌다.
                tg = p.get("target")
                if not any(str(e.get("ref", "")).startswith("internal.style_color") for e in p.get("evidence") or []):
                    errs.append(f"{path}.evidence: 새 컬러는 스타일 × 컬러 판매(internal.style_color) 근거 1개 이상(12/7)")
                rel = (SCD.get("released_colors") or {}).get(tg)
                if rel is None:
                    warns.append(f"{path}: 대상 {tg} 가 internal.style_color 에 없음 — scripts/style_color_sales.py 범위 확인")
                else:
                    rtxt = re.sub(r"\(.*?\)", "", str(p.get("region") or ""))   # 괄호 안 설명('중국·동남아는 이미 입고')은 대상 지역이 아님
                    regs = [k for w, k in PROP_RG if w in rtxt] or [k for _, k in PROP_RG]
                    RGK = {k: w for w, k in PROP_RG}
                    txt = " ".join(str(p.get(k) or "") for k in ("what", "region", "color_now", "title"))
                    for col in p.get("colors") or []:
                        fam = COLOR_ALIAS.get(str(col).strip().lower(), str(col).strip().lower())
                        here = [r for r in regs if fam in (rel.get(r) or [])]
                        other = [r for r in RGK if r not in regs and fam in (rel.get(r) or [])]
                        if here:
                            errs.append(f"{path}.colors: '{col}' 는 대상 {tg} 의 같은 품번 계열에서 이미 {'·'.join(RGK[r] for r in here)} 에 입고된 컬러 — 새 컬러로 제안 금지(다른 지역 확대만 허용, 12/7)")
                        elif other and not re.search(r"확대|넓", txt):
                            errs.append(f"{path}.colors: '{col}' 는 {'·'.join(RGK[r] for r in other)} 에서 이미 팔린 컬러 — 지역 확대라고 밝히기(what·region·color_now 에 '확대')")
            if "pcs" not in (p.get("volume") or ""):
                errs.append(f"{path}.volume: 칸 v2 물량 안에서의 물량(pcs)과 계산 근거")
            if not mk:
                errs.append(f"{path}.cites: 시장에서 뜨는 컬러 근거(무신사 mu:·인스타 ig:·럭셔리 pr:) 1개 이상")
        if t == "market_add":
            if len(mk) < 2 or not any(str(c).split(":")[0] in ("mu", "ig", "pr") for c in mk):
                errs.append(f"{path}.cites: 마켓 상품 인용 2개 이상(무신사 mu:·인스타 ig:·럭셔리 pr: 중 1개 이상 포함)")
            if not p.get("gap_check"):
                errs.append(f"{path}.gap_check 없음 — 판매 시즌·차기 RAW 라벨로 우리 구성에 그 모양·소재·기능이 없다는 확인")
            ce = str(p.get("cell") or "")
            m_ = re.match(r"^\s*(.+?)\s*×\s*(.+?)\s*$", ce)
            if not m_:
                errs.append(f"{path}.cell '{ce}' — '라이프스타일 × 칸' 형식으로 넣을 칸")
            elif cells and not any(c.get("lifestyle") == m_.group(1) and c.get("fit") == m_.group(2) and (c.get("models_to") or 0) > 0 for c in cells):
                errs.append(f"{path}.cell '{ce}' 는 plan_top.cells 에 모델이 있는 칸이 아님 — 칸 v2 물량이 있는 칸에 넣기(모델을 더하면 scale.py --alloc-v2 로 다시 계산)")
        if t == "upgrade":
            if not mk and not any("voc" in str(e.get("ref", "")) or "reviews" in str(e.get("ref", "")) for e in p.get("evidence") or []):
                errs.append(f"{path}: 업그레이드 근거(VOC·경쟁사·럭셔리 사양·시장 이슈 인용) 없음")
            if p.get("price") and not (p.get("evidence") or mk):
                errs.append(f"{path}.price: 가격 방향은 근거가 있을 때만")
            # 12/7 사용자 지적(커브러너 운영 기간·PLC): 대상이 style_color.groups 계열에 있으면 운영 기간·판매 창별 추이(plc)를 적는다
            gin = [g for g, gv in (SCD.get("groups") or {}).items() if p.get("target") in (gv.get("parts") or [])]
            if gin and not p.get("plc"):
                errs.append(f"{path}.plc 없음 — 대상 {p.get('target')} 는 계열 '{gin[0]}'(internal.style_color.groups)에 있음: 첫 판매·운영한 판매 창 수·창별 판매·컬러 단위 상품당 판매로 꺾였는지 적기(12/7)")
        for k in PROP_NUMKEYS:
            v = p.get(k)
            for s_ in (v if isinstance(v, list) else [v]):
                if isinstance(s_, str):
                    for n in nums_in(s_):
                        if not known(n, pool):
                            errs.append(f"숫자 출처 없음 {n:g} ← .{path}.{k}: {s_[:80]}")


VIEW_SECS = ("top", "ov", "c1", "c2", "c3", "c4", "c5", "c6", "c7")
VIEW_NOID = {"id", "link", "cards", "ours", "refs", "kind", "unit"}


def _view_checks(an, pool, errs, warns):
    """12/7 화면 정리 시제품(build_site --layout v2): analysis.view 의 결정 카드·섹션 결론 제목.
    글 안 숫자와 막대 숫자는 다른 글과 같은 기준(팩·조사·계산식)으로 대조한다. 기존 키는 건드리지 않는다."""
    vw = an.get("view")
    if not vw:
        return
    def leaves(o, p):
        if isinstance(o, dict):
            for k, v in o.items():
                if k in VIEW_NOID:
                    continue
                yield from leaves(v, f"{p}.{k}")
        elif isinstance(o, list):
            for i, v in enumerate(o):
                yield from leaves(v, f"{p}[{i}]")
        elif isinstance(o, (int, float)) and not isinstance(o, bool):
            yield p, o, [float(o)]
        elif isinstance(o, str):
            yield p, o, nums_in(o)
    for p, t, ns in leaves(vw, "view"):
        for n in ns:
            if not known(n, pool):
                errs.append(f"숫자 출처 없음 {n:g} ← {p}: {str(t)[:80]}")
    cards = vw.get("cards") or []
    ids = {c.get("id") for c in cards}
    if cards and not 3 <= len(cards) <= 4:
        errs.append(f"view.cards: 결정 카드는 3~4장(지금 {len(cards)}장)")
    for i, c in enumerate(cards):
        if not c.get("claim") or not c.get("tag"):
            errs.append(f"view.cards[{i}]: tag·claim(결론 한 줄) 필요")
        if len(c.get("chips") or []) > 2:
            errs.append(f"view.cards[{i}]: 핵심 숫자 칩은 2개까지")
        if c.get("link") not in VIEW_SECS:
            errs.append(f"view.cards[{i}]: link 는 {'·'.join(VIEW_SECS)} 중 하나(근거 섹션)")
        if not (c.get("ours") or c.get("refs")):
            warns.append(f"view.cards[{i}]: 사진(ours·refs)이 없다")
    for k, s in (vw.get("sections") or {}).items():
        if k not in VIEW_SECS:
            errs.append(f"view.sections.{k}: 섹션 id 는 {'·'.join(VIEW_SECS)} 중 하나")
        if not s.get("title_claim"):
            errs.append(f"view.sections.{k}: title_claim(결론 문장 제목) 필요")
        if len(s.get("lines") or []) > 2:
            errs.append(f"view.sections.{k}: 보이는 글은 2줄까지(나머지는 '자세히'에 그대로 있다)")
        for j, ln in enumerate([s.get("title_claim") or ""] + list(s.get("lines") or [])):
            if len(nums_in(ln)) >= 4:
                warns.append(f"view.sections.{k}: 문장에 숫자 {len(nums_in(ln))}개 — 3개 이상은 칩·막대로")
        for c in s.get("cards") or []:
            if c not in ids:
                errs.append(f"view.sections.{k}.cards: 없는 결정 카드 '{c}'")


LAYOUT_N = {"sales": 4, "dna": 3, "plan": 5}   # build_site RESTRUCT_JS 가 순서로 자리를 잡는다(agent/LAYOUT_FRAME.md)
LAYOUT_TR = re.compile(r"공용|큰 로고|작은 로고|여유 핏|넉넉한 핏|몸에 맞는 핏")
LAYOUT_TR_SOFT = re.compile(r"평직|기모|와플|자카드|쭈리")   # 한글 상품명 안에도 나오는 말 — 경고만(상품명은 '이름(품번)'으로 써도 된다)   # 라벨값은 RAW 영어 그대로(사용자 12/7)
LAYOUT_BAN = re.compile(r"(?<!니)다[.\s]*$")   # 문장 끝 '~다' 중 '~니다'가 아닌 것 = 반말


def load_layout(item, an):
    """layout 은 analysis 안(TR) 또는 analysis/layout/<STEM>.json(다른 페이지 — analysis 본문을 건드리지 않음)."""
    f = ROOT / f"analysis/layout/{item}.json"
    if not an.get("layout") and f.exists():
        an["layout"] = json.loads(f.read_text(encoding="utf-8"))
    return an


REASON_RE = re.compile(r"(때문에|라서|여서|해서|아서|어서|려서|져서|워서|와서|돼서|해져서|므로|으니|기에|이라|았고|었고|였고|만큼|인데|는데|은데|지만|면서)")
def reason_first(p, t, errs, warns, hard=True):
    """12/14 사용자: 헤드라인 = '어떠한 이유 때문에 이렇게 해야 한다' — 이유(근거)가 먼저, 결론(행동)이 뒤. '결론 — 이유' 금지."""
    t = str(t or "").strip()
    if not t:
        return
    out = errs if hard else warns
    if re.search(r"니다\s*[—–-]\s", t):
        out.append(f"{p}: '결론 — 이유' 순서 — 이유를 앞에, 결론을 뒤에(‘…라서/때문에 …합니다’): {t[:50]}")
    elif not REASON_RE.search(t):
        out.append(f"{p}: 이유가 없는 결론 — ‘[근거] 때문에/라서 [행동]합니다’ 한 문장으로: {t[:50]}")

def _layout_checks(an, errs, warns):
    """12/7 보고서 공통 틀: 섹션 = 헤드라인(결론 한 문장) → 설명(2~4문장, 마지막 = 그래서) → 포인트(0~5) → 그림·근거(코드가 붙임)."""
    L = an.get("layout")
    if not L:
        warns.append("layout 없음 — 공통 틀(agent/LAYOUT_FRAME.md)이 적용되지 않는다")
        return
    for part, n in LAYOUT_N.items():
        if part == "dna" and not ((an.get("directions") or {}).get("cross_checks")):
            n = 2   # 회의·사내 분석 대조가 없으면 dna ③ 자리는 비운다
        xs = L.get(part)
        if not isinstance(xs, list) or len(xs) != n:
            errs.append(f"layout.{part}: 섹션 {n}개여야 한다(지금 {len(xs) if isinstance(xs, list) else 0}개) — 자리가 순서로 정해져 있다")
            continue
        for i, x in enumerate(xs):
            p = f"layout.{part}[{i}]"
            head, desc, pts = str(x.get("head") or ""), str(x.get("desc") or ""), x.get("points") or []
            if not head:
                errs.append(f"{p}: head(결론 한 문장) 없음")
            elif len(head) > 100:
                warns.append(f"{p}.head {len(head)}자 — 100자 안으로(이유 → 결론 한 문장)")
            if head and (part == "plan" or (part == "dna" and i == 1)):
                reason_first(f"{p}.head", head, errs, warns)
            elif head:
                reason_first(f"{p}.head", head, errs, warns, hard=False)
            if not desc:
                errs.append(f"{p}: desc(설명) 없음")
            else:
                ss = [t for t in re.split(r"(?<=다\.)\s+", desc.strip()) if t]
                if not 2 <= len(ss) <= 4:
                    warns.append(f"{p}.desc 문장 {len(ss)}개 — 2~4문장(마지막 문장 = 그래서 무엇인가, 화면에서 굵게)")
            if len(pts) > 5:
                errs.append(f"{p}.points {len(pts)}개 — 5개까지")
            if part == "sales" and i == 3 and len(pts) < 3:
                warns.append(f"{p}: 가격·출고·컬러·소재 리뷰는 포인트 4개(가격:·출고:·컬러:·소재:)")
            if part == "plan" and i == 3 and len(pts) < 3:
                warns.append(f"{p}: 27F 가격·출고·컬러·소재 결정은 포인트 4개(가격:·출고:·컬러:·소재:)")
            for t in [head, desc, *map(str, pts)]:
                m = LAYOUT_TR.search(t)
                m2 = LAYOUT_TR_SOFT.search(t)
                if m2 and not m:
                    warns.append(f"{p}: '{m2.group()}' — 상품명(품번 앞)이 아니면 RAW 라벨값으로(Jacquard·Waffle·Brushed-Fleece 등)")
                if m:
                    errs.append(f"{p}: 라벨을 한글로 옮김 '{m.group()}' — RAW 라벨값 그대로(UNISEX·Big&Mega Logo·Semi Over 등)")
                for sent in re.split(r"(?<=\.)\s+", t):
                    if LAYOUT_BAN.search(sent.strip()):
                        errs.append(f"{p}: 반말 어미 — 존댓말로: …{sent.strip()[-30:]}")
                        break
                if re.search(r"\d장", t):
                    errs.append(f"{p}: '숫자+장' — 단위는 pcs")

def _category_checks(an, errs, warns):
    """12/8 사용자: STRATEGY 1 Category = 상품 구성 전략(잘 팔린 칸 확대 · 덜 팔린 칸은 고쳐서 확대 · 점진적 발주 확대). 물량은 결과로 뒤에."""
    C = (an.get("layout") or {}).get("category")
    if not C:
        warns.append("layout.category 없음 — Category 헤드라인이 물량 자동 문장으로 나온다(agent/CATEGORY_STRATEGY.md)")
        return
    head, desc = str(C.get("head") or ""), str(C.get("desc") or "")
    if not head:
        errs.append("layout.category.head 없음")
    elif len(head) > 110:
        errs.append(f"layout.category.head {len(head)}자 — 110자 안(이유 → 구성 전략 한 문장)")
    reason_first("layout.category.head", head, errs, warns)
    reason_first("plan_top.headline", (an.get("plan_top") or {}).get("headline"), errs, warns)
    reason_first("headline", an.get("headline"), errs, warns)
    for _ls, _x in (((an.get("layout") or {}).get("ui") or {}).get("v47") or {}).get("life", {}).items() if isinstance((((an.get("layout") or {}).get("ui") or {}).get("v47") or {}).get("life"), dict) else []:
        if isinstance(_x, dict) and _x.get("head"):
            reason_first(f"layout.ui.v47.life.{_ls}.head", _x["head"], errs, warns)
    if re.search(r"pcs|물량|입고", head):
        errs.append("layout.category.head: 물량·입고로 시작하지 않는다 — 상품 구성 전략(어느 칸을 키우고 어느 칸을 고치나)")
    ss = [t for t in re.split(r"(?<=다\.)\s+", desc.strip()) if t]
    if not 2 <= len(ss) <= 4:
        errs.append(f"layout.category.desc 문장 {len(ss)}개 — 2~4문장(마지막 = 그래서, 굵게)")
    G, F = C.get("grow") or [], C.get("fix") or []
    if not 1 <= len(G) <= 3:
        errs.append(f"layout.category.grow {len(G)}개 — 잘 팔린 칸 1~3개")
    if not 1 <= len(F) <= 3:
        errs.append(f"layout.category.fix {len(F)}개 — 덜 팔린 칸 1~3개(빼기만 하지 말고 고쳐서 다시 키울 길)")
    for i, x in enumerate(G):
        for k in ("cell", "fact", "how"):
            if not str(x.get(k) or "").strip():
                errs.append(f"layout.category.grow[{i}].{k} 없음")
    for i, x in enumerate(F):
        for k in ("cell", "fact", "fix", "then"):
            if not str(x.get(k) or "").strip():
                errs.append(f"layout.category.fix[{i}].{k} 없음")
    if not str(C.get("path") or "").strip():
        errs.append("layout.category.path 없음 — 성장 경로(판매율을 올린 뒤 어느 칸부터 발주를 늘리나)")
    texts = [head, desc, str(C.get("path") or "")] + [str(v) for x in G + F for v in x.values()]
    for t in texts:
        m = LAYOUT_TR.search(t)
        if m:
            errs.append(f"layout.category: 라벨을 한글로 옮김 '{m.group()}' — RAW 라벨값 그대로")
        for sent in re.split(r"(?<=\.)\s+", t):
            if LAYOUT_BAN.search(sent.strip()):
                errs.append(f"layout.category: 반말 어미 — 존댓말로: …{sent.strip()[-30:]}")
                break
        if re.search(r"\d장", t):
            errs.append("layout.category: '숫자+장' — 단위는 pcs")


def validate(item):
    pack = json.loads((ROOT / f"packs/{item}.json").read_text(encoding="utf-8"))
    web_txt = (ROOT / f"research/{item}_web.md").read_text(encoding="utf-8") if (ROOT / f"research/{item}_web.md").exists() else ""
    an = load_layout(item, json.loads((ROOT / f"analysis/{item}.json").read_text(encoding="utf-8")))
    errs, warns = [], []
    # R18 분량 문턱(사용자 지적 12/3 '절약형 페이지가 빈약'): core 모드 게시 금지 · full 섹션 필수 · 분석 글 양 기준
    FULL_KEYS = ("summary", "situation", "insights", "directions", "strategy", "labels", "plan_check", "market", "sns", "voc", "news", "gaps")
    if an.get("mode") == "core":
        errs.append("분량: core 모드는 게시하지 않는다 — full 방식으로 situation·insights·directions·strategy 등을 쓴다(R18)")
    miss = [k for k in FULL_KEYS if not an.get(k)]
    if miss:
        errs.append(f"분량: 빠진 섹션 {', '.join(miss)} — 기존 페이지(TS 등)와 같은 섹션을 모두 쓴다(R18)")
    _sz = len(json.dumps(an, ensure_ascii=False))
    if _sz < 90000:
        errs.append(f"분량: 분석 글 {_sz:,}자 — 기존 full 페이지(TS 13.9만·TS_28S 13.4만 자)의 2/3(9만 자) 이상이어야 한다(R18)")
    try:   # R19 품질 검사(VOC 행동형 · 상품명+품번 · 인용 사진 모양 · 인스타 창 · 사진 확인표)
        import check_quality as _cq
        _e, _w = _cq.quality(item, an, pack)
        errs += _e; warns += _w
    except ImportError:
        sys.path.insert(0, str(ROOT / "scripts")); import check_quality as _cq
        _e, _w = _cq.quality(item, an, pack); errs += _e; warns += _w
    core = an.get("mode") == "core"   # core 모드: summary·situation·directions·strategy·insights·gaps·labels·plan_check·market·sns·voc·common_axes·kpis·sales·cross_checks 는 쓰지 않는다(RULES_DIGEST §4)
    if core:   # 코드가 pack 에서 아는 plan_top 필드(모델 수·기준·이동)는 build_site.core_fill 이 채운 뒤 같은 검사를 한다
        import importlib.util as _ilc
        _spc = _ilc.spec_from_file_location("bs_core", ROOT / "scripts" / "build_site.py"); _bsc = _ilc.module_from_spec(_spc); _spc.loader.exec_module(_bsc)
        an = _bsc.core_fill(pack, an)

    if core:
        for k in ("item", "plan_top", "next_plan", "decisions", "verdict", "bridge"):
            if k not in an:
                errs.append(f"필수 키 없음: {k}")
    else:
        for k in ("item", "headline", "summary", "kpis", "sales", "labels", "plan_check", "market", "sns", "voc", "gaps", "next_plan", "decisions"):
            if k not in an:
                errs.append(f"필수 키 없음: {k}")
    for name, lo, hi in ((("next_plan", 4, 8), ("decisions", 3, 5)) if core else (("summary", 3, 5), ("kpis", 4, 6), ("gaps", 3, 7), ("next_plan", 4, 8), ("decisions", 3, 5))):
        n = len(an.get(name) or [])
        if not lo <= n <= hi:
            warns.append(f"{name} 개수 {n} (권장 {lo}~{hi})")
    INS_TYPE = {"숨은 승자", "숨은 위험", "시장 공백", "자료 간 충돌", "지역 차이", "시점", "가격", "조합"}
    for p, k, v in walk_enums(an):
        if k == "type" and (p.startswith(".insights[") or p.startswith(".plan_top.insights_top[")):
            if v not in INS_TYPE:
                errs.append(f"{p}: '{v}' 허용값 아님 {sorted(INS_TYPE)}")
            continue
        if k == "type" and p.startswith(".proposals["):   # 12/7 차기 시즌 제안 유형(new_color|market_add|upgrade) — 아래 proposals 검사가 본다
            continue
        if k == "action" and p.startswith(".voc."):   # R19 VOC 행동형: 개선|강화 (check_quality 가 검사)
            continue
        if v not in ENUM[k]:
            errs.append(f"{p}: '{v}' 허용값 아님 {sorted(ENUM[k])}")

    # derived
    derived_vals = set()
    _derived_unknown = []
    for d in an.get("derived") or []:
        try:
            got = safe_eval(d.get("expr", ""))
            derived_vals.add(float(got))
            derived_vals.add(float(d.get("value")))
            if abs(got - float(d.get("value"))) > max(0.051, abs(got) * 0.005):
                errs.append(f"derived '{d.get('name')}': {d.get('expr')} = {got:.3f} ≠ {d.get('value')}")
            for n in nums_in(d.get("expr", "")):
                if not known(n, PACK_NUMS[item] | WEB_NUMS[item]):
                    _derived_unknown.append((d.get('name'), n))   # 12/6: 계산식(alloc) 값이면 아래에서 빼고 경고
        except Exception as e:  # noqa: BLE001
            errs.append(f"derived '{d.get('name')}' 계산 실패: {e}")

    alloc_vals = set()   # 3-W: scale.py --alloc 결과(칸·라이프스타일·지역·전체 물량, 27S 대비 %)도 숫자 출처
    # 12/7 ACC v2: acc_v2 가 붙은 페이지는 물량 기준이 acc_v2.alloc(기간 판매 + 리드타임 목표 재고 − 이어지는 품번 재고, 비교 = 판매 시즌 실제 입고).
    #   기존 이니셜 기준(scale.py --alloc) 대조는 이 페이지에서만 끈다. 다른 페이지는 그대로.
    V2PA = None
    if ((((pack.get("internal") or {}).get("scale") or {}).get("category") or {}).get("acc_v2") or {}).get("alloc") and (an.get("plan_top") or {}).get("cells"):
        try:
            import importlib.util as _ilv
            _spv = _ilv.spec_from_file_location("bs_v2", ROOT / "scripts" / "build_site.py"); _bsv = _ilv.module_from_spec(_spv); _spv.loader.exec_module(_bsv)
            V2PA = _bsv.plan_alloc_v2(pack, an, item)
        except Exception as _e:  # noqa: BLE001
            errs.append(f"acc_v2 물량 계산 실패: {_e}")
    if V2PA:
        _A2 = V2PA["v2"]
        _pk_tot = ((((pack["internal"]["scale"]["category"]["acc_v2"]).get("alloc")) or {}).get("total")) or {}
        if any(abs((_pk_tot.get(k) or 0) - (_A2["total"].get(k) or 0)) > 1 for k in ("KOR", "CHN", "SEA", "total")):
            errs.append(f"팩 acc_v2.alloc 합계 {_pk_tot} ≠ 지금 plan_top.cells 로 다시 계산한 값 {_A2['total']} — python -X utf8 scripts/scale.py --alloc-v2 {item} --save 후 다시")
        def _accv(o):
            if isinstance(o, dict):
                for vv in o.values():
                    _accv(vv)
            elif isinstance(o, list):
                for vv in o:
                    _accv(vv)
            elif isinstance(o, (int, float)) and not isinstance(o, bool):
                alloc_vals.add(float(o))
        _accv(_A2); _accv(V2PA.get("dec")); _accv(V2PA.get("life"))
        for _lv, _o in (V2PA.get("life") or {}).items():
            if _lv.startswith("_"):
                continue
            alloc_vals.add(float((_o.get("KOR") or 0) + (_o.get("CHN") or 0)))
            alloc_vals.add(float((_o.get("KOR") or 0) + (_o.get("CHN") or 0) + (_o.get("SEA") or 0)))
            for _cr in (_o.get("cells") or {}).values():
                alloc_vals.add(float((_cr.get("KOR") or 0) + (_cr.get("CHN") or 0)))
                alloc_vals.add(float((_cr.get("KOR") or 0) + (_cr.get("CHN") or 0) + (_cr.get("SEA") or 0)))
        for _k in ("KOR", "CHN", "SEA", "total"):
            alloc_vals.add(float(abs((_A2["total"].get(_k) or 0) - ((_A2.get("stor_cy") or {}).get(_k) or 0))))
        alloc_vals.add(float((_A2["total"].get("KOR") or 0) + (_A2["total"].get("CHN") or 0)))
        alloc_vals.add(float(((_A2.get("stor_cy") or {}).get("KOR") or 0) + ((_A2.get("stor_cy") or {}).get("CHN") or 0)))
        for _it in V2PA.get("issues") or []:
            errs.append(f"결정 {_it['decision']} '{_it['option']}' effect 의 물량 — acc_v2 계산값 {_it['key']} {_it['calc_total']:,.0f}pcs 와 다름: {_it['effect'][:80]}")
    try:
        if V2PA:
            raise StopIteration   # v2 페이지: 기존 이니셜 기준 alloc 숫자는 출처로 쓰지 않음
        import importlib.util as _ilu0
        _sp0 = _ilu0.spec_from_file_location("scale_mod0", ROOT / "scripts" / "scale.py"); _sm0 = _ilu0.module_from_spec(_sp0); _sp0.loader.exec_module(_sm0)
        _pt0 = an.get("plan_top") or {}; _LS0 = _pt0.get("lifestyles") or []
        if _pt0.get("cells") and ((pack.get("internal") or {}).get("scale")):
            _a0 = _sm0.alloc(pack["internal"]["scale"], {x.get("value"): x.get("models_to") or 0 for x in _LS0},
                             {x.get("value"): {r: ((x.get("regions") or {}).get(r) or {}).get("models_to") for r in ("KOR", "CHN")} for x in _LS0}, _pt0["cells"])
            def _acc0(o):
                if isinstance(o, dict):
                    for vv in o.values():
                        _acc0(vv)
                elif isinstance(o, list):
                    for vv in o:
                        _acc0(vv)
                elif isinstance(o, (int, float)) and not isinstance(o, bool):
                    alloc_vals.add(float(o))
            _acc0(_a0)
            for _o in _a0.values():
                if isinstance(_o, dict):
                    k_, c_ = _o.get("KOR"), _o.get("CHN")
                    if isinstance(k_, (int, float)) and isinstance(c_, (int, float)):
                        alloc_vals.add(float(k_ + c_))
                    for _cr in (_o.get("cells") or {}).values():
                        alloc_vals.add(float((_cr.get("KOR") or 0) + (_cr.get("CHN") or 0)))
    except StopIteration:
        pass
    except Exception as _e0:  # noqa: BLE001
        warns.append(f"alloc 숫자 목록 실패: {_e0}")
    pool = PACK_NUMS[item] | WEB_NUMS[item] | derived_vals | alloc_vals
    # 문장 속 숫자
    for p, t in walk_texts(an):
        for n in nums_in(t):
            if not known(n, pool):
                errs.append(f"숫자 출처 없음 {n:g} ← {p}: {t[:80]}")
    _proposal_checks(an, pack, pool, errs, warns)
    _view_checks(an, pool, errs, warns)
    _layout_checks(an, errs, warns)
    _category_checks(an, errs, warns)
    try:   # 12/8 본문 전체 한글 라벨(1:1 라벨은 오류, 뜻이 여럿인 말은 경고)
        sys.path.insert(0, str(ROOT / "scripts")); import ko_label_check as _KO
        _soft = re.compile(r"기모|스트레치|플리스|애슬레[져저]|넉넉한|여유|루즈|쭈리")
        _h = _KO.hits(an, pack, item)
        _hard = [x for x in _h if not _soft.search(x[1])]
        if _hard:
            errs.append(f"본문 한글 라벨 {len(_hard)}곳 — RAW 값으로(scripts/ko_label_raw.py): " + " · ".join(f"{p_}:{w_}" for p_, w_, _ in _hard[:4]))
        if len(_h) > len(_hard):
            warns.append(f"뜻이 여럿인 한글 소재·핏 말 {len(_h) - len(_hard)}곳 — 라벨값이면 RAW로(기모·스트레치·플리스 등)")
    except ImportError:
        pass
    # 12/7 사용자: "HD 보니깐 또 있다. 적용한다." — 본문 전체 반말 끝(~한다·~이다)·'숫자장' 금지(고치기: scripts/polite_fix.py)
    try:
        import polite_fix as _PF
        import label_raw_fix as _LRF
        _bm = [p for p, s in _LRF.walk(an) if not _PF.skip(p, s) and _PF.fix_text(s)[1]]
        if _bm:
            errs.append(f"반말 끝·'장' 단위 {len(_bm)}곳 — 존댓말(~합니다·~입니다)·pcs로: {', '.join(_bm[:3])} (python -X utf8 scripts/polite_fix.py <STEM>)")
    except ImportError:
        pass

    if core:   # parts.strategy 는 문장 목록이라 위 검사(키 이름 기준)에 걸리지 않는다 — core 에서는 따로 본다
        for k_, q_ in (an.get("parts") or {}).items():
            for j_, t_ in enumerate((q_ or {}).get("strategy") or []):
                for n in nums_in(t_):
                    if not known(n, pool):
                        errs.append(f"숫자 출처 없음 {n:g} ← parts.{k_}.strategy[{j_}]: {t_[:80]}")
    # 근거
    web_ids = set(re.findall(r"^\s*-?\s*\[(\d+)\]", web_txt, re.M)) | set(re.findall(r"\n\[(\d+)\]", web_txt))
    n_ev = 0
    for p, e in walk_evidence(an):
        n_ev += 1
        src, ref, val = e.get("src"), str(e.get("ref", "")), e.get("value")
        if src == "web":
            ids = re.findall(r"\[(\d+)\]", ref)
            if not ids:
                errs.append(f"{p}: web 근거는 [n] 형식")
            for i in ids:
                if i not in web_ids:
                    errs.append(f"{p}: 웹 출처 [{i}] 없음")
            for n in nums_in(val or ""):
                if not known(n, WEB_NUMS[item]):
                    warns.append(f"{p}: web 근거 숫자 {n:g} 조사 파일에 없음")
        elif src == "pack":
            if ref.startswith("md:"):
                for n in nums_in(val or ""):
                    if not known(n, PACK_NUMS[item]):
                        errs.append(f"{p}: md 근거 숫자 {n:g} pack에 없음")
                continue
            ok, actual = resolve(pack, ref)
            if not ok:
                errs.append(f"{p}: pack 경로 못 찾음 '{ref}'")
            elif not match_value(val, actual):
                errs.append(f"{p}: 값 불일치 '{ref}' 적은 값 {val} / 실제 {json.dumps(actual, ensure_ascii=False)[:80]}")
        else:
            errs.append(f"{p}: src는 pack|web")
    # 근거 없는 주장
    for sect in (() if core else ("summary", "gaps", "next_plan", "labels")):   # core: 근거는 있는 것만 검사(plan_top.category 는 3개 이상 — 아래)
        for i, x in enumerate(an.get(sect) or []):
            if not x.get("evidence"):
                errs.append(f"{sect}[{i}] 근거(evidence) 없음")

    # 품번
    parts = {s["part_cd"] for s in pack["internal"]["styles"]["cy_all"]} | {s["part_cd"] for s in pack["internal"]["styles"]["ny_all"]}
    ny_parts = {s["part_cd"] for s in pack["internal"]["styles"]["ny_all"]}
    def chk_parts(lst, path, only_ny=False):
        for pc in lst or []:
            if pc not in (ny_parts if only_ny else parts):
                errs.append(f"{path}: 품번 {pc} {'27F RAW에' if only_ny else 'pack에'} 없음")
    for i, x in enumerate(an.get("sales", {}).get("drivers", []) + an.get("sales", {}).get("drags", [])):
        chk_parts(x.get("styles"), f"sales.drivers/drags[{i}]")
    for sect in ("gaps", "next_plan"):
        for i, x in enumerate(an.get(sect) or []):
            chk_parts(x.get("styles_27f"), f"{sect}[{i}]", only_ny=True)
    # 모델 수 합
    ny_total = len(ny_parts)
    reco = [x.get("models_reco") for x in an.get("next_plan") or [] if isinstance(x.get("models_reco"), (int, float))]
    if reco and sum(reco) > ny_total * 1.3:
        warns.append(f"권고 모델 수 합 {sum(reco)} > 27F RAW {ny_total}×1.3 — 규모 확인")
    vd = an.get("verdict") or {}
    for k in ("do", "because", "watch"):
        if not vd.get(k):
            errs.append(f"verdict.{k} 없음 — 결론(무엇을 한다)·근거·주의 세 줄 필수")
    if len(vd.get("do") or "") > 60:
        warns.append(f"verdict.do {len(vd['do'])}자 — 한 문장 50자 안팎")
    pack_txt = json.dumps(pack, ensure_ascii=False)
    sit = an.get("situation") or {}
    pts = sit.get("points") or []
    dr = an.get("directions") or {}
    items = dr.get("items") or []
    pids = {x.get("id") for x in an.get("next_plan") or []}
    stg = an.get("strategy") or {}
    wy = sit.get("why") or []
    if not core:
        # 1막 현재 상황 · 2막 방향성
        pack_txt = json.dumps(pack, ensure_ascii=False)
        SRC = ["자사 판매", "지역", "라벨", "한국 시장", "중국 시장", "경쟁사", "SNS", "RED", "VOC"]   # 12/18 RED(샤오훙수) 추가
        sit = an.get("situation") or {}
        if not sit.get("headline"):
            errs.append("situation.headline 없음 — 화면 맨 위 '현재 상황' 제목")
        pts = sit.get("points") or []
        have = {p.get("source") for p in pts}
        for need in ("자사 판매", "한국 시장", "경쟁사", "SNS"):
            if need not in have:
                errs.append(f"situation.points 에 '{need}' 진단 없음")
        for i, p in enumerate(pts):
            tag = f"situation.points[{i}]({p.get('source')})"
            if p.get("source") not in SRC:
                errs.append(f"{tag}: source 는 {SRC} 중 하나")
            for k in ("title", "text"):
                if not p.get(k):
                    errs.append(f"{tag}: {k} 없음")
            if len(p.get("evidence") or []) < 2:
                errs.append(f"{tag}: 근거 2개 이상 필요")
            nums = p.get("numbers") or []
            if not 2 <= len(nums) <= 4:
                errs.append(f"{tag}: numbers 2~4개 필요(현재 {len(nums)})")
            for n in nums:
                if not n.get("label") or not n.get("value"):
                    errs.append(f"{tag}: numbers 항목에 label·value 필요")
            if p.get("source") in ("한국 시장", "경쟁사", "SNS"):
                imgs = p.get("images") or []
                _nmi = len(pack.get("market_items") or {})
                _ineed = (0 if _nmi < 3 else 3) if _nmi < MKT_SCARCE else 3   # 12/6: 시장 상품이 거의 없는 아이템(RS_28S 1개)은 있는 만큼
                if len(imgs) < _ineed:
                    errs.append(f"{tag}: 사진 {_ineed}장 이상 필요(현재 {len(imgs)})")
            for im in p.get("images") or []:
                if not im.get("img") or im["img"] not in pack_txt:
                    errs.append(f"{tag}: 이미지 주소가 pack에 없음 — {str(im.get('img'))[:60]}")
            if p.get("source") == "경쟁사":
                srcs = {e.get("src") for e in p.get("evidence") or []}
                if not {"pack", "web"} <= srcs:
                    errs.append(f"{tag}: 경쟁사 진단은 pack 근거와 web 근거가 모두 필요")
        dr = an.get("directions") or {}
        if not dr.get("headline"):
            errs.append("directions.headline 없음")
        if not sit.get("so_what"):
            errs.append("situation.so_what 없음 — 상황이 다음 시즌에 뜻하는 것 한 문장")
        lg = dr.get("logic") or []
        if not 3 <= len(lg) <= 4:
            errs.append(f"directions.logic 3~4줄 필요(현재 {len(lg)}) — 방향 헤드라인의 근거")
        for i, x in enumerate(lg):
            if x.get("source") not in SRC + ["전략·회의"] or not x.get("text") or not x.get("evidence"):
                errs.append(f"directions.logic[{i}]: source·text·evidence 필요")
        if len({x.get("source") for x in lg}) < 3:
            errs.append("directions.logic: 서로 다른 출처 3개 이상 필요")
        if not {x.get("source") for x in lg} & {"한국 시장", "중국 시장", "경쟁사", "SNS"}:
            errs.append("directions.logic: 외부 출처(한국 시장·중국 시장·경쟁사·SNS) 1개 이상 필요")
        if not dr.get("giveup"):
            errs.append("directions.giveup 없음 — 이 방향을 택해서 하지 않는 것")
        items = dr.get("items") or []
        if not 4 <= len(items) <= 6:
            errs.append(f"directions.items 4~6개 필요(현재 {len(items)})")
        SUP = ["자사 판매", "한국 시장", "경쟁사", "SNS", "VOC", "전략·회의"]
        SIGN = {"같은 방향", "반대", "엇갈림", "자료 없음"}
        pids = {x.get("id") for x in an.get("next_plan") or []}
        for i, d in enumerate(items):
            tag = f"directions.items[{i}]"
            if d.get("move") not in {"늘린다", "줄인다", "새로 넣는다", "지킨다", "나눈다"}:
                errs.append(f"{tag}: move 값 오류 — {d.get('move')}")
            for k in ("title", "text"):
                if not d.get(k):
                    errs.append(f"{tag}: {k} 없음")
            sup = d.get("support") or {}
            same = 0
            for k in SUP:
                v = sup.get(k)
                if not v:
                    errs.append(f"{tag}: support['{k}'] 없음(자료가 없으면 sign='자료 없음')")
                    continue
                if v.get("sign") not in SIGN:
                    errs.append(f"{tag}: support['{k}'].sign 은 {sorted(SIGN)} 중 하나")
                if v.get("sign") != "자료 없음" and (not v.get("text") or not v.get("evidence")):
                    errs.append(f"{tag}: support['{k}'] 에 text·evidence 필요")
                same += v.get("sign") == "같은 방향"
            if same < 2:
                warns.append(f"{tag}: '같은 방향' 출처가 {same}개 — 2개 이상이어야 방향으로 올린다(사내만이면 text에 밝힐 것)")
            for pid in d.get("plan_ids") or []:
                if pid not in pids:
                    errs.append(f"{tag}: plan_ids {pid} 없음")
            for im in d.get("images") or []:
                if not im.get("img") or im["img"] not in pack_txt:
                    errs.append(f"{tag}: 이미지 주소가 pack에 없음 — {str(im.get('img'))[:60]}")
        # AI 판단 · 전략
        ins = an.get("insights") or []
        if not 5 <= len(ins) <= 8:
            errs.append(f"insights 5~8개 필요(현재 {len(ins)})")
        for i, x in enumerate(ins):
            tag = f"insights[{i}]"
            for k in ("title", "observe", "interpret", "counter", "conclusion"):
                if not x.get(k):
                    errs.append(f"{tag}: {k} 없음")
            if x.get("confidence") not in {"높음", "중간", "낮음"}:
                errs.append(f"{tag}: confidence 는 높음|중간|낮음")
            if len(set(x.get("sources") or [])) < 2:
                errs.append(f"{tag}: 출처(sources) 2개 이상 필요 — 한 자료만 읽은 것은 인사이트가 아님")
            if len(x.get("evidence") or []) < 3:
                errs.append(f"{tag}: 근거 3개 이상 필요")
            chk_parts(x.get("styles"), tag)
            for im in x.get("images") or []:
                if not im.get("img") or im["img"] not in pack_txt:
                    errs.append(f"{tag}: 이미지 주소가 pack에 없음")
        stg = an.get("strategy") or {}
        pf = stg.get("portfolio") or []
        if not pf:
            errs.append("strategy.portfolio 없음")
        else:
            seen_pf, add_names = {}, []
            for i, x in enumerate(pf):
                if x.get("role") not in {"핵심", "성장", "시험", "정리"}:
                    errs.append(f"strategy.portfolio[{i}]: role 오류 — {x.get('role')}")
                if not x.get("name") or not x.get("why"):
                    errs.append(f"strategy.portfolio[{i}]: name·why 필요")
                chk_parts(x.get("styles"), f"strategy.portfolio[{i}]", only_ny=True)
                for pc in x.get("styles") or []:
                    if pc in seen_pf:
                        errs.append(f"strategy.portfolio: {pc} 가 묶음 [{seen_pf[pc]}]·[{i}]에 중복")
                    seen_pf[pc] = i
                add_names += x.get("add_names") or []
            miss = sorted(ny_parts - set(seen_pf))
            if miss:
                errs.append(f"strategy.portfolio: 역할이 없는 품번 {len(miss)}개 — {', '.join(miss[:8])}{' …' if len(miss) > 8 else ''}")
            br_adds = [a.get("name") for st in (an.get("bridge") or {}).get("steps") or [] for a in st.get("add") or []]
            if sorted(add_names) != sorted(br_adds):
                errs.append(f"strategy.portfolio add_names {sorted(add_names)} ≠ bridge 신규 {sorted(br_adds)}")
            rm_all = {pc for st in (an.get("bridge") or {}).get("steps") or [] for pc in st.get("remove") or []}
            for i, x in enumerate(pf):
                if x.get("role") in ("핵심", "성장") and set(x.get("styles") or []) & rm_all:
                    warns.append(f"strategy.portfolio[{i}]({x.get('role')}·{x.get('name')}): 빼는 품번 포함 — {sorted(set(x['styles']) & rm_all)[:4]}")
        for k in ("korea", "china"):
            v = (stg.get("region") or {}).get(k) or {}
            if not v.get("text") or len(v.get("do") or []) < 3 or not v.get("evidence"):
                errs.append(f"strategy.region.{k}: text · do 3개 · evidence 필요")
        for k in ("price", "timing", "color_material"):
            v = stg.get(k) or {}
            if not v.get("text") or not v.get("evidence"):
                errs.append(f"strategy.{k}: text · evidence 필요")
        if len((stg.get("price") or {}).get("bands") or []) < 3:
            errs.append("strategy.price.bands 3개 이상 필요")
        sc = stg.get("scenarios") or []
        if {x.get("name") for x in sc} != {"보수안", "권고안", "공격안"}:
            errs.append("strategy.scenarios 는 보수안·권고안·공격안 세 가지")
        for x in sc:
            if x.get("name") == "권고안" and x.get("models") != (an.get("bridge") or {}).get("end"):
                errs.append(f"strategy.scenarios 권고안 모델 수 {x.get('models')} ≠ bridge.end {(an.get('bridge') or {}).get('end')}")
        # 7차-2: 사실마다 이유와 근거
        wy = sit.get("why") or []
        if not 2 <= len(wy) <= 3:
            errs.append(f"situation.why 2~3개 필요(현재 {len(wy)}) — '지금' 줄의 사실마다 이유와 근거(3-F ⑨)")
        for i, w in enumerate(wy):
            for k in ("fact", "reason"):
                if not w.get(k):
                    errs.append(f"situation.why[{i}].{k} 없음")
            bs = w.get("basis") or []
            if not 2 <= len(bs) <= 3:
                errs.append(f"situation.why[{i}].basis 2~3줄 필요(현재 {len(bs)})")
            for j, b in enumerate(bs):   # 12/7: 출처 이름만('자사 판매'·'경쟁사') 적어 화면 WHY 가 비던 것
                b = str(b).strip()
                if len(b) < 20 or (not re.search(r"\d", b) and len(b) < 40):   # 숫자 없는 근거는 40자 이상 문장(전략·회의 인용)만
                    errs.append(f"situation.why[{i}].basis[{j}] 는 숫자와 비교 기준이 든 근거 문장이어야 함(출처 이름만 금지): '{b[:30]}'")
            evs = w.get("evidence") or []
            if len(evs) < 3:
                errs.append(f"situation.why[{i}] 근거 3개 이상 필요(현재 {len(evs)})")
            if not any(e.get("src") == "web" or re.match(r"^(market|sns|voc_chn|common_axes|dna|china_weekly)", str(e.get("ref", ""))) for e in evs):
                errs.append(f"situation.why[{i}]: 사내 판매 밖 근거(기사·무신사·경쟁사·인스타·VOC·회의) 1개 이상 필요")
            if w.get("fact") and w.get("reason") and w["reason"].strip() == w["fact"].strip():
                errs.append(f"situation.why[{i}]: reason 이 fact 를 반복함")
        for i, p in enumerate(pts):
            if not p.get("why"):
                errs.append(f"situation.points[{i}]({p.get('source')}).why 없음 — 이 결론이 왜 그런지 한 문장(3-F ⑨)")
    # 8차: DNA · 라인별 전략 · 원인 3단계 · 모호한 말
    for i, p in enumerate(sit.get("points") or []):
        tn = len(nums_in(p.get("title", "")))
        if tn > 1 or re.match(r"^\s*[-+]?\d", p.get("title", "")):
            errs.append(f"situation.points[{i}].title: 카드 제목에 숫자가 많거나 숫자로 시작 — 해석을 제목으로(3-H ④): {p.get('title','')[:40]}")
        if len(nums_in(p.get("text", ""))) > 8:
            errs.append(f"situation.points[{i}].text: 숫자 {len(nums_in(p.get('text','')))}개 — 표에 있는 숫자를 옮기지 말고 분석을(3-H ④, 8개 이하)")
        # 12/8 사용자: "PART 1 자사 판매·지역 설명이 너무 짧다" — 카드 최소 분량(트레이닝 수준, agent/SITUATION_EXPAND.md)
        # 12/8 R43 교정 지시: 200자·90자 하한은 '검토 신호' — 오류가 아니라 경고. 짧으면 비교 기준·대표 품번·행동이 빠졌는지 보고, 충분한 문단을 글자 수 때문에 늘리지 않는다.
        _sn = lambda t: len(re.findall(r"(?:다|\))\.(?=\s|$)|다(?=\s*$)", str(t or "").strip()))
        _t, _w = str(p.get("text") or ""), str(p.get("why") or "")
        if _sn(_t) < 3 or len(_t) < 200:
            warns.append(f"situation.points[{i}]({p.get('source')}).text 짧음(검토 신호) — {_sn(_t)}문장·{len(_t)}자, 3문장 이상·200자 이상(사실→비교 기준→대표 모델(품번)→27F에 하는 일)")
        if _sn(_w) < 2 or len(_w) < 90:
            warns.append(f"situation.points[{i}]({p.get('source')}).why 짧음(검토 신호) — {_sn(_w)}문장·{len(_w)}자, 2문장 이상·90자 이상(이유 + 받쳐 주는 근거·반대 사례)")
    for path_, txt_ in _walk_top if False else []:
        pass
    SKIP_D = {"evidence", "derived", "glossary", "ref", "img", "url", "products", "styles", "styles_27f", "remove", "modify", "value", "label",
              "refs", "kpis", "numbers", "news", "market", "sales", "labels", "plan_check", "common_axes", "voc", "sns", "gaps", "data_gaps", "summary", "bridge", "timing"}
    def _dense(o, path=""):
        if isinstance(o, dict):
            for k, v in o.items():
                if k not in SKIP_D:
                    _dense(v, f"{path}.{k}")
        elif isinstance(o, list):
            for i, v in enumerate(o):
                _dense(v, f"{path}[{i}]")
        elif isinstance(o, str):
            n_ = len(nums_in(o))
            if n_ > 8:
                errs.append(f"{path}: 숫자 과다 {n_}개 — 주장을 받치는 숫자만 남기고 나머지는 표·근거로(3-H ④, 8개 이하)")
    _dense(an)
    # 10차: 문장에 나온 상품은 카드로 — MLB 품번은 products/styles 에, 경쟁 브랜드는 images 에
    CODE_ = re.compile(r"(?<![A-Za-z0-9])\d[A-Z]{3,4}[A-Z0-9]{4,6}(?![A-Za-z0-9])")
    allc_ = {x["part_cd"] for x in pack["internal"]["styles"]["cy_all"]} | {x["part_cd"] for x in pack["internal"]["styles"]["ny_all"]}
    brands_ = {b.get("brand") for b in pack["market"]["competitors"].get("brands") or []} | {b.get("brand") for b in pack["market"]["musinsa"].get("brands") or []}
    brands_ = {b for b in brands_ if b and len(b) >= 3 and b not in ("MLB",)}
    def _txt(o):
        out = []
        def w(x):
            if isinstance(x, dict):
                for k, v in x.items():
                    if k not in ("evidence", "products", "styles", "styles_27f", "images", "refs", "img", "url", "derived"):
                        w(v)
            elif isinstance(x, list):
                for v in x:
                    w(v)
            elif isinstance(x, str):
                out.append(x)
        w(o)
        return " ".join(out)
    for gname, lst, key in (("situation.points", sit.get("points") or [], "products"), ("insights", an.get("insights") or [], "styles"),
                            ("directions.items", items, "products"), ("strategy.lines", (an.get("strategy") or {}).get("lines") or [], "products")):
        for i, o in enumerate(lst):
            t_ = _txt(o)
            have_ = set(o.get("products") or []) | set(o.get("styles") or []) | set(o.get("styles_27f") or [])
            miss_ = sorted({c for c in CODE_.findall(t_) if c in allc_} - have_)
            if miss_:
                errs.append(f"{gname}[{i}]: 문장에 나온 MLB 품번 {miss_[:5]} 이 {key} 에 없음 — 스타일 카드로 보이게(사용자 지적)")
            bm_ = sorted(b for b in brands_ if b in t_)
            if bm_ and gname != "strategy.lines" and not (o.get("images") or o.get("refs")):
                errs.append(f"{gname}[{i}]: 경쟁사 {bm_[:3]} 를 말하는데 경쟁사 사진(images, pack 무신사·카탈로그 상품 이미지·링크·이름)이 없음")
    # 11차: 시장 상품 인용(cites) · 27F 결정의 근거 고리(trace) · 새 모델의 기준 상품(ref_market)
    mi_ = pack.get("market_items") or {}
    if mi_:
        MKT_WORDS = re.compile(r"무신사|경쟁사|인스타|SNS|브랜드|FILA|아디다스|adidas|살로몬|lululemon|Nike|노스페이스|코오롱|디스커버리")
        def _cites(o, path, need):
            cs = o.get("cites") or []
            for c in cs:
                if c not in mi_:
                    errs.append(f"{path}.cites: {c} 는 pack market_items 에 없음")
            need = (0 if len(mi_) < 3 else min(need, len(mi_))) if len(mi_) < MKT_SCARCE else need   # 12/6: 시장 상품 희소(3개 미만이면 같은 상품을 여러 곳에 억지로 달지 않는다)
            if len([c for c in cs if c in mi_]) < need:
                errs.append(f"{path}: 시장 상품 인용 cites {need}개 이상 필요(현재 {len(cs)}) — 문장이 말하는 실제 상품을 find_market.py 로 찾아 달기(3-I ①)")
        for i, w in enumerate(sit.get("why") or []):
            if MKT_WORDS.search(" ".join([w.get("reason") or ""] + (w.get("basis") or []))):
                _cites(w, f"situation.why[{i}]", 2)
        for i, p in enumerate(pts):
            if p.get("source") in ("한국 시장", "중국 시장", "경쟁사", "SNS"):
                _cites(p, f"situation.points[{i}]({p.get('source')})", 3)
            elif MKT_WORDS.search(_txt(p)):
                _cites(p, f"situation.points[{i}]({p.get('source')})", 1)
        for i, d in enumerate(items):
            _cites(d, f"directions.items[{i}]", 2)
        for i, x in enumerate((an.get("strategy") or {}).get("lines") or []):
            _cites(x, f"strategy.lines[{i}]", 3)
        for i, x in enumerate([] if core else (an.get("next_plan") or [])):
            _cites(x, f"next_plan[{i}]", 2)
        for i, x in enumerate(an.get("insights") or []):
            if MKT_WORDS.search(_txt(x)):
                _cites(x, f"insights[{i}]", 1)
        rvc = (sit.get("region_view") or {}).get("cites") or []
        for c in rvc:
            if c not in mi_:
                errs.append(f"situation.region_view.cites: {c} 없음")
        for st_ in (an.get("bridge") or {}).get("steps") or []:
            for ad in st_.get("add") or []:
                rm = ad.get("ref_market") or []
                if (not rm and not core and len(mi_) >= MKT_SCARCE) or any(c not in mi_ for c in rm):
                    errs.append(f"bridge add '{ad.get('name')}': ref_market(겨냥하는 시장 상품 1~3개, market_items id) 필요(3-I ③)")
    TFROM = re.compile(r"^(판매|한국과 중국|한국 시장|중국 시장|경쟁사|SNS|VOC|MLB DNA|기사|AI 판단 I\d+)$")
    for gname, lst in (("strategy.lines", (an.get("strategy") or {}).get("lines") or []), ("next_plan", [] if core else (an.get("next_plan") or []))):
        for i, x in enumerate(lst):
            tr = x.get("trace") or []
            if len(tr) < 2:
                errs.append(f"{gname}[{i}]: trace 2개 이상 필요 — 이 결정이 어느 분석에서 나왔나(3-I ②)")
            for t_ in tr:
                if not TFROM.match(str(t_.get("from", ""))) or not t_.get("note"):
                    errs.append(f"{gname}[{i}].trace: from 은 판매|한국과 중국|한국 시장|중국 시장|경쟁사|SNS|VOC|MLB DNA|기사|AI 판단 In 중 하나 + note")
    # 12차: 중국 시장은 중국 지사 주간 리포트가 1순위
    if pack.get("china_weekly") and not pack["meta"].get("acc"):
        for i, p in enumerate(pts):
            evr = [str(e.get("ref", "")) for e in p.get("evidence") or []]
            if p.get("source") == "중국 시장":
                if sum(r.startswith("china_weekly") for r in evr) < 3:
                    errs.append(f"situation.points[{i}](중국 시장): 중국 지사 주간 리포트(china_weekly) 근거 3개 이상 필요 — 기사보다 앞(3-J)")
                _n_cn = sum(1 for k in (pack.get("market_items") or {}) if str(k).startswith("cn:"))   # 12/6: 팩에 티몰 상품이 없거나 3개 미만이면 있는 만큼만 요구
                if sum(1 for c in p.get("cites") or [] if str(c).startswith("cn:")) < min(3, _n_cn):
                    errs.append(f"situation.points[{i}](중국 시장): cites 에 티몰 경쟁사 상품(cn:) 3개 이상 필요(3-J)")
            if p.get("source") == "VOC" and (pack["china_weekly"].get("voc")) and not any(r.startswith("china_weekly.voc") for r in evr):
                errs.append(f"situation.points[{i}](VOC): 중국 지사 매장 VOC(china_weekly.voc) 근거 필요(3-J)")
    # 13차: 모델마다 AI 판단 · 라인 가격·물량 · 인스타 예시는 최근
    REASON_HINT = re.compile(r"원|위안|판매율|발주|리딩|같은 칸|겹|입고|수요|VOC|불만|가격|중국|한국|라벨|26F|25F|\d")
    for st_ in (an.get("bridge") or {}).get("steps") or []:
        rw, mh = st_.get("remove_why") or {}, st_.get("modify_how") or {}
        for c in st_.get("remove") or []:
            r_ = rw.get(c) or ""
            if len(r_) < 40 or not REASON_HINT.search(r_):
                errs.append(f"bridge '{st_.get('label', '')[:20]}': 빼는 품번 {c} 의 remove_why 없음/부족 — 가격·리딩 예상 품번·발주 예상·판매율 등 이 품번만의 이유(3-K ②)")
        for c in st_.get("modify") or []:
            if len(mh.get(c) or "") < 30:
                errs.append(f"bridge '{st_.get('label', '')[:20]}': 사양 변경 품번 {c} 의 modify_how 없음/부족 — 무엇을 무엇으로 왜(3-K ②)")
        for ad in st_.get("add") or []:
            if len(ad.get("why") or "") < 30:
                errs.append(f"bridge add '{ad.get('name')}': why(왜 넣나 + 겨냥 가격·물량) 필요(3-K ②)")
    for i, x in enumerate((an.get("strategy") or {}).get("lines") or []):
        pl_ = x.get("plan") or {}
        if not pl_.get("volume"):
            errs.append(f"strategy.lines[{i}].plan.volume 없음 — 주력/소물량 시험/고가 소물량 + 이유(3-K ③)")
        if len(re.findall(r"\d[\d,.]*\s*(?:만\s*)?(?:원|위안)", str(pl_.get("price") or ""))) < 2:
            errs.append(f"strategy.lines[{i}].plan.price: 시장 가격 대비 자리를 원·위안 숫자 2개 이상으로(3-K ③)")
    sw_ = (pack.get("meta") or {}).get("sales_week")
    _win = (((pack.get("meta") or {}).get("seasons") or {}).get("windows") or {})
    if _win.get("mode") == "가장 최근 26주" and (_win.get("instagram") or [None, None])[1]:
        sw_ = _win["instagram"][1]          # 끝난 시즌 기획: 시장 자료 기간의 끝을 기준으로
    if sw_ and mi_:
        import datetime as _dt
        lim_ = (_dt.date.fromisoformat(sw_) - _dt.timedelta(days=42)).isoformat()
        def _igw(o, path=""):
            if isinstance(o, dict):
                for k, v in o.items():
                    if k == "cites" and isinstance(v, list):
                        for c in v:
                            m_ = mi_.get(c) or {}
                            if str(c).startswith("ig:") and (m_.get("followers") or 0) > 300000:
                                errs.append(f"{path}.cites: 인스타 {c}(@{m_.get('brand')}, 팔로워 {int(m_.get('followers') or 0):,})는 대형 계정 — 팔로워 30만 이하 게시물로(3-K ①)")
                            if str(c).startswith("ig:") and str(m_.get("date") or "") < lim_:
                                errs.append(f"{path}.cites: 인스타 {c}({m_.get('date')})는 판매 기준주 6주 전보다 오래됨 — 최근·유사 게시물로(3-K ①)")
                    else:
                        _igw(v, f"{path}.{k}")
            elif isinstance(o, list):
                for j, v in enumerate(o):
                    _igw(v, f"{path}[{j}]")
        _igw(an)
    gl = an.get("glossary") or []
    if len(gl) < 8 and not core:
        errs.append(f"glossary 8개 이상 필요(현재 {len(gl)}) — 분석에 나온 라벨 값의 우리말 뜻(3-H ②)")
    for i, g in enumerate(gl):
        if not all(g.get(k) for k in ("axis", "value", "ko", "means")):
            errs.append(f"glossary[{i}]: axis·value·ko·means 필요")
    if len(dr.get("answer_terms") or []) > 3:
        errs.append("directions.answer_terms 3개 이내 — 나머지는 glossary로(3-H ②)")
    CALC = re.compile(r"입고 효과|판매율 효과|같은 입고에서 덜 팔린 몫|덜 팔린 몫|입고를 줄인 몫|판매율(?:도|이|은)? -\d")
    for path_, txt_ in [("situation.headline", sit.get("headline")), ("directions.answer", dr.get("answer")), ("directions.headline", dr.get("headline")), ("verdict.do", (an.get("verdict") or {}).get("do"))] + [(f"situation.why[{i}].reason", w.get("reason")) for i, w in enumerate(sit.get("why") or [])] + [(f"situation.points[{i}].title", p.get("title")) for i, p in enumerate(sit.get("points") or [])]:
        if txt_ and CALC.search(txt_):
            errs.append(f"{path_}: 계산 용어 '{CALC.search(txt_).group()}' — '물량을 줄여서 덜 판 것'·'같은 물량을 넣고도 덜 팔린 것'처럼(3-H ①)")
    cy_codes = {x["part_cd"] for x in pack["internal"]["styles"]["cy_all"]}
    if pack.get("brand_dna") and not core:
        dfit = dr.get("dna_fit") or []
        if not 2 <= len(dfit) <= 4:
            errs.append(f"directions.dna_fit 2~4개 필요(현재 {len(dfit)}) — MLB 브랜드 DNA와의 연결(3-G ①)")
        for i, x in enumerate(dfit):
            if not all(x.get(k) for k in ("axis", "dna_says", "sales_shows", "plan_27f")):
                errs.append(f"directions.dna_fit[{i}]: axis·dna_says·sales_shows·plan_27f 필요(판정 칸 fit 은 쓰지 않음 — 3-H ③)")
            if not any(str(e.get("ref", "")).startswith("brand_dna") for e in x.get("evidence") or []):
                errs.append(f"directions.dna_fit[{i}]: brand_dna 근거 필요")
        for i, d in enumerate(items):
            if not d.get("dna"):
                errs.append(f"directions.items[{i}].dna 없음 — 연결된 DNA 축")
    KTAG = {"가격", "기능", "날씨·시점", "컬러", "겉감·소재", "핏·기장", "충전재", "채널", "수요"}
    for i, p in enumerate(pts):
        if p.get("source") in ("한국 시장", "중국 시장", "경쟁사"):
            ks = p.get("keys") or []
            if not 3 <= len(ks) <= 5:
                errs.append(f"situation.points[{i}]({p.get('source')}).keys 핵심 요인 3~5개 필요(현재 {len(ks)}) — 3-G ⑤")
            for k in ks:
                if k.get("tag") not in KTAG:
                    errs.append(f"situation.points[{i}].keys: tag '{k.get('tag')}' 는 {sorted(KTAG)} 중 하나")
                if not k.get("text") or not re.search(r"\d", k.get("text", "")):
                    errs.append(f"situation.points[{i}].keys: text 에 숫자 필요 — {str(k.get('text'))[:30]}")
    lines_ = (an.get("strategy") or {}).get("lines") or []
    if not core and not 2 <= len(lines_) <= 4:
        errs.append(f"strategy.lines 2~4개 필요(현재 {len(lines_)}) — 라인별 전략(3-G ②)")
    for i, x in enumerate(lines_):
        tag = f"strategy.lines[{i}]({x.get('line')})"
        for k in ("line", "now", "why"):
            if not x.get(k):
                errs.append(f"{tag}.{k} 없음")
        if x.get("verdict") not in ("늘린다", "지킨다", "줄인다", "바꾼다"):
            errs.append(f"{tag}.verdict 는 늘린다|지킨다|줄인다|바꾼다")
        pl = x.get("plan") or {}
        for k in ("models_now", "models_reco", "spec", "price", "timing", "region"):
            if pl.get(k) in (None, ""):
                errs.append(f"{tag}.plan.{k} 없음")
        if pl.get("timing") and not re.search(r"\d+\s*월|\d{1,2}/\d{1,2}|\d{4}-\d{2}", str(pl["timing"])):
            errs.append(f"{tag}.plan.timing 에 날짜(몇 월·몇 일)가 없음 — 언제 → 언제(3-G ②)")
        pr_ = x.get("products") or []
        _ok_codes = cy_codes | {x["part_cd"] for x in pack["internal"]["styles"].get("ny_all") or []}   # 메시지대로 기준 구성 품번도 인정
        if sum(1 for c in pr_ if c in cy_codes) < (2 if len(cy_codes) >= 2 else 0) or sum(1 for c in pr_ if c in _ok_codes) < 2:   # 12/7 판매 시즌 품번이 1개뿐인 ACC(BGX)
            errs.append(f"{tag}.products 판매 시즌 품번 2개 이상 필요(본문에 나온 기준 구성 품번도 함께 넣을 수 있음)")
        allc2_ = cy_codes | {y["part_cd"] for y in pack["internal"]["styles"]["ny_all"]}
        for c in pr_:
            if c not in allc2_:
                errs.append(f"{tag}.products: {c} 는 pack 품번이 아님")
        if pack["internal"].get("recent_weeks") and not any("recent_weeks" in str(e.get("ref", "")) for e in x.get("evidence") or []):
            errs.append(f"{tag}: 최근 3주 흐름(internal.recent_weeks) 근거 필요")
    if wy and pack["internal"].get("change_decomp"):
        refs0 = " ".join(str(e.get("ref", "")) for e in wy[0].get("evidence") or [])
        if "change_decomp" not in refs0 or ("recent_weeks" not in refs0 and pack["internal"].get("recent_weeks")):
            errs.append("situation.why[0]: 판매 변화의 원인은 internal.change_decomp(얼마나)와 internal.recent_weeks(지금은) 근거를 포함(3-G ③)")
    VAGUE2 = re.compile(r"그대로 보인다|그대로 드러|결정이 보인다|이 드러난다|가 드러난다|읽힌다|값을 설명|좁게 들어|힘을 싣|결을 맞|자리를 잡|물량을 (?:\S{1,6} )?(?:모으|모은|몰아|싣)")
    ABBR = re.compile(r"사내|\d+\s?M(?![a-zA-Z0-9])|\bSKU\b|\bST\b|W/S|\bLY\b|\bCY\b")
    def _v2(o, path=""):
        if isinstance(o, dict):
            for k, v in o.items():
                if k in ("evidence", "ref", "src", "img", "url", "derived", "id", "key", "links", "plan_ids", "products", "styles", "styles_27f", "remove", "modify", "like"):
                    continue
                _v2(v, f"{path}.{k}")
        elif isinstance(o, list):
            for i, v in enumerate(o):
                _v2(v, f"{path}[{i}]")
        elif isinstance(o, str):
            m = VAGUE2.search(o)
            if m:
                errs.append(f"{path}: 모호한 표현 '{m.group()}' — 무엇을·몇 개·언제·어디로(3-G ④): …{o[max(0, m.start() - 15):m.end() + 15]}…")
            m = ABBR.search(o)
            if m:
                errs.append(f"{path}: '{m.group()}' — 'MLB'·'n개' 등 풀어 쓰기(3-G ④): …{o[max(0, m.start() - 15):m.end() + 15]}…")
            # 12/9 라벨 조합 이름은 축 값을 ' × '로 잇는다 — 'Comfortable·Slim 라벨 조합'처럼 한 축 값만 나열하고 '조합'이라 부르면 오류(R55 ×표기 · 같은 축 값이라 후보 검사에서 빠지던 구멍)
            for m in COMBO_RE.finditer(o):
                span = m.group(1).strip()
                if span and "×" not in span and re.search(r"[A-Za-z]", span) and not re.fullmatch(r"(?:\d{2}[FS](?:\s?RAW)?|RAW|MLB)", span):
                    errs.append(f"{path}: 라벨 조합 이름에 '×' 없음 '{span} {m.group(2)}' — 'Outdoor × Comfortable'처럼 라이프스타일 × 핏(실제 교차 조합)으로, 한 축 값 나열이면 '조합' 대신 '핏 Comfortable·Slim'(R55 ×): …{o[max(0, m.start() - 10):m.end() + 10]}…")
    COMBO_RE = re.compile(r"((?:(?<=^)|(?<=[\s(·,]))[A-Za-z0-9&'][A-Za-z0-9&' .×\-]*(?:·[A-Za-z0-9&' .×\-]+)*)\s?(라벨 조합(?!별)|조합(?!별|의 커브)(?=[은는이가을를에의\s)·,.]|$))")
    _v2(an)
    # 3-M: 문장 틀 고정 · 라벨값 중심
    PERSON = re.compile(r"(?:손님|고객|소비자)(?:들)?(?:은|는|이|가)\s")
    ANTHRO = re.compile(r"(?:이|가|은|는)\s?\S{0,12}?(?:냈다|냈고|냈으며|냈지만)|수요를 받|쥐었|쥔\s|골랐|이겼|이기는|이긴\s|밀렸|통했|먹혔|선택받|주인공|무기(?:다|로|가|이)|열쇠")
    names_ = sorted({x["prdt_nm"] for x in pack["internal"]["styles"]["cy_all"] + pack["internal"]["styles"]["ny_all"] if x.get("prdt_nm")}, key=len, reverse=True)
    CODE_RE = re.compile(r"\b3[A-Z0-9]{2}[A-Z]{2}[A-Z0-9]\d{3}\b|\b3A[A-Z]{2}[A-Z0-9]{4,5}N\b")   # 12/6: ACC 품번(N 끝)
    SKIP_M = ("evidence", "ref", "src", "img", "url", "derived", "id", "key", "links", "plan_ids", "products", "styles", "styles_27f",
              "remove", "modify", "like", "remove_why", "modify_how", "modify_ref", "images", "refs", "ref_market", "cites", "glossary", "winners", "losers", "trace")
    def _m3(o, path=""):
        if isinstance(o, dict):
            for k, v in o.items():
                if k not in SKIP_M:
                    _m3(v, f"{path}.{k}")
        elif isinstance(o, list):
            for i, v in enumerate(o):
                _m3(v, f"{path}[{i}]")
        elif isinstance(o, str):
            for rx, why in ((PERSON, "사람을 주어로 — 라벨값을 주어로"), (ANTHRO, "상품을 사람처럼 쓴 표현 — '~는 X%다/~이며'로")):
                m = rx.search(o)
                if m:
                    errs.append(f"{path}: {why}(3-M ④) '{m.group().strip()}': …{o[max(0, m.start() - 15):m.end() + 15]}…")
            for nm in names_:
                i0 = o.find(nm)
                if i0 >= 0 and not CODE_RE.match(o[i0 + len(nm):i0 + len(nm) + 14].lstrip("( ")):
                    errs.append(f"{path}: 모델 '{nm}'은 이름(품번)으로 — 예시로만(3-M ①)")
                    break
    _m3(an)
    vd_ = an.get("verdict") or {}
    heads = [("headline", an.get("headline")), ("situation.headline", sit.get("headline")), ("directions.answer", dr.get("answer")),
             ("directions.headline", dr.get("headline"))] + [(f"verdict.{k}", vd_.get(k)) for k in ("do", "because", "watch")]
    heads += [(f"directions.region_split.{k}", v) for k, v in (dr.get("region_split") or {}).items()]
    heads += [(f"directions.logic[{i}]", x.get("text")) for i, x in enumerate(dr.get("logic") or [])]
    titles = [(f"situation.points[{i}].title", p.get("title")) for i, p in enumerate(sit.get("points") or [])]
    titles += [(f"directions.items[{i}].title", p.get("title")) for i, p in enumerate(dr.get("items") or [])]
    titles += [(f"insights[{i}].title", p.get("title")) for i, p in enumerate(an.get("insights") or [])]
    for path_, t in heads + titles:
        if not t:
            continue
        if CODE_RE.search(t) or any(nm in t for nm in names_):
            errs.append(f"{path_}: 제목·맨 위 문장에 모델 이름·품번 — 라벨값으로(3-M ①): {t[:60]}")
    for path_, t in titles:
        if t and "—" in t:
            errs.append(f"{path_}: 제목을 대시(—)로 잇지 않는다 — 비교 결론 한 줄(3-M ②): {t[:60]}")
        elif t and len(t) > 36:
            warns.append(f"{path_}: 제목 {len(t)}자 — 30자 안팎(3-M ②)")
    cards = [(f"situation.points[{i}]", (p.get("text") or "") + " " + (p.get("why") or "")) for i, p in enumerate(sit.get("points") or [])]
    cards += [(f"directions.items[{i}]", p.get("text") or "") for i, p in enumerate(dr.get("items") or [])]
    cards += [(f"insights[{i}]", " ".join(p.get(k) or "" for k in ("observe", "interpret", "conclusion"))) for i, p in enumerate(an.get("insights") or [])]
    # 3-N: 맨 위 요약 상품 카드
    mi_ = pack.get("market_items") or {}
    cyc_ = {x["part_cd"] for x in pack["internal"]["styles"]["cy_all"]}
    nyc_ = {x["part_cd"] for x in pack["internal"]["styles"]["ny_all"]}
    def _refs(o, path, need, cy_only=True):
        pr, ci = o.get("products") or [], o.get("cites") or []
        for c in pr:
            if c not in (cyc_ if cy_only else cyc_ | nyc_):
                errs.append(f"{path}.products: {c} 는 {'26F 판매 시즌' if cy_only else 'pack'} 품번이 아님")
        for c in ci:
            if c not in mi_:
                errs.append(f"{path}.cites: {c} 는 market_items 에 없음")
        if len(mi_) < MKT_SCARCE:
            need = min(need, len(pr) + len(mi_))
        if len(pr) + len(ci) < need:
            errs.append(f"{path}: 상품 카드(products+cites) {need}개 이상 필요(현재 {len(pr) + len(ci)}) — 3-N")
    for i, w in enumerate(sit.get("why") or []):
        _refs(w, f"situation.why[{i}]", 3)
    ar_ = dr.get("answer_refs")
    if not ar_:
        if not core:
          errs.append("directions.answer_refs 없음 — 27F 답을 보여 주는 상품 카드(3-N ②)")
    else:
        _refs(ar_, "directions.answer_refs", 4)
        if len(ar_.get("products") or []) < min(2, max(1, len(cy_codes))) or len(ar_.get("cites") or []) < min(2, len(mi_) if len(mi_) < MKT_SCARCE else 2):
            errs.append("directions.answer_refs: MLB 품번 2개 이상 + 시장 상품 2개 이상(3-N ②)")
        if not ar_.get("why"):
            errs.append("directions.answer_refs.why 없음")
    for i, l in enumerate((an.get("strategy") or {}).get("lines") or []):
        _refs(l, f"strategy.lines[{i}]", 2, cy_only=False)
    # 3-O: 파트마다 결론·전략
    pts_ = an.get("parts") or {}
    for k in (("sales", "region", "market", "dna", "line", "plan") if core else ("sales", "region", "market", "dna", "plan")):
        q = pts_.get(k)
        if not q:
            (warns if core else errs).append(f"parts.{k} 없음 — 파트 끝 결론·전략(3-O)")
            continue
        if not q.get("conclusion") or (not core and not q.get("question")):
            errs.append(f"parts.{k}: {'conclusion' if core else 'question·conclusion'} 필요(3-O)")
        if CODE_RE.search(q.get("conclusion") or ""):
            errs.append(f"parts.{k}.conclusion: 모델 품번 금지(3-O)")
        if len(q.get("conclusion") or "") > 110:
            warns.append(f"parts.{k}.conclusion {len(q['conclusion'])}자 — 한 문장으로 줄이기")
        st_ = q.get("strategy") or []
        if not 2 <= len(st_) <= 3:
            errs.append(f"parts.{k}.strategy 2~3개(현재 {len(st_)})")
        for j, s_ in enumerate(st_):
            if not re.search(r"\d", s_):
                errs.append(f"parts.{k}.strategy[{j}]: 모델 수·시점·가격·비중 중 숫자 하나는 필요(3-O)")
        if not core and len(q.get("evidence") or []) < 2:
            errs.append(f"parts.{k}: 근거 2개 이상(3-O)")
        if (q.get("conclusion") or "").strip() and (q.get("conclusion") or "").strip() in {(sit.get("headline") or "").strip(), (dr.get("answer") or "").strip()}:
            errs.append(f"parts.{k}.conclusion: 맨 위 요약 문장 그대로 반복 금지(3-O)")
    mk_ = pts_.get("market") or {}
    if mk_ and not core:
        srcs_ = {str(e.get("ref", "")).split(".")[0] if e.get("src") == "pack" else "web" for e in mk_.get("evidence") or []}
        if len(srcs_ & {"market", "sns", "voc", "voc_chn", "china_weekly", "web", "common_axes", "market_items"}) < 2:
            errs.append("parts.market: 시장·경쟁사·SNS·VOC·중국 리포트 중 서로 다른 출처 근거 2곳 이상(3-O)")
        if "27" not in (mk_.get("conclusion") or "") and "28" not in (mk_.get("conclusion") or ""):
            errs.append("parts.market.conclusion: 시장 비중 vs 27F(28S) 구성 비중 비교 문장이어야 함(3-O)")
    # 3-P: 시즌 진행 중이면 25F 마감·진도 근거를 반드시 본다
    if not ((pack.get("meta") or {}).get("seasons") or {}).get("sales_closed", True):
        refs_all = json.dumps(an, ensure_ascii=False)
        if "ly_cl_st" not in refs_all and "sw_progress_pct" not in refs_all and not (core and re.search(r"마감|같은 주", refs_all)):
            errs.append("시즌 진행 중인데 25F 마감 판매율(ly_cl_st)·진도(sw_progress_pct) 근거가 하나도 없음 — 시점 착시 점검(3-P ①)")
    # 3-R: 큰 전략 — 카테고리 규모 → 라이프스타일 → 신규·주력
    pt_ = an.get("plan_top") or {}
    sc_ = (pack.get("internal") or {}).get("scale") or {}
    if V2PA:   # 12/7 ACC v2: 3-T ① 비교 기준(vol_base·volume_pct·share_from)도 판매 시즌 실제 입고(화면과 같은 build_site.v2_scale)
        sc_ = _bsv.v2_scale(sc_, V2PA["v2"], pack["internal"]["scale"]["category"]["acc_v2"])
    MV = lambda v: "키운다" if v >= 5 else ("줄인다" if v <= -5 else "유지")
    if not pt_:
        errs.append("plan_top 없음 — 카테고리 규모·라이프스타일·신규·주력 3단 전략(3-R)")
    elif not sc_:
        errs.append("pack internal.scale 없음 — scale.py 실행 필요(3-R)")
    else:
        sc_c, ca = sc_["category"], pt_.get("category") or {}
        BL_ = (pack.get("meta") or {}).get("seasons", {}).get("base_label")
        if BL_ and (pt_.get("headline") or not core) and BL_ not in (pt_.get("headline") or ""):
            errs.append(f"plan_top.headline 에 비교 기준 '{BL_}'(RAW) 이 없음 — '{BL_} RAW n개 → m개'로(3-T ①)")
        if (not pt_.get("headline") and not core) or CODE_RE.search(pt_.get("headline") or ""):
            errs.append("plan_top.headline 필요·품번 금지(3-R)")
        g = ca.get("growth_assumption_pct")
        if not core and (not (ca.get("growth_why") or "").strip() or (g is None and not an.get("plan_top", {}).get("cells"))):
            errs.append("plan_top.category: growth_why 필요(칸 배분 전이면 growth_assumption_pct 도)(3-R ①)")
        else:
            pass  # volume_to 검사는 3-U(scale.category.plan.total)
            if abs((ca.get("volume_from") or 0) - (sc_c.get("stor_cy") or 0)) > 1:
                errs.append(f"plan_top.category.volume_from 은 internal.scale.category.stor_cy({sc_c.get('stor_cy')})(3-R ①)")
        vb_, vt2, vp = sc_c.get("vol_base") or ca.get("volume_from"), ca.get("volume_to"), ca.get("volume_pct")
        VBL = (sc_c.get("compare") or {}).get("volume") or "기준"
        if ca.get("volume_base") is None or abs((ca.get("volume_base") or 0) - (vb_ or 0)) > 1:
            errs.append(f"plan_top.category.volume_base 는 {VBL} {vb_}(internal.scale.category.vol_base)(3-T ①)")
        if vb_ and vt2 and (vp is None or abs((vt2 / vb_ - 1) * 100 - vp) > 0.6):
            errs.append(f"plan_top.category.volume_pct {vp} — {VBL} 대비 {round((vt2 / vb_ - 1) * 100, 1)}(3-T ①)")
        # 3-S ①: move 는 판매 시즌 대비 모델 수 변화, 지역·SKU 필드
        mpc = lambda o: (o.get("models_to") / o.get("models_base") - 1) * 100 if o.get("models_base") and o.get("models_to") is not None else None
        mp_ = mpc(ca)
        if mp_ is not None and ca.get("move") != MV(mp_):
            errs.append(f"plan_top.category.move '{ca.get('move')}' — RAW 모델 {ca.get('models_base')}→{ca.get('models_to')}({round(mp_, 1)}%)면 '{MV(mp_)}'(3-T ①)")
        if ca.get("models_pct") is None or (mp_ is not None and abs(ca["models_pct"] - mp_) > 0.6):
            errs.append(f"plan_top.category.models_pct 필요·RAW 대비 % ({None if mp_ is None else round(mp_, 1)})(3-T ①)")
        if ca.get("models_vs_base") != (ca.get("models_to") or 0) - (ca.get("models_base") or 0):
            errs.append(f"plan_top.category.models_vs_base = models_to − models_base ({(ca.get('models_to') or 0) - (ca.get('models_base') or 0)})(3-S ①)")
        if not core and sc_c.get("sku_cy") and (ca.get("sku_from") != sc_c.get("sku_cy") or ca.get("sku_base") != sc_c.get("sku_base") or not ca.get("sku_to")):
            errs.append(f"plan_top.category.sku_from/base/to 필요 — {sc_c.get('sku_cy')}/{sc_c.get('sku_base')}/권장(3-S ①)")
        for rg in ("KOR", "CHN"):
            r_ = (ca.get("regions") or {}).get(rg) or {}
            if r_.get("volume_to") is None or (not core and (r_.get("models_to") is None or not ((r_.get("tag") or {}).get("to")))):
                errs.append(f"plan_top.category.regions.{rg}: models_to·volume_to·tag.to 필요(3-T ①)")
            sr_ = (sc_c.get("regions") or {}).get(rg) or {}
            if sr_.get("models_base") is not None and r_.get("models_base") != sr_.get("models_base"):
                errs.append(f"plan_top.category.regions.{rg}.models_base 는 {sr_.get('models_base')}(RAW 중 그 지역 발주 모델)(3-T ①)")
            if sr_.get("vol_base") and r_.get("volume_to") is not None and (r_.get("volume_pct") is None or abs((r_["volume_to"] / sr_["vol_base"] - 1) * 100 - r_["volume_pct"]) > 0.6):
                errs.append(f"plan_top.category.regions.{rg}.volume_pct {r_.get('volume_pct')} — {VBL} 대비 {round((r_['volume_to'] / sr_['vol_base'] - 1) * 100, 1)}(3-T ①)")
        if ca.get("models_from") != sc_c.get("styles_cy") or ca.get("models_base") != sc_c.get("styles_base"):
            errs.append(f"plan_top.category.models_from/base 는 {sc_c.get('styles_cy')}/{sc_c.get('styles_base')}(internal.scale)(3-R)")
        if len(ca.get("evidence") or []) < 3:
            errs.append("plan_top.category 근거 3개 이상(3-R)")
        LS = pt_.get("lifestyles") or []
        want = {x["value"] for x in sc_["lifestyles"]}
        have = {x.get("value") for x in LS}
        if want - have:
            errs.append(f"plan_top.lifestyles 빠진 값: {sorted(want - have)}(3-R ③)")
        if LS and sum(x.get("models_to") or 0 for x in LS) != ca.get("models_to"):
            errs.append(f"plan_top.lifestyles models_to 합 {sum(x.get('models_to') or 0 for x in LS)} ≠ category.models_to {ca.get('models_to')}(3-R ③)")
        if LS and (not core or any(x.get("share_to") is not None for x in LS)) and abs(sum(x.get("share_to") or 0 for x in LS) - 100) > 1.5:
            errs.append(f"plan_top.lifestyles share_to 합 {round(sum(x.get('share_to') or 0 for x in LS), 1)} ≠ 100(3-R ③)")
        for i, x in enumerate(LS):
            mpx = mpc(x)
            if mpx is not None and x.get("move") != MV(mpx):
                errs.append(f"plan_top.lifestyles[{i}]({x.get('value')}).move '{x.get('move')}' — RAW 모델 {x.get('models_base')}→{x.get('models_to')}({round(mpx, 1)}%)면 '{MV(mpx)}'(3-T ①)")
            if not x.get("models_base") and x.get("models_to") and x.get("move") != "키운다":
                errs.append(f"plan_top.lifestyles[{i}]({x.get('value')}): RAW 0개에서 새로 넣으면 '키운다'(3-T ①)")
            sx_ = next((s for s in sc_["lifestyles"] if s["value"] == x.get("value")), {})
            if sx_ and (x.get("models_base") != sx_.get("styles_base") or x.get("models_from") != sx_.get("styles_cy")):
                errs.append(f"plan_top.lifestyles[{i}]({x.get('value')}).models_base/from 는 {sx_.get('styles_base')}/{sx_.get('styles_cy')}(3-T ①)")
            if sx_ and sx_.get("vol_base_share") is not None and abs((x.get("share_from") or 0) - sx_["vol_base_share"]) > 1:
                errs.append(f"plan_top.lifestyles[{i}]({x.get('value')}).share_from 는 {VBL} 비중 {sx_['vol_base_share']}(3-T ①)")
            for rg in ("KOR", "CHN"):
                xr_ = (x.get("regions") or {}).get(rg) or {}
                if xr_.get("volume_to") is None:
                    errs.append(f"plan_top.lifestyles[{i}]({x.get('value')}).regions.{rg}.volume_to(장) 필요(3-T ①)")
                vbx = (((sx_.get("regions") or {}).get(rg)) or {}).get("vol_base")
                if vbx and xr_.get("volume_to") is not None and (xr_.get("volume_pct") is None or abs((xr_["volume_to"] / vbx - 1) * 100 - xr_["volume_pct"]) > 0.6):
                    errs.append(f"plan_top.lifestyles[{i}]({x.get('value')}).regions.{rg}.volume_pct {xr_.get('volume_pct')} — {VBL} {vbx} 대비 {round((xr_['volume_to'] / vbx - 1) * 100, 1)}(3-T ①)")
            # 12/7 사용자: 첫머리에 '27F 라이프스타일'을 박으면 어색함 → 판매 시즌 사실로 시작, 차기 시즌은 글 안 어디든 있으면 됨
            PLN_ = pack['meta']['seasons'].get('plan') or ''
            if PLN_ and PLN_ not in (x.get("why") or ""):
                errs.append(f"plan_top.lifestyles[{i}]({x.get('value')}).why 에 차기 시즌({PLN_}) 할 일이 없음(3-T ①)")
            if not core and sc_c.get("sku_cy") and x.get("sku_to") is None:
                errs.append(f"plan_top.lifestyles[{i}]({x.get('value')}).sku_from/base/to 필요(3-S ①)")
            if not x.get("why") or (not core and len(x.get("evidence") or []) < 1):
                errs.append(f"plan_top.lifestyles[{i}]({x.get('value')}): why·근거 필요(3-R)")
        NW, HR = pt_.get("new") or [], pt_.get("hero") or []
        # 12/8 R44(사용자 2차 지시): 첫 화면 핵심 판단 2~3개 = 발견 → 제안 → 지금 결정/확인 후 확정 + 근거·PART 05 결정 연결
        _K = ((an.get("layout") or {}).get("keys")) or []
        _DI = {d.get("id") for d in an.get("decisions") or []}
        if _K:
            if not 2 <= len(_K) <= 3:
                errs.append(f"layout.keys 핵심 판단 2~3개(현재 {len(_K)})")
            for i_, k_ in enumerate(_K):
                if not (k_.get("find") and k_.get("propose")):
                    errs.append(f"layout.keys[{i_}]: find(발견)·propose(제안) 필요")
                if k_.get("state") not in ("지금 결정", "확인 후 확정"):
                    errs.append(f"layout.keys[{i_}].state 는 '지금 결정' 또는 '확인 후 확정'")
                if k_.get("state") == "확인 후 확정" and not re.match(r"^(시착|수주|판매)", str(k_.get("by") or "")):
                    errs.append(f"layout.keys[{i_}]: 확인 후 확정은 by='시착|수주|판매 — 무엇을' 필요")
                if k_.get("dec") and k_["dec"] not in _DI:
                    errs.append(f"layout.keys[{i_}].dec '{k_['dec']}' 결정에 없음")
                if not k_.get("ev"):
                    errs.append(f"layout.keys[{i_}].ev(근거 위치) 필요")
        elif an.get("layout"):
            warns.append("layout.keys(첫 화면 핵심 판단 2~3개) 없음 — 12/8 R44 지시")
        for i_, x in enumerate(NW + HR):
            c_ = x.get("card") or {}
            if c_.get("trial") and not re.match(r"^(시착|수주|판매)", str((c_.get("confirm") or {}).get("by") or "")):
                errs.append(f"plan_top 카드 {i_}({x.get('name') or x.get('part_cd')}): 시험 제안은 card.confirm.by='시착|수주|판매 — 무엇을' 필요")
        _cards = [x for x in NW + HR if (x.get("card") or {}).get("raw_status")]
        if _cards:   # 12/8 R43 교정 지시: Product 는 27F RAW 대조 — '신규 추가'는 모델 수 변화표의 추가 수와 같아야 함(0개도 가능)
            _add = sum(len(s_.get("add") or []) for s_ in (an.get("bridge") or {}).get("steps") or [])
            _n_add = sum((x.get("count") or 1) for x in _cards if x["card"]["raw_status"] == "신규 추가")
            if _n_add != _add:
                errs.append(f"plan_top: '신규 추가' {_n_add}개 ≠ 모델 수 변화표 추가 {_add}개 — RAW에 이미 있는 모델을 신규로 쓰지 않기")
            for i_, x in enumerate(NW + HR):
                c_ = x.get("card") or {}
                if c_ and c_.get("raw_status") not in ("신규 추가", "사양 변경", "유지", "판매 확인 후보"):
                    errs.append(f"plan_top 카드 {i_}: raw_status 는 신규 추가·사양 변경·유지 중 하나")
                if c_ and not all(c_.get(k) for k in ("carry", "gap", "change")):
                    errs.append(f"plan_top 카드 {i_}: carry·gap·change 세 줄이 모두 필요")
            if len(NW) > 5:
                errs.append(f"plan_top.new 5묶음 이내(현재 {len(NW)})(3-R ④)")
        elif not 1 <= len(NW) <= 5:
            errs.append(f"plan_top.new 1~5묶음(현재 {len(NW)})(3-R ④)")
        if core and len(HR) > 6:
            errs.append(f"plan_top.core 주력 품번 6개 이내(현재 {len(HR)})(3-R ④)")
        elif not core and not 3 <= len(HR) <= 6:
            errs.append(f"plan_top.hero 3~6개(현재 {len(HR)})(3-R ④)")
        for i, h in enumerate(HR):
            if h.get("part_cd") not in (cyc_ | nyc_):
                errs.append(f"plan_top.hero[{i}].part_cd {h.get('part_cd')} 는 pack 품번이 아님(3-R ④)")
            if not h.get("why") and not core:
                errs.append(f"plan_top.hero[{i}].why 없음")
        for i, n in enumerate(NW):
            for c in n.get("cites") or []:
                if c not in mi_:
                    errs.append(f"plan_top.new[{i}].cites: {c} 는 market_items 에 없음")
            for c in n.get("products") or []:
                if c not in (cyc_ | nyc_):
                    errs.append(f"plan_top.new[{i}].products: {c} 는 pack 품번이 아님")
    # 3-S ③⑤⑥⑨: 계산 과정 문장·감각어·마감 시즌 '같은 주'·인스타 다양성
    BAN = re.compile(r"계산값|몫을|몫이|몫은|몫으로|같은 물량에서|물량을 바꿔서|물량 효과|판매율 효과|같은 물량을 넣고")
    SENSE = re.compile(r"(매끈한|도톰한|부드러운|탄탄한|쫀쫀한|톡톡한|포근한)(?!\s*\()")
    closed_ = bool(((pack.get("meta") or {}).get("seasons") or {}).get("sales_closed"))
    for p_, s_ in walk_texts(an):
        if any(k in p_ for k in (".cites", ".evidence", "glossary", ".images", "derived", "news[", ".low_samples")):
            continue
        m_ = BAN.search(s_)
        if m_:
            errs.append(f"{p_}: 계산 과정 표현 '{m_.group(0)}' — 결과를 바로 말하기(3-S ③)")
        m_ = SENSE.search(s_)
        if m_:
            errs.append(f"{p_}: 감각어 '{m_.group(1)}' 뒤에 (라벨) 필요 — 예: 매끈한(터치감 Lv1~2)(3-S ⑤)")
        if closed_ and "같은 주" in s_:
            errs.append(f"{p_}: 마감 시즌인데 '같은 주' — '{(pack['meta']['seasons'].get('ly'))} 마감 vs {(pack['meta']['seasons'].get('sales'))} 마감'으로(3-S ⑥)")
    ig_ = collections.Counter()
    def _cites(o):
        if isinstance(o, dict):
            for k, v in o.items():
                if k in ("cites", "ref_market") and isinstance(v, list):
                    for c in v:
                        if str(c).startswith("ig:"):
                            ig_[c] += 1
                else:
                    _cites(v)
        elif isinstance(o, list):
            for v in o:
                _cites(v)
    _cites(an)
    acc_ = collections.Counter()
    for c, n in ig_.items():
        acc_[(mi_.get(c) or {}).get("brand")] += 1
    for a, n in acc_.items():
        if a and n > 2:
            errs.append(f"인스타 계정 @{a} 인용 {n}개 게시물 — 한 계정 2개까지(3-S ⑨)")
    if ig_:
        small = sum(1 for c in ig_ if ((mi_.get(c) or {}).get("followers") or 0) <= 300000)
        if small / len(ig_) < 0.5:
            errs.append(f"인스타 인용 {len(ig_)}개 중 팔로워 30만 이하 {small}개 — 절반 이상이어야(3-S ⑨)")
    if not core and "internal.scale.hits" not in json.dumps((an.get("parts") or {}).get("sales") or {}, ensure_ascii=False):
        errs.append("parts.sales 근거에 internal.scale.hits(적중률) 필요(3-S ⑦)")
    # 3-U: 계산식에서 나온 숫자만 게시한다 — 다음 시즌 물량은 scale.plan(지역)·scale.alloc(라이프스타일×지역)만, 시장 성장 가정은 scale.growth 만
    import importlib.util as _ilu
    _sp = _ilu.spec_from_file_location("scale_mod", ROOT / "scripts" / "scale.py"); _sm = _ilu.module_from_spec(_sp); _sp.loader.exec_module(_sm)
    _sc = ((pack.get("internal") or {}).get("scale")) or {}
    _pl = (_sc.get("category") or {}).get("plan")
    _pt = an.get("plan_top") or {}
    allowed_v = set()
    _ALN = "scale.py --alloc"
    if V2PA:   # 12/7 ACC v2: 전체·지역 물량과 '대비 %'는 acc_v2.alloc(비교 = 판매 시즌 실제 입고)
        _pl = dict(V2PA["life"]["_plan"]); _pl["growth_pct"] = 0
        _ALN = "acc_v2.alloc"
    if _pl and _pt:
        _ca = _pt.get("category") or {}
        _gr = _sc["category"]["growth"]
        _ct0 = _pt.get("cells")
        if _ct0 and not V2PA:   # 3-W: 칸이 있으면 물량은 판매 극대화 배분(alloc_grow)의 지역 합
            _LS0 = _pt.get("lifestyles") or []
            _pl = _sm.alloc(_sc, {x.get("value"): x.get("models_to") or 0 for x in _LS0},
                            {x.get("value"): {r: ((x.get("regions") or {}).get(r) or {}).get("models_to") for r in ("KOR", "CHN")} for x in _LS0}, _ct0).get("_plan") or _pl
        if abs((_ca.get("volume_to") or 0) - _pl["total"]) > 1:
            errs.append(f"plan_top.category.volume_to {_ca.get('volume_to')} — 계산식 값 {_pl['total']}({_ALN} 의 전체)(3-W)")
        if not _ct0 and (_ca.get("growth_assumption_pct") is None or abs(_ca["growth_assumption_pct"] - (_pl.get("growth_pct") or 0)) > 0.11):
            errs.append(f"plan_top.category.growth_assumption_pct {_ca.get('growth_assumption_pct')} — 계산식 값 {_pl.get('growth_pct')}(3-U)")
        _vbp = (_pl.get("vs_base_pct") or {}).get("total")
        if _ct0 and _vbp is not None and (_ca.get("volume_pct") is None or abs(_ca["volume_pct"] - _vbp) > 0.11):
            errs.append(f"plan_top.category.volume_pct {_ca.get('volume_pct')} — 계산식 값 {_vbp}({'판매 시즌 실제 입고' if V2PA else '기준 물량'} 대비)(3-W)")
        for rg in ("KOR", "CHN"):
            r_ = (_ca.get("regions") or {}).get(rg) or {}
            if abs((r_.get("volume_to") or 0) - _pl[rg]) > 1:
                errs.append(f"plan_top.category.regions.{rg}.volume_to {r_.get('volume_to')} — 계산식 값 {_pl[rg]}({_ALN})(3-W)")
            if _gr[rg]["pct"] is not None and (r_.get("growth_assumption_pct") is None or abs(r_["growth_assumption_pct"] - _gr[rg]["pct"]) > 0.11):
                errs.append(f"plan_top.category.regions.{rg}.growth_assumption_pct {r_.get('growth_assumption_pct')} — 계산식 값 {_gr[rg]['pct']}({_gr[rg]['src']})(시장 참고)")
        if V2PA:
            _re = (_ca.get("regions") or {}).get("ETC") or {}
            if _re.get("volume_to") is not None and abs(_re["volume_to"] - (_pl.get("ETC") or 0)) > 1:
                errs.append(f"plan_top.category.regions.ETC.volume_to {_re.get('volume_to')} — 계산식 값 {_pl.get('ETC')}(acc_v2.alloc 동남아 등)")
            _sv = (V2PA["v2"].get("stor_cy") or {}).get("total")
            if _ca.get("volume_base") is not None and _sv and abs(_ca["volume_base"] - _sv) > 1:
                errs.append(f"plan_top.category.volume_base {_ca.get('volume_base')} — v2 페이지의 비교 기준은 판매 시즌 실제 입고 {_sv}(acc_v2.alloc.stor_cy.total)")
        if _pt.get("layout") == "R13":   # R13 읽는 층: 이유(사실→그래서) · 인사이트 3 · 점검 조건 · 짧은 한·중 표
            _r2 = _ca.get("reasons2") or {}
            for _k in (("sales", "base", "sns", "comp") if (_r2 or not core) else ()):   # core: reasons(한 줄)만 쓰므로 reasons2 는 적었을 때만
                _q = _r2.get(_k) or {}
                if not (_q.get("fact") or "").strip() or not (_q.get("so") or "").strip():
                    errs.append(f"plan_top.category.reasons2.{_k} — fact(사실·숫자)와 so(그래서·행동) 둘 다(R13)")
                else:
                    if len(_q["fact"]) > 40: errs.append(f"reasons2.{_k}.fact {len(_q['fact'])}자 — 40자 안(R13)")
                    if len(_q["so"]) > 32: errs.append(f"reasons2.{_k}.so {len(_q['so'])}자 — 32자 안(R13)")
            _it = _pt.get("insights_top") or []
            if len(_it) != 3:
                errs.append(f"plan_top.insights_top {len(_it)}개 — 3개(표만 봐서는 모르는 것)(R13)")
            for _i, _x in enumerate(_it):
                _tx = (_x.get("text") or "").strip()
                if not _tx or not (_x.get("so") or "").strip():
                    errs.append(f"plan_top.insights_top[{_i}] text(온전한 문장: 무엇이·어느 지역·어떤 지표·무엇 대비)·so 필요(R14)")
                elif len(_tx) > 170 or len(_x["so"]) > 70:
                    errs.append(f"plan_top.insights_top[{_i}] text ≤170·so ≤70자(R14)")
            _rk = _pt.get("risks") or []
            if not 2 <= len(_rk) <= 3:
                errs.append(f"plan_top.risks {len(_rk)}개 — 2~3개 {{what, check, then}}(R13)")
            for _i, _x in enumerate(_rk):
                for _k in ("what", "check", "then"):
                    if not (_x.get(_k) or "").strip():
                        errs.append(f"plan_top.risks[{_i}].{_k} 없음(R13)")
                    elif len(_x[_k]) > 70:
                        errs.append(f"plan_top.risks[{_i}].{_k} {len(_x[_k])}자 — 70자 안(R13)")
            for _i, _x in enumerate(_ca.get("kr_cn") or []):
                for _k in ("kor_s", "chn_s", "so_s"):
                    if not (_x.get(_k) or "").strip():
                        if not core:
                            errs.append(f"plan_top.category.kr_cn[{_i}].{_k} 없음 — 첫 화면용 짧은 글(R13)")
                    elif len(_x[_k]) > 26:
                        errs.append(f"plan_top.category.kr_cn[{_i}].{_k} {len(_x[_k])}자 — 26자 안(R13)")
            _ap = _pt.get("action_plan") or []
            if not core and not 4 <= len(_ap) <= 8:
                errs.append(f"plan_top.action_plan {len(_ap)}개 — 4~8개 {{when, who, what, ref}} 권고안 기준 결정 뒤 할 일(R13)")
            for _i, _x in enumerate(_ap):
                for _k in ("when", "who", "what"):
                    if not (_x.get(_k) or "").strip():
                        errs.append(f"plan_top.action_plan[{_i}].{_k} 없음(R13)")
            for _i, _d in enumerate(an.get("decisions") or []):
                _od = _d.get("options_detail") or []
                _labels = [o.get("label") for o in _od]
                if sorted(_labels) != sorted(_d.get("options") or []):
                    errs.append(f"decisions[{_i}].options_detail 의 label 이 options 와 같아야 함(선택지마다 하나)(R13)")
                for _j, _o in enumerate(_od):
                    if not (_o.get("effect") or "").strip():
                        errs.append(f"decisions[{_i}].options_detail[{_j}].effect 없음 — 이 안을 고르면 무엇이 몇에서 몇으로 바뀌나(R13)")
                    if not (_o.get("actions") or []):
                        errs.append(f"decisions[{_i}].options_detail[{_j}].actions 없음 — [{{when, who, what}}](R13)")
            _rv = ROOT / f"review/{item}.json"
            if _rv.exists():
                try:
                    _rvj = json.loads(_rv.read_text(encoding="utf-8"))
                    if not _rvj.get("final_check"):
                        errs.append("review: 최종 재검토(final_check) 없음 — 고친 화면을 새 독자가 다시 읽고 점수를 매겨야 한다(R13)")
                    else:
                        _fc = _rvj["final_check"]
                        _fsc = _fc.get("scores") or {}
                        _low = [k for k, v in _fsc.items() if isinstance(v, (int, float)) and v < 4]
                        if _low or (_fc.get("open") or []):
                            errs.append(f"review.final_check: 4점 미만 {_low} · 남은 문제 {len(_fc.get('open') or [])}건 — 고친 뒤 다시 재검토(R13)")
                except Exception as _e:
                    errs.append(f"review 파일 읽기 실패: {_e}")
        if _ct0:   # R10 화면 틀: 이유 4줄 · 한국·중국 차이 · 라이프스타일 한 줄
            _rs = _ca.get("reasons") or {}
            for _k, _nm in (("sales", "판매 시즌 판매(전년 대비)"), ("base", "기준 RAW 구성"), ("sns", "SNS · 검색"), ("comp", "경쟁사")):
                _v = (_rs.get(_k) or "").strip()
                if not _v:
                    errs.append(f"plan_top.category.reasons.{_k} 없음 — '{_nm}' 이유 한 줄(R10)")
                elif len(_v) > 90:
                    errs.append(f"plan_top.category.reasons.{_k} {len(_v)}자 — 90자 안 한 줄로(자세한 건 why)(R10)")
            _kc = _ca.get("kr_cn") or []
            if len(_kc) < 3:
                errs.append("plan_top.category.kr_cn 3개 이상 — 한국·중국이 다르게 팔린 점 [{topic, kor, chn, so}](R10)")
            for _i, _x in enumerate(_kc):
                for _k in ("topic", "kor", "chn", "so"):
                    if not ((_x.get(_k) or (_x.get("what") if core and _k == "topic" else None)) or "").strip():
                        errs.append(f"plan_top.category.kr_cn[{_i}].{_k} 없음(R10)")
            for _i, _x in enumerate(_pt.get("lifestyles") or []):
                _s = (_x.get("short") or "").strip()
                if not _s:
                    errs.append(f"plan_top.lifestyles[{_i}]({_x.get('value')}).short 없음 — 무엇을 할지 한 줄(R10)")
                elif len(_s) > 70:
                    errs.append(f"plan_top.lifestyles[{_i}]({_x.get('value')}).short {len(_s)}자 — 70자 안(R10)")
        _LS = _pt.get("lifestyles") or []
        _mt = {x.get("value"): x.get("models_to") or 0 for x in _LS}
        _rm = {x.get("value"): {r: ((x.get("regions") or {}).get(r) or {}).get("models_to") for r in ("KOR", "CHN")} for x in _LS}
        _ct = _pt.get("cells")
        if (_sc["category"].get("cells") or {}).get("rows"):   # R12: F/W(발주 전)도 칸 단위 배분
            if not _ct:
                errs.append("plan_top.cells 없음 — 칸(라이프스타일 × 핏)별 권장 모델 수 [{lifestyle, fit, models_to}] (3-V ④)")
            else:
                for _v, _m in _mt.items():
                    _s = sum(c.get("models_to") or 0 for c in _ct if c.get("lifestyle") == _v)
                    if _s != _m:
                        errs.append(f"plan_top.cells: {_v} 칸 모델 합 {_s} ≠ lifestyles.models_to {_m}(3-V ④)")
        _al = {k: v for k, v in V2PA["life"].items() if not k.startswith("_")} if V2PA else _sm.alloc(_sc, _mt, _rm, _ct)
        for i, x in enumerate(_LS):
            o = _al.get(x.get("value")) or {}
            for rg in ("KOR", "CHN"):
                want = o.get(rg)
                got = ((x.get("regions") or {}).get(rg) or {}).get("volume_to")
                if want is None:
                    if got not in (None, 0):
                        errs.append(f"plan_top.lifestyles[{i}]({x.get('value')}).regions.{rg}.volume_to {got} — 판매 이력이 없어 계산 불가 → null + note '계산 불가(판매 이력 없음)'(3-U)")
                elif got is None or abs(got - want) > 1:
                    errs.append(f"plan_top.lifestyles[{i}]({x.get('value')}).regions.{rg}.volume_to {got} — 계산식 값 {want}({_ALN})(3-U)")
                if want:
                    allowed_v.add(round(want))
            for _cr in (o.get("cells") or {}).values():   # 칸별 계산 물량(지역별·한국+중국 합)도 계산식 값
                for _k in ("KOR", "CHN"):
                    if _cr.get(_k):
                        allowed_v.add(round(_cr[_k]))
                allowed_v.add(round((_cr.get("KOR") or 0) + (_cr.get("CHN") or 0)))
            if not V2PA and o.get("share_kc") is not None and abs((x.get("share_to") or 0) - o["share_kc"]) > 0.6:
                errs.append(f"plan_top.lifestyles[{i}]({x.get('value')}).share_to {x.get('share_to')} — 계산식 값 {o['share_kc']}(한국+중국 물량 비중)(3-U)")
        for k in ("KOR", "CHN", "ETC", "total"):
            allowed_v.add(round(_pl[k] or 0))
        for _o in _al.values():   # 3-W 칸 계산의 출발 물량(27S 발주·26S 입고·모델당 발주)
            for _cr in ((_o or {}).get("cells") or {}).values() if isinstance(_o, dict) else []:
                for _cc in (_cr.get("calc") or {}).values():
                    for _k in ("base", "ord27", "stor26", "vol", "per_model", "per_model_median", "per_model_next"):   # 12/16: scale 결과의 모델당 물량도 계산식 값(문장에 쓸 수 있게)
                        if isinstance(_cc.get(_k), (int, float)) and _cc.get(_k):
                            allowed_v.add(round(_cc[_k]))
    try:   # 결정 선택지별 물량(화면 코드와 같은 계산)도 계산식 값
        _spb = _ilu.spec_from_file_location("bs_mod", ROOT / "scripts" / "build_site.py"); _bs = _ilu.module_from_spec(_spb); _spb.loader.exec_module(_bs)
        _pa = V2PA if V2PA else (_bs.plan_alloc(pack, an) or {})   # v2 페이지는 acc_v2 선택지 물량(기존 계산은 돌리지 않음 — review/_decision_check.json 을 덮지 않게)
        for _dv in (_pa.get("dec") or {}).values():
            for _x in _dv.values():
                for _k in ("KOR", "CHN", "ETC", "total"):
                    if _x.get(_k):
                        allowed_v.add(round(_x[_k]))
                if _pl and _x.get("total") and _pl.get("total"):
                    allowed_v.add(abs(round(_x["total"] - _pl["total"])))
    except Exception as _e:  # noqa: BLE001
        warns.append(f"결정 선택지 물량 계산 실패: {_e}")
    # 글에 나온 'N장' 은 실제 자료(pack) 숫자이거나 계산식 결과여야 한다
    def _nums(o, acc):
        if isinstance(o, dict):
            for v in o.values():
                _nums(v, acc)
        elif isinstance(o, list):
            for v in o:
                _nums(v, acc)
        elif isinstance(o, (int, float)) and not isinstance(o, bool):
            acc.add(abs(round(o)))   # 12/6: 감소 값(−N)도 'N장'으로 쓸 수 있게 절댓값
    _nums(pack, allowed_v)
    allowed_v |= {abs(a) for a in list(allowed_v)}
    # 12/6: 팩 글자 값 안에 'N장/Npcs' 로 적힌 자료 수량(예: 전략서 요약 속 '목표 발주 N pcs')도 자료 값
    def _strs(o):
        if isinstance(o, dict):
            for v in o.values():
                yield from _strs(v)
        elif isinstance(o, list):
            for v in o:
                yield from _strs(v)
        elif isinstance(o, str) and ("장" in o or "pcs" in o):
            yield o
    for _t in _strs(pack):
        for _m in re.finditer(r"(\d{1,3}(?:,\d{3})+|\d{3,})\s*(?:장|pcs)", _t):
            allowed_v.add(int(_m.group(1).replace(",", "")))
    # 12/6: derived 의 합·차(+·− 만, 모든 항이 자료·계산식 값, 계산 결과 = value)는 계산식 값으로 인정(3-U '차이는 derived 에 계산식')
    for _ in range(2):   # 합의 합까지 한 단계 더
        for _d in an.get("derived") or []:
            _ex = str((_d or {}).get("expr") or "").replace(",", "").replace(" ", "")
            if not _ex or not re.fullmatch(r"\(?-?\d+(?:\.\d+)?\)?(?:[+\-]\(?\d+(?:\.\d+)?\)?)+", _ex):
                continue
            _ops = [abs(round(float(t))) for t in re.findall(r"\d+(?:\.\d+)?", _ex)]
            try:
                _val = float(eval(_ex, {"__builtins__": {}}))   # 숫자와 + − 괄호만 통과한 식
            except Exception:  # noqa: BLE001
                continue
            if all(any(abs(o_ - a) <= max(1, a * 0.001) for a in allowed_v if a) for o_ in _ops) and abs(_val - float(_d.get("value") or 0)) <= 1:
                allowed_v.add(abs(round(_val)))
    for _nm, _n in _derived_unknown:
        if not any(abs(float(_n) - a) <= max(1, a * 0.001) for a in allowed_v if a):
            warns.append(f"derived '{_nm}' 식의 숫자 {_n} 출처 불명")
    PCS = re.compile(r"(\d{1,3}(?:,\d{3})+|\d{3,})\s*(?:장|pcs)(?![A-Za-z])")   # 12/6: 'pcs' 로 쓴 숫자도 3-U 검사(전에는 '장'만 봐서 빠져나감)
    bad_pcs = []
    for p_, s_ in walk_texts(an):
        if any(k in p_ for k in (".cites", ".evidence", "glossary", "derived", "news[", ".ref")):
            continue
        for m_ in PCS.finditer(s_):
            v_ = int(m_.group(1).replace(",", ""))
            if not any(abs(v_ - a) <= max(1, a * 0.001) for a in allowed_v if a):
                bad_pcs.append((p_, m_.group(0), s_[max(0, m_.start() - 30):m_.end() + 10]))
    for p_, g_, ctx in bad_pcs[:40]:
        errs.append(f"{p_}: '{g_}' 는 자료·계산식에 없는 장수 — 지우거나 계산식 값으로: '…{ctx}…'(3-U)")
    if len(bad_pcs) > 40:
        errs.append(f"… 계산식에 없는 장수 {len(bad_pcs) - 40}개 더(3-U)")
    # 3-V: 잘 팔린 칸 점검 — plan_top.category.hits_why 가 잘 팔린 칸마다 답한다
    _cl = (((_sc.get("category") or {}).get("cells")) or {}).get("rows") or []
    if _cl and _pt and (not core or (_pt.get("category") or {}).get("hits_why")):
        hw = ((_pt.get("category") or {}).get("hits_why")) or ""
        if not hw:
            errs.append("plan_top.category.hits_why 없음 — '잘 팔린 상품은 더 늘리나?' 칸 점검 표에 답하는 2~3문장(3-V)")
        for r_ in _cl:
            if r_.get("hit") and r_.get("n_cy"):
                if r_["lifestyle"] not in hw or r_["fit"] not in hw:
                    errs.append(f"plan_top.category.hits_why: 잘 팔린 칸 '{r_['lifestyle']} × {r_['fit']}'({r_.get('verdict')})에 대한 답이 없음(3-V)")
    # 3-T ③: 판매율·판매 비중·물량·입고·발주 숫자를 말하는 문장은 지역(한국·중국·동남아·전체)을 밝힌다
    REGW = re.compile(r"한국|중국|동남아|전체|세 지역|합계|티몰|무신사|네이버|타오바오|도우인|국내|전 지역|지역별|매장")
    NUMW = re.compile(r"(판매율|판매 비중|입고|물량|발주)[^.。]{0,18}?\d(?!\d*[SFW])|\d[\d,.]*\s*(%|장)\s*[^.。]{0,6}(판매율|판매 비중|입고|물량)")
    SKIP_ = (".cites", ".evidence", "glossary", ".images", "derived", "news[", ".low_samples", ".value", ".ref", "voc", "sns", "market.", "competitors", "hits_table")
    reg_miss = []
    for p_, s_ in walk_texts(an):
        if any(k in p_ for k in SKIP_):
            continue
        for sen in re.split(r"(?<=[.。!?])\s+", s_):
            if NUMW.search(sen) and not REGW.search(sen):
                reg_miss.append((p_, sen[:70]))
    for p_, sen in reg_miss[:40]:
        errs.append(f"{p_}: 숫자에 지역이 없음 — 앞에 한국·중국·전체를 붙인다: '{sen}'(3-T ③)")
    if len(reg_miss) > 40:
        errs.append(f"… 지역 없는 숫자 문장 {len(reg_miss) - 40}개 더(3-T ③)")
    rv_ = ROOT / "review" / f"{item}.json"
    if not rv_.exists():
        warns.append(f"독자 검토(review/{item}.json) 없음 — READER_REVIEW.md 단계(3-T ⑤)")
    else:
        rvj = json.loads(rv_.read_text(encoding="utf-8"))
        open_ = [r for r in rvj.get("items") or [] if not r.get("resolution")]
        if open_:
            errs.append(f"독자 검토 {len(open_)}건 미해결 — review/{item}.json 각 항목에 resolution(고친 문장 또는 남긴 이유)(3-T ⑤)")
    # 3-Q: 모호한 동사는 'n개 → m개' 없이 쓰지 않는다
    VAGUE = re.compile(r"되돌|회복|보강|강화|효율화|최적화|재편|정비|손본|키운다|키웁니다|키우고|힘을 싣|무게를 두|집중한다|집중합니다|집중하고")
    COUNT = re.compile(r"\d+\s*개\s*(에서|→|->|로|를)\s*\d*|\d+\s*→\s*\d+")
    acts = [("directions.answer", dr.get("answer")), ("verdict.do", (an.get("verdict") or {}).get("do"))]
    acts += [(f"directions.region_split.{k}", v) for k, v in (dr.get("region_split") or {}).items()]
    acts += [(f"parts.{k}.strategy[{j}]", s_) for k, q in pts_.items() for j, s_ in enumerate((q or {}).get("strategy") or [])]
    for i, l in enumerate((an.get("strategy") or {}).get("lines") or []):
        acts += [(f"strategy.lines[{i}].plan.{k}", v) for k, v in (l.get("plan") or {}).items() if isinstance(v, str)]
    def _strs(o, p):
        if isinstance(o, str):
            yield p, o
        elif isinstance(o, dict):
            for k, v in o.items():
                if k not in ("evidence", "cites", "products", "styles", "styles_27f", "images", "remove", "add", "modify", "trace", "move", "value", "part_cd"):
                    yield from _strs(v, f"{p}.{k}")
        elif isinstance(o, list):
            for i, v in enumerate(o):
                yield from _strs(v, f"{p}[{i}]")
    seen_ = {p for p, _ in acts}
    for k in ("strategy", "decisions", "bridge", "next_plan", "gaps", "plan_top"):
        acts += [x for x in _strs(an.get(k), k) if x[0] not in seen_]
    acts += [("situation.so_what", sit.get("so_what")), ("directions.headline", dr.get("headline")), ("directions.giveup", dr.get("giveup"))]
    acts += [x for x in _strs(dr.get("items"), "directions.items")]
    for path_, s_ in acts:
        for sent in re.split(r"(?<=[다.])\s+|;|·\s", s_ or ""):
            if VAGUE.search(sent) and not COUNT.search(sent):
                errs.append(f"{path_}: 모호한 동사('{VAGUE.search(sent).group(0)}')에 'n개에서 m개로'가 없음 — {sent[:50]}(3-Q)")
    for i, x in enumerate(dr.get("cross_checks") or []):
        for f_ in ("source", "they_say", "we_say", "why_differ"):
            if not x.get(f_):
                errs.append(f"directions.cross_checks[{i}].{f_} 없음(3-P ④)")
    if item == "DJ" and len(dr.get("cross_checks") or []) < 1:
        errs.append("DJ: directions.cross_checks 에 [43] DJ AGENT 대조 1개 이상(3-P ④)")
    _all = json.dumps(an, ensure_ascii=False)
    if re.search(r"DS ?LAB|\[44\]", _all, re.I) and item == "DJ":
        errs.append("DS LAB 공유본([44])은 이전 category_ai를 참고해 만든 자료라 근거로 쓰지 않는다(2026-12-03 사용자 지시) — 언급·인용 삭제")
    for path_, t in cards:
        n_ = len(set(CODE_RE.findall(t)))
        if n_ > 2:
            errs.append(f"{path_}: 모델 {n_}개 언급 — 라벨값 중심, 모델은 예시 2개까지(3-M ①)")
    # 7차: 한국·중국 분리 · 지역별 답 · 용어 풀이 · 상품 카드 · 비교 기준 · 시나리오 손실 근거 · 미입력 판정
    rv = sit.get("region_view") or {}
    for k in (() if core else ("headline", "both", "korea", "china", "weak", "growth")):
        if not rv.get(k):
            errs.append(f"situation.region_view.{k} 없음 — 한국·중국 분리 진단(규칙서 3-F ①)")
    if not core and len(rv.get("evidence") or []) < 6:
        errs.append(f"situation.region_view 근거 6개 이상 필요(현재 {len(rv.get('evidence') or [])})")
    br_ = (pack.get("internal") or {}).get("brand_region") or {}
    me_, med_ = br_.get("this") or {}, br_.get("chn_share_median")
    if me_ and med_ is not None and (me_.get("chn_share") or 0) < med_ + 5:
        _vd = an.get("verdict") or {}
        _cands = [("situation.headline", sit.get("headline")), ("directions.answer", dr.get("answer")), ("directions.headline", dr.get("headline"))]
        _cands += [(f"verdict.{k}", _vd.get(k)) for k in ("do", "because", "watch")]
        _cands += [(f"situation.points[{i}].{k}", p.get(k)) for i, p in enumerate(sit.get("points") or []) for k in ("title", "text")]
        for path_, txt_ in _cands:
            if txt_ and re.search(r"중국\S{0,6}\s?\S{0,6}(비중|차지|쏠)", txt_):
                errs.append(f"{path_}: 중국 비중을 특징으로 씀 — 이 아이템 {me_.get('chn_share')}%는 MLB 의류 아이템 중간값 {med_}%와 비슷하다(3-F ①)")
    rs = dr.get("region_split") or {}
    for k in (() if core else ("한국", "중국")):
        v = rs.get(k)
        if not v:
            errs.append(f"directions.region_split['{k}'] 없음 — 지역별 집중 한 줄(3-F ②)")
        elif len(v) > 35:
            errs.append(f"directions.region_split['{k}'] {len(v)}자 — 35자 이내")
    terms = dr.get("answer_terms") or []
    tnames = [x.get("term", "") for x in terms]
    for x in terms:
        if not x.get("term") or not x.get("means"):
            errs.append("directions.answer_terms: term·means 필요")
    VAGUE = ["기본형", "베이직", "트렌드형", "쉘형", "올드머니", "기본 사양", "팔린 사양", "팔린 유형", "1위 사양"]
    top_txt = " ".join([dr.get("answer") or "", " ".join(rs.values()) if rs else "", (an.get("verdict") or {}).get("do") or ""])
    for w in VAGUE:
        if w in top_txt and not any(w in tn or tn in w for tn in tnames if tn):
            errs.append(f"맨 위 문장의 '{w}'가 무엇인지 answer_terms 에 라벨로 풀어야 함(3-F ③)")
    cy_codes = {x["part_cd"] for x in pack["internal"]["styles"]["cy_all"]}
    all_codes = cy_codes | {x["part_cd"] for x in pack["internal"]["styles"]["ny_all"]}
    for i, p in enumerate(pts):
        pr = p.get("products") or []
        _need = min(3, len(cy_codes))   # 12/6: 판매 시즌 품번이 3개 미만인 작은 아이템(PD 2개)은 있는 만큼
        if p.get("source") in ("자사 판매", "지역", "라벨") and not _need <= len(pr) <= 6:
            errs.append(f"situation.points[{i}]({p.get('source')}): products 판매 시즌 품번 {_need}~6개 필요(현재 {len(pr)}) — 사진 카드(3-F ④)")
        for c in pr:
            if c not in cy_codes:
                errs.append(f"situation.points[{i}].products: {c} 는 pack 판매 시즌 품번이 아님")
    for i, d in enumerate(items):
        for c in d.get("products") or []:
            if c not in all_codes:
                errs.append(f"directions.items[{i}].products: {c} 는 pack 품번이 아님")
    BARE_AVG = re.compile(r"(?:^|(?<=[(,·])|(?<=[로은는이가을를고며서다와과도] ))평균(?=[\s0-9(의보다과와을를은는이가,)]|$)")
    tops = [("situation.headline", sit.get("headline")), ("directions.answer", dr.get("answer")), ("directions.headline", dr.get("headline")),
            ("verdict.do", (an.get("verdict") or {}).get("do")), ("verdict.because", (an.get("verdict") or {}).get("because"))]
    tops += [(f"directions.logic[{i}]", x.get("text")) for i, x in enumerate(dr.get("logic") or [])]
    tops += [(f"situation.region_view.{k}", rv.get(k)) for k in ("headline", "both", "korea", "china", "weak", "growth")]
    for path_, txt_ in tops:
        if txt_ and BARE_AVG.search(txt_):
            m_ = BARE_AVG.search(txt_)
            errs.append(f"{path_}: '평균'만 쓰면 무엇의 평균인지 모름 — '다운 전체 평균'·'경량 평균'·'한국 평균'처럼(3-F ⑤): …{txt_[max(0, m_.start() - 15):m_.end() + 12]}…")
    for i, x in enumerate((an.get("strategy") or {}).get("scenarios") or []):
        for k in ("drops", "sales_at_risk", "fallback"):
            if not x.get(k):
                errs.append(f"strategy.scenarios[{i}]({x.get('name')}): {k} 없음 — 손실 판단 근거(3-F ⑦)")
    axk = {a["key"]: a for a in pack["internal"]["axes"]}
    for i, c in enumerate(an.get("plan_check") or []):
        a = axk.get(c.get("axis"))
        if a and (a.get("tba_ny_pct") or 0) >= 50 and c.get("status") in ("정합", "점검"):
            errs.append(f"plan_check[{i}] {c.get('axis')}·{c.get('value')}: 기준 구성 {a.get('tba_ny_pct')}% 미입력인데 '{c.get('status')}' — '입력 보완'으로(3-F ⑥)")
    # 6차: 두 줄 헤드라인 · 용어 · 기사 활용
    if len(sit.get("headline") or "") > 50:
        errs.append(f"situation.headline {len(sit['headline'])}자 — 50자 이내로(지금 상황 한 문장)")
    ans = dr.get("answer") or ""
    if not ans and not core:
        errs.append("directions.answer 없음 — 다음 시즌 답 한 문장(45자 이내)")
    elif len(ans) > 45:
        errs.append(f"directions.answer {len(ans)}자 — 45자 이내로")
    BAN = re.compile(r"η²|설명력|(?<![가-힣])지수|\bTTL\b|\bKOR\b|\bCHN\b|\bSEA\b|YoY|\bTBA\b|\bpack\b|가중|중위")
    CODE = re.compile(r"^(TTL|KOR|CHN|SEA|TBA)$")
    def _ban(o, path=""):
        if isinstance(o, dict):
            for k, v in o.items():
                if k in ("evidence", "ref", "src", "img", "url", "derived", "id", "key", "axis", "links", "plan_ids"):
                    continue
                _ban(v, f"{path}.{k}")
        elif isinstance(o, list):
            for i, v in enumerate(o):
                _ban(v, f"{path}[{i}]")
        elif isinstance(o, str) and not CODE.match(o.strip()):
            m = BAN.search(o)
            if m:
                errs.append(f"{path}: 담당자가 모르는 용어 '{m.group()}' — 쉬운 말로(규칙서 3-E ②): …{o[max(0, m.start() - 15):m.end() + 15]}…")
    _ban(an)
    wf = ROOT / f"research/{item}_web.md"
    if wf.exists():
        part = wf.read_text(encoding="utf-8").split("## 출처 목록", 1)[-1]
        all_web = set(re.findall(r"^\s*-?\s*\[(\d+)\]", part, re.M))
        used_web = set()
        def _web(o):
            if isinstance(o, dict):
                if o.get("src") == "web":
                    used_web.update(re.findall(r"\d+", str(o.get("ref"))))
                for v in o.values():
                    _web(v)
            elif isinstance(o, list):
                for v in o:
                    _web(v)
        _web(an)
        used_web &= all_web
        # 12/6: S/S·F/W 두 페이지가 한 조사 파일을 같이 쓰면(WS_web.md) 다른 시즌 절에서만 쓰인 출처는 분모에서 뺀다
        body = wf.read_text(encoding="utf-8").split("## 출처 목록", 1)[0]
        secs = re.split(r"^(#{2,3} .*)$", body, flags=re.M)
        if re.search(r"F/W|가을·겨울", body) and re.search(r"S/S|봄·여름", body):
            ss_page = bool(re.search(r"_\d\dS$", str(an.get("stem") or item)))
            SS_H, FW_H = re.compile(r"S/S|봄·여름|SS2\d"), re.compile(r"F/W|가을·겨울|FW2\d")
            own, other, h2, h3 = set(), set(), "", ""
            for chunk in secs:
                if re.match(r"^## ", chunk or ""):
                    h2, h3 = chunk, ""
                    continue
                if re.match(r"^### ", chunk or ""):
                    h3 = chunk
                    continue
                h = h3 if (SS_H.search(h3) or FW_H.search(h3)) else h2
                refs = set(re.findall(r"\[(\d+)\]", chunk or ""))
                is_ss, is_fw = bool(SS_H.search(h)), bool(FW_H.search(h))
                if is_ss and not is_fw:
                    (own if ss_page else other).update(refs)
                elif is_fw and not is_ss:
                    (other if ss_page else own).update(refs)
                else:   # 시즌 없는 절(경쟁사 표 등): 줄 단위로 시즌 글자를 본다
                    LSS = re.compile(r"\(S/S\)|26S|27S|SS2\d|봄|여름|린넨|시어서커|냉감")
                    LFW = re.compile(r"\(F/W\)|26F|27F|FW2\d|가을|겨울|플란넬|코듀로이")
                    for ln_ in (chunk or "").splitlines():
                        r_ = set(re.findall(r"\[(\d+)\]", ln_))
                        if not r_:
                            continue
                        ss_, fw_ = bool(LSS.search(ln_)), bool(LFW.search(ln_))
                        if ss_ and not fw_:
                            (own if ss_page else other).update(r_)
                        elif fw_ and not ss_:
                            (other if ss_page else own).update(r_)
                        else:
                            own.update(r_)
            only_other = (other - own) & all_web
            if only_other:
                all_web = all_web - only_other
                used_web &= all_web
        if all_web and len(used_web) / len(all_web) < 0.7 and not core:
            miss = sorted(all_web - used_web, key=int)
            errs.append(f"기사 활용 부족: 조사한 출처 {len(all_web)}개 중 {len(used_web)}개만 인용(70% 이상 필요) — 안 쓴 번호 {miss}")
        warns.append(f"기사 활용: 조사 출처 {len(all_web)}개 중 {len(used_web)}개 인용")
        nw = an.get("news") or []
        if not core and not 8 <= len(nw) <= 12:
            errs.append(f"news(기사로 본 시장) 8~12건 필요(현재 {len(nw)})")
        regs = [x.get("region") for x in nw]
        for rg in (() if core else ("한국", "중국", "글로벌")):
            if regs.count(rg) < 2:
                errs.append(f"news: '{rg}' 기사 2건 이상 필요(현재 {regs.count(rg)})")
        ok_ids = {x.get("id") for x in (dr.get("items") or [])} | {x.get("id") for x in an.get("next_plan") or []}
        for i, x in enumerate(nw):
            for k in ("region", "date", "fact", "meaning"):
                if not x.get(k):
                    errs.append(f"news[{i}]: {k} 없음")
            if x.get("region") not in ("한국", "중국", "글로벌"):
                errs.append(f"news[{i}]: region 은 한국·중국·글로벌 중 하나")
            if not any(e.get("src") == "web" for e in x.get("evidence") or []):
                errs.append(f"news[{i}]: 웹 근거(src: web) 필요")
            for l in x.get("links") or []:
                if l not in ok_ids:
                    errs.append(f"news[{i}]: links {l} 는 방향(R)·제안(P) id 가 아님")
    # 자료 활용 범위: 묶음별 인용 수
    POOLS = [("사내 요약", r"^internal\.summary"), ("라벨 축", r"^internal\.axes"), ("스타일 목록", r"^internal\.styles"), ("컬러", r"^internal\.color"),
             ("중국 VOC", r"^voc_chn"), ("무신사 후기", r"^market\.musinsa\.reviews"), ("무신사", r"^market\.musinsa\.(?!reviews)"),
             ("경쟁사 카탈로그", r"^market\.competitors"), ("인스타", r"^sns"), ("공통 기준", r"^common_axes"), ("전략서", r"^strategy"), ("회의 원문", r"^dna"), ("브랜드 DNA", r"^brand_dna"), ("중국 지사 리포트", r"^china_weekly")]
    refs, n_web = [], 0
    def _collect(o):
        nonlocal n_web
        if isinstance(o, dict):
            if "src" in o and "ref" in o:
                if o["src"] == "web":
                    n_web += 1
                else:
                    refs.append(str(o["ref"]))
            for v in o.values():
                _collect(v)
        elif isinstance(o, list):
            for v in o:
                _collect(v)
    _collect(an)
    cover = {}
    for nm, pat in POOLS:
        cover[nm] = sum(1 for r in refs if re.search(pat, r))
    cover["웹 기사"] = n_web
    empty = {"전략서": not pack.get("strategy"), "회의 원문": not pack.get("dna"), "브랜드 DNA": not pack.get("brand_dna"), "중국 지사 리포트": not pack.get("china_weekly") or bool(pack["meta"].get("acc")),   # 용품: 중국 지사 리포트에 아이템 자료 없음(12/5)
             "중국 VOC": not pack.get("voc_chn"),
             "무신사 후기": not (pack["market"]["musinsa"].get("reviews") or {}).get("themes"), "컬러": not pack["internal"].get("color")}
    MIN = {"라벨 축": 40, "스타일 목록": 15, "무신사": 8, "경쟁사 카탈로그": 6, "인스타": 6, "웹 기사": 12, "중국 VOC": 4, "공통 기준": 4, "컬러": 3, "무신사 후기": 3, "사내 요약": 6, "전략서": 3, "회의 원문": 2, "브랜드 DNA": 6, "중국 지사 리포트": 10}
    if len(pack.get("market_items") or {}) < MKT_SCARCE:   # 12/6: 시장 상품 희소 — 시장 묶음 최소 인용을 3으로
        for _k in ("무신사", "경쟁사 카탈로그", "인스타"):
            if _k in MIN:
                MIN[_k] = min(MIN[_k], 3)
        warns.append(f"시장 상품 희소 모드: market_items {len(pack.get('market_items') or {})}개 — 시장 인용 최소 수를 있는 만큼으로 낮춤(페이지에 '시장 자료 없음 — 이유'를 밝혔는지 독자 검토에서 확인)")
    for nm, need in ({} if core else MIN).items():
        if empty.get(nm):
            continue
        if cover.get(nm, 0) < need:
            errs.append(f"자료 활용 부족: '{nm}' 인용 {cover.get(nm, 0)}개 (최소 {need}개) — pack의 이 묶음을 분석에 쓸 것")
    warns.append("자료 묶음별 인용 수: " + " · ".join(f"{k} {v}" for k, v in cover.items()))
    br = an.get("bridge")
    if not br:
        errs.append("bridge(모델 수 다리표) 없음")
    else:
        if br.get("start") != ny_total:
            errs.append(f"bridge.start {br.get('start')} ≠ 27F RAW 모델 수 {ny_total}")
        tot = br.get("start", 0) + sum(st.get("delta", 0) for st in br.get("steps") or [])
        if tot != br.get("end"):
            errs.append(f"bridge: start+Σdelta = {tot} ≠ end {br.get('end')}")
        seen_rm = {}
        for i, st in enumerate(br.get("steps") or []):
            rm = st.get("remove") or []
            chk_parts(rm, f"bridge.steps[{i}].remove", only_ny=True)
            for pc in rm:
                if pc in seen_rm:
                    errs.append(f"bridge: {pc} 가 steps[{seen_rm[pc]}]·[{i}]에서 두 번 빠짐")
                seen_rm[pc] = i
            if st.get("delta", 0) < 0 and len(rm) != -st["delta"]:
                warns.append(f"bridge.steps[{i}] delta {st['delta']} ≠ 빼는 품번 {len(rm)}개")
            adds = st.get("add") or []
            if st.get("delta", 0) > 0 and len(adds) != st["delta"]:
                errs.append(f"bridge.steps[{i}] 신규 +{st['delta']}개인데 add(신규 모델 라벨) {len(adds)}개 — 매트릭스에 놓을 수 없음")
            for j, ad in enumerate(adds):
                if not ad.get("name"):
                    errs.append(f"bridge.steps[{i}].add[{j}] name 없음")
                if ad.get("like") and ad["like"] not in parts:
                    errs.append(f"bridge.steps[{i}].add[{j}] like 품번 {ad['like']} pack에 없음")
                if not ad.get("like") and not ad.get("labels"):
                    errs.append(f"bridge.steps[{i}].add[{j}] like 또는 labels 필요")
            chk_parts(st.get("modify"), f"bridge.steps[{i}].modify", only_ny=True)
            for pc in st.get("modify") or []:
                if pc in seen_rm:
                    errs.append(f"bridge: {pc} 는 빼는 모델인데 사양 변경(modify)에도 있음")
            if st.get("plan_id") and st["plan_id"] not in {x.get("id") for x in an.get("next_plan") or []}:
                errs.append(f"bridge.steps[{i}] plan_id {st['plan_id']} 없음")
    gap_ids = {g.get("id") for g in an.get("gaps") or []}
    for i, x in enumerate(an.get("next_plan") or []):
        for k in ("name", "plain"):
            if not x.get(k):
                errs.append(f"next_plan[{i}] {k}(쉬운 우리말 제목·한 줄 설명) 없음")
        if len(x.get("plain") or "") > 110:
            warns.append(f"next_plan[{i}] plain {len(x['plain'])}자 — 두 문장·100자 안팎으로")
        for g in x.get("gap_ids") or []:
            if g not in gap_ids:
                errs.append(f"next_plan[{i}] gap_ids {g} 없음")
    plan_ids = {x.get("id") for x in an.get("next_plan") or []}
    for i, d in enumerate(an.get("decisions") or []):
        if d.get("recommend") not in (d.get("options") or []):
            warns.append(f"decisions[{i}] 권고안이 선택지에 없음")
        for pid in d.get("plan_ids") or []:
            if pid not in plan_ids:
                errs.append(f"decisions[{i}] plan_ids {pid} 없음")
    if "bridge" in json.dumps({k: v for k, v in an.items() if k not in ("bridge", "derived")}, ensure_ascii=False).replace('"src"', ""):
        for sect in ("summary", "next_plan", "decisions", "gaps"):
            if "bridge" in json.dumps([{k: v for k, v in x.items() if k != "evidence"} for x in an.get(sect) or []], ensure_ascii=False):
                errs.append(f"{sect}: 화면 문장에 내부 용어 'bridge' — '모델 수 변화표'로 쓴다")
    try:   # 12/6 사실 대조(독립 재검토 오류 종류): TAG 범위·RAW 모델 수·지역 판매율·순위·S/S 의 F/W 근거
        errs += _fact_checks(item, an, pack)
    except Exception as _efc:  # noqa: BLE001
        warns.append(f"사실 대조 검사 실패: {_efc}")
    return errs, warns, n_ev


# ═══ 12/6 사실 대조 검사(독립 재검토에서 찾은 오류 종류 — review/_independent_findings_1206.md) ═══
# 확실한 패턴만 본다: TAG 범위 · RAW 모델 수 · 지역 판매율 · '가장 많이 늘리는 칸' · S/S 페이지의 F/W 근거
_FC_SKIP = {"evidence", "refs", "derived", "styles", "styles_27f", "gap_ids", "plan_ids", "winners", "losers", "img", "url", "links", "cites", "trace", "glossary"}
_FC_SEG = re.compile(r"(?<!\d)\.\s+|\s·\s|;\s|\n")
_FC_RNG = re.compile(r"(\d[\d,]*(?:\.\d)?)\s*(만\s*)?(원|위안)?\s*[~∼]\s*(\d[\d,]*(?:\.\d)?)\s*(만\s*)?(원|위안)")
_FC_MKT = re.compile(r"티몰|무신사|경쟁|가운데|상위|카탈로그|브랜드|FILA|Nike|나이키|아디다스|lululemon|룰루레몬|MISS|ONLY|MO&Co|기사|시장|유니클로")
_FC_CHG = re.compile(r"제외|내림|내립|낮춤|낮춘|낮춰|낮춥|올림|올린|올려|올립|조정|바꿔|바꾼|바꾸|바꿉")
_FC_AX = ("lifestyle", "FIT_INFO1", "NECK_TYPE", "GRAPHIC", "PRDT_WEIGHT", "SLOT2_NM", "WEAVE", "TYPE", "LENGTH_NM")
_FC_GEN = {"여성": "women's", "남성": "men's"}


def _fc_leaves(o, p="", ctx=None):
    """화면 문장(문자열 잎) + 문맥 라이프스타일(strategy.lines[].line · plan_top.lifestyles[].value)."""
    if isinstance(o, dict):
        c = o.get("line") if isinstance(o.get("line"), str) else (o.get("value") if ("models_to" in o and isinstance(o.get("value"), str)) else ctx)
        for k, v in o.items():
            if k in _FC_SKIP:
                continue
            yield from _fc_leaves(v, f"{p}.{k}", c)
    elif isinstance(o, list):
        for i, v in enumerate(o):
            yield from _fc_leaves(v, f"{p}[{i}]", ctx)
    elif isinstance(o, str):
        yield p, o, ctx


def _fact_checks(item, an, pack):
    errs = []
    st_ = (pack.get("internal") or {}).get("styles") or {}
    ny = st_.get("ny_all") or []
    if not ny:
        return errs
    base = (pack.get("meta") or {}).get("ny") or ""
    plan = ((pack.get("meta") or {}).get("seasons") or {}).get("plan") or ""
    lifes = sorted({(x.get("labels") or {}).get("lifestyle") for x in ny} - {None, "", "TBA"}, key=len, reverse=True)
    PT = an.get("plan_top") or {}
    LSD = {x.get("value"): x for x in PT.get("lifestyles") or [] if isinstance(x.get("value"), str)}
    leaves = list(_fc_leaves(an))

    # ① TAG 범위 — 문장의 'TAG/정가/RAW a~b원(위안)' 이 그 라이프스타일(없으면 RAW 전체)·지역의 기준 시즌 RAW 실제 TAG 와 맞나
    def _prices(life, cur, scope):
        k = "tag_price" if cur == "원" else "tag_price_chn"
        out = set()
        for x in ny:
            if life and (x.get("labels") or {}).get("lifestyle") != life:
                continue
            o = {"KOR": x.get("ord_kor") or 0, "CHN": x.get("ord_chn") or 0}.get(scope)
            if o is None:
                o = (x.get("ord_kor") or 0) + (x.get("ord_chn") or 0) + (x.get("ord_gvl") or 0)
            if o > 0 and x.get(k):
                out.add(float(x[k]))
        return sorted(out)
    def _covers(seg, cur, pr):
        got = []
        for mm in re.finditer(r"(\d[\d,]*(?:\.\d)?)\s*(만\s*)?" + cur, seg):
            got.append(float(mm.group(1).replace(",", "")) * (10000 if mm.group(2) else 1))
        for mm in _FC_RNG.finditer(seg):
            if mm.group(6) == cur:
                got.append(float(mm.group(1).replace(",", "")) * (10000 if (mm.group(2) or mm.group(5)) and float(mm.group(1).replace(",", "")) < 1000 else 1))
        return bool(got) and min(got) == pr[0] and max(got) == pr[-1]
    for p, t, ctx in leaves:
        for seg in _FC_SEG.split(t):
            for m in _FC_RNG.finditer(seg):
                cur = m.group(6)
                b = float(m.group(4).replace(",", "")) * (10000 if m.group(5) else 1)
                a = float(m.group(1).replace(",", "")) * (10000 if (m.group(2) or (m.group(5) and float(m.group(1).replace(",", "")) < 1000)) else 1)
                pre, post = seg[max(0, m.start() - 30):m.start()], seg[m.end():m.end() + 25]
                if not (re.search(r"TAG|정가|RAW", pre) or "RAW" in post) or _FC_MKT.search(pre):
                    continue
                if re.search(r"원대|구간|가격대", pre) or post.startswith("대"):
                    continue   # 가격 구간(10~14만원대) 표기
                if m.group(5) and a % 10000 == 0 and b % 10000 == 0:
                    continue   # 12/6: '5~7만 원' 같은 만원 단위 구간 이름(실제 TAG 는 59,000 처럼 끝자리가 있다)
                if _FC_CHG.search(seg):
                    continue   # '(…제외)' · 가격을 내리는/바꾸는 제안은 예외
                life, pos = None, -1
                for L in lifes:
                    i_ = seg[:m.start()].rfind(L)
                    if i_ > pos:
                        pos, life = i_, L
                if life is None and isinstance(ctx, str) and ctx in lifes:
                    life = ctx
                if life is None and not ("RAW" in pre or "RAW" in post):
                    continue   # 라이프스타일 없이 전체 범위와 비교하는 것은 'RAW' 가 범위 바로 앞뒤에 있을 때만
                if ".regions.KOR." in p or ".regions.CHN." in p:
                    scope = "KOR" if ".regions.KOR." in p else "CHN"
                elif cur == "원":
                    scope = "KOR" if "한국" in pre else None
                else:
                    scope = "CHN" if "중국" in pre else None
                pr = _prices(life, cur, scope)
                if not pr or (a, b) == (pr[0], pr[-1]):
                    continue
                unit = cur
                where = f"{life or '전체'}{' ' + ('한국' if scope == 'KOR' else '중국') if scope else ''}"
                shown = "·".join(f"{v:,.0f}" for v in pr[:10])
                if a not in pr or b not in pr:
                    errs.append(f"사실(TAG): {p} '{m.group(0)}' — {base} RAW {where} 발주 모델 TAG 는 {pr[0]:,.0f}~{pr[-1]:,.0f}{unit}({shown}), {a:,.0f}·{b:,.0f} 중 RAW 에 없는 값이 있다(예외면 '(…제외)' 표기)")
                elif ((life and re.search(r"RAW\s*(?:\S+\s*)?(?:와|과)?\s*같|RAW\s*(?:\S+\s*)?그대로|RAW\s*범위", post))
                      or (not life and re.search(r"\.tag\.(?:to|now)$", p) and re.match(r"\s*\(\s*" + re.escape(base) + r"\s*RAW\s*(?:와|과)?\s*(?:같|그대로|범위)", post)))                         and not re.search(r"기본|반팔|긴팔|집업|중심|신규|일부|베이직", seg[:m.start()])                         and not _covers(seg, cur, pr):   # 'RAW 와 같다'고 밝힌 범위는 최소~최대가 같아야 한다(같은 문장에 나머지 가격을 따로 적었으면 통과)
                    errs.append(f"사실(TAG): {p} '{m.group(0)}' 를 '{base} RAW 와 같다'고 썼지만 {base} RAW {where} 발주 모델 TAG 는 {pr[0]:,.0f}~{pr[-1]:,.0f}{unit}({shown}) — 범위를 맞추거나 일부만이면 대상을 적는다")

    # ② RAW 모델 수 — '<라벨값>(을|은) <base> RAW (한국|중국) n개(에서 m개)' : n 은 팩 ny_all, m 은 plan_top(라이프스타일·칸)
    vals = {}
    axes_of = {}
    for x in ny:
        for a_ in _FC_AX:
            v = str((x.get("labels") or {}).get(a_) or "")
            if v and v != "TBA" and len(v) >= 3:
                vals.setdefault(v.lower(), v)
                axes_of.setdefault(v.lower(), set()).add(a_)
    vlist = sorted(vals, key=len, reverse=True)
    lsv = {v.lower() for v in LSD}
    fits = {str((x.get("labels") or {}).get("FIT_INFO1") or "").lower() for x in ny}
    has_reg = {"한국": any((x.get("ord_kor") or 0) > 0 for x in ny), "중국": any((x.get("ord_chn") or 0) > 0 for x in ny)}

    def _labs(sub):
        out, t_ = [], sub.lower()
        for v in vlist:
            for mm in list(re.finditer(r"(?<![a-z0-9])" + re.escape(v) + r"(?![a-z0-9])", t_)):
                out.append(v)
                t_ = t_[:mm.start()] + " " * len(v) + t_[mm.end():]
        for k, g in _FC_GEN.items():
            if k in t_:
                out.append(g)
                t_ = t_.replace(k, " ")
        return out, t_

    def _counts(ls, reg):
        import itertools
        opts = [sorted(axes_of.get(v, set())) + ["*"] if v not in ("women's", "men's") else ["gender"] for v in ls]
        res = set()
        for combo in itertools.product(*opts):
            for raw in (False, True):
                for only_ord in (False, True):
                    n_ = 0
                    for x in ny:
                        L = x.get("labels") or {}
                        if only_ord and (x.get("ord_kor") or 0) + (x.get("ord_chn") or 0) + (x.get("ord_gvl") or 0) <= 0:
                            continue
                        if reg and (x.get("ord_kor" if reg == "한국" else "ord_chn") or 0) <= 0:
                            continue
                        ok = True
                        for v, ax in zip(ls, combo):
                            axs = (_FC_AX + ("gender",)) if ax == "*" else (ax,)
                            if not any(str((L.get("_raw_" + a_) if raw and ("_raw_" + a_) in L else L.get(a_)) or "").lower() == v for a_ in axs):
                                ok = False
                                break
                        n_ += ok
                    res.add(n_)
        return res
    P_ = re.compile(re.escape(base) + r"\s*RAW\s*(?:(한국|중국)\s*)?(?:발주\s*)?(\d+)개(?:\s*(?:에서|→|->)\s*(?:" + re.escape(plan) + r"\s*)?(\d+)개(?!\s*(?:를|을)))?") if base else None
    RES_ = re.compile(r"한국|중국|모델|수|에는|은|는|을|를|이|가|도|×|\bx\b|\s" + (("|" + re.escape(plan)) if plan else "") + "|" + re.escape(base))
    for p, t, ctx in (leaves if P_ else []):
        for seg in _FC_SEG.split(t):
            if "바로잡" in seg:
                continue   # RAW 라벨 바로잡기 설명은 원값·바로잡은 값이 섞인다
            for m in P_.finditer(seg):
                n = int(m.group(2))
                pre = seg[:m.start()]
                cut = max(pre.rfind(c) for c in (",", "—", "(", "，", ":", "."))
                sub = pre[cut + 1:]
                ls, rest = _labs(sub)
                if RES_.sub("", rest):
                    continue   # 라벨값이 아닌 묶음(텐셀·장식형 등)은 판단하지 않는다
                rs = [r for r in ("한국", "중국") if r in sub]
                if len(rs) > 1:
                    continue
                reg = m.group(1) or (rs[0] if rs else None)
                if reg and not has_reg[reg]:
                    continue
                if not ls:
                    if isinstance(ctx, str) and ctx in LSD and p.startswith(".plan_top.lifestyles"):
                        ls = [ctx.lower()]
                    else:
                        continue
                cs = _counts(ls, reg)
                lab = " × ".join(vals.get(v, v) for v in ls) + (f" {reg}" if reg else "")
                if n not in cs:
                    errs.append(f"사실(모델 수): {p} '{lab} {base} RAW {n}개' — 팩 {base} RAW 는 {'/'.join(map(str, sorted(cs)))}개")
                if m.group(3) is not None:
                    to, want = int(m.group(3)), None
                    if len(ls) == 1 and ls[0] in lsv:
                        x = LSD[[v for v in LSD if v.lower() == ls[0]][0]]
                        want = x.get("models_to") if reg is None else ((x.get("regions") or {}).get("KOR" if reg == "한국" else "CHN") or {}).get("models_to")
                    elif len(ls) == 2 and set(ls) <= (lsv | fits):
                        for c in PT.get("cells") or []:
                            if {str(c.get("lifestyle")).lower(), str(c.get("fit")).lower()} == set(ls):
                                want = c.get("models_to") if reg is None else (c.get("regions") or {}).get("KOR" if reg == "한국" else "CHN")
                    if want is not None and want != to:
                        errs.append(f"사실(모델 수): {p} '{lab} {n}개 → {to}개' — plan_top 의 {plan} 모델 수는 {want}개")

    # ②-2 'RAW n개(한국 a·중국 b)' — n 이 RAW 전체 모델 수일 때 a·b 는 한국·중국 발주 모델 수
    if base:
        BD = re.compile(re.escape(base) + r"\s*RAW\s*(\d+)개\s*\(\s*한국\s*(\d+)\s*개?\s*[·,]\s*중국\s*(\d+)\s*개?\s*\)")
        n_all = len(ny)
        n_k = sum(1 for x in ny if (x.get("ord_kor") or 0) > 0)
        n_c = sum(1 for x in ny if (x.get("ord_chn") or 0) > 0)
        for p, t, ctx in leaves:
            for m in BD.finditer(t):
                n, a_, b_ = int(m.group(1)), int(m.group(2)), int(m.group(3))
                if n == n_all and has_reg["한국"] and has_reg["중국"] and (a_, b_) != (n_k, n_c):
                    errs.append(f"사실(모델 수): {p} '{m.group(0)}' — 팩 {base} RAW {n_all}개 중 한국 발주 {n_k}개·중국 발주 {n_c}개")

    # ③ 지역 판매율 — '중국(한국) 판매율 x%' 가 같은 문장 품번·라벨값의 전체 판매율과 같고 그 지역 값이 아니면 ✗
    cy = {x["part_cd"]: x for x in st_.get("cy_all") or []}
    rows = {}
    for a_ in (pack.get("internal") or {}).get("axes") or []:
        for r in a_.get("rows") or []:
            v = str(r.get("value"))
            if v and v != "TBA" and len(v) >= 3:
                rows.setdefault(v, []).append(r)
    rvl = sorted(rows, key=len, reverse=True)
    RR = re.compile(r"(한국|중국)\s*(?:판매율\s*)?(\d{1,3}\.\d)%")
    for p, t, ctx in leaves:
        for seg in _FC_SEG.split(t):
            ms = list(RR.finditer(seg))
            if not ms or "×" in seg:
                continue   # 조합(라이프스타일 × 핏) 값은 축 표에 없어 판단하지 않는다
            T, RG, ents = set(), {"한국": set(), "중국": set()}, []
            for pc in re.findall(r"(?<![A-Za-z0-9])[0-9][A-Z]{3,4}[A-Z0-9]{4,6}(?![A-Za-z0-9])", seg):
                x = cy.get(pc)
                if x:
                    ents.append(pc); T.add(x.get("st")); RG["한국"].add(x.get("kor_st")); RG["중국"].add(x.get("chn_st"))
            tt = seg
            for v in rvl:
                if re.search(r"(?<![A-Za-z0-9])" + re.escape(v) + r"(?![A-Za-z0-9])", tt):
                    tt = tt.replace(v, " ")
                    for r in rows[v]:
                        ents.append(v); T.add(r.get("cy_st"))
                        RG["한국"].update({r.get("kor_st"), r.get("kor_ly_sw_st"), r.get("kor_ly_cl_st")})
                        RG["중국"].update({r.get("chn_st"), r.get("chn_ly_sw_st"), r.get("chn_ly_cl_st")})
            if not ents:
                continue
            for m in ms:
                reg, x = m.group(1), float(m.group(2))
                inT = any(v is not None and abs(v - x) < 0.051 for v in T)
                inR = any(v is not None and abs(v - x) < 0.051 for v in RG[reg])
                if inT and not inR:
                    errs.append(f"사실(지역 판매율): {p} '{m.group(0)}' — {x}% 는 {'·'.join(dict.fromkeys(ents))} 의 전체 판매율이다(그 {reg} 값이 아님)")

    # ④ 순위 — '가장 많이/크게 늘(어나|리)는 칸·곳·조합' 이 alloc 증가폭(28S 물량 − 27S 발주) 1위 칸을 가리키나
    try:
        import importlib.util as _ilf
        _spf = _ilf.spec_from_file_location("scale_fc", ROOT / "scripts" / "scale.py"); _smf = _ilf.module_from_spec(_spf); _spf.loader.exec_module(_smf)
        sc = (pack.get("internal") or {}).get("scale")
        al = _smf.alloc(sc, {k: x.get("models_to") or 0 for k, x in LSD.items()},
                        {k: {r: ((x.get("regions") or {}).get(r) or {}).get("models_to") for r in ("KOR", "CHN")} for k, x in LSD.items()}, PT.get("cells")) if (sc and PT.get("cells") and not ((sc.get("category") or {}).get("acc_v2") or {}).get("alloc")) else None   # 12/7 v2 페이지는 기존 증가폭 순위 대조 끔
    except Exception:  # noqa: BLE001
        al = None
    if al:
        inc = {"KOR": {}, "CHN": {}, "TTL": {}}
        for life, o in al.items():
            if not isinstance(o, dict):
                continue
            for fit, cr in (o.get("cells") or {}).items():
                tot = 0
                for r in ("KOR", "CHN"):
                    if cr.get(r) is None:
                        continue
                    d = (cr.get(r) or 0) - (((cr.get("calc") or {}).get(r) or {}).get("ord27") or 0)
                    inc[r][(life, fit)] = d
                    tot += d
                inc["TTL"][(life, fit)] = tot
        top = {r: max(v, key=v.get) for r, v in inc.items() if v}
        RK = re.compile(r"가장\s*(?:많이|크게)\s*늘(?:어나|리)는\s*(?:(칸|곳|조합)|(?=\S+\s*×))")
        CELL = re.compile(r"(한국|중국)?\s*([A-Z][A-Za-z]+)\s*×\s*([A-Z][A-Za-z]+(?:\s[A-Z][A-Za-z]+)?)")
        for p, t, ctx in leaves:
            for seg in _FC_SEG.split(t):
                for m in RK.finditer(seg):
                    after = seg[m.end():m.end() + 90]
                    if m.group(1) is None:
                        after = seg[m.end():m.end() + 40]
                    claims = [c for c in CELL.finditer(after) if c.group(2) in LSD or c.group(2) in lifes][:3]
                    if not claims:
                        continue
                    span = after[:claims[-1].end()]
                    bare = {L for L in lifes if re.search(r"(?<![A-Za-z])" + re.escape(L) + r"(?![A-Za-z])(?!\s*×)", span)}   # '중국 Oldmoney와 …' 처럼 라이프스타일 단위로 쓴 곳
                    pre = seg[max(0, m.start() - 60):m.start()]
                    reg = None
                    if ".regions.KOR" in p:
                        reg = "KOR"
                    elif ".regions.CHN" in p:
                        reg = "CHN"
                    if claims[0].group(1):
                        reg = "KOR" if claims[0].group(1) == "한국" else "CHN"
                    elif "한국+중국" in pre + after[:40]:
                        reg = "TTL"
                    elif reg is None:
                        rs = [r for r, w in (("KOR", "한국"), ("CHN", "중국")) if w in pre]
                        reg = rs[-1] if len(rs) == 1 else None
                    cand = [reg] if reg else ["TTL", "KOR", "CHN"]
                    ok = False
                    for r in cand:
                        tl = top.get(r)
                        if tl and (any(c.group(2) == tl[0] and c.group(3).strip() == tl[1] for c in claims) or tl[0] in bare):
                            ok = True
                    if not ok and reg and top.get(reg):
                        tl = top[reg]
                        nm = {"KOR": "한국", "CHN": "중국", "TTL": "한국+중국"}[reg]
                        errs.append(f"사실(순위): {p} '가장 많이 늘리는' 칸을 {', '.join(c.group(0).strip() for c in claims)}(으)로 썼지만 scale.py --alloc 기준 {nm} 증가폭 1위는 {tl[0]} × {tl[1]}(+{inc[reg][tl]:,.0f}장)")
                    elif not ok and not reg:
                        tl = top.get("TTL")
                        errs.append(f"사실(순위): {p} '가장 많이 늘리는' 칸 {', '.join(c.group(0).strip() for c in claims)} 이 scale.py --alloc 증가폭 1위(한국+중국 {tl[0]} × {tl[1]})·한국·중국 1위 어디에도 없다")

    # ⑤ 시즌 — S/S 페이지의 결정·전략·점검 문장에 F/W(W4x 중국 주간·'가을 신상') 수치를 근거로 쓰지 않는다
    if str(plan).endswith("S"):
        SCOPE = re.compile(r"^\.(decisions|strategy|next_plan|verdict|plan_top\.(risks|category\.(why|hits_why|regions\.\w+\.why)|insights_top|action_plan))")
        FW = re.compile(r"W4\d|W5[0-2]|가을\s*신상|FW\s*신상|F/W\s*신상|26FW|가을\s*(?:중국|W4)")
        EXC = re.compile(r"참고|분위기|신호로|신호다|쓰지 않|반대|공백|틀릴|다시 본|다시 봅|기준이라|겨울 주간|F/W 시점|가을 시장")
        for p, t, ctx in leaves:
            if not SCOPE.search(p) or re.search(r"\.(risk|what|fallback|counter|growth_why)$", p) or ".market" in p:
                continue   # 틀릴 수 있는 이유·반론·시장 성장 설명은 F/W 반대 신호를 적어도 된다
            if p.endswith(".watch") and re.search(r"인데|지만|다만|와 달리|반면", t):
                continue   # 지켜볼 것: '계산은 늘지만 F/W 흐름은 반대' 같은 경고
            for seg in _FC_SEG.split(t):
                for m in FW.finditer(seg):
                    near = seg[max(0, m.start() - 40):m.end() + 40]
                    if not re.search(r"[-−+]?\d+(?:\.\d+)?\s*%", near) or EXC.search(seg):
                        continue
                    errs.append(f"시즌: {p} — {plan} 페이지 결정·전략 문장에 F/W 수치('{seg[max(0, m.start() - 20):m.end() + 30].strip()}')를 근거로 썼다. 빼거나 '분위기 참고·물량 판단에 쓰지 않음'을 밝힌다")
                    break
    return list(dict.fromkeys(errs))


PACK_NUMS, WEB_NUMS = {}, {}

if __name__ == "__main__":
    bad = False
    for it in sys.argv[1:] or ["DJ", "TR"]:
        pk = json.loads((ROOT / f"packs/{it}.json").read_text(encoding="utf-8"))
        PACK_NUMS[it] = all_numbers(pk, set())
        wf = ROOT / f"research/{it}_web.md"
        WEB_NUMS[it] = set(nums_in(wf.read_text(encoding="utf-8"))) if wf.exists() else set()
        if not (ROOT / f"analysis/{it}.json").exists():
            print(f"[{it}] analysis 없음")
            bad = True
            continue
        e, w, n = validate(it)
        print(f"[{it}] 근거 {n}개 · 오류 {len(e)} · 경고 {len(w)}")
        for x in e:
            print("  ✗", x)
        for x in w:
            print("  △", x)
        bad |= bool(e)
    sys.exit(1 if bad else 0)

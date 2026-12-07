"""주간 갱신 2단계(시제품, 12/6) — 분석 글의 각 문장이 어떤 자료 값에 기대는지 잇고(영향 지도), pack_diff 결과와 합쳐
'이번 주 손볼 키 목록'·등급(A 자동 / B 부분 수정 / C 새 근거 / D 전면 재분석 신호)·에이전트용 변경 묶음을 낸다.

1) 영향 지도만:   python -X utf8 scripts/impact_map.py DJ [--basis packs/DJ.json]
     → review/<STEM>_impact.json  {분석 경로: {card, refs, cites, alloc, derived, weak, mention_keys, free_nums}}
2) 이번 주 등급:  python -X utf8 scripts/impact_map.py DJ --diff review/DJ_packdiff.json [--basis old|new]
     → review/<STEM>_weekly.json (키별 등급·자동 교체 후보) · review/<STEM>_change_bundle.md (B·C 만 담은 에이전트 입력 1개)
     --basis : 분석 글이 맞춰 쓰인 쪽(기본 old = 지난주 pack). 시범처럼 분석이 새 pack 기준이면 new.
3) 화면 글 비교:  python -X utf8 scripts/impact_map.py --page-diff review/old/DJ_page.txt review/DJ_page.txt [--out x.md]
     → 바뀐 화면 문단만(독립 검토 입력)

영향 잇는 방법(사람이 손으로 표시하지 않음):
  - 문장이 속한 카드(가장 가까운 evidence/cites 를 가진 객체)의 evidence.ref·cites
  - 문장 속 숫자를 ① 카드 근거 값 ② 물량 배분(scale.alloc, 지금 plan_top) ③ derived 값(그 식의 숫자도 다시 자료로) ④ pack 전체 값(후보가 적을 때만, '약한 연결')에 대조
  - 임계 이벤트(칸·라벨값 이름)가 문장에 글자로 나오면 '언급 연결'
읽기만 한다: analysis/·packs/ 는 고치지 않는다(자동 교체는 후보 목록까지만, 적용은 기존 sync_numbers.py·renumber.py).
"""
import difflib
import json
import re
import sys
from collections import Counter, defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
from validate_analysis import TEXT_KEYS, nums_in, all_numbers, resolve  # noqa: E402
import pack_diff as pdf  # noqa: E402

SKIP = ("evidence", "refs", "derived", "styles", "styles_27f", "options", "gap_ids", "plan_ids", "winners", "losers")
RANKW = re.compile(r"\d위|위권|가장|최다|최고|최저|상위|하위|순위|1등|top", re.I)
HANGUL = re.compile(r"[가-힣]")


def tok_est(s):
    """토큰 어림: 한글 1자 ≈ 1토큰, 그 밖 ≈ 3.5자/토큰."""
    s = str(s)
    h = len(HANGUL.findall(s))
    return int(h + (len(s) - h) / 3.5)


def close(a, b):
    return abs(a - b) <= 0.051 or (b and abs(a - b) / abs(b) <= 0.005) or abs(a - round(b)) < 1e-9


def ctx_of(o):
    refs = [e.get("ref") for e in (o.get("evidence") or []) if isinstance(e, dict) and e.get("src") == "pack" and e.get("ref")]
    ev = [e for e in (o.get("evidence") or []) if isinstance(e, dict)]
    cites = [str(c) for k in ("cites", "ref_market") for c in (o.get(k) or []) if isinstance(o.get(k), list)]
    return dict(refs=refs, ev=ev, cites=cites)


def walk(o, path="", ctx=None, card=""):
    """(문장 경로, 글, 카드 경로, 카드 근거) — validate_analysis.walk_texts 와 같은 경로 표기."""
    if isinstance(o, dict):
        c = ctx_of(o)
        if c["refs"] or c["cites"] or c["ev"]:
            ctx, card = c, path
        for k, v in o.items():
            if k in SKIP:
                continue
            if k in TEXT_KEYS and isinstance(v, (str, int, float)) and not isinstance(v, bool):
                yield f"{path}.{k}", str(v), card, ctx
            else:
                yield from walk(v, f"{path}.{k}", ctx, card)
    elif isinstance(o, list):
        for i, v in enumerate(o):
            yield from walk(v, f"{path}[{i}]", ctx, card)


def rev_index(flat):
    """pack 숫자 → 경로들(반올림 1자리)."""
    ix = defaultdict(list)
    for k, v in flat.items():
        if pdf.isnum(v) and abs(v) > 3:
            ix[round(float(v), 1)].append(k)
            if not float(v).is_integer():
                ix[float(round(v))].append(k)
    return ix


def specific(n):
    """'약한 연결'에 쓸 만큼 흔하지 않은 숫자: 소수가 있거나 100 이상(딱 떨어지는 100·1000 류 제외)."""
    a = abs(n)
    if not float(a).is_integer():
        return True
    return a >= 100 and a % 100 != 0


def norm_tokens(s):
    return [t for t in re.split(r"[./|]", str(s)) if t and t not in ("rows", "internal", "")]


GENERIC = re.compile(r"^[a-z0-9_]+$|^[A-Z0-9_]+$|^(cy|ly|ny|TTL|KOR|CHN|rows)$")


def named_in(ref, text):
    """근거 경로의 라벨값 이름(Outdoor·30~34만·Light 등)이 글에 그대로 나오는가."""
    names = [t for t in re.split(r"[./]", str(ref)) if len(t) >= 2 and not GENERIC.match(t)]
    return bool(names) and any(n in text for n in names)


def sub_in(ev_t, dep_t):
    it = iter(dep_t)
    return all(any(t == d for d in it) for t in ev_t)


def build_map(stem, an, basis):
    """basis = 계산식까지 붙인 pack(분석 글이 맞춰 쓰인 쪽)."""
    flat = pdf.flatten(basis)
    ix = rev_index(flat)
    try:
        af = pdf.alloc_flat(pdf.alloc_of(basis, an))
    except Exception:  # noqa: BLE001
        af = {}
    aval = defaultdict(list)
    for k, (v, _, _) in af.items():
        if pdf.isnum(v) and abs(v) >= 100:
            aval[round(abs(v))].append(k)
        elif pdf.isnum(v) and not float(v).is_integer():   # 기준 대비 % 같은 소수
            aval[round(abs(v), 1)].append(k)
    # plan_top 숫자 필드(배분 결과를 옮겨 적은 값)
    der = []
    for d in an.get("derived") or []:
        if not isinstance(d, dict):
            continue
        ops = [float(t) for t in re.findall(r"\d+(?:\.\d+)?", str(d.get("expr") or "").replace(",", ""))]
        deps = []
        for o_ in ops:
            if specific(o_):
                cand = ix.get(round(o_, 1)) or ix.get(float(round(o_))) or []
                if 0 < len(cand) <= 6:
                    deps += cand
                deps += aval.get(round(o_), [])[:3]
        der.append(dict(name=d.get("name"), value=d.get("value"), deps=sorted(set(deps))))
    M, stats = {}, Counter()
    for path, text, card, ctx in walk(an):
        ctx = ctx or dict(refs=[], ev=[], cites=[])
        ent = dict(card=card, refs=list(dict.fromkeys(ctx["refs"])), cites=list(dict.fromkeys(ctx["cites"])), num_refs=[], alloc=[], derived=[], weak=[], free_nums=[])
        for n in nums_in(text):
            if abs(n) <= 3 and float(n).is_integer():
                continue
            hit = False
            for e in ctx["ev"]:
                if e.get("src") == "pack" and e.get("ref") and any(close(n, a) for a in all_numbers(e.get("value"), set())):
                    ent["num_refs"].append(e["ref"])
                    hit = True
            ak = round(abs(n)) if abs(n) >= 100 else (round(abs(n), 1) if not float(n).is_integer() else None)
            if ak is not None and aval.get(ak):
                ent["alloc"] += aval[ak][:3]
                hit = True
            for d in der:
                if specific(n) and pdf.isnum(d["value"]) and abs(abs(n) - abs(d["value"])) <= 0.051:
                    ent["derived"].append(d["name"])
                    hit = True
            if not hit and specific(n):
                cand = ix.get(round(abs(n), 1)) or ix.get(round(n, 1)) or []
                pref = [c for c in cand if any(c.startswith(".".join(norm_tokens(r)[:1])) for r in ctx["refs"])] or cand
                if 0 < len(pref) <= 6:
                    ent["weak"] += pref
                    hit = True
            if not hit:
                ent["free_nums"].append(n)
        for k in ("num_refs", "alloc", "derived", "weak"):
            ent[k] = list(dict.fromkeys(ent[k]))
        M[path] = ent
        stats["문장"] += 1
        stats["근거 있음"] += bool(ent["refs"] or ent["cites"])
        stats["숫자 연결"] += bool(ent["num_refs"] or ent["alloc"] or ent["derived"] or ent["weak"])
        stats["못 이은 숫자 있음"] += bool(ent["free_nums"])
    return M, der, stats


def numset(v):
    return sorted(round(x, 1) for x in all_numbers(v, set()))


def fmt_like(new, sample):
    s = str(sample)
    if "." in s:
        return f"{new:,.{len(s.split('.')[-1])}f}" if "," in s else f"{new:.{len(s.split('.')[-1])}f}"
    return f"{round(new):,}" if ("," in s or abs(new) >= 10000) else f"{round(new)}"


def grade(stem, an, M, der, D, cur, oth, cur_flat, oth_flat):
    """cur = 글이 맞춰 쓰인 pack, oth = 비교 대상(이번 주 새 pack)."""
    try:
        a_cur = pdf.alloc_flat(pdf.alloc_of(cur, an))
        a_oth = pdf.alloc_flat(pdf.alloc_of(oth, an))
    except Exception:  # noqa: BLE001
        a_cur = a_oth = {}
    ref_cache = {}
    stats_ref = Counter()

    def dna_remap(r):
        """dna.<순번>... 은 새 노트가 들어오면 순번이 밀린다 → 같은 노트(note_id+title)의 새 순번으로 바꿔 비교."""
        m = re.match(r"dna[./](\d+)(.*)$", r)
        if not m:
            return r
        i = int(m.group(1))
        lc, lo = cur.get("dna") or [], oth.get("dna") or []
        if i >= len(lc) or not isinstance(lc[i], dict):
            return r
        key = (lc[i].get("note_id"), lc[i].get("title"))
        for j, x in enumerate(lo):
            if isinstance(x, dict) and (x.get("note_id"), x.get("title")) == key:
                return f"dna.{j}{m.group(2)}"
        return r

    def ref_change(r):
        if r not in ref_cache:
            ok_c, vc = resolve(cur, r)
            r2 = dna_remap(r)
            ok_o, vo = resolve(oth, r2)
            if r2 != r:
                stats_ref["dna 순번 밀림"] += 1
            if not ok_o:
                tk = re.split(r"[./]", r)
                k = next((k for k in range(1, len(tk) + 1) if not resolve(oth, ".".join(tk[:k]))[0]), len(tk))
                # 앞쪽 3마디 안에서 끊기면 옛·새 pack 의 구조(빌드 코드) 차이 — 자료 변화로 치지 않는다
                ref_cache[r] = ("비교 불가", vc, None) if k <= 3 else ("사라짐", vc, None)
            elif not ok_c:
                ref_cache[r] = ("새로", None, vo)
            elif numset(vc) != numset(vo) or (not numset(vc) and vc != vo):
                ref_cache[r] = ("바뀜", vc, vo)
            else:
                ref_cache[r] = None
        return ref_cache[r]

    der_by = {d["name"]: d for d in der}
    sev_ev = [e for e in D["events"] if e["type"] in ("임계 넘음", "판정 바뀜", "방향 뒤집힘", "순위 바뀜")]
    for e in sev_ev:
        e["_t"] = norm_tokens(".".join(e.get("tokens") or []))
        # 언급 연결용 이름: 칸·라벨값(마지막 1~2개 이름 토큰)
        names = [t for t in e["_t"][-2:] if len(t) >= 3 and not re.fullmatch(r"[a-z_]+|KOR|CHN|TTL|all|cells|category|scale", t)]
        e["_names"] = names if len(names) >= 2 else []   # 이름 2개(라이프스타일 × 핏 등)일 때만 글자 언급으로 잇는다
    gone_items = set()
    for e in D["events"]:
        if e["type"] == "새 근거" and e["path"].startswith("market_items"):
            gone_items |= set(e.get("old") or [])
    texts_all = {p: t for p, t, _, _ in walk(an)}
    out = {}
    for path, ent in M.items():
        ch, evs, why = [], [], []
        tx = texts_all.get(path, "")
        named = [r for r in ent["refs"] if r not in ent["num_refs"] and named_in(r, tx)]
        for r in list(dict.fromkeys(ent["num_refs"] + named + ent["refs"])):
            c = ref_change(r)
            if c:
                # strong = 글 속 숫자가 이 근거 값이거나(num_refs) 글에 이 근거의 라벨값 이름이 나옴(named)
                ch.append(dict(dep=r, kind=c[0], cur=numset(c[1])[:4] if c[1] is not None else None, new=numset(c[2])[:4] if c[2] is not None else None,
                               strong=r in ent["num_refs"] or r in named))
        for k in ent["alloc"]:
            if a_cur.get(k, (None,))[0] != a_oth.get(k, (None,))[0]:
                ch.append(dict(dep=k, kind="바뀜", cur=a_cur.get(k, (None,))[0], new=a_oth.get(k, (None,))[0], strong=True))
        for k in ent["weak"]:
            if cur_flat.get(k) != oth_flat.get(k):
                ch.append(dict(dep=k, kind="바뀜", cur=cur_flat.get(k), new=oth_flat.get(k), strong=False))
        for nm in ent["derived"]:
            for k in der_by.get(nm, {}).get("deps", []):
                vc = a_cur.get(k, (None,))[0] if k.startswith("alloc.") else cur_flat.get(k)
                vo = a_oth.get(k, (None,))[0] if k.startswith("alloc.") else oth_flat.get(k)
                if vc != vo:
                    ch.append(dict(dep=f"derived:{nm} ← {k}", kind="바뀜", cur=vc, new=vo, strong=True))
        # 임계 이벤트는 '강한' 연결(글 속 숫자·이름이 닿는 근거·배분·derived·약한 숫자 연결)로만 잇는다 — 같은 카드라는 이유만으론 잇지 않음
        #   (약한 숫자 연결·derived 의 재료는 숫자 교체 후보로만 쓰고 임계 연결에는 쓰지 않는다 — 우연히 같은 숫자가 많다)
        dep_t = [norm_tokens(r) for r in ent["num_refs"] + named + ent["alloc"]]
        for e in sev_ev:
            if any(sub_in(e["_t"], t) for t in dep_t if len(e["_t"]) >= 2):
                if e["type"] == "순위 바뀜" and not RANKW.search(texts_all.get(path, "")):
                    continue   # 순위가 바뀌어도 글이 순위를 말하지 않으면 숫자만 바뀐 것(A)
                evs.append(e["note"])
        gone = [c for c in ent["cites"] if c in gone_items]
        if gone:
            why.append(f"인용한 시장 근거 사라짐 {gone[:3]}")
        if any(x["kind"] == "사라짐" for x in ch):
            why.append("근거 경로가 새 자료에 없음")
        ch = [x for x in ch if x["kind"] != "비교 불가"]
        out[path] = dict(changes=ch, events=list(dict.fromkeys(evs)), why=why, card=ent["card"], cites=ent["cites"])
    # 언급 연결(글에 칸·라벨값 이름이 직접 나오는 문장)
    texts = {p: t for p, t, _, _ in walk(an)}
    for e in sev_ev:
        if not e["_names"]:
            continue
        for p, t in texts.items():
            if all(re.search(rf"(?<![A-Za-z]){re.escape(n)}(?![A-Za-z])", t) for n in e["_names"]):
                if e["note"] not in out[p]["events"]:
                    out[p]["events"].append(e["note"])
                    out[p].setdefault("mention", []).append(e["note"])
    # 등급
    for p, o in out.items():
        if o["events"] or o["why"]:
            o["grade"] = "B"
        elif any(x.get("strong") or x["dep"] in M[p]["weak"] or x["dep"].startswith(("alloc.", "derived:")) for x in o["changes"]):
            o["grade"] = "A"
        elif o["changes"]:
            o["grade"] = "참고"   # 같은 카드의 근거 값만 바뀜 — 이 문장의 숫자·이름은 닿지 않음(손대지 않음, 카드 묶음에만 표시)
        else:
            o["grade"] = "-"
        # A 자동 교체 후보: 글 속 숫자 = 바뀐 근거의 지금 값 → 새 값(근거 값이 한 개일 때만)
        reps = []
        if o["grade"] == "A":
            t = texts[p]
            for x in o["changes"]:
                if not (x["dep"] in M[p]["num_refs"] or x["dep"].startswith("alloc.")):
                    continue   # 자동 교체는 글 속 숫자 = 근거 값(evidence)·배분 값일 때만(sync_numbers·renumber 와 같은 기준)
                cv, nv = x["cur"], x["new"]
                if isinstance(cv, list):
                    if len(cv) != 1 or not nv or len(nv) != 1:
                        continue
                    cv, nv = cv[0], nv[0]
                if not (pdf.isnum(cv) and pdf.isnum(nv)) or cv == nv:
                    continue
                for m in re.finditer(r"(?<![\d.,])\d[\d,]*(?:\.\d+)?", t):
                    try:
                        val = float(m.group(0).replace(",", ""))
                    except ValueError:
                        continue
                    if close(val, abs(cv)) and abs(val) > 3:
                        reps.append(dict(old=m.group(0), new=fmt_like(abs(nv), m.group(0)), dep=x["dep"]))
            o["auto"] = list({r["old"]: r for r in reps}.values())
            if not o["auto"]:
                o["grade"] = "A?"   # 기대는 값은 바뀌었지만 글 속 숫자와 1:1 로 안 맞음(기간·합계 표현) → 사람이 한 번 보기
    # C: 새 근거 → 그 근거 종류를 이미 인용하는 섹션
    sec_cite = defaultdict(Counter)
    sec_ref = defaultdict(Counter)
    for p, ent in M.items():
        sec = re.match(r"\.([^.\[]+)", p).group(1)
        for c in ent["cites"]:
            sec_cite[c.split(":")[0]][sec] += 1
        for r in ent["refs"]:
            sec_ref[norm_tokens(r)[0] if norm_tokens(r) else ""][sec] += 1
    C = []
    target = {"market_items.mu": ("mu", None), "market_items.ig": ("ig", None), "market_items.ct": ("ct", None), "market_items.cn": ("cn", None),
              "dna": (None, "dna"), "china_weekly.insights": (None, "china_weekly"), "naver_kwd.top": (None, "naver_kwd"), "market.musinsa.top_goods": ("mu", None), "sns.top_posts": ("ig", None)}
    for e in D["events"]:
        if e["type"] not in ("새 근거", "목록 구성 바뀜") or e["path"] not in target:
            continue
        cp, rp = target[e["path"]]
        secs = (sec_cite[cp] if cp else sec_ref[rp]).most_common(3)
        items = e.get("new") or []
        C.append(dict(note=e["note"], area=e["area"], sections=[s for s, _ in secs], items=items[:12], n=len(items)))
    # D: 전면 재분석 신호
    Dsig = []
    for e in D["events"]:
        if e["type"] == "RAW 모델 추가/삭제" and e.get("big"):
            Dsig.append(e["note"])
    pt = an.get("plan_top") or {}
    vf = (pt.get("category") or {}).get("volume_from")
    tc, to = a_cur.get("alloc.plan.total", (None,))[0], a_oth.get("alloc.plan.total", (None,))[0]
    if pdf.isnum(vf) and pdf.isnum(tc) and pdf.isnum(to) and vf and ((tc >= vf) != (to >= vf)):
        Dsig.append(f"전체 물량 방향 뒤집힘: 기준 {vf:,.0f} 대비 {tc:,.0f} → {to:,.0f}")
    for x in (cur["internal"]["scale"].get("lifestyles") or []):
        for r in ("KOR", "CHN"):
            b = ((x.get("regions") or {}).get(r) or {}).get("vol_base")
            k = f"alloc.life.{x['value']}.{r}"
            vc, vo = a_cur.get(k, (None,))[0], a_oth.get(k, (None,))[0]
            if b and pdf.isnum(vc) and pdf.isnum(vo) and (vc >= b) != (vo >= b) and abs(vo / b - 1) >= 0.03:
                Dsig.append(f"{x['value']} {r} 물량 방향 뒤집힘(기준 {b:,.0f}: {vc:,.0f} → {vo:,.0f})")
    n_txt = len(out)
    nb = sum(1 for o in out.values() if o["grade"] == "B")
    if n_txt and nb / n_txt >= 0.30:
        Dsig.append(f"B 등급 문장 {nb}/{n_txt}({nb / n_txt:.0%}) — 30% 이상이면 부분 수정보다 다시 쓰기가 싸다")
    return out, C, Dsig, texts


def bundle_md(stem, out, C, Dsig, texts, D, an):
    L = [f"# {stem} 이번 주 변경 묶음 — 이 파일만 보고 B 문장을 고치고, C 후보를 넣을지 정한다", "",
         f"자료: {D['old_meta']} → {D['new_meta']}", "규칙: 분석→결론 순서 유지. 아래 '지금 문장'의 결론이 새 숫자와 맞지 않으면 문장을 다시 쓴다. 수정은 review/<STEM>_weekly_edits.json {edits:[{path,old,new}]} 로(apply_edits.py).", ""]
    if Dsig:
        L += ["## D 전면 재분석 신호 — 사용자 확인 먼저", ""] + [f"- {x}" for x in Dsig] + [""]
    cards = defaultdict(list)
    for p, o in out.items():
        if o["grade"] == "B":
            cards[o["card"]].append(p)
    L += [f"## B 부분 수정 — 카드 {len(cards)}개 · 문장 {sum(len(v) for v in cards.values())}개", ""]
    for cd, ps in cards.items():
        L.append(f"### {cd or '(카드 없음)'}")
        evs = list(dict.fromkeys(e for p in ps for e in out[p]["events"]))
        whys = list(dict.fromkeys(w for p in ps for w in out[p]["why"]))
        if evs or whys:
            L.append("이번 주 임계: " + " / ".join((evs + whys)[:6]))
        chs = {}
        for p in ps:
            for x in out[p]["changes"]:
                if x["cur"] == x["new"] or x["kind"] == "비교 불가":
                    continue
                if x.get("strong") or len(chs) < 6:
                    chs.setdefault(x["dep"], x)
        if chs:
            L.append("숫자: " + "; ".join(f"{k} {v['cur']}→{v['new']}" for k, v in list(chs.items())[:8]))
        for p in ps:
            L.append(f"- `{p}`: {texts[p]}")
        L.append("")
    if C:
        L += ["## C 새 근거 후보 — 넣을지 판단(넣으면 그 섹션 cites/evidence 에 추가)", ""]
        mi = (D.get("_new_market_items") or {})
        for c in C:
            L.append(f"- [{c['area']}] {c['note']} → 섹션 {', '.join(c['sections']) or '?'}")
            for it in c["items"][:8]:
                x = (mi.get(it) or mi.get(f"mu:{it}")) if isinstance(it, str) else None
                if x:
                    L.append(f"  - {it} {x.get('brand') or x.get('user') or ''} {str(x.get('name') or '')[:40]} {x.get('points') or x.get('eng') or x.get('qty') or ''}")
                else:
                    L.append(f"  - {str(it)[:90]}")
    return "\n".join(L)


def page_diff(old_f, new_f):
    def secs(t):
        parts = re.split(r"(?m)^(### \[[^\]]*\])\s*$", t)
        d, key = {}, "_head"
        for x in parts:
            if x.startswith("### ["):
                key = x
            else:
                d[key] = d.get(key, "") + x
        return d
    a, b = secs(Path(old_f).read_text(encoding="utf-8")), secs(Path(new_f).read_text(encoding="utf-8"))
    L, n_ch, tok = [], 0, 0
    for k in list(dict.fromkeys(list(b) + list(a))):
        if a.get(k, "") == b.get(k, ""):
            continue
        n_ch += 1
        al, bl = [x for x in a.get(k, "").splitlines() if x.strip()], [x for x in b.get(k, "").splitlines() if x.strip()]
        sm = difflib.SequenceMatcher(None, al, bl)
        L.append(f"## {k}")
        for op, i1, i2, j1, j2 in sm.get_opcodes():
            if op == "equal":
                continue
            L += [f"- {x}" for x in al[i1:i2]] + [f"+ {x}" for x in bl[j1:j2]]
    txt = "\n".join(L)
    return txt, n_ch, len(a.keys() | b.keys()), tok_est(txt)


def main():
    a = sys.argv[1:]
    if a and a[0] == "--page-diff":
        txt, n, tot, t = page_diff(a[1], a[2])
        out = Path(a[a.index("--out") + 1]) if "--out" in a else ROOT / "review/page_diff.md"
        out.write_text(txt, encoding="utf-8")
        print(f"바뀐 화면 구역 {n}/{tot} · 검토 입력 약 {t:,}토큰 → {out}")
        return
    stem = a[0]
    an = json.loads((ROOT / f"analysis/{stem}.json").read_text(encoding="utf-8"))
    outdir = Path(a[a.index("--outdir") + 1]) if "--outdir" in a else ROOT / "review"
    outdir.mkdir(exist_ok=True)
    if "--diff" not in a:
        bp = Path(a[a.index("--basis") + 1]) if "--basis" in a else ROOT / f"packs/{stem}.json"
        basis = pdf.prepare(stem, json.loads(bp.read_text(encoding="utf-8")))
        M, der, st = build_map(stem, an, basis)
        (outdir / f"{stem}_impact.json").write_text(json.dumps(dict(stem=stem, basis=str(bp), stats=st, derived=der, map=M), ensure_ascii=False, indent=1), encoding="utf-8")
        print(f"[{stem}] 영향 지도 {dict(st)} → {outdir / (stem + '_impact.json')}")
        return
    D = json.loads(Path(a[a.index("--diff") + 1]).read_text(encoding="utf-8"))
    side = a[a.index("--basis") + 1] if "--basis" in a else "old"
    old = pdf.prepare(stem, json.loads(Path(D["old"]).read_text(encoding="utf-8")), D.get("keep_scale"))
    new = pdf.prepare(stem, json.loads(Path(D["new"]).read_text(encoding="utf-8")), D.get("keep_scale"))
    cur, oth = (new, old) if side == "new" else (old, new)
    M, der, st = build_map(stem, an, cur)
    out, C, Dsig, texts = grade(stem, an, M, der, D, cur, oth, pdf.flatten(cur), pdf.flatten(oth))
    D["_new_market_items"] = {**(old.get("market_items") or {}), **(new.get("market_items") or {})}
    md = bundle_md(stem, out, C, Dsig, texts, D, an)
    g = Counter(o["grade"] for o in out.values())
    n_auto = sum(len(o.get("auto") or []) for o in out.values())
    full_an = tok_est(json.dumps(an, ensure_ascii=False))
    res = dict(stem=stem, basis=side, diff=D["old"] + " → " + D["new"], map_stats=st, grades=dict(g), auto_numbers=n_auto,
               C=C, D=Dsig, bundle_tokens=tok_est(md), full_analysis_tokens=full_an,
               keys={p: o for p, o in out.items() if o["grade"] != "-"})
    # A 자동 교체를 apply_edits.py 형식으로(앞뒤 글자를 붙여 문장 안에서 한 번만 나오게) — 적용은 사람이 정한 순서에서 apply_edits 로
    edits = []
    for p, o in out.items():
        t = texts[p]
        for rp in o.get("auto") or []:
            # 12/7: 숫자만 보고 바꾸다 시즌 코드(26F→28F)·날짜(11/29→14/29)·가격(49,000원)을 망가뜨림 → 그런 자리는 건너뜀,
            #       같은 숫자가 문장에 두 번 이상이면 어느 쪽인지 모르므로 자동 교체하지 않는다(A? 로 사람이 봄)
            ms = [m for m in re.finditer(rf"(?<![\d.,/:]){re.escape(rp['old'])}(?![\d/A-Za-z])(?!,\d)", t)]
            pricey = re.search(r"price|tag|amt|krw|cny|원", str(rp.get("dep", "")), re.I)
            ms = [m for m in ms if pricey or not re.match(r"\s?(원|위안|만원)", t[m.end():m.end() + 3])]
            if len(ms) != 1:
                continue
            for m in ms:
                for w in (0, 4, 8, 14):
                    a_, b_ = max(0, m.start() - w), min(len(t), m.end() + w)
                    if t.count(t[a_:b_]) == 1:
                        frag = t[a_:b_]
                        edits.append(dict(path=p, old=frag, new=frag.replace(rp["old"], rp["new"], 1), dep=rp["dep"]))
                        break
                break
    (outdir / f"{stem}_weekly_auto_edits.json").write_text(json.dumps(dict(edits=edits), ensure_ascii=False, indent=1), encoding="utf-8")
    (outdir / f"{stem}_weekly.json").write_text(json.dumps(res, ensure_ascii=False, indent=1, default=str), encoding="utf-8")
    (outdir / f"{stem}_change_bundle.md").write_text(md, encoding="utf-8")
    print(f"[{stem}] 문장 {len(out)} · 등급 {dict(g)} · 자동 교체 숫자 {n_auto} · C {len(C)}묶음 · D {len(Dsig)} · 변경 묶음 약 {tok_est(md):,}토큰(분석 전체 약 {full_an:,}) → {outdir / (stem + '_change_bundle.md')}")


if __name__ == "__main__":
    main()

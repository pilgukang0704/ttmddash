"""카테고리 AI 기준 기록(ledger) — 12/8 사용자 지시: 분석·구성·결정이 같은 기준으로 움직이도록 제안마다 기록 하나.
기준서: agent/LEDGER_STANDARD.md · 파일: analysis/ledger/<STEM>.json (analysis 본문·팩은 고치지 않는다)

  python -X utf8 scripts/ledger.py check  ST [ST…]            자동 검수(출처 값·품번·시즌·지역·RAW 모델 수·선택 충돌·제외 상품 잔존·계산식 대조)
  python -X utf8 scripts/ledger.py impact ST --old OLD_PACK [--new NEW_PACK] [--bundle review/weekly/<주>/<ST>_weekly.json] [--apply] [--path LEDGER]
                                                               주간 갱신: 바뀐 근거 → 연결된 제안·결정·첫 화면 글만 찾고, --apply 면 근거 값과 '다시 볼 것' 표시만 갱신

선택 결과 계산(evaluate·resolve)은 화면 JS(build_site.py LEDGER_JS)와 같은 규칙이다 — 한쪽을 바꾸면 다른 쪽도 바꾸고 review/ledger_test.py 로 대조한다.
"""
import hashlib, itertools, json, re, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
from validate_analysis import resolve, match_value  # noqa: E402  기존 근거 경로 해석·값 대조 재사용

CODE = re.compile(r"^\d[A-Z]{3,4}[A-Z0-9]{4,6}$")
KINDS = {"모델 제외", "신규 추가", "사양 변경", "유지·시험", "지역 한정", "컬러 추가", "상대 판매 호조", "보충 발주", "확인 후 확정"}


def jl(p):
    return json.loads(Path(p).read_text(encoding="utf-8"))


def lpath(st):
    return ROOT / f"analysis/ledger/{st}.json"


def load(st, path=None):
    p = Path(path) if path else lpath(st)
    return jl(p) if p.exists() else None


# ───────────────────────── 선택 결과 계산 ─────────────────────────
def _D(L):
    return {d["id"]: d for d in L["decisions"]}


def _opt(L, did, lab):
    return next((o for o in _D(L)[did]["options"] if o["label"] == lab), None)


def dn(L, did):
    return f"결정 {[d['id'] for d in L['decisions']].index(did) + 1}"


def mname(L, m):
    return (L.get("names") or {}).get(m) or m


def rdesc(v):
    if not v:
        return "빼기"
    if "*" in v:
        return "넣기"
    return "넣기(" + "·".join({"KOR": "한국", "CHN": "중국", "SEA": "동남아 등"}.get(r, r) for r in v) + ")"


SCOPE_NM = {"total": "전체", "KOR": "한국", "CHN": "중국"}


def scope_name(s):
    if s in SCOPE_NM:
        return SCOPE_NM[s]
    base, _, reg = s.partition("@")
    t = base.split(":", 1)[1].replace("|", " × ") if ":" in base else base
    return (SCOPE_NM.get(reg, reg) + " " if reg else "") + t


def in_scope(L, m, s):
    A = (L.get("attrs") or {}).get(m) or {}
    base, _, _ = s.partition("@")
    if base in ("total", "KOR", "CHN"):
        return True
    if base.startswith("LS:"):
        return A.get("ls") == base[3:]
    if base.startswith("CELL:"):
        return f"{A.get('ls')}|{A.get('cell')}" == base[5:]
    return False


def scope_count(L, state, s):
    reg = s if s in ("KOR", "CHN") else (s.partition("@")[2] or None)
    sel = [m for m, v in state.items() if v and in_scope(L, m, s)]
    if reg:
        if any("*" in state[m] for m in sel):
            return None
        sel = [m for m in sel if reg in state[m]]
    return len(sel)


def evaluate(L, assign):
    """assign = {결정 id: 고른 선택지 이름 | None(적용 안 함)} → 품번 상태·충돌·모델 수"""
    st = {m: (sorted(r) if r else None) for m, r in L["models"].items()}
    own, viol, issues, cells_only = {}, [], [], False

    def setm(m, v, did, lab):
        v = sorted(v) if v else None
        cur = st.get(m)
        if m in own and own[m][0] != did and cur != v:
            o = own[m]
            viol.append({"ds": [o[0], did], "msg": f"{mname(L, m)}을 {dn(L, o[0])} '{o[1]}'은 {rdesc(cur)}, {dn(L, did)} '{lab}'은 {rdesc(v)}로 둡니다"})
            return
        st[m] = v
        own[m] = (did, lab)
    for did in L["order"]:
        lab = assign.get(did)
        if not lab:
            continue
        ops = (_opt(L, did, lab) or {}).get("ops") or {}
        if ops.get("cells_only"):
            cells_only = True
        for m in ops.get("remove") or []:
            setm(m, None, did, lab)
        for m, r in (ops.get("set") or {}).items():
            setm(m, r, did, lab)
    n = {k: scope_count(L, st, k) for k in ("total", "KOR", "CHN")}
    for did in L["order"]:
        lab = assign.get(did)
        o = _opt(L, did, lab) if lab else None
        if not o or o.get("count") is None or cells_only or did == L.get("first") or _D(L)[did].get("start"):
            continue   # 전체 구성 결정의 'n개'는 출발 구성 — 뒤 결정이 바꾼 모델 수는 결과 줄에 보인다(기존 dec_logic 규칙)
        sc = _D(L)[did].get("scope") or "total"
        got = scope_count(L, st, sc)
        if got is None or got == o["count"]:
            continue
        others = sorted({own[m][0] for m in own if own[m][0] != did and in_scope(L, m, sc)}, key=L["order"].index)
        if others:
            viol.append({"ds": [did] + others, "msg": f"{dn(L, did)} '{lab}'은 {scope_name(sc)} {o['count']}개인데, 이 조합이면 {got}개입니다"})
        else:
            issues.append(f"{dn(L, did)} '{lab}': 이름은 {scope_name(sc)} {o['count']}개, 품번 연산 결과는 {got}개")
    return {"state": st, "own": {m: list(v) for m, v in own.items()}, "viol": viol, "n": n, "issues": issues, "cells_only": cells_only}


def resolve_picks(L, picks):
    """화면 규칙: 고른 것만으로 충돌을 보고, 미선택 결정은 결정 순서대로 AI 권고 → 다른 안 → 적용 안 함 순으로 맞춘다."""
    D = _D(L)
    pk = {k: v for k, v in picks.items() if v}
    eff, status = dict(pk), {}
    for did in L["order"]:
        if did in pk:
            status[did] = "pick"
            continue
        d = D[did]
        cands = [d["recommend"]] + [o["label"] for o in d["options"] if o["label"] != d["recommend"]]
        for c in cands:
            t = dict(eff)
            t[did] = c
            if not [v for v in evaluate(L, t)["viol"] if did in v["ds"]]:
                eff[did] = c
                status[did] = "rec" if c == d["recommend"] else "locked"
                break
        else:
            eff[did] = None
            status[did] = "void"
    return eff, status


def prop_state(L, P, ev, eff):
    """제안이 지금 선택 결과에서 살아 있나 → (True, '') | (False, 빠진 이유)"""
    for did, labs in (P.get("requires") or {}).items():
        if eff.get(did) not in labs:
            why = f"{dn(L, did)} '{eff.get(did)}'" if eff.get(did) else f"{dn(L, did)} 적용 안 됨"
            return False, why
    w = P.get("when", "present")
    for m in P.get("models") or []:
        v = ev["state"].get(m)
        bad = (w == "absent" and v) or (w == "present" and not v) or (isinstance(w, dict) and (v or []) != sorted(w.get("regions") or []))
        if bad:
            o = ev["own"].get(m)
            return False, (f"{dn(L, o[0])} '{o[1]}'" if o else "지금 선택")
    return True, ""


def actions_for(L, ev, eff, status):
    act = {p["id"]: prop_state(L, p, ev, eff)[0] for p in L["proposals"]}
    out, seen = [], set()
    for a in L.get("actions") or []:
        if status.get(a["dec"]) == "void":
            continue
        fol = bool(a.get("follow")) and eff.get(a["dec"]) != a["option"]   # 상품별 할 일: 그 상품이 남아 있으면 고른 안과 상관없이 남긴다
        if eff.get(a["dec"]) != a["option"] and not a.get("follow"):
            continue
        if a.get("items"):
            its = [x["text"] for x in a["items"] if (not x.get("prop") or act.get(x["prop"])) and not (fol and not x.get("prop")) and x["text"] not in seen]
            seen.update(its)
            gs = ""
            for g in a.get("groups") or []:   # 한 문장에 묶인 여러 품번: 살아 있는 것만 남긴다
                gi = [x["text"] for x in g["items"] if not x.get("prop") or act.get(x["prop"])]
                if gi:
                    gs += g.get("lead", "") + g.get("join", "·").join(gi) + g.get("tail", "")
            if not its and not gs:
                continue
            what = (a.get("lead") or "") + a.get("join", ", ").join(its) + gs + (a.get("tail") or "")
        else:
            if a.get("props") and not any(act.get(p) for p in a["props"]):
                continue
            what = a["what"]
        out.append({"dec": a["dec"], "when": a.get("when", ""), "who": a.get("who", ""), "what": what, "follow": fol})
    return out


# ───────────────────────── 자동 검수 ─────────────────────────
def _season_of(pack, code):
    se = (pack.get("meta") or {}).get("seasons") or {}
    S = pack["internal"]["styles"]
    for k, s in (("cy_all", se.get("sales")), ("ly_all", se.get("ly")), ("ny_all", se.get("plan"))):
        if any(x.get("part_cd") == code for x in S.get(k) or []):
            return s
    return None


def _labels(pack, code):
    for k in ("cy_all", "ly_all", "ny_all"):
        for x in pack["internal"]["styles"].get(k) or []:
            if x.get("part_cd") == code:
                return x.get("labels") or {}
    return {}


def combos(L):
    return [dict(zip(L["order"], c)) for c in itertools.product(*[[o["label"] for o in _D(L)[d]["options"]] for d in L["order"]])]


def check(st, verbose=True):
    L = load(st)
    if not L:
        return None
    pack = jl(ROOT / f"packs/{st}.json")
    an = jl(ROOT / f"analysis/{st}.json")
    E, W, INFO = [], [], []
    se = pack["meta"]["seasons"]
    raw = [x["part_cd"] for x in pack["internal"]["styles"]["ny_all"]]
    # 1) 시즌·RAW
    if L.get("seasons", {}).get("sales") != se.get("sales") or L.get("seasons", {}).get("plan") != se.get("plan"):
        E.append(f"시즌: 기록 {L.get('seasons')} ≠ 팩 판매 {se.get('sales')}·기획 {se.get('plan')}")
    if L.get("raw_start") != len(raw) or L.get("raw_start") != (an.get("bridge") or {}).get("start"):
        E.append(f"RAW 모델 수: 기록 {L.get('raw_start')} · 팩 {len(raw)} · 변화표 {(an.get('bridge') or {}).get('start')}")
    for m in L["models"]:
        if not m.startswith("ADD:") and m not in raw:
            E.append(f"품번 {m}: {se.get('plan')} RAW(ny_all)에 없음")
    removed_plan = sorted(set(raw) - set(L["models"]))
    br_rm = sorted({x for s in (an.get("bridge") or {}).get("steps") or [] for x in (s.get("remove") or [])})
    if removed_plan != br_rm:
        E.append(f"빼는 품번: 기록 {removed_plan} ≠ 모델 수 변화표 {br_rm}")
    n_add = sum(len(s.get("add") or []) for s in (an.get("bridge") or {}).get("steps") or [])
    if sum(1 for m in L["models"] if m.startswith("ADD:")) != n_add:
        E.append(f"추가 모델: 기록 {sum(1 for m in L['models'] if m.startswith('ADD:'))}개 ≠ 변화표 {n_add}개")
    rec = {d["id"]: d["recommend"] for d in L["decisions"]}
    ev0 = evaluate(L, rec)
    if ev0["n"]["total"] != (an.get("bridge") or {}).get("end"):
        E.append(f"권고 조합 모델 수 {ev0['n']['total']} ≠ 변화표 끝 {(an.get('bridge') or {}).get('end')}")
    for v in ev0["viol"]:
        E.append(f"권고 조합 충돌: {v['msg']}")
    for x in ev0["issues"]:
        E.append(f"권고 조합: {x}")
    # 결정·선택지가 분석과 같은가(이름은 분석의 decisions 를 그대로 씀)
    AD = {d["id"]: d for d in an.get("decisions") or []}
    for d in L["decisions"]:
        a = AD.get(d["id"])
        if not a:
            E.append(f"{d['id']}: 분석 decisions 에 없음")
            continue
        if [o["label"] for o in d["options"]] != list(a.get("options") or []) or d["recommend"] != a.get("recommend"):
            E.append(f"{d['id']}: 선택지·권고가 분석 decisions 와 다름 — 기록을 다시 만들 것")
        for o in d["options"]:
            if (o.get("ops") or {}).get("cells_only"):
                W.append(f"{dn(L, d['id'])} '{o['label']}': 품번 미지정(라벨 조합 개수만) — 제외 품번을 데이터로 적지 못함")
    # 2) 제안: 출처 값·품번·시즌·지역·사양
    ids = set()
    for P in L["proposals"]:
        pid = P["id"]
        if pid in ids:
            E.append(f"{pid}: id 중복")
        ids.add(pid)
        if P.get("kind") not in KINDS:
            E.append(f"{pid}: kind '{P.get('kind')}' 은 {sorted(KINDS)} 중 하나")
        for m in P.get("models") or []:
            if m not in L["models"] and m not in raw:
                E.append(f"{pid}: 모델 {m} 이 기록·RAW 어디에도 없음")
        if not P.get("evidence"):
            E.append(f"{pid}: 근거(evidence) 없음")
        for e in P.get("evidence") or []:
            ok, v = resolve(pack, e["ref"])
            if not ok:
                E.append(f"{pid}: 근거 경로 없음 {e['ref']}")
            elif not match_value(str(e.get("value")), v):
                E.append(f"{pid}: 근거 값 {e.get('value')} ≠ 팩 {v} ({e['ref']})")
        for b in P.get("basis") or []:
            s = _season_of(pack, b["code"])
            if s != b.get("season"):
                E.append(f"{pid}: 근거 품번 {b['code']} 시즌 기록 {b.get('season')} ≠ 팩 {s}")
        rg = P.get("region")
        if rg and P.get("kind") != "모델 제외":
            for m in P.get("models") or []:
                v = ev0["state"].get(m) or []
                if v and "*" not in v and not set(rg) <= set(v):
                    E.append(f"{pid}: 지역 {rg} 이 권고 조합의 {m} 지역 {v} 밖")
        sp = P.get("spec")
        if sp:
            got_raw = _labels(pack, sp["raw"]).get(sp["axis"])
            got_sale = _labels(pack, sp["sale"]).get(sp["axis"]) if sp.get("sale") else None
            if got_raw != sp.get("from"):
                E.append(f"{pid}: RAW {sp['raw']} {sp['axis']} = {got_raw} (기록 from {sp.get('from')})")
            if sp.get("sale") and got_sale != sp.get("to"):
                E.append(f"{pid}: 판매 품번 {sp['sale']} {sp['axis']} = {got_sale} — 제안 사양 to {sp.get('to')} 과 다름(실적이 사양으로 이어지지 않음)")
        if P.get("kind") == "상대 판매 호조":
            for e in P.get("class") or []:
                ok, v = resolve(pack, e["ref"])
                if not ok or v != e["is"]:
                    E.append(f"{pid}: 분류 {e['ref']} = {v} (기록 {e['is']}) — 상대 호조는 같은 카테고리·지역 가운데값 기준 분류로만")
        if P.get("kind") == "보충 발주":
            c = P.get("condition") or {}
            ok, tv = resolve(pack, c.get("target_ref", ""))
            if not ok or tv != c.get("target"):
                E.append(f"{pid}: 목표 재고 주수 {c.get('target')} ≠ 팩 {tv} ({c.get('target_ref')})")
            if P.get("class"):
                E.append(f"{pid}: 보충 발주는 목표 재고 주수 조건으로만 판단(상대 호조 분류를 근거로 쓰지 않음)")
            for r, ref in (c.get("now_refs") or {}).items():
                ok, v = resolve(pack, ref)
                trig = ok and v is not None and v < (tv or 0)
                if (c.get("now") or {}).get(r) != ("보충" if trig else "보충 안 함"):
                    E.append(f"{pid}: {r} 지금 재고 주수 {v} vs 목표 {tv} → '{'보충' if trig else '보충 안 함'}'인데 기록은 {(c.get('now') or {}).get(r)}")
        if P.get("confirm") and not (P["confirm"].get("by") and P["confirm"].get("hold")):
            W.append(f"{pid}: 확인 조건에 by·hold 중 빠진 것")
    # 3) 모든 선택 조합: 기록 모델 수 ↔ 기존 계산식(cells) 대조, 충돌, 제외 상품의 실행 목록 잔존
    try:
        import importlib.util as ilu
        spec = ilu.spec_from_file_location("bs", ROOT / "scripts/build_site.py")
        bs = ilu.module_from_spec(spec)
        spec.loader.exec_module(bs)
        decx = bs.dec_logic(pack, an, st, None) or {}
    except Exception as ex:  # noqa: BLE001
        decx = {}
        E.append(f"계산식(dec_logic) 실패: {ex} — 이 페이지는 보류")
    AN_D = [d["id"] for d in an.get("decisions") or []]
    mism, nviol, left = [], 0, []
    for cb in combos(L):
        ev = evaluate(L, cb)
        nviol += bool(ev["viol"])
        key = "|".join(str((AD[d].get("options") or []).index(cb[d])) if d in cb else "0" for d in AN_D)
        dx = (decx.get("combos") or {}).get(key)
        if dx and not ev["cells_only"] and not ev["viol"] and dx["n"]["total"] != ev["n"]["total"]:
            mism.append(f"{' · '.join(cb[d] for d in L['order'])}: 기록 {ev['n']['total']}개 · 계산식 {dx['n']['total']}개")
        if ev["viol"]:
            continue
        eff, status = resolve_picks(L, cb)
        ev2 = evaluate(L, {k: v for k, v in eff.items() if v})
        acts = actions_for(L, ev2, eff, status)
        txt = " / ".join(a["what"] for a in acts)
        for P in L["proposals"]:
            ok, why = prop_state(L, P, ev2, eff)
            if ok or not P.get("models") or any(ev2["state"].get(m) for m in P["models"]):
                continue   # 제외 상품 = 제안의 품번이 지금 선택에서 빠진 경우(지역만 바뀐 것은 아님)
            for al in (P.get("aliases") or []) + [m for m in P.get("models") or [] if CODE.match(m)]:
                owners = {ev2["own"][m][0] for m in P.get("models") or [] if m in ev2["own"]}
                for a in acts:
                    if al in a["what"] and a["dec"] not in owners:   # 빼기를 고른 그 결정의 할 일은 빠진 상품을 이름으로 부를 수 있다
                        left.append(f"[{' · '.join(cb[d] for d in L['order'])}] {P['id']}({al}) 빠졌는데 할 일에 남음: {a['what'][:80]}")
    if mism:
        W.append(f"모델 수 기록 ↔ 계산식(cells) 다른 조합 {len(mism)}개 — 예: {mism[0]}")
    for x in sorted(set(left))[:20]:
        E.append(x)
    INFO.append(f"선택 조합 {len(combos(L))}개 중 충돌 {nviol}개")
    res = {"stem": st, "errors": E, "warnings": W, "info": INFO, "proposals": len(L["proposals"]), "actions": len(L.get("actions") or [])}
    if verbose:
        print(f"[{st}] 제안 {res['proposals']} · 할 일 {res['actions']} · 오류 {len(E)} · 경고 {len(W)} · {INFO[0]}")
        for x in E:
            print("  ✗", x)
        for x in W:
            print("  !", x)
    return res


# ───────────────────────── 주간 갱신 ─────────────────────────
def impact(st, old, new=None, bundle=None, apply=False, path=None):
    lp = Path(path) if path else lpath(st)
    L = jl(lp)
    po, pn = jl(old), jl(new or ROOT / f"packs/{st}.json")
    an = jl(ROOT / f"analysis/{st}.json")
    lay = an.get("layout") or (jl(ROOT / f"analysis/layout/{st}.json") if (ROOT / f"analysis/layout/{st}.json").exists() else {})
    week = (pn.get("meta") or {}).get("sales_week")
    out = {"stem": st, "old_week": (po.get("meta") or {}).get("sales_week"), "new_week": week, "changed": [], "hold": [], "flipped": [], "residual": [], "decisions": [], "keys": [], "applied": 0}
    hit = {}
    for P in L["proposals"]:
        for i, e in enumerate(P.get("evidence") or []):
            okn, vn = resolve(pn, e["ref"])
            if not okn:
                out["hold"].append({"prop": P["id"], "why": f"새 팩에 근거 경로 없음: {e['ref']}"})
                continue
            if not match_value(str(e.get("value")), vn):
                hit.setdefault(P["id"], []).append({"i": i, "ref": e["ref"], "old": e.get("value"), "new": vn})
        for t in P.get("tests") or []:   # 판단 방향: a op b 가 새 팩에서도 맞나
            oka, a = resolve(pn, t["a"])
            okb, b = (True, t["b"]) if isinstance(t.get("b"), (int, float)) else resolve(pn, t["b"])
            if not (oka and okb) or a is None or b is None:
                out["hold"].append({"prop": P["id"], "why": f"판단 검사 값을 못 읽음: {t}"})
                continue
            if not {">": a > b, ">=": a >= b, "<": a < b, "<=": a <= b}[t["op"]]:
                out["flipped"].append({"prop": P["id"], "test": f"{t['a']} {t['op']} {t['b']}", "now": [a, b]})
    if bundle and Path(bundle).exists():   # 기존 변경 묶음(impact_map) 의 B·C·D 키 → 그 키를 출처로 둔 제안
        keys = jl(bundle).get("keys") or {}
        bk = {k for k, v in keys.items() if str(v.get("grade", "")).startswith(("B", "C", "D"))}   # impact_map 등급: B 부분 수정 · C 새 근거 · D 전면 재분석
        for P in L["proposals"]:
            m = sorted(k for k in bk for s_ in P.get("src") or [] if k == s_ or k.startswith(s_ + ".") or k.startswith(s_ + "["))
            if m:
                hit.setdefault(P["id"], []).append({"bundle": m})
    out["changed"] = [{"prop": k, "why": v} for k, v in sorted(hit.items())]
    touched = sorted(set(hit) | {x["prop"] for x in out["flipped"]} | {x["prop"] for x in out["hold"]})
    PD = {p["id"]: p for p in L["proposals"]}
    out["decisions"] = sorted({d for k in touched for d in (PD[k].get("decisions") or [])})
    out["keys"] = sorted({i for k in touched for i in ([PD[k]["key"]] if PD[k].get("key") is not None else [])})
    # 별도 layout·요약에 이전 판단이 남았나: 판단이 뒤집힌 제안의 이름·품번이 첫 화면 글에 그대로 있으면 후보로
    texts = [("layout.keys", json.dumps(lay.get("keys") or [], ensure_ascii=False)), ("layout.category", json.dumps(lay.get("category") or {}, ensure_ascii=False)),
             ("headline", json.dumps(an.get("headline") or "", ensure_ascii=False)), ("plan_top.headline", json.dumps((an.get("plan_top") or {}).get("headline") or "", ensure_ascii=False))]
    for f in out["flipped"] + out["hold"]:
        P = PD[f["prop"]]
        for al in (P.get("aliases") or []) + [m for m in P.get("models") or [] if CODE.match(m)]:
            for w, t in texts:
                if al in t:
                    out["residual"].append({"prop": P["id"], "where": w, "mention": al})
    status = "보류" if out["hold"] or out["flipped"] else ("갱신" if hit else "변화 없음")
    out["status"] = status
    if apply:
        n = 0
        for k, ws in hit.items():
            P = PD[k]
            for w in ws:
                if "i" in w and P["evidence"][w["i"]].get("value") != w["new"]:
                    P["evidence"][w["i"]]["value"] = w["new"]
                    n += 1
            rv = {"week": week, "why": "근거 값 바뀜 — 이 제안의 글·결정을 다시 볼 것"}
            if P.get("review") != rv:
                P["review"] = rv
                n += 1
        for f in out["flipped"] + out["hold"]:
            P = PD[f["prop"]]
            hv = {"week": week, "why": f.get("why") or f"판단 뒤집힘: {f.get('test')}"}
            if P.get("hold") != hv:
                P["hold"] = hv
                n += 1
        out["applied"] = n
        if n:
            lp.write_text(json.dumps(L, ensure_ascii=False, indent=1), encoding="utf-8")
    od = ROOT / "review/ledger"
    od.mkdir(parents=True, exist_ok=True)
    body = json.dumps(out, ensure_ascii=False, indent=1, sort_keys=True)
    (od / f"{st}_impact.json").write_text(body, encoding="utf-8")
    out["hash"] = hashlib.sha1(body.encode()).hexdigest()[:10]
    return out


def main():
    a = sys.argv[1:]
    if not a or a[0] not in ("check", "impact"):
        sys.exit(__doc__)
    if a[0] == "check":
        bad = 0
        for st in a[1:]:
            r = check(st)
            if r is None:
                print(f"[{st}] 기준 기록 없음 — analysis/ledger/{st}.json")
                continue
            bad += bool(r["errors"])
        sys.exit(1 if bad else 0)
    st = a[1]
    opt = lambda k: a[a.index(k) + 1] if k in a else None  # noqa: E731
    r = impact(st, opt("--old"), opt("--new"), opt("--bundle"), "--apply" in a, opt("--path"))
    print(f"[{st}] {r['old_week']} → {r['new_week']} · 상태 {r['status']} · 근거 바뀐 제안 {len(r['changed'])} · 판단 뒤집힘 {len(r['flipped'])} · 보류 {len(r['hold'])} · 다시 볼 결정 {r['decisions']} · 첫 화면 핵심 판단 {r['keys']} · 잔존 후보 {len(r['residual'])} · 적용 {r['applied']} · 결과 {r['hash']}")
    for x in r["flipped"]:
        print("  뒤집힘", x)
    for x in r["hold"][:10]:
        print("  보류", x)
    for x in r["residual"][:10]:
        print("  잔존 후보", x)


if __name__ == "__main__":
    main()

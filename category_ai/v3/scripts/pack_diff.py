"""주간 갱신 1단계(시제품, 12/6) — 같은 STEM 의 옛 pack 과 새 pack 을 비교해 '이번 주 무엇이 바뀌었나'를 영역별로 낸다.

python -X utf8 scripts/pack_diff.py DJ --old ../backup_R25_packs/DJ.json [--new packs/DJ.json] [--keep-scale] [--out review/DJ_packdiff]
  → review/<STEM>_packdiff.json (impact_map.py 가 읽음) · review/<STEM>_packdiff.md (사람용 요약)

- 리스트는 순서가 아니라 품번·id·라벨값 등 '이름'으로 짝지어 비교한다(순서만 바뀐 것을 변화로 세지 않음).
- 계산식(internal.scale)은 기본으로 옛·새 pack 모두 지금의 scale.py 로 다시 계산한다 → 계산식 변경이 아닌 '자료 변경'만 남는다
  (--keep-scale 이면 pack 안의 값 그대로). analysis/<STEM>.json 이 있으면 그 plan_top(모델 수·칸)으로 옛·새 물량 배분(alloc)도 비교한다.
- 임계 넘음: 판매율 배수(idx)가 1.0·1.10 을 넘나듦 · 판정 글자(signal·quad·verdict·hit) 바뀜 · 증감 부호 뒤집힘 · 상위 순위 바뀜 ·
  RAW 모델 추가/삭제 · RAW 라벨 변경 · 첫 발주 · 새 시장 상품/인스타 게시물/중국 상품/DNA 노트.
읽기만 한다: packs/·analysis/ 는 고치지 않는다.
"""
import copy
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))

# ── 영역 나누기(앞에서부터 처음 맞는 것) ─────────────────────────────
AREAS = [
    ("계산식(scale)", r"^internal\.scale"),
    ("RAW 구성", r"^internal\.styles\.ny_all|^meta\.seasons\.base|^internal\.label_fix|^strategy"),
    ("실제 발주", r"^meta\.seasons\.order_src"),
    ("라벨별 판매율", r"^internal\.(axes|label_cuts|color)|^common_axes"),
    ("지역", r"^internal\.(region_compare|region_top|brand_region)"),
    ("판매", r"^internal\.|^meta\.sales_week|^style_cards"),
    ("무신사", r"^market\.musinsa|^market_items\.mu:"),
    ("경쟁사", r"^market\.competitors|^market_items\.ct:"),
    ("인스타", r"^sns|^market_items\.ig:"),
    ("네이버", r"^naver_kwd"),
    ("중국 주간", r"^china_weekly|^voc_chn|^market_items\.cn:"),
    ("DNA", r"^dna|^brand_dna"),
    ("기타", r"."),
]
AREA_RE = [(a, re.compile(p)) for a, p in AREAS]


def area_of(path):
    p = path.replace("/", ".")
    for a, rx in AREA_RE:
        if rx.search(p):
            return a
    return "기타"


# ── 이름으로 짝짓는 평탄화 ─────────────────────────────────────────
ID1 = ("part_cd", "id", "note_id", "key", "kwd", "link", "goods", "style", "value", "axis", "dimension", "name", "brand", "user", "week", "b", "theme", "region", "title", "date")
ID2 = (("axis", "value"), ("lifestyle", "fit"), ("note_id", "title"), ("week_end", "title"), ("brand", "lifestyle"), ("value", "n"))


def id_of(lst):
    """리스트 원소를 짝지을 이름 필드. 못 찾으면 None(순번)."""
    ds = [x for x in lst if isinstance(x, dict)]
    if not ds or len(ds) != len(lst):
        return None
    for f in ID1:
        vs = [x.get(f) for x in ds]
        if all(v is not None and not isinstance(v, (dict, list)) for v in vs) and len(set(map(str, vs))) == len(vs):
            return (f,)
    for fs in ID2:
        vs = [tuple(x.get(f) for f in fs) for x in ds]
        if all(None not in v for v in vs) and len(set(map(str, vs))) == len(vs):
            return fs
    return None


def flatten(o, pre="", out=None):
    if out is None:
        out = {}
    if isinstance(o, dict):
        if not o:
            out[pre] = {}
        for k, v in o.items():
            flatten(v, f"{pre}.{k}" if pre else str(k), out)
    elif isinstance(o, list):
        if o and all(not isinstance(x, (dict, list)) for x in o):
            out[pre] = tuple(o)          # 글자·숫자 목록은 한 값으로(집합 비교)
            return out
        f = id_of(o)
        for i, v in enumerate(o):
            key = "|".join(str(v.get(x)) for x in f) if f else f"#{i}"
            flatten(v, f"{pre}.{key}", out)
        if not o:
            out[pre] = ()
    else:
        out[pre] = o
    return out


def isnum(v):
    return isinstance(v, (int, float)) and not isinstance(v, bool)


PCTISH = re.compile(r"(st|pct|share|yoy|rate|_pp|progress)(_|$)|_st_|st$", re.I)


def size_of(path, a, b):
    """변화 크기 등급: 작음(반올림 수준)·보통·큼."""
    if not (isnum(a) and isnum(b)):
        return "큼" if a != b else "없음"
    d = b - a
    leaf = path.split(".")[-1]
    if PCTISH.search(leaf):           # % 값은 %p 로
        return "작음" if abs(d) < 0.5 else ("보통" if abs(d) < 3 else "큼")
    if leaf.endswith("idx"):
        return "작음" if abs(d) < 0.03 else ("보통" if abs(d) < 0.1 else "큼")
    r = abs(d) / abs(a) if a else (1 if d else 0)
    return "작음" if r < 0.01 else ("보통" if r < 0.05 else "큼")


# ── 임계 넘음 찾기 ────────────────────────────────────────────────
IDX_KEYS = re.compile(r"(^|_)idx$")
JUDGE_KEYS = {"signal", "quad", "verdict", "hit", "tag", "base_kind", "move", "small_sample"}
SIGN_KEYS = re.compile(r"yoy|diff|effect|^d_|_pp$|growth|vs_|chg|wk_vs_ly")
RANKS = [  # (이름, 평탄화 접두어 정규식) — 상위 3개 구성 또는 순서가 바뀌면 임계
    ("판매율 상위 품번", r"^internal\.styles\.top_st$"), ("판매율 하위 품번", r"^internal\.styles\.bottom_st$"),
    ("판매 수량 상위", r"^internal\.styles\.best_qty$"), ("한국 상위", r"^internal\.region_top\.KOR$"), ("중국 상위", r"^internal\.region_top\.CHN$"),
    ("무신사 상위 상품", r"^market\.musinsa\.top_goods$"), ("무신사 브랜드", r"^market\.musinsa\.brands$"),
    ("네이버 키워드", r"^naver_kwd\.top$"), ("중국 브랜드 월간", r"^china_weekly\.brand_rank_month\.all$"),
    ("인스타 상위 게시물", r"^sns\.top_posts$"),
]


def cross(a, b, lines=(1.0, 1.10), min_move=0.03):
    """배수가 선을 넘나듦. 0.03 미만 움직임(0.99→1.00 같은 경계 흔들림)은 넘음으로 치지 않는다."""
    if not (isnum(a) and isnum(b)) or abs(b - a) < min_move:
        return []
    return [t for t in lines if (a >= t) != (b >= t)]


def signal_class(s):
    """판정 글자의 뜻만 비교(빌드 코드가 문구를 바꾼 것은 변화로 치지 않음): 강함/약함/평균권."""
    t = str(s)
    hits = [(m.start(), c) for c, rx in (("강함", r"강|잘 팔"), ("약함", r"약"), ("평균권", r"평균")) for m in [re.search(rx, t)] if m]
    return min(hits)[1] if hits else t   # 문장에서 먼저 나온 판정어


def get_list(pack, dotted):
    cur = pack
    for k in dotted.split("."):
        if isinstance(cur, dict):
            cur = cur.get(k)
        else:
            return None
    return cur if isinstance(cur, list) else None


RANK_ID = {"market.musinsa.top_goods": "goods", "market.musinsa.brands": "brand", "naver_kwd.top": "kwd",
           "china_weekly.brand_rank_month.all": "name", "sns.top_posts": "link"}


def ident(x, prefer=None):
    if not isinstance(x, dict):
        return str(x)
    for f in ((prefer,) if prefer else ()) + ("part_cd", "kwd", "brand", "name", "link", "id", "goods"):
        if x.get(f) is not None:
            return str(x.get(f))
    return json.dumps(x, ensure_ascii=False)[:40]


def rank_events(old, new):
    ev = []
    paths = {"internal.styles.top_st", "internal.styles.bottom_st", "internal.styles.best_qty", "internal.region_top.KOR", "internal.region_top.CHN",
             "market.musinsa.top_goods", "market.musinsa.brands", "naver_kwd.top", "china_weekly.brand_rank_month.all", "sns.top_posts"}
    names = {re.sub(r"[\^$\\]", "", rx): n for n, rx in RANKS}
    for p in sorted(paths):
        lo, ln = get_list(old, p), get_list(new, p)
        if lo is None or ln is None:
            continue
        io, inn = [ident(x, RANK_ID.get(p)) for x in lo], [ident(x, RANK_ID.get(p)) for x in ln]
        if io[:3] != inn[:3]:
            ev.append(dict(type="순위 바뀜", area=area_of(p), path=p, old=io[:3], new=inn[:3], note=f"{names.get(p, p)} 상위 3 — {' > '.join(io[:3])} → {' > '.join(inn[:3])}", tokens=p.split(".")))
        add, rm = [x for x in inn if x not in io], [x for x in io if x not in inn]
        if add or rm:
            ev.append(dict(type="목록 구성 바뀜", area=area_of(p), path=p, old=rm[:8], new=add[:8], note=f"{names.get(p, p)} 새로 들어옴 {len(add)} · 빠짐 {len(rm)}", tokens=p.split(".")))
    # MLB 의 중국 월간 순위
    def mlb_rank(pk):
        for x in get_list(pk, "china_weekly.brand_rank_month.all") or []:
            if "MLB" in str(x.get("name", "")).upper():
                return x.get("rank")
    a, b = mlb_rank(old), mlb_rank(new)
    if a != b and (a or b):
        ev.append(dict(type="순위 바뀜", area="중국 주간", path="china_weekly.brand_rank_month.all.MLB", old=a, new=b, note=f"MLB 중국 월간 순위 {a} → {b}", tokens=["china_weekly", "brand_rank_month"]))
    return ev


def raw_events(old, new):
    ev = []
    so = {x["part_cd"]: x for x in (old["internal"]["styles"].get("ny_all") or [])}
    sn = {x["part_cd"]: x for x in (new["internal"]["styles"].get("ny_all") or [])}
    add, rm = sorted(set(sn) - set(so)), sorted(set(so) - set(sn))
    base = max(len(so), 1)
    if add or rm:
        big = (len(add) + len(rm)) >= max(3, 0.10 * base)
        ev.append(dict(type="RAW 모델 추가/삭제", area="RAW 구성", path="internal.styles.ny_all", old=rm, new=add, big=big,
                       note=f"RAW {len(so)} → {len(sn)}개 (추가 {len(add)} · 삭제 {len(rm)}){' — 대폭(10% 이상)' if big else ''}", tokens=["ny_all"]))
    lab = []
    for pc in set(so) & set(sn):
        lo, ln = so[pc].get("labels") or {}, sn[pc].get("labels") or {}
        for k in sorted(set(lo) | set(ln)):
            if not k.startswith("_") and lo.get(k) != ln.get(k):
                lab.append((pc, k, lo.get(k), ln.get(k)))
        oo = (so[pc].get("ord_kor") or 0) + (so[pc].get("ord_chn") or 0)
        on = (sn[pc].get("ord_kor") or 0) + (sn[pc].get("ord_chn") or 0)
        if not oo and on:
            ev.append(dict(type="첫 발주", area="실제 발주", path=f"internal.styles.ny_all.{pc}", old=oo, new=on, note=f"{pc} {sn[pc].get('prdt_nm')} 첫 발주 {on:,.0f}장", tokens=["ny_all", pc]))
    if lab:
        ev.append(dict(type="RAW 라벨 변경", area="RAW 구성", path="internal.styles.ny_all.labels", old=None, new=[f"{a} {b}: {c} → {d}" for a, b, c, d in lab[:30]],
                       note=f"RAW 라벨 바뀐 곳 {len(lab)}개 (품번 {len({x[0] for x in lab})}개)", tokens=["ny_all"]))
    return ev


def new_item_events(old, new):
    ev = []
    mo, mn = old.get("market_items") or {}, new.get("market_items") or {}
    label = {"mu": ("무신사", "새 무신사 상품"), "ig": ("인스타", "새 인스타 게시물"), "ct": ("경쟁사", "새 경쟁사 상품"), "cn": ("중국 주간", "새 중국 상품")}
    for pfx, (ar, nm) in label.items():
        add = sorted(k for k in mn if k.startswith(pfx + ":") and k not in mo)
        rm = sorted(k for k in mo if k.startswith(pfx + ":") and k not in mn)
        if add or rm:
            ev.append(dict(type="새 근거", area=ar, path=f"market_items.{pfx}", old=rm, new=add, note=f"{nm} {len(add)}개 · 빠진 것 {len(rm)}개", tokens=["market_items"]))
    do = {(x.get("note_id"), x.get("title")) for x in (old.get("dna") or []) if isinstance(x, dict)}
    dn = [x for x in (new.get("dna") or []) if isinstance(x, dict) and (x.get("note_id"), x.get("title")) not in do]
    if dn:
        ev.append(dict(type="새 근거", area="DNA", path="dna", old=None, new=[f"{x.get('week_end')} {x.get('title')}" for x in dn[:20]], note=f"새 DNA(회의 노트) {len(dn)}개", tokens=["dna"]))
    for p, nm in (("china_weekly.week", "중국 주간 리포트 주차"), ("naver_kwd.max_week", "네이버 기준 주"), ("meta.sales_week", "판매 기준 주"), ("market.musinsa.period", "무신사 기간")):
        a, b = get_val(old, p), get_val(new, p)
        if a != b:
            ev.append(dict(type="기준 주 바뀜", area=area_of(p), path=p, old=a, new=b, note=f"{nm} {a} → {b}", tokens=p.split(".")))
    io = {x.get("title") for x in ((old.get("china_weekly") or {}).get("insights") or [])}
    ins = [x.get("title") for x in ((new.get("china_weekly") or {}).get("insights") or []) if x.get("title") not in io]
    if ins:
        ev.append(dict(type="새 근거", area="중국 주간", path="china_weekly.insights", old=None, new=ins[:10], note=f"새 중국 주간 인사이트 {len(ins)}개", tokens=["china_weekly"]))
    return ev


def get_val(pack, dotted):
    cur = pack
    for k in dotted.split("."):
        if isinstance(cur, dict):
            cur = cur.get(k)
        else:
            return None
    return cur


# ── 계산식·배분 다시 계산 ─────────────────────────────────────────
def prepare(stem, pack, keep_scale=False):
    p = copy.deepcopy(pack)
    if keep_scale and (p.get("internal") or {}).get("scale"):
        return p
    import scale as sm  # noqa: E402
    sm.apply_label_fix(stem, p)
    p["internal"]["scale"] = sm.scale(p)
    return p


def alloc_of(pack, an):
    import scale as sm  # noqa: E402
    LS = (an.get("plan_top") or {}).get("lifestyles") or []
    mt = {x["value"]: x.get("models_to") or 0 for x in LS}
    rm = {x["value"]: {r: ((x.get("regions") or {}).get(r) or {}).get("models_to") for r in ("KOR", "CHN")} for x in LS}
    ct = (an.get("plan_top") or {}).get("cells")
    return sm.alloc(pack["internal"]["scale"], mt, rm, ct)


def alloc_flat(out):
    """배분 결과 → {'alloc.cell.<라이프스타일>.<핏>.<지역>': (물량, 배수, 출발 종류)} · 라이프스타일·지역·전체."""
    d = {}
    for v, o in (out or {}).items():
        if v == "_plan":
            for k in ("KOR", "CHN", "ETC", "total"):
                d[f"alloc.plan.{k}"] = (o.get(k), None, None)
                d[f"alloc.plan_pct.{k}"] = ((o.get("vs_base_pct") or {}).get(k), None, None)   # 기준 대비 %
            d["alloc.plan_pct.vs_stor"] = (o.get("vs_stor_pct"), None, None)
            continue
        for r in ("KOR", "CHN"):
            d[f"alloc.life.{v}.{r}"] = (o.get(r), None, None)
        for fit, cr in (o.get("cells") or {}).items():
            calc = cr.get("calc") or {}
            for r in ("KOR", "CHN"):
                if cr.get(r) is None:
                    continue
                c = calc.get(r) if isinstance(calc.get(r), dict) else calc
                ix = c.get("idx") if c.get("idx") is not None else c.get("signal_idx")
                if ix is None and c.get("st") is not None and c.get("avg"):
                    ix = round(min(c["st"], 100) / c["avg"], 2)
                d[f"alloc.cell.{v}.{fit}.{r}"] = (cr.get(r), ix, c.get("base_kind"))
    return d


def alloc_events(ao, an_):
    ev, rows = [], []
    for k in sorted(set(ao) | set(an_)):
        o, n = ao.get(k, (None, None, None)), an_.get(k, (None, None, None))
        if o == n:
            continue
        vo, vn = o[0], n[0]
        pct = round((vn / vo - 1) * 100, 1) if (isnum(vo) and isnum(vn) and vo) else None
        rows.append(dict(key=k, old=vo, new=vn, pct=pct, idx_old=o[1], idx_new=n[1], kind_old=o[2], kind_new=n[2]))
        tk = k.split(".")
        for t in cross(o[1], n[1]):
            ev.append(dict(type="임계 넘음", area="계산식(scale)", path=k, old=o[1], new=n[1], note=f"칸 {' × '.join(tk[2:4])} {tk[-1]} 판매율 배수 {o[1]} → {n[1]} ({t:.2f} 선 넘음)", tokens=tk))
        if o[2] != n[2] and o[2] and n[2]:
            ev.append(dict(type="판정 바뀜", area="계산식(scale)", path=k, old=o[2], new=n[2], note=f"칸 {' × '.join(tk[2:4])} {tk[-1]} 출발 물량 {o[2]} → {n[2]}", tokens=tk))
    return ev, rows


# ── 본체 ─────────────────────────────────────────────────────────
def diff(stem, old_path, new_path=None, keep_scale=False):
    new_path = Path(new_path) if new_path else ROOT / f"packs/{stem}.json"
    old_raw = json.loads(Path(old_path).read_text(encoding="utf-8"))
    new_raw = json.loads(new_path.read_text(encoding="utf-8"))
    old, new = prepare(stem, old_raw, keep_scale), prepare(stem, new_raw, keep_scale)
    fo, fn = flatten(old), flatten(new)
    changes, struct = [], {}
    for k in sorted(set(fo) | set(fn)):
        a, b = fo.get(k, KeyError), fn.get(k, KeyError)
        if a == b:
            continue
        ar = area_of(k)
        if a is KeyError or b is KeyError:
            # 옛 판에 영역 자체가 없던 경우(구조 추가)는 자료 변화로 세지 않는다
            parent = k.rsplit(".", 1)[0]
            top = ".".join(k.split(".")[:2])
            side = fo if a is KeyError else fn
            if not any(x == top or x.startswith(top + ".") for x in side):
                struct[top] = struct.get(top, 0) + 1
                continue
            changes.append(dict(path=k, area=ar, kind="추가" if a is KeyError else "삭제", old=None if a is KeyError else a, new=None if b is KeyError else b, size="큼"))
            continue
        if isinstance(a, tuple) and isinstance(b, tuple):
            changes.append(dict(path=k, area=ar, kind="목록", old=[x for x in a if x not in b][:10], new=[x for x in b if x not in a][:10], size="큼" if set(a) != set(b) else "작음"))
            continue
        changes.append(dict(path=k, area=ar, kind="값", old=a, new=b, size=size_of(k, a, b)))
    events = []
    for c in changes:
        if c["kind"] != "값":
            continue
        leaf = c["path"].split(".")[-1]
        tk = c["path"].split(".")[:-1]
        if IDX_KEYS.search(leaf):
            for t in cross(c["old"], c["new"]):
                events.append(dict(type="임계 넘음", area=c["area"], path=c["path"], old=c["old"], new=c["new"], note=f"{'.'.join(tk[-3:])} {leaf} {c['old']} → {c['new']} ({t:.2f} 선 넘음)", tokens=tk))
        elif leaf in JUDGE_KEYS:
            if leaf == "signal" and signal_class(c["old"]) == signal_class(c["new"]):
                continue
            events.append(dict(type="판정 바뀜", area=c["area"], path=c["path"], old=c["old"], new=c["new"], note=f"{'.'.join(tk[-3:])} {leaf}: {c['old']} → {c['new']}", tokens=tk))
        elif SIGN_KEYS.search(leaf) and isnum(c["old"]) and isnum(c["new"]) and min(abs(c["old"]), abs(c["new"])) >= 0.5 and (c["old"] > 0) != (c["new"] > 0):
            events.append(dict(type="방향 뒤집힘", area=c["area"], path=c["path"], old=c["old"], new=c["new"], note=f"{'.'.join(tk[-3:])} {leaf} {c['old']} → {c['new']} (증감 방향 뒤집힘)", tokens=tk))
    events += rank_events(old, new) + raw_events(old, new) + new_item_events(old, new)
    an_f = ROOT / f"analysis/{stem}.json"
    alloc_rows, alloc_ok = [], None
    if an_f.exists():
        an = json.loads(an_f.read_text(encoding="utf-8"))
        try:
            ev2, alloc_rows = alloc_events(alloc_flat(alloc_of(old, an)), alloc_flat(alloc_of(new, an)))
            events += ev2
            alloc_ok = True
        except Exception as e:  # noqa: BLE001
            alloc_ok = f"배분 비교 실패: {e}"
    # 계산식(scale) 쪽 변화는 자료 변화의 결과 — 영역 합계에서 따로 센다
    summ = {}
    for c in changes:
        s = summ.setdefault(c["area"], dict(changed=0, added=0, removed=0, big=0, mid=0, small=0))
        s[{"값": "changed", "목록": "changed", "추가": "added", "삭제": "removed"}[c["kind"]]] += 1
        s[{"큼": "big", "보통": "mid", "작음": "small", "없음": "small"}[c["size"]]] += 1
    res = dict(stem=stem, old=str(old_path), new=str(new_path), keep_scale=keep_scale,
               old_meta=dict(built_at=old["meta"].get("built_at"), sales_week=old["meta"].get("sales_week")),
               new_meta=dict(built_at=new["meta"].get("built_at"), sales_week=new["meta"].get("sales_week")),
               summary=summ, structure_added=struct, events=events, alloc=alloc_rows, alloc_ok=alloc_ok,
               n_changes=len(changes), changes=changes)
    return res, old, new


def to_md(r):
    L = [f"# {r['stem']} pack 비교 — {r['old_meta']['built_at']}(판매 {r['old_meta']['sales_week']}) → {r['new_meta']['built_at']}(판매 {r['new_meta']['sales_week']})", "",
         f"옛: `{r['old']}`  새: `{r['new']}`  계산식: {'pack 값 그대로' if r['keep_scale'] else '둘 다 지금 scale.py 로 다시 계산(자료 변화만)'}", "",
         "## 영역별 바뀐 값", "", "| 영역 | 값 바뀜 | 추가 | 삭제 | 큼 | 보통 | 작음(반올림 수준) |", "|---|---:|---:|---:|---:|---:|---:|"]
    for a, _ in AREAS:
        s = r["summary"].get(a)
        if s:
            L.append(f"| {a} | {s['changed']} | {s['added']} | {s['removed']} | {s['big']} | {s['mid']} | {s['small']} |")
    if r["structure_added"]:
        L += ["", "옛 판에 없던 영역(구조 추가 — 자료 변화로 세지 않음): " + ", ".join(f"{k}({v})" for k, v in sorted(r["structure_added"].items()))]
    from collections import Counter
    cnt = Counter(e["type"] for e in r["events"])
    L += ["", f"## 임계·새 근거 {len(r['events'])}건 — " + " · ".join(f"{k} {v}" for k, v in cnt.most_common()), ""]
    for t, _ in cnt.most_common():
        L.append(f"### {t}")
        for e in [e for e in r["events"] if e["type"] == t][:25]:
            L.append(f"- [{e['area']}] {e['note']}")
        more = cnt[t] - 25
        if more > 0:
            L.append(f"- … {more}건 더")
    if r["alloc"]:
        big = [x for x in r["alloc"] if x["pct"] is not None and abs(x["pct"]) >= 5]
        L += ["", f"## 물량 배분(지금 plan_top 기준) 바뀐 칸 {len(r['alloc'])}개 · 5% 이상 {len(big)}개", ""]
        for x in sorted(r["alloc"], key=lambda x: -abs(x["pct"] or 0))[:20]:
            L.append(f"- {x['key']}: {x['old']} → {x['new']} ({x['pct']}%) 배수 {x['idx_old']} → {x['idx_new']}")
    elif r["alloc_ok"] not in (None, True):
        L += ["", r["alloc_ok"]]
    L += ["", "## 크게 바뀐 값(영역별 10개)", ""]
    for a, _ in AREAS:
        cs = [c for c in r["changes"] if c["area"] == a and c["size"] == "큼"][:10]
        if cs:
            L.append(f"**{a}**")
            L += [f"- {c['path']}: {json.dumps(c['old'], ensure_ascii=False)[:60]} → {json.dumps(c['new'], ensure_ascii=False)[:60]}" for c in cs]
    return "\n".join(L)


if __name__ == "__main__":
    a = sys.argv[1:]
    stem = a[0]
    oldp = a[a.index("--old") + 1]
    newp = a[a.index("--new") + 1] if "--new" in a else None
    out = Path(a[a.index("--out") + 1]) if "--out" in a else ROOT / f"review/{stem}_packdiff"
    r, _, _ = diff(stem, oldp, newp, keep_scale="--keep-scale" in a)
    out.parent.mkdir(exist_ok=True)
    Path(str(out) + ".json").write_text(json.dumps(r, ensure_ascii=False, indent=1, default=str), encoding="utf-8")
    Path(str(out) + ".md").write_text(to_md(r), encoding="utf-8")
    from collections import Counter
    ce = Counter(e["type"] for e in r["events"])
    print(f"[{stem}] 바뀐 값 {r['n_changes']}개 · 영역 " + " ".join(f"{k}:{v['changed'] + v['added'] + v['removed']}" for k, v in r["summary"].items())
          + f" · 임계/새 근거 {dict(ce)} · 배분 바뀐 칸 {len(r['alloc'])} → {out}.md")

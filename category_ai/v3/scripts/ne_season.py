"""12/21 A2 — 새 판 시즌 매핑 한 곳.

스템 → 팩(meta.seasons) → 판매·비교·출발 구성·제안 시즌과 화면 글자, 파일 이름 접미사.
  28S 의류·용품: 스템 "<IT>_28S"  판매 26S(마감) · 비교 25S 마감 · 출발 27S 발주(확정 결과) · 제안 28S
  FW 의류·용품:  스템 "<IT>"      판매 26F(진행 중) · 비교 25F 같은 주·마감 · 출발 27F 선발주(RAW) · 제안 27FW

데이터 키(팩·계산 파일의 시즌 코드)는 sales·ly·base·plan_code, 화면 글자는 *_lbl 과 base_ord·plan 이다.
28S 값은 12/21 이전 스크립트에 적혀 있던 글자와 한 글자도 다르지 않아야 한다(바이트 회귀 검사).

새 판 스크립트는 `from ne_season import SN as _SN` 로 쓴다. SN 은 실행 인자(또는 NE_STEM)의 스템으로 정한다.
  _SN.sales "26S"/"26F"   _SN.ly "25S"/"25F"   _SN.base "27S"/"27F"   _SN.plan "28S"/"27FW"(화면)
  _SN.base_ord "27S 발주"/"27F 선발주"   _SN.suffix "_28S"/""   _SN.it28 = 28S 품목 코드(FW면 None — 28S 전용 품목 조건이 FW에서 돌지 않게)
"""
import json
import os
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
STEM_RE = re.compile(r"^(GRP_)?[A-Z]{2,10}(_[A-Z]{2,10})?(_\d\d[SF])?$")

# 화면 표기(12/21 결정): 출발 구성 "27F 선발주", 제안 "27FW". 판매는 진행 중이라 기준 주를 붙여 쓴다(sales_asof).
_FW_LBL = {"base_ord": "{base} 선발주", "plan": "{base}W"}


class Season:
    def __init__(self, stem, meta=None):
        self.stem = stem
        it = stem[4:] if stem.startswith("GRP_") else stem
        self.item = it.split("_")[0]
        sfx = re.search(r"(_\d\d[SF])$", stem)
        self.suffix = sfx.group(1) if sfx else ""
        m = meta or {}
        if self.suffix == "_28S" or (m.get("plan") == "28S"):
            self.fw = False
            self.sales, self.ly, self.base, self.plan_code = m.get("sales", "26S"), m.get("ly", "25S"), m.get("base", "27S"), m.get("plan", "28S")
            self.plan = self.plan_code
            self.base_ord = f"{self.base} 발주"
            self.prev_win = "25F"           # 판매 시즌 전 창(첫 판매 주가 앞 시즌 창에 걸친 모델)
            self.sales_closed = True
            self.sales_ss, self.base_ord_ss = f"{self.sales}S", f"{self.base}S 발주"   # 화면 머리 "26SS 판매 → 27SS 발주"
        else:
            self.fw = True
            self.sales, self.ly, self.base = m.get("sales", "26F"), m.get("ly", "25F"), m.get("base", "27F")
            self.plan_code = m.get("plan", self.base)
            self.plan = _FW_LBL["plan"].format(base=self.base)
            self.base_ord = _FW_LBL["base_ord"].format(base=self.base)
            self.prev_win = self.sales[:2] + "S"
            self.sales_closed = bool(m.get("sales_closed", False))
            self.sales_ss, self.base_ord_ss = f"{self.sales[:2]}FW", self.base_ord   # "26FW 판매 → 27F 선발주"
        # 12/22 FW 공통: 27F 선발주가 한 모델도 없는 품목(ne_fw_pack 이 meta.seasons.pre_total 에 적음). 28S·값 없는 팩은 False
        self.pre_total = m.get("pre_total")
        self.nopre = bool(self.fw and self.pre_total is not None and float(self.pre_total) == 0)
        self.sales_week = m.get("sales_week")
        self.ly_week = m.get("ly_week")
        self.ly_close = m.get("ly_close")
        self.windows = m.get("windows") or {}
        # 12/22 ACC(용품) 새 판: 용품 분기는 이 한 곳에서 판단한다(plan/acc_groups.json pages 에 있는 품목).
        #   acc_group  HEADWEAR·BAG·SHOES·ETC_ACC   lead_weeks = 목표 재고 주수(생산 리드타임, v2_params.target_woc: 모자 12·가방 14·신발 16·기타 12)
        #   type1      화면 표기(DB_PRDT TYPE1, 세 글자 코드 금지)   acc_win  판매 창(S/S 3~8월, F/W 9~2월)
        #   의류 스템은 acc=False 라 값이 모두 None(의류 출력 불변)
        _ap = _acc_page(self.item)
        self.acc = bool(_ap)
        self.acc_group = (_ap or {}).get("group")
        self.lead_weeks = _acc_lead(self.acc_group) if self.acc else None
        self.type1 = _acc_type1(self.item) if self.acc else None
        self.acc_ko = ((_ap or {}).get("title_ko") or "").replace(" S/S", "").replace(" F/W", "") or None
        self.acc_win = (("2026-09-01", "2027-02-28") if self.fw else ("2026-03-01", "2026-08-31")) if self.acc else None
        self.it28 = None if self.fw else self.item
        self.c27_tag = f"_{self.base}" if self.fw else ""
        self.tmall_win = (f"20{self.sales[:2]}-09-01", self.sales_week or f"20{int(self.sales[:2]) + 1}-02-28") if self.fw else ("2026-03-01", "2026-08-31")   # 출발 구성 컬러 발주 파일: 28S color27_<IT>.json · FW color27_<IT>_27F.json
        # 다시 볼 시점: 28S는 출발 시즌(27S) 판매가 나오는 4·5월, FW는 출발 구성이 곧 제안 시즌이라 26F 마감(2027-02 말) 뒤 3월
        if self.fw:
            self.chk1_s = f"{self.sales} 마감"
            self.chk1 = self.chk2 = f"2027년 3월 {self.chk1_s}"
            self.chk1_ym = self.conf_ym = "2027-03"
            self.conf_m = "2027년 3월"
        else:
            self.chk1_s = self.base
            self.chk1, self.chk2 = f"2027년 4월 {self.base}", f"2027년 5월 {self.base}"
            self.chk1_ym, self.conf_ym, self.conf_m = "2027-04", "2027-05", "2027년 5월"

    # 화면 보조 글자
    @property
    def sales_asof(self):
        """판매 기준 글자: 28S '26S'(마감) · FW '26F(12/20 기준)'."""
        if not self.fw or not self.sales_week:
            return self.sales
        y, mo, d = self.sales_week.split("-")
        return f"{self.sales}({int(mo)}/{int(d)} 기준)"

    @property
    def ly_cmp(self):
        """비교 글자: 28S '25S 마감' · FW '25F 같은 주'."""
        return f"{self.ly} 같은 주" if self.fw else f"{self.ly} 마감"

    def __repr__(self):
        return f"Season({self.stem}: {self.sales}→{self.base_ord}→{self.plan}, fw={self.fw})"


_ACC_CFG = None


def _acc_cfg():
    global _ACC_CFG
    if _ACC_CFG is None:
        f = ROOT / "plan/acc_groups.json"
        try:
            _ACC_CFG = json.loads(f.read_text(encoding="utf-8")) if f.exists() else {}
        except Exception:
            _ACC_CFG = {}
    return _ACC_CFG


def _acc_page(item):
    """12/22 ACC: 품목 코드가 용품 페이지(acc_groups.json pages[].item)면 그 페이지 설정(첫 줄), 아니면 None."""
    for p in _acc_cfg().get("pages") or []:
        if p.get("item") == item:
            return p
    return None


def _acc_lead(group):
    return ((_acc_cfg().get("v2_params") or {}).get("target_woc") or {}).get(group)


def _acc_type1(item):
    """화면 표기 = DB_PRDT TYPE1(build_site.ACC_TYPE1 과 같은 값). 표가 없으면 acc_source.CATEGORY 이름."""
    try:
        sys.path.insert(0, str(ROOT / "scripts"))
        import acc_source as _AS
        return _AS.CATEGORY.get(item) or item
    except Exception:
        return item


def _pack_meta(stem):
    cands = []
    if os.environ.get("NE_PACKS"):
        cands.append(Path(os.environ["NE_PACKS"]) / f"{stem}.json")
    cands += [ROOT / "new/r79/override/packs" / f"{stem}.json", ROOT / "packs" / f"{stem}.json"]
    for f in cands:
        if f.exists():
            try:
                with open(f, encoding="utf-8") as fh:
                    head = fh.read(200000)
                i = head.find('"seasons"')
                if i >= 0:   # 큰 팩을 통째로 읽지 않고 meta.seasons 만
                    j = head.find("{", i)
                    depth, k = 0, j
                    while k < len(head):
                        depth += head[k] == "{"
                        depth -= head[k] == "}"
                        if depth == 0:
                            return json.loads(head[j:k + 1])
                        k += 1
                return (json.loads(f.read_text(encoding="utf-8")).get("meta") or {}).get("seasons") or {}
            except Exception:
                continue
    return {}


def market_titles(stem):
    """12/22 FW 공통: 시장 라벨(경쟁사·무신사·인스타 온톨로지 디자인 값) 소문자 → 화면 Title Case 표(classic t-shirt → Classic T-Shirt).
    값은 research/ne/gap_<STEM>.json 의 라벨 값과 팩 market·sns 분포(dist·monthly_post) 키에서 모은다(기사 제목은 건드리지 않게 라벨 값만). 28S는 빈 표."""
    s = get(stem)
    if not s.fw:
        return {}
    pat = re.compile(r"[a-z][a-z\-_ ]*[a-z]")   # 12/22: snake_case 시장 라벨(graphic_print)도 포함
    out = set()
    _dist_keys = set()

    def ok(v):
        return isinstance(v, str) and pat.fullmatch(v) and (" " in v or "-" in v or "_" in v) and len(v.replace("_", " ").split()) <= 3

    def walk(o, path, keys_only):
        if isinstance(o, dict):
            for k, v in o.items():
                if ok(k) and ("dist" in path or "monthly_post" in path) and "region" not in path:
                    out.add(k)
                    if keys_only:
                        _dist_keys.add(k)
                if not keys_only and ok(v) and path.split(".")[-1:] != ["region"]:
                    out.add(v)
                walk(v, f"{path}.{k}", keys_only)
        elif isinstance(o, list):
            for v in o:
                walk(v, path, keys_only)
    g = ROOT / "research/ne" / f"gap_{stem}.json"
    if g.exists():
        walk(json.loads(g.read_text(encoding="utf-8")), "gap.dist", False)
    for f in ([Path(os.environ["NE_PACKS"]) / f"{stem}.json"] if os.environ.get("NE_PACKS") else []) + [ROOT / "new/r79/override/packs" / f"{stem}.json"]:
        if f.exists():
            pk = json.loads(f.read_text(encoding="utf-8"))
            walk({k: pk.get(k) for k in ("market", "sns")}, "", True)
            break
    # snake_case 값은 시장 라벨 값 자리(축 rows.value · market_top 첫 값 · 팩 dist 키)에서 온 것만 쓰고, JSON 키 이름(coverage_pct 같은 코드 이름)은 뺀다
    keys = set()

    def kwalk(o):
        if isinstance(o, dict):
            keys.update(o.keys())
            for v in o.values():
                kwalk(v)
        elif isinstance(o, list):
            for v in o:
                kwalk(v)
    snake_ok = set()
    if g.exists():
        gj = json.loads(g.read_text(encoding="utf-8"))
        kwalk(gj)
        for A_ in (gj.get("axes") or {}).values():
            snake_ok.update(r.get("value") for r in A_.get("rows") or [] if isinstance(r, dict))
            for t in (A_.get("market_top") or {}).values():
                if t and isinstance(t, list) and t[0]:
                    snake_ok.add(t[0][0] if isinstance(t[0], list) else t[0])
    _code = re.compile(r"vlm_|.*_(pct|nm|n|cnt|id|cd)$")
    out = {v for v in out if "_" not in v or (v in snake_ok or v in _dist_keys) and v not in keys and not _code.match(v)}
    # 한 낱말 소문자 시장 라벨(windbreaker)은 축 rows.value · market_top 값에서만(CSS 낱말 none·auto 같은 것과 섞이지 않게 4자 이상·멈춤 낱말 제외)
    _stop = {"none", "auto", "left", "right", "bold", "block", "flex", "grid", "hidden", "normal", "other", "unknown", "center", "inherit", "solid", "white", "black"}
    out |= {v for v in snake_ok if isinstance(v, str) and re.fullmatch(r"[a-z]{4,}", v) and v not in _stop and v not in keys}
    tc = lambda w: "-".join(x[:1].upper() + x[1:] for x in w.split("-"))
    return {v: " ".join(tc(w) for w in v.replace("_", " ").split()) for v in sorted(out, key=len, reverse=True)}


_CACHE = {}


def get(stem):
    if stem not in _CACHE:
        _CACHE[stem] = Season(stem, _pack_meta(stem))
    return _CACHE[stem]


def _argv_stem():
    if os.environ.get("NE_STEM"):
        return os.environ["NE_STEM"]
    for a in sys.argv[1:]:
        if STEM_RE.match(a):
            return a
    return "TS_28S"


def _check_argv():
    stems = [a for a in sys.argv[1:] if STEM_RE.match(a)]
    kinds = {get(s).fw for s in stems}
    if len(kinds) > 1:
        raise SystemExit(f"ne_season: 28S 와 FW 스템을 한 번에 돌릴 수 없습니다 {stems}")


if __name__ != "__main__":
    _check_argv()
SN = get(_argv_stem())


def use(stem):
    """여러 스템을 도는 스크립트가 스템마다 부른다(같은 종류만 허용)."""
    global SN
    s = get(stem)
    if s.fw != SN.fw:
        raise SystemExit(f"ne_season: 시즌 종류가 다른 스템 {stem}")
    SN.__dict__.update(s.__dict__)
    return SN


if __name__ == "__main__":
    for s in sys.argv[1:] or ["TS_28S", "DJ"]:
        x = get(s)
        print(x, x.sales_asof, x.ly_cmp, x.suffix or "(접미사 없음)", x.prev_win)

"""PART 04 맺음(parts.line)이 없는 품목에 같은 틀의 결론·전략을 만든다.
숫자는 모두 analysis.plan_top.lifestyles(모델 수 · 지역별 권고 물량)에서 가져오고, 근거는 pack의 Lifestyle별 RAW 모델 수를 가리킨다."""
import json, sys, glob, os, pathlib
V3 = pathlib.Path(__file__).parent.parent; apply = "--apply" in sys.argv
def josa(w, a, b):  # 받침에 따라 은/는
    c = w[-1]; 
    if "가" <= c <= "힣": return a if (ord(c) - 0xAC00) % 28 else b
    return a if c.lower() in "lmnr" else b
n_done = 0
for f in sorted(glob.glob(str(V3 / "analysis" / "*.json"))):
    st = os.path.basename(f)[:-5]
    if st.startswith(("GRP", "_")) or not (V3 / "site_round" / f"{st}.html").exists(): continue
    raw = open(f, "rb").read(); A = json.loads(raw.decode("utf-8"))
    if (A.get("parts") or {}).get("line"): continue
    rows = [x for x in (A.get("plan_top") or {}).get("lifestyles") or [] if (x.get("models_base") or 0) or (x.get("models_to") or 0)]
    if not rows: print(st, "자료 없음"); continue
    pl = "28S" if st.endswith("_28S") else "27F"
    vol = lambda x, r: float(((x.get("regions") or {}).get(r) or {}).get("volume_to") or 0)
    tot = lambda x: vol(x, "KOR") + vol(x, "CHN")
    rows.sort(key=lambda x: -tot(x)); total = sum(tot(x) for x in rows)
    def piece(x):
        a, z, v = int(x.get("models_base") or 0), int(x.get("models_to") or 0), x["value"]
        return f"{v} {a}개 그대로" if a == z else f"{v} {a}개에서 {z}개로"
    shown = rows[:4]
    share = "·".join(f"{x['value']} {tot(x) / total * 100:.1f}%" for x in rows[:3] if tot(x) > 0) if total else ""
    concl = f"{pl} 모델 수는 " + ", ".join(piece(x) for x in shown) + " 둡니다" + "."
    strat = []
    for x in rows[:3]:
        k, c = vol(x, "KOR"), vol(x, "CHN")
        if k + c <= 0: continue
        strat.append(x["value"] + " " + "·".join(p for p in (f"한국 {k:,.0f}pcs" if k else "", f"중국 {c:,.0f}pcs" if c else "") if p))
    if len(strat) < 2:
        x = rows[0]; mk = ((x.get("regions") or {}).get("KOR") or {}).get("models_to") or 0; mc = ((x.get("regions") or {}).get("CHN") or {}).get("models_to") or 0
        strat.append(f"{x['value']} 모델은 한국 {mk}개·중국 {mc}개")
    P = json.load(open(V3 / "packs" / f"{st}.json", encoding="utf-8"))
    ax = next((a for a in P["internal"]["axes"] if a.get("key") == "lifestyle"), {"rows": []})
    ny = {r["value"]: r.get("ny_n") for r in ax["rows"]}
    ev = [{"src": "pack", "ref": f"internal.axes/lifestyle/{x['value']}/ny_n", "value": ny[x["value"]]} for x in rows[:3] if ny.get(x["value"]) is not None]
    mism = [(x["value"], x.get("models_base"), ny.get(x["value"])) for x in rows if ny.get(x["value"]) is not None and int(ny[x["value"]]) != int(x.get("models_base") or 0)]
    q = {"question": "라이프스타일별로 무엇을 늘리고 줄이나?", "conclusion": concl, "strategy": strat[:3], "evidence": ev}
    print(st, len(concl), "|", concl, "|", strat, ("| RAW 수 다름 " + str(mism)) if mism else "")
    if apply:
        A.setdefault("parts", {})["line"] = q
        nl = "\r\n" if b"\r\n" in raw else "\n"
        open(f, "w", encoding="utf-8", newline=nl).write(json.dumps(A, ensure_ascii=False, indent=1) + ("\n" if raw.endswith(b"\n") else ""))
    n_done += 1
print("품목", n_done)

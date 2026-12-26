# -*- coding: utf-8 -*-
"""R117 — analysis/new/fix116/<STEM>.json 의 문장 교정을 화면 원본과 원고에 적용한다.

기본은 검사만 한다. --apply 를 주면 new/r79/<STEM>_r84.html, new/r79/<STEM>.html,
override analysis·layout JSON 에서 old 를 new 로 바꾼다. 화면 원본(_r84.html)에 old 가 없으면
그 품목은 적용하지 않는다. 적용 뒤에는 ne_pres_entry.py 로 site_round 를 다시 만든다.
"""
import io, json, sys, glob, os, re

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BAN = ["MLB는", "판매율이 두 해 모두", "MLB에 없던", "→", "기대됩니다", "η", "TTL"]


def rd(p):
    return io.open(p, encoding="utf-8", newline="").read()


def variants(s):
    """화면 원본은 JSON 문자열 안의 글자라 표기가 다를 수 있다."""
    v = [s, s.replace("\\/", "/"), s.replace("/", "\\/")]
    try:
        v.append(json.dumps(s, ensure_ascii=False)[1:-1])
    except Exception:
        pass
    out = []
    for x in v:
        if x not in out:
            out.append(x)
    return out


def main():
    apply = "--apply" in sys.argv
    only = [a for a in sys.argv[1:] if not a.startswith("--")]
    bad = 0
    done = []
    for fp in sorted(glob.glob(os.path.join(ROOT, "analysis", "new", os.environ.get("NE_FIX_DIR", "fix116"), "*.json"))):
        stem = os.path.basename(fp)[:-5]
        if only and stem not in only:
            continue
        fx = json.load(io.open(fp, encoding="utf-8"))
        targets = [os.path.join(ROOT, "new", "r79", stem + "_r84.html"),
                   os.path.join(ROOT, "new", "r79", stem + ".html"),
                   os.path.join(ROOT, "new", "r79", "override", "analysis", stem + ".json"),
                   os.path.join(ROOT, "new", "r79", "override", "layout", stem + ".json")]
        txt = {p: rd(p) for p in targets if os.path.exists(p)}
        main_p = targets[0]
        ok = True
        for i, e in enumerate(fx.get("edits", [])):
            old, new = e["old"], e["new"]
            n = txt[main_p].count(old)
            flags = []
            if n == 0:
                flags.append("화면 원본에 old 없음")
                ok = False
            if old == new:
                flags.append("old와 new가 같음")
            for b in BAN:
                if b in new and b not in old:
                    flags.append("금지 표현 " + b)
            if re.search(r"[<>]", new) and not re.search(r"[<>]", old):
                flags.append("new에 태그 글자")
            if len(new) - len(old) > 200:
                flags.append("200자 넘게 늘어남")
            print("%-8s #%d 화면 %d곳 %+d자 %s" % (stem, i + 1, n, len(new) - len(old), " / ".join(flags) or "ok"))
            if flags:
                bad += 1
        if not ok:
            continue
        if apply:
            for e in fx.get("edits", []):
                for p in txt:
                    for o in variants(e["old"]):
                        if o in txt[p]:
                            nw = e["new"]
                            if o != e["old"]:
                                nw = variants(e["new"])[variants(e["old"]).index(o)] if len(variants(e["new"])) == len(variants(e["old"])) else e["new"]
                            txt[p] = txt[p].replace(o, nw)
                            break
            for p in txt:
                io.open(p, "w", encoding="utf-8", newline="").write(txt[p])
            done.append(stem)
        for r in fx.get("report", []):
            print("   보고:", r)
    print("문제 %d건" % bad, "· 적용", " ".join(done) if apply else "· 검사만 함")


if __name__ == "__main__":
    main()

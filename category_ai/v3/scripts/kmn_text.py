"""회의 자료(S3 key_meeting_notes 에서 받은 중국 리포트 HTML·PDF) → 글만 뽑은 txt (에이전트가 읽고 인용하는 용도).
HTML: 보이는 글 + 스크립트 안 문자열 상수(한글·중문·숫자 포함 25자 이상). PDF: pypdf 로 쪽별 글.
결과: category_ai/cache/key_meeting_notes/_text/<날짜>_<이름>.txt
실행: python -X utf8 v3/scripts/kmn_text.py
"""
import re
from pathlib import Path

KMN = Path(__file__).resolve().parents[2] / "cache/key_meeting_notes"
OUT = KMN / "_text"


def html_text(t):
    t = re.sub(r"data:[^\"')\s]{100,}", "", t)
    strs = re.findall(r"[\"'`]([^\"'`\n]*[가-힣一-鿿][^\"'`\n]{20,600})[\"'`]", "".join(re.findall(r"<script[\s\S]*?</script>", t)))
    body = re.sub(r"<script[\s\S]*?</script>|<style[\s\S]*?</style>", "", t)
    body = re.sub(r"<[^>]+>", "\n", body).replace("&nbsp;", " ")
    lines = [l.strip() for l in body.split("\n") if l.strip()]
    seen, out = set(), []
    for l in lines + ["--- 스크립트 문자열 ---"] + strs:
        l = re.sub(r"<[^>]+>", " ", l).strip()
        if l and l not in seen:
            seen.add(l)
            out.append(l)
    return "\n".join(out)


def pdf_text(p):
    from pypdf import PdfReader
    r = PdfReader(str(p))
    return "\n".join(f"=== p{i + 1}\n{(pg.extract_text() or '').strip()}" for i, pg in enumerate(r.pages))


if __name__ == "__main__":
    OUT.mkdir(exist_ok=True)
    for f in sorted(KMN.rglob("*")):
        if f.is_dir() or "_text" in f.parts or re.search(r"weekly report", f.name, re.I):
            continue
        try:
            txt = pdf_text(f) if f.suffix.lower() == ".pdf" else html_text(f.read_text(encoding="utf-8", errors="ignore")) if f.suffix.lower() == ".html" else None
        except Exception as e:
            print("실패", f.name, e)
            continue
        if txt is None:
            continue
        dst = OUT / f"{f.parent.name}_{f.stem}.txt"
        dst.write_text(txt, encoding="utf-8")
        print(f"{dst.name}  {len(txt):,}자")

"""화면 이미지 깨짐 검사 — 게시 전에 site/<STEM>.html 이 부르는 이미지 주소를 실제로 받아 본다.

사용: python -X utf8 scripts/check_images.py [STEM ...]   (없으면 site/*.html 전부)
  - 같은 주소는 한 번만, 병렬 GET(Range bytes=0-0, 브라우저 User-Agent, Referer static-dashff)
  - 200/206 이 아니면 목록 출력, 하나라도 있으면 종료코드 1
  - 결과는 review/_image_check.json 에 캐시 — 24시간 안에 OK 였던 주소는 다시 보지 않는다(깨진 주소는 매번 다시 본다)
  - 화면이 그리지 않는 스타일 카드 CAD 칸("img_cad")에만 있는 주소는 빼고 본다
  - 페이지의 <img> 가 모두 referrerpolicy="no-referrer" 면 브라우저처럼 Referer 없이 받는다
    (무신사 image.msscdn.net 은 static-dashff Referer 를 붙이면 멀쩡한 사진도 404 를 준다)
"""
import json
import re
import sys
import time
import urllib.error
import urllib.request
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CACHE = ROOT / "review/_image_check.json"
TTL = 24 * 3600
UA = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0 Safari/537.36"
REF = "https://static-dashff.fnf.co.kr/"
URL_RE = re.compile(r"https?://[^\s\"'<>`\\)]+")
IMG_RE = re.compile(r"\.(jpe?g|png|webp|gif|avif)(\b|$)|/images?/|/thnail/|/originals/|alicdn\.com|xhscdn", re.I)
CAD_RE = re.compile(r'"img_cad"\s*:\s*"(https?://[^"]+)"')


def page_urls(html):
    html = html.replace("\\/", "/").replace("&amp;", "&")
    cnt = {}
    for u in URL_RE.findall(html):
        u = u.rstrip(".,;")
        if IMG_RE.search(u.split("?")[0]):
            cnt[u] = cnt.get(u, 0) + 1
    for u in CAD_RE.findall(html):   # CAD 칸에만 나오는 주소는 화면이 부르지 않는다
        if u in cnt:
            cnt[u] -= 1
    return {u for u, n in cnt.items() if n > 0}


def no_referrer(html):
    tags = re.findall(r"<img\s[^>]*", html)
    return bool(tags) and all('referrerpolicy="no-referrer"' in t for t in tags)


def fetch(u, ref=True):
    h = {"User-Agent": UA, "Range": "bytes=0-0", "Accept": "image/*,*/*;q=0.8"}
    if ref:
        h["Referer"] = REF
    req = urllib.request.Request(u, headers=h)
    for attempt in range(2):
        try:
            with urllib.request.urlopen(req, timeout=20) as r:
                return r.status
        except urllib.error.HTTPError as e:
            return e.code
        except Exception as e:  # 연결 오류는 한 번 더
            if attempt:
                return f"ERR {type(e).__name__}"
            time.sleep(1)


def main(stems, site_dir=None):
    sd = Path(site_dir) if site_dir else ROOT / "site"   # 12/9 R54: 새 라운드 화면 폴더도 검사
    files = [sd / f"{s}.html" for s in stems] if stems else sorted(sd.glob("*.html"))
    use, ref = {}, {}
    for f in files:
        if not f.exists():
            print(f"✗ 없음: {f}")
            continue
        html = f.read_text(encoding="utf-8")
        nr = no_referrer(html)
        for u in page_urls(html):
            use.setdefault(u, []).append(f.stem)
            ref[u] = ref.get(u, False) or not nr   # Referer 를 보내는 페이지가 하나라도 있으면 Referer 로 본다
    cache = json.loads(CACHE.read_text(encoding="utf-8")) if CACHE.exists() else {}
    now = time.time()
    todo = [u for u in use if not (cache.get(u, {}).get("ok") and now - cache[u].get("t", 0) < TTL)]
    print(f"이미지 {len(use)}개 (페이지 {len(files)}개) · 새로 확인 {len(todo)}개")
    with ThreadPoolExecutor(24) as ex:
        for u, st in zip(todo, ex.map(fetch, todo, [ref[u] for u in todo])):
            cache[u] = {"status": st, "ok": st in (200, 206), "t": now}
    CACHE.parent.mkdir(exist_ok=True)
    CACHE.write_text(json.dumps(cache, ensure_ascii=False, indent=1), encoding="utf-8")
    # 12/6: 분석이 인용한 사진(analysis·사진 확인표에 주소가 있는 것)이 깨지면 ✗(게시 멈춤),
    #       팩 갤러리·카탈로그처럼 화면이 onerror 로 카드째 숨기는 사진은 △(경고만)
    cited = set()
    for f in files:
        for src in (ROOT / f"analysis/{f.stem}.json", ROOT / f"review/{f.stem}_photo_check.json"):
            if src.exists():
                t = src.read_text(encoding="utf-8")
                cited |= {u for u in use if u in t}
    bad_all = sorted((u for u in use if not cache[u]["ok"]), key=lambda u: (use[u], u))
    bad = [u for u in bad_all if u in cited]
    for u in bad_all:
        print(f"{'✗' if u in cited else '△'} {cache[u]['status']}  {','.join(sorted(set(use[u])))}  {u}")
    print(f"인용 사진 깨짐 {len(bad)}개 · 화면이 숨기는 자료 사진 깨짐 {len(bad_all) - len(bad)}개")
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))

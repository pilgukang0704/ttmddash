"""Total Merchandising Agent — 허브 실행 (P0)

1) 등록 카드(hub/registry/agents/*.json)를 읽고
2) 각 에이전트 상태를 모은다: 작업 스케줄러 결과 · 결과물 갱신 시각 · 최신 주소(해시 배포 주소는 로그에서)
3) (선택) 대시보드 캡처를 새로 찍고
4) 포털 hub/portal/ 을 만든다: index.html · status/latest.json · registry/agents.json · reports/weekly-ai-report.html
5) (선택) Snowflake FNF.ORG_MLB_AX.TMD_HUB_SIGNAL 에 상태 행을 적재
6) (선택) S3 mlb_ax/total_merchandising_agent/ 에 올린다

사용법 (FNF_DATA 에서):
  venv_py311\\Scripts\\python.exe -X utf8 Total_Merchandising_Dashboard\\hub\\hub_run.py              # 만들기만
  ... hub_run.py --capture --snowflake --publish                                                     # 매주 실행
"""
import argparse, glob, html as H, json, re, subprocess, sys, urllib.request
from datetime import datetime, timedelta
from pathlib import Path

HUB = Path(__file__).resolve().parent
F = HUB.parents[1]                                  # FNF_DATA
REG = HUB / "registry" / "agents"
PORTAL = HUB / "portal"
BUCKET, PREFIX = "op-milkyway-pub-s3", "mlb_ax/total_merchandising_agent/"
PUBLIC = "https://static-dashff.fnf.co.kr/" + PREFIX   # CloudFront 는 폴더 주소(/)에 index.html 을 붙여주지 않음 → 링크는 항상 .../index.html
AWS = ["--profile", "fnf-trend-dashboard", "--region", "ap-northeast-2", "--no-cli-pager"]
GROUPS = [("guide", "사람이 정한 방향", "#6f9bb5"), ("market", "시장 · 트렌드", "#7b4dff"), ("internal", "사내 실적", "#0071e3"),
          ("plan", "기획 · 실행", "#1f9d55"), ("team", "타 부서 · 지사", "#c77700")]
CADENCE = {"weekly": "매주 자동", "manual": "수동", "fixed": "고정", "received": "수령본", "realtime": "실시간"}
NOW = datetime.now()
RUN_ID = NOW.strftime("%Y%m%d_%H%M")


def log(*a):
    print(*a, flush=True)


# ── 상태 수집 ─────────────────────────────────────────────
def task_info(names):
    if not names:
        return {}
    ps = ("$r=@{}; foreach($n in @(" + ",".join(f"'{n}'" for n in names) + ")){ try { $i = Get-ScheduledTask -TaskName $n -ErrorAction Stop | Get-ScheduledTaskInfo; "
          "$r[$n]=@{last=$i.LastRunTime.ToString('s'); next=$i.NextRunTime.ToString('s'); result=$i.LastTaskResult} } catch { $r[$n]=$null } }; $r | ConvertTo-Json -Compress")
    out = subprocess.run(["powershell", "-NoProfile", "-Command", ps], capture_output=True, text=True, timeout=60).stdout.strip()
    return json.loads(out) if out else {}


def newest(pattern):
    files = [Path(p) for p in glob.glob(str(F / pattern))]
    return max(files, key=lambda p: p.stat().st_mtime) if files else None


def resolve_url(card):
    u = card.get("url")
    if not u:
        return None
    if u["type"] == "fixed":
        return u["value"]
    if u["type"] == "hub_page":
        return PUBLIC + u["value"]
    if u["type"] == "log_hash":
        rx = re.compile(r"https://[a-f0-9]+\." + re.escape(u["project"]) + r"\.pages\.dev")
        files = sorted((Path(p) for p in glob.glob(str(F / u["log"]))), key=lambda p: p.stat().st_mtime, reverse=True)
        for p in files:
            hits = rx.findall(p.read_text(encoding="utf-8", errors="ignore"))
            if hits:
                return hits[-1] + u.get("suffix", "")
    return None


def url_alive(url):
    if not url or "dcsai.fnf.co.kr" in url:
        return None
    try:
        req = urllib.request.Request(url.split("#")[0], method="HEAD", headers={"User-Agent": "Mozilla/5.0"})
        return urllib.request.urlopen(req, timeout=20).status == 200
    except Exception:
        return False


def fmt(dt):
    return dt.strftime("%m/%d %H:%M") if dt else "—"


def label_gap_state():
    """V_LABEL_ALIGNMENT_GAP 건수(12/7 Brand 정렬 요청 2-5). 0 이 아니면 '확인 필요'."""
    import os
    saved = dict(os.environ)  # 서비스 계정 설정이 뒤의 TMD_HUB_SIGNAL 적재 접속에 번지지 않게
    try:
        sys.path.insert(0, str(HUB / "sql/views"))
        sys.path.insert(0, str(HUB))
        from apply_views import use_org_account
        use_org_account()
        import sf
        con = sf.connect()
        try:
            rows = con.cursor().execute("SELECT IFF(GAP_TYPE = 'LIFESTYLE_GROUP_NOT_MAPPED', 'BRAND 라이프스타일', SOURCE), COUNT(*), SUM(ROW_COUNT), SUM(NEW_ROW_COUNT) "
                                        "FROM FNF.ORG_MLB_AX.V_LABEL_ALIGNMENT_GAP GROUP BY 1 ORDER BY 1").fetchall()
        finally:
            con.close()
    except Exception as ex:
        return "warn", f"조회 실패: {str(ex)[:40]}"
    finally:
        os.environ.clear()
        os.environ.update(saved)
    if not rows:
        return "ok", "정상 (미연결 0)"
    return "warn", "확인 필요 · " + " · ".join(f"{s} {int(n):,}행" for s, _, n, _ in rows)


def collect(cards):
    tasks = task_info([c["task"] for c in cards if c.get("task")])
    rows = []
    for c in cards:
        fr = c.get("freshness") or {}
        f = newest(fr["glob"]) if fr.get("glob") else (F / fr["log"] if fr.get("log") and (F / fr["log"]).exists() else None)
        updated = datetime.fromtimestamp(f.stat().st_mtime) if f else None
        url = resolve_url(c)
        # 허브가 직접 만드는 페이지(hub_page)는 이번 실행에서 새로 올리므로 확인하지 않음
        alive = url_alive(url) if c.get("cadence") in ("weekly", "manual") and (c.get("url") or {}).get("type") != "hub_page" else None
        t = tasks.get(c.get("task")) if c.get("task") else None
        last = datetime.fromisoformat(t["last"]) if t and t.get("last") and not t["last"].startswith("1999") else None
        stale = c.get("stale_days")
        cad = c.get("cadence")
        state, why = "info", CADENCE.get(cad, "")
        if cad == "weekly":
            code = t.get("result") if t else None
            ref = last or updated
            if t is None:
                state, why = "warn", "스케줄러 작업 없음"
            elif code == 267009:
                state, why = "run", "실행 중"
            elif code not in (0, None):
                state, why = "fail", f"실패 (코드 {code})"
            elif ref and stale and NOW - ref > timedelta(days=stale):
                state, why = "warn", f"{(NOW - ref).days}일째 실행 안 됨"
            else:
                state, why = "ok", "정상"
        elif cad == "manual":
            if updated and stale and NOW - updated > timedelta(days=stale):
                state, why = "warn", f"{(NOW - updated).days}일째 갱신 없음"
            elif updated:
                d = (NOW - updated).days
                state, why = "ok", "오늘 갱신" if d == 0 else f"{d}일 전 갱신"
        if c.get("check") == "label_gap":
            state, why = label_gap_state()
        if alive is False and state in ("ok", "warn"):
            state, why = "warn", "주소가 열리지 않음"
        rows.append(dict(id=c["id"], name=c["name"], team=c["team"], group=c["group"], cadence=cad, schedule=c.get("schedule"),
                         host=c.get("host"), desc=c.get("desc", ""), url=url, url_ok=alive, state=state, why=why,
                         last_run=last.isoformat(timespec="minutes") if last else None,
                         updated=updated.isoformat(timespec="minutes") if updated else None,
                         next_run=t.get("next") if t else None, img=c.get("img"), order=c.get("order", 99), hub=c.get("hub")))
        log(f"  {state:4} {c['id']:18} {why:16} {url or ''}")
    return rows


# ── 캡처 ─────────────────────────────────────────────────
def capture(cards, rows):
    from playwright.sync_api import sync_playwright
    from PIL import Image
    want = [(c, r) for c, r in zip(cards, rows) if c.get("img") == "auto" and r["url"] and r["url_ok"]]
    with sync_playwright() as p:
        b = p.chromium.launch()
        for c, r in want:
            pg = b.new_page(viewport={"width": 1440, "height": 900})
            try:
                pg.goto(r["url"], wait_until="load", timeout=180000)
                pg.wait_for_timeout(c.get("capture_wait", 8000))
                tmp = PORTAL / "img" / f"_{c['id']}.png"
                pg.screenshot(path=str(tmp))
                im = Image.open(tmp).convert("RGB")
                im.resize((1120, int(im.height * 1120 / im.width)), Image.LANCZOS).save(
                    PORTAL / "img" / f"{c['id']}.jpg", "JPEG", quality=76, optimize=True, progressive=True)
                tmp.unlink()
                log(f"  캡처 {c['id']}")
            except Exception as e:
                log(f"  캡처 실패 {c['id']}: {str(e)[:120]}")
            finally:
                pg.close()
        b.close()


# ── 주간 AI 리포트 페이지 ─────────────────────────────────
def render_ai_report():
    md = newest("Report/Master_Analysis_parallel/5_Master_Final_Report_*.md")
    if not md:
        return
    body = H.escape(md.read_text(encoding="utf-8"))
    body = re.sub(r"^# (.*)$", r"<h1>\1</h1>", body, flags=re.M)
    body = re.sub(r"\*\*(.+?)\*\*", r"<b>\1</b>", body)
    out = PORTAL / "reports" / "weekly-ai-report.html"
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(
        "<!doctype html><html lang=ko><head><meta charset=utf-8><meta name=viewport content='width=device-width,initial-scale=1'>"
        "<meta name=robots content='noindex,nofollow'><title>MLB 주간 AI 리포트</title>"
        "<link rel=stylesheet href='https://cdn.jsdelivr.net/gh/orioncactus/pretendard@v1.3.9/dist/web/variable/pretendardvariable-dynamic-subset.min.css'>"
        "<style>body{margin:0;background:#f5f5f7;font-family:'Pretendard Variable',Pretendard,sans-serif}"
        ".p{max-width:1000px;margin:32px auto;background:#fff;border-radius:18px;padding:32px 40px;box-shadow:0 10px 30px rgba(0,0,0,.08);"
        "white-space:pre-wrap;font-size:15px;line-height:1.75;color:#1d1d1f}h1{margin:0 0 6px;font-size:26px;white-space:normal}"
        ".tag{display:inline-block;background:#e8f1fd;color:#0071e3;font-weight:700;font-size:12px;padding:4px 10px;border-radius:99px;margin-bottom:10px}"
        "a.bk{display:inline-block;margin:24px 0 0 24px;color:#0071e3;font-size:14px;text-decoration:none}"
        "@media(max-width:680px){.p{margin:0;border-radius:0;padding:22px 16px}}</style></head><body>"
        f"<a class=bk href='../index.html'>← Total Merchandising Agent</a><div class=p><span class=tag>매주 월 06:50 자동 · {md.stem[-13:]}</span>{body}</div></body></html>",
        encoding="utf-8")


# ── 포털 HTML ────────────────────────────────────────────
CSS = """
:root{--bg:#f5f5f7;--card:#fff;--ink:#1d1d1f;--sub:#6e6e73;--line:#e3e3e8;--blue:#0071e3;--green:#1f9d55;--amber:#c77700;--red:#d93a3a}
*{box-sizing:border-box;margin:0;padding:0}
body{font-family:"Pretendard Variable",Pretendard,-apple-system,"Segoe UI",sans-serif;background:var(--bg);color:var(--ink);-webkit-font-smoothing:antialiased;line-height:1.5;overflow-x:hidden}
a{color:inherit;text-decoration:none}
.wrap{max-width:1280px;margin:0 auto;padding:0 24px}
@media(max-width:600px){.wrap{padding:0 16px}}
nav{position:sticky;top:0;z-index:50;background:rgba(0,0,0,.78);backdrop-filter:saturate(180%) blur(20px);-webkit-backdrop-filter:saturate(180%) blur(20px)}
nav .wrap{display:flex;align-items:center;gap:24px;height:52px;overflow-x:auto;scrollbar-width:none}
nav b{color:#fff;font-size:14px;font-weight:700;white-space:nowrap}
nav a{color:#c7c7cc;font-size:13px;white-space:nowrap}
nav a:hover{color:#fff}
nav .r{margin-left:auto;color:#6cb4ff;font-weight:600}
.hero{background:#000;color:#f5f5f7;position:relative;overflow:hidden;padding:64px 0 56px}
.hero:before{content:"";position:absolute;inset:-30% -10% auto;height:120%;background:radial-gradient(50% 50% at 30% 40%,rgba(0,113,227,.45),transparent 70%),radial-gradient(40% 40% at 75% 30%,rgba(123,77,255,.35),transparent 70%);filter:blur(20px);pointer-events:none}
.hero .wrap{position:relative;display:flex;justify-content:space-between;align-items:flex-end;gap:28px;flex-wrap:wrap}
.eyebrow{font-size:13px;font-weight:600;letter-spacing:.12em;text-transform:uppercase;color:#6cb4ff}
.hero h1{font-size:clamp(34px,5vw,62px);font-weight:800;letter-spacing:-.035em;line-height:1.05;margin:10px 0 8px;background:linear-gradient(90deg,#fff 0%,#9fd0ff 45%,#c3a8ff 100%);-webkit-background-clip:text;background-clip:text;color:transparent}
.hero .when{font-size:14px;color:#a1a1a6}
.kpis{display:flex;flex-wrap:wrap;gap:10px}
.kpi{background:rgba(255,255,255,.06);border:1px solid rgba(255,255,255,.1);border-radius:16px;padding:10px 16px;min-width:104px}
.kpi b{display:block;font-size:26px;font-weight:800;color:#fff}
.kpi span{font-size:12px;color:#a1a1a6}
.kpi.ok b{color:#5fd38d}.kpi.warn b{color:#ffb347}.kpi.fail b{color:#ff6b6b}
section{padding:48px 0 0}
section:last-of-type{padding-bottom:64px}
.sec-h{display:flex;align-items:baseline;gap:12px;margin-bottom:16px;flex-wrap:wrap}
.sec-h h2{font-size:clamp(22px,2.6vw,30px);font-weight:800;letter-spacing:-.03em}
.sec-h span{font-size:13px;color:var(--sub)}
.alerts{display:flex;flex-direction:column;gap:8px}
.al{display:flex;gap:12px;align-items:center;background:#fff;border:1px solid var(--line);border-left:4px solid var(--amber);border-radius:12px;padding:10px 14px;font-size:14px}
.al.fail{border-left-color:var(--red)}
.al b{min-width:150px}
.al span{color:var(--sub)}
.al a{margin-left:auto;color:var(--blue);font-weight:600;font-size:13px;white-space:nowrap}
.allok{background:#e6f6ec;color:var(--green);border-radius:12px;padding:12px 16px;font-size:14px;font-weight:600}
.tl{background:#fff;border:1px solid var(--line);border-radius:20px;padding:20px 22px;overflow-x:auto}
.tlr{position:relative;display:flex;justify-content:space-between;gap:8px;min-width:640px}
.tlr:before{content:"";position:absolute;left:4%;right:4%;top:10px;height:2px;background:var(--line)}
.tp{position:relative;flex:1;text-align:center;font-size:12px;color:var(--sub)}
.tp i{display:block;width:20px;height:20px;border-radius:50%;margin:0 auto 8px;border:4px solid #fff;background:#c7c7cc;box-shadow:0 0 0 1px var(--line)}
.tp b{display:block;color:var(--ink);font-size:14px}
.tp em{font-style:normal;display:block;font-size:11px;margin-top:2px}
.s-ok i{background:var(--green)}.s-warn i{background:var(--amber)}.s-fail i{background:var(--red)}.s-run i{background:var(--blue)}
.s-ok em{color:var(--green)}.s-warn em{color:var(--amber)}.s-fail em{color:var(--red)}
.tp.hub i{background:var(--blue);box-shadow:0 0 0 5px rgba(0,113,227,.25)}
.group{margin-top:26px}
.group h3{font-size:14px;font-weight:700;color:var(--sub);margin-bottom:10px;display:flex;align-items:center;gap:8px}
.group h3 i{display:inline-block;width:8px;height:8px;border-radius:50%}
.grid{display:grid;grid-template-columns:repeat(auto-fill,minmax(230px,1fr));gap:14px}
.grid>*{min-width:0}
.ag{background:var(--card);border-radius:18px;overflow:hidden;border:1px solid var(--line);display:flex;flex-direction:column;transition:transform .2s,box-shadow .2s}
a.ag:hover{transform:translateY(-3px);box-shadow:0 12px 28px rgba(0,0,0,.09)}
.ag .th{aspect-ratio:16/10;background:#f0f0f3 left top/cover no-repeat;border-bottom:1px solid var(--line);display:flex;align-items:center;justify-content:center;color:#aeaeb2;font-size:13px}
.ag .bd{padding:12px 14px 14px;display:flex;flex-direction:column;gap:5px;flex:1}
.ag .tp1{display:flex;align-items:center;gap:8px}
.ag .nm{font-size:15px;font-weight:700;letter-spacing:-.01em;flex:1;min-width:0;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}
.ag .ds{font-size:12.5px;color:var(--sub);flex:1}
.st{font-size:11px;font-weight:700;padding:3px 9px;border-radius:99px;white-space:nowrap}
.st.ok{background:#e6f6ec;color:var(--green)}.st.warn{background:#fff3e0;color:var(--amber)}.st.fail{background:#fde8e8;color:var(--red)}
.st.run{background:#e8f1fd;color:var(--blue)}.st.info{background:#f0f0f3;color:#48484a}
.meta{display:flex;flex-wrap:wrap;gap:4px 10px;font-size:11.5px;color:var(--sub);margin-top:2px}
.meta b{font-weight:600;color:#3a3a3c}
.tag{font-size:10.5px;font-weight:600;padding:2px 8px;border-radius:99px;background:#f0f0f3;color:#48484a}
.add{margin-top:28px;display:flex;align-items:center;gap:14px;flex-wrap:wrap;border:2px dashed #c7c7cc;border-radius:18px;padding:16px 20px;font-size:14px;color:var(--sub)}
.add b{color:var(--ink)}
.add code{font-family:ui-monospace,Consolas,monospace;font-size:12.5px;background:#fff;border:1px solid var(--line);border-radius:8px;padding:3px 8px;color:var(--ink)}
footer{padding:24px 0 40px;color:var(--sub);font-size:12px;text-align:center}
"""


def e(s):
    return H.escape(str(s)) if s is not None else ""


def build_portal(rows):
    checked = [r for r in rows if r["cadence"] in ("weekly", "manual")]
    n = {k: sum(r["state"] == k for r in checked) for k in ("ok", "warn", "fail")}
    when = NOW.strftime("%Y-%m-%d %H:%M")

    issues = [r for r in rows if r["state"] in ("warn", "fail")]
    if issues:
        alerts = "".join(
            f'<div class="al {r["state"]}"><b>{e(r["name"])}</b><span>{e(r["why"])}</span>'
            + (f'<a href="{e(r["url"])}" target="_blank" rel="noopener">열기 →</a>' if r["url"] else "") + "</div>" for r in issues)
    else:
        alerts = '<div class="allok">이번 주 자동 실행 · 수동 갱신 모두 정상입니다</div>'

    weekly = sorted([r for r in rows if r["cadence"] == "weekly"], key=lambda r: (r["schedule"] or "", r["order"]))
    tl = ""
    for r in weekly:
        lr = datetime.fromisoformat(r["last_run"]) if r["last_run"] else None
        tl += (f'<div class="tp s-{r["state"]}"><i></i><b>{e((r["schedule"] or "").replace("월 ", ""))}</b>{e(r["name"])}'
               f'<em>{e(r["why"])} · {fmt(lr)}</em></div>')
    tl += '<div class="tp hub"><i></i><b>07:30</b>Total Merchandising Agent<em style="color:#0071e3">이 페이지 갱신</em></div>'

    groups = ""
    for gid, glabel, color in GROUPS:
        items = sorted([r for r in rows if r["group"] == gid], key=lambda r: r["order"])
        if not items:
            continue
        cards = ""
        for r in items:
            img = r["img"]
            src = f"img/{r['id']}.jpg" if img == "auto" else (f"img/{img}" if img and img != "none" else None)
            th = f'<div class="th" style="background-image:url({src}?v={RUN_ID})"></div>' if src else '<div class="th">화면 없음 · 파일 결과물</div>'
            t = r["last_run"] or r["updated"]
            tlabel = "실행" if r["last_run"] else "갱신"
            meta = f'<span><b>{e(r["team"])}</b></span>'
            if t:
                meta += f'<span>{tlabel} {fmt(datetime.fromisoformat(t))}</span>'
            if r["schedule"]:
                meta += f'<span>{e(r["schedule"])}</span>'
            if r["host"]:
                meta += f'<span class="tag">{e(r["host"])}</span>'
            label = r["why"] if r["state"] != "info" else CADENCE.get(r["cadence"], "")
            inner = (f'{th}<div class="bd"><div class="tp1"><div class="nm">{e(r["name"])}</div><span class="st {r["state"]}">{e(label)}</span></div>'
                     f'<div class="ds">{e(r["desc"])}</div><div class="meta">{meta}</div></div>')
            cards += (f'<a class="ag" href="{e(r["url"])}" target="_blank" rel="noopener">{inner}</a>' if r["url"] else f'<div class="ag">{inner}</div>')
        groups += f'<div class="group"><h3><i style="background:{color}"></i>{e(glabel)} · {len(items)}</h3><div class="grid">{cards}</div></div>'

    page = f"""<!doctype html>
<html lang="ko"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<meta name="robots" content="noindex,nofollow">
<title>Total Merchandising Agent</title>
<link rel="stylesheet" href="https://cdn.jsdelivr.net/gh/orioncactus/pretendard@v1.3.9/dist/web/variable/pretendardvariable-dynamic-subset.min.css">
<style>{CSS}</style></head><body>
<nav><div class="wrap"><b>Total Merchandising Agent</b><a href="#check">이번 주 점검</a><a href="#monday">월요일 흐름</a><a href="#agents">에이전트</a><a class="r" href="plan/index.html">통합 계획 →</a></div></nav>
<header class="hero"><div class="wrap">
  <div><div class="eyebrow">MLB · 전체 에이전트 허브</div><h1>Total Merchandising Agent</h1>
  <div class="when">{when} 기준 · 매주 월 07:30 자동 갱신</div></div>
  <div class="kpis">
    <div class="kpi"><b>{len(rows)}</b><span>등록 에이전트</span></div>
    <div class="kpi ok"><b>{n['ok']}</b><span>정상</span></div>
    <div class="kpi warn"><b>{n['warn']}</b><span>확인 필요</span></div>
    <div class="kpi fail"><b>{n['fail']}</b><span>실패</span></div>
  </div>
</div></header>
<section id="check"><div class="wrap"><div class="sec-h"><h2>이번 주 점검</h2><span>자동 실행 · 수동 갱신 대상 {len(checked)}개</span></div><div class="alerts">{alerts}</div></div></section>
<section id="monday"><div class="wrap"><div class="sec-h"><h2>월요일 아침 흐름</h2></div><div class="tl"><div class="tlr">{tl}</div></div></div></section>
<section id="agents"><div class="wrap"><div class="sec-h"><h2>에이전트</h2><span>누르면 최신 화면이 열립니다</span></div>{groups}
<div class="add"><b>+ 에이전트 추가</b><span>등록 카드 한 장</span><code>hub/registry/agents/&lt;id&gt;.json</code><span>→ 다음 갱신 때 자동 표시</span></div>
</div></section>
<footer>Total Merchandising Agent · RUN {RUN_ID} · <a href="status/latest.json">status.json</a> · <a href="registry/agents.json">registry.json</a></footer>
</body></html>"""
    (PORTAL / "index.html").write_text(page, encoding="utf-8")


# ── Snowflake ────────────────────────────────────────────
def to_snowflake(rows):
    sys.path.insert(0, str(HUB))
    import sf
    week = (NOW - timedelta(days=NOW.weekday())).date()
    score = {"ok": 1.0, "run": 1.0, "warn": 0.5, "fail": 0.0}
    con = sf.connect()
    try:
        cur = con.cursor()
        cur.execute((HUB / "sql" / "tmd_hub_signal.sql").read_text(encoding="utf-8"))
        data = [(RUN_ID, str(week), r["id"], "status.state", score.get(r["state"]),
                 json.dumps({k: r[k] for k in ("state", "why", "cadence", "last_run", "updated", "team", "group")}, ensure_ascii=False), r["url"])
                for r in rows]
        # PARSE_JSON 은 VALUES 다중 행에 못 쓰므로 한 행씩 (P0 상태 행은 20개 안팎)
        for d in data:
            cur.execute("INSERT INTO TMD_HUB_SIGNAL (RUN_ID, WEEK_START, SOURCE, METRIC, VALUE, DETAIL, EVIDENCE_URL) "
                        "SELECT %s, %s, %s, %s, %s, PARSE_JSON(%s), %s", d)
        n = cur.execute("SELECT COUNT(*) FROM TMD_HUB_SIGNAL WHERE RUN_ID = %s", (RUN_ID,)).fetchone()[0]
        log(f"  Snowflake TMD_HUB_SIGNAL += {n}행 (RUN {RUN_ID})")
    finally:
        con.close()


# ── S3 ──────────────────────────────────────────────────
TYPES = {".html": ("text/html; charset=utf-8", "no-cache"), ".json": ("application/json; charset=utf-8", "no-cache"),
         ".jpg": ("image/jpeg", "public, max-age=3600")}


def publish():
    files = [p for p in PORTAL.rglob("*") if p.is_file() and p.suffix in TYPES and not p.name.startswith("_")]
    for p in files:
        key = PREFIX + p.relative_to(PORTAL).as_posix()
        ctype, cache = TYPES[p.suffix]
        r = subprocess.run(["aws", "s3api", "put-object", "--bucket", BUCKET, "--key", key, "--body", str(p),
                            "--content-type", ctype, "--cache-control", cache, *AWS], capture_output=True, text=True)
        if r.returncode:
            raise RuntimeError(f"S3 업로드 실패 {key}: {r.stderr.strip()}")
    req = urllib.request.Request(PUBLIC + "index.html", headers={"User-Agent": "Mozilla/5.0"})
    same = urllib.request.urlopen(req, timeout=30).read() == (PORTAL / "index.html").read_bytes()
    log(f"  S3 {len(files)}개 업로드 · 공개 페이지 {'일치' if same else '불일치(캐시?)'} {PUBLIC}index.html")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--capture", action="store_true")
    ap.add_argument("--snowflake", action="store_true")
    ap.add_argument("--publish", action="store_true")
    a = ap.parse_args()
    cards = [json.loads(p.read_text(encoding="utf-8")) for p in sorted(REG.glob("*.json"))]
    log(f"[{RUN_ID}] 등록 카드 {len(cards)}장")
    (PORTAL / "img").mkdir(parents=True, exist_ok=True)
    rows = collect(cards)
    if a.capture:
        capture(cards, rows)
    render_ai_report()
    build_portal(rows)
    for sub, obj in (("status/latest.json", dict(run_id=RUN_ID, at=NOW.isoformat(timespec="minutes"), agents=rows)),
                     ("registry/agents.json", cards)):
        out = PORTAL / sub
        out.parent.mkdir(parents=True, exist_ok=True)
        out.write_text(json.dumps(obj, ensure_ascii=False, indent=1), encoding="utf-8")
    log(f"  포털 생성 {PORTAL / 'index.html'}")
    fails = 0
    if a.snowflake:
        try:
            to_snowflake(rows)
        except Exception as ex:
            fails += 1
            log(f"  Snowflake 실패: {ex}")
    if a.publish:
        publish()
    return 1 if fails else 0


if __name__ == "__main__":
    sys.exit(main())

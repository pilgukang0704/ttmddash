"""공식 28S 새 판 페이지에 '프레젠테이션' 진입 카드를 넣는다(ne_r84_fix 다음 단계, 여러 번 돌려도 카드는 하나).

입력/출력  new/r79/<STEM>_r84.html (제자리 수정) → site_round/<STEM>.html 로 복사
링크       presentations/<STEM>_summary.html  (scripts/ne_deck_v7.py 가 만든다)
  python -X utf8 scripts/ne_pres_entry.py TS_28S MT_28S HD_28S TR_28S PT_28S
"""
import os as _os, sys as _sys; _sys.path.insert(0, _os.path.dirname(_os.path.abspath(__file__)))
from ne_season import SN as _SN   # 12/21 A2 시즌 매핑(scripts/ne_season.py)
import html
import re
import shutil
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
IKO = {"TS": "티셔츠", "MT": "맨투맨", "HD": "후드티", "TR": "트레이닝 집업", "PT": "트레이닝 팬츠", "SWT": "스웨터", "TO": "탑", "PQ": "카라 티셔츠", "DR": "데님 셔츠", "OP": "원피스", "WS": "우븐 셔츠", "RS": "반팔 맨투맨", "WP": "우븐 팬츠", "SM": "우븐 반바지", "SP": "니트 반바지", "DP": "데님 팬츠", "SK": "스커트", "DS": "데님 스커트", "WJ": "바람막이", "JP": "점퍼", "DK": "데님 재킷", "DJ": "다운 점퍼", "DV": "다운 베스트", "PD": "패딩 점퍼", "FD": "플리스 점퍼", "UBC": "언스트럭처 볼캡", "SBC": "스트럭처 볼캡", "HAT": "햇·썬캡·매쉬캡·비니", "BNE": "비니·동절 모자", "CRB": "크로스백", "HOB": "호보백", "TOB": "토트백·버킷백", "POU": "파우치", "BGX": "버킷백·백팩", "SOX": "양말", "ETC": "기타 ACC"}
IKO.update({"CHK": "청키", "RUN": "러너·아웃도어", "SNK": "스니커즈", "LNR": "라이너", "SMS": "썸머 슈즈"})   # 12/22 신발 — 키 추가만
MARK = '<div class="tab on" id="t1">'
CSS = ("<style id=presCss>#presEntry{display:flex;align-items:center;justify-content:space-between;flex-wrap:wrap;gap:12px 22px;padding:15px 18px;margin:10px 0 17px;"
       "border:1px solid #d7e6e2;border-left:4px solid #00846d;border-radius:10px;background:#f3f8f7}"
       "#presEntry strong{font-size:17px;font-weight:800}#presEntry small{display:block;color:#4e5968;font-size:14px;margin-top:3px;line-height:1.55}"
       "#presEntry div:first-child{flex:1 1 425px}#presEntry a{display:inline-block;text-decoration:none;padding:10px 18px;border-radius:6px;background:#17384a;color:#fff;font-size:15px;font-weight:700;white-space:nowrap}"
       "#presEntry a:hover{background:#00846d}</style>")


def card(stem):
    ko = IKO.get(stem.split("_")[0], stem)
    return (f'<section id="presEntry" aria-label="{_SN.plan} {html.escape(ko)} 프레젠테이션 요약"><div><strong>{_SN.plan} {html.escape(ko)} 프레젠테이션 요약</strong>'
            f'<small>이 보고서를 8쪽으로 요약했습니다. {_SN.sales} 진단, {_SN.base}→{_SN.plan} 구성, 시장 이미지, 시장 추가 모델, DNA·컬러, 구성 매트릭스, {_SN.plan} 물량·결정, 일정·주의 순서입니다.</small></div>'
            f'<div><a href="presentations/{html.escape(stem)}_summary.html" target="_blank" rel="noopener">프레젠테이션 ↗</a></div></section>')


def main():
    for stem in sys.argv[1:]:
        src = ROOT / "new/r79" / f"{stem}_r84.html"
        if not (ROOT / "site_round/presentations" / f"{stem}_summary.html").exists():
            sys.exit(f"{stem}: 프레젠테이션 파일이 없습니다 — 먼저 ne_deck_v7.py {stem}")
        h = src.read_text(encoding="utf-8")
        h = re.sub(r"<style id=presCss>.*?</style>", "", h, flags=re.S)
        h = re.sub(r'<section id="presEntry".*?</section>', "", h, flags=re.S)
        assert h.count(MARK) == 1, f"{stem}: 넣을 자리({MARK})가 {h.count(MARK)}곳"
        h = h.replace(MARK, CSS + card(stem) + MARK, 1)
        src.write_text(h, encoding="utf-8")
        shutil.copyfile(src, ROOT / "site_round" / f"{stem}.html")
        print("ok", stem, h.count('id="presEntry"'))


if __name__ == "__main__":
    main()

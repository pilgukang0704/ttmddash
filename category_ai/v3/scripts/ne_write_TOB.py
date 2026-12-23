"""12/22 새 판 용품 TOB_28S(토트백·버킷백) 원고 — 가방 공용 틀 scripts/ne_write_bag.py(ne_write_acc.py 위)를 쓴다. analysis/new/TOB_28S.json 만 쓴다.
TOB_28S 사정: 26S 모델 4개 → 27S 발주 9개(근거 없음 4개 = 품목 묶음 계산). 중국·동남아 Oldmoney × Mini 칸은 호조인데 27S 발주에 없다. 버킷백도 이 품목에 든다.
  NE_PACKS=<abs>/new/r79/override/packs NE_STEM=TOB_28S python scripts/ne_write_TOB.py  →  analysis/new/TOB_28S.json
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from ne_write_bag import build

SO = {
 "I1": "같은 칸이라도 한국과 중국 등급이 달라, 28S 물량은 칸 계산식으로 지역마다 따로 정했습니다.",
 "I2": "중국 Oldmoney × Mini 호조 칸은 27S 발주에 모델이 없어, 28S에 업그레이드 모델을 다시 넣는 안을 PART 5 결정에 올렸습니다.",
 "I3": "28S 물량은 26S 전체 판매 증가율이 아니라 칸 계산식으로 정했습니다.",
 "I4": "Suede 소재는 26S MLB 판매가 느려 28S에 늘리지 않습니다.",
 "I5": "28S 가격은 26S 정가를 기준으로 두고, 27S 발주 가격이 확정되면 무신사 가격대와 다시 비교합니다.",
 "I6": "한국 white 비중은 본발주 때 26S 컬러별 기간 판매로 다시 정합니다.",
 "I7": "버킷백은 묶음 절에서 함께 보고, 이 페이지에서는 물량을 따로 정하지 않았습니다."
}

build("TOB_28S", "토트백·버킷백", "TOB", {"insight_so": SO})

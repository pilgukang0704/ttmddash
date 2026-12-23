"""12/22 새 판 용품 HOB_28S(호보백) 원고 — 가방 공용 틀 scripts/ne_write_bag.py(ne_write_acc.py 위)를 쓴다. analysis/new/HOB_28S.json 만 쓴다.
HOB_28S 사정: 26S 모델 11개 → 27S 발주 8개. 한국 Wellness × Small 칸은 호조인데 27S 발주에 모델이 없다(26S 판매 3분의 2를 낸 모델 4개가 이어지지 않음).
  NE_PACKS=<abs>/new/r79/override/packs NE_STEM=HOB_28S python scripts/ne_write_HOB.py  →  analysis/new/HOB_28S.json
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from ne_write_bag import build

SO = {
 "I1": "26S 판매 상위 모델이 있던 칸 가운데 Wellness × Small 호조 칸은 27S 발주에 모델이 없어, 28S에 업그레이드 모델을 다시 넣는 안을 PART 5 결정에 올렸습니다.",
 "I2": "Semi Matt 광택 모델은 본발주 때 칸 등급과 함께 다시 넣을지 확인합니다.",
 "I3": "한국과 중국은 칸 등급이 달라, 28S 물량은 칸 계산식으로 지역마다 따로 정했습니다.",
 "I4": "28S 첫 입고는 판매 창이 시작되기 전에 들어오게 하고, 리오더는 시즌 후반 판매까지 보고 정합니다.",
 "I5": "26S에 잘 팔린 가격대는 27S 발주 가격이 확정되면 기간 판매로 다시 셉니다.",
 "I6": "28S 호보백 물량은 시장 성장률을 곱하지 않고, 칸 계산식으로만 정했습니다.",
 "I7": "Nylon 호보백은 게시물이 적어 시장 신호로만 두고, 시험 상한 안에서 넣을지 PART 5에서 정합니다."
}

build("HOB_28S", "호보백", "HOB", {"insight_so": SO})

"""12/22 새 판 용품 BGX(버킷백·백팩) 원고 — 가방 공용 틀 scripts/ne_write_bag.py(ne_write_acc.py 위)를 쓴다. analysis/new/BGX.json 만 쓴다.
BGX(FW) 사정: 26F 모델 1개(기간 판매 적음, 이월 재고로만 판매), 25F 10개에서 줄었다. 27F RAW 6개(유지 1·근거 없음 5), 시장 추가 0.
  NE_PACKS=<abs>/new/r79/override/packs NE_STEM=BGX python scripts/ne_write_BGX_FW.py  →  analysis/new/BGX.json
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from ne_write_bag import build

SO = {
 "I1": "27FW는 27F RAW 모델을 유지하되, 판매 이력이 없는 칸의 모델은 품목 모델당 평균 물량 비중으로 지역 물량을 나눠 받습니다.",
 "I2": "데님·모노그램 모델은 27F RAW 그대로 두고, 출고 뒤 첫 판매 속도를 보고 리오더합니다.",
 "I3": "버킷백은 중국 중심으로 두고, 한국 물량은 본발주 전에 1월 누적 판매로 다시 봅니다.",
 "I4": "26F 판매로 27FW를 판단하고, 1월까지 기간 판매로 칸 등급을 다시 계산합니다.",
 "I5": "같은 몸판 백팩 두 모델은 본발주 전에 한 모델의 컬러로 합칠지 확인합니다.",
 "I6": "한국 백팩 가격은 27F RAW 가격이 확정되면 무신사 가격대와 다시 비교합니다."
}

build("BGX", "버킷백·백팩", "BGX", {"insight_so": SO})

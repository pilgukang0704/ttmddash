"""12/22 새 판 용품 TOB(토트백·버킷백) 원고 — 가방 공용 틀 scripts/ne_write_bag.py(ne_write_acc.py 위)를 쓴다. analysis/new/TOB.json 만 쓴다.
TOB(FW) 사정: 26F 3개 → 27F RAW 4개 모두 근거 없음. 25F 한국에는 같은 품목 판매가 없어 한국은 같은 주 비교를 하지 않는다.
  NE_PACKS=<abs>/new/r79/override/packs NE_STEM=TOB python scripts/ne_write_TOB_FW.py  →  analysis/new/TOB.json
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from ne_write_bag import build

SO = {
 "I1": "27FW는 빠진 Premium × Large 호조 칸에 퀼팅 PU 쇼퍼 업그레이드 모델 1개를 다시 넣는 안을 PART 5 결정에 올렸습니다.",
 "I2": "27FW 물량은 26F 기간 판매와 목표 재고 주수로 칸마다 칸 계산식으로 정합니다.",
 "I3": "참을 단 토트처럼 두 지역 모두 판매가 낮았던 사양은 27FW에 늘리지 않습니다.",
 "I4": "Monogram 모델은 27F RAW 그대로 두고, 장식 사양은 본발주 때 칸 등급과 함께 확인합니다.",
 "I5": "27FW 물량은 칸 등급별 칸 계산식으로 나눠, 판매가 느린 칸에 물량이 몰리지 않게 합니다.",
 "I6": "Suede 소재는 1월 말까지 기간 판매를 다시 보고 넣을지 정합니다.",
 "I7": "27FW 새 컬러는 본발주 때 26F 컬러별 기간 판매로 고르고, black은 중심 색으로 둡니다."
}

build("TOB", "토트백·버킷백", "TOB", {"insight_so": SO})

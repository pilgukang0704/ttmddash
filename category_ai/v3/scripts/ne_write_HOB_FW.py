"""12/22 새 판 용품 HOB(호보백) 원고 — 가방 공용 틀 scripts/ne_write_bag.py(ne_write_acc.py 위)를 쓴다. analysis/new/HOB.json 만 쓴다.
HOB(FW) 사정: 27F RAW 9개(지역 재배정 2·유지 1·근거 없음 6). Premium × Small 호조 칸이 27F RAW에서 빠졌다.
  NE_PACKS=<abs>/new/r79/override/packs NE_STEM=HOB python scripts/ne_write_HOB_FW.py  →  analysis/new/HOB.json
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from ne_write_bag import build

SO = {
 "I1": "27FW는 이 모델이 있던 Premium × Small 호조 칸에 업그레이드 모델 1개를 다시 넣는 안을 PART 5 결정에 올렸습니다.",
 "I2": "27FW 물량은 26F 전체 판매율이 아니라 칸 계산식으로 정하고, 1월 누적 판매로 진도를 다시 계산합니다.",
 "I3": "27FW 물량은 칸 등급에 따라 칸 계산식으로 나눠, 판매가 느린 칸에 입고가 몰리지 않게 합니다.",
 "I4": "지역 재배정 모델은 칸 등급이 호조인 지역에 물량을 두고, 부진인 지역에는 늘리지 않습니다.",
 "I5": "새 형태 모델은 판매 이력이 없는 칸의 모델이라, 지역 물량(품목 전체 계산값)을 품목 모델당 평균 물량 비중으로 나눠 받습니다.",
 "I6": "26F에 팔린 Premium 칸이 27F RAW에 비어 있어, 그 칸에 모델을 다시 넣을지 PART 5에서 정합니다."
}

build("HOB", "호보백", "HOB", {"insight_so": SO})

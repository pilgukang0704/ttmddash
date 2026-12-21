"""12/22 새 판 용품 CRB(크로스백) 원고 — 가방 공용 틀 scripts/ne_write_bag.py(ne_write_acc.py 위)를 쓴다. analysis/new/CRB.json 만 쓴다.
CRB(FW) 사정: 26F 진행 중(12/20) → 27F RAW 12개 모두 근거 없음, 선발주 0. 26F Premium 칸이 27F RAW에서 빠지고 Oldmoney가 새로 들어왔다(라벨 이름이 바뀐 것인지 확인 필요).
  NE_PACKS=<abs>/new/r79/override/packs NE_STEM=CRB python scripts/ne_write_CRB_FW.py  →  analysis/new/CRB.json
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from ne_write_bag import build

SO = {
 "I1": "27FW는 빠진 Premium × Medium 호조 칸에 업그레이드 모델 1개를 다시 넣는 안을 PART 5 결정에 올렸고, 물량은 칸 계산식으로 정합니다.",
 "I2": "27FW 물량은 판매 증가율이 아니라 칸마다 판매 예상과 목표 재고 주수로 계산하는 칸 계산식으로 정했습니다.",
 "I3": "Mini 칸에 들어온 27F RAW 모델은 판매 이력이 없는 칸의 모델이라, 지역 물량(품목 전체 계산값)을 품목 모델당 평균 물량 비중으로 나눠 받습니다.",
 "I4": "Monogram 모델 수는 27F RAW 그대로 두고, 티몰 MCM 판매 증감은 본발주 전에 다시 확인합니다.",
 "I5": "Nylon 소재는 경쟁사 한 출처 신호라서, 시험 상한 안에서 넣을지 PART 5 결정에서 정합니다.",
 "I6": "판매 이력이 없는 가격대 모델은 27F RAW 가격이 확정되면 다시 보고, 지금은 구성 판정에 쓰지 않습니다."
}

build("CRB", "크로스백", "CRB", {"insight_so": SO})

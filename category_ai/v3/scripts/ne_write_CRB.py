"""12/22 새 판 용품 CRB_28S(크로스백) 원고 — 26S 판매(마감) → 27S 발주(확정 결과) → 28S 가이드.
가방 공용 틀 scripts/ne_write_bag.py(ne_write_acc.py 위)를 쓴다. 이 파일은 analysis/new/CRB_28S.json 만 쓴다.
CRB_28S 사정(12/22 기준, 매주 다시 돌면 숫자는 자료에서 다시 읽음):
- 칸 = 라이프스타일 × 크기(Mini·Small·Medium, PREP 크기 칸). 26S 모델 6개, 27S 발주 8개(모두 새 품번).
- 26S Street × Mini(데님 모노그램 미니·빈티지 나일론 미니)는 한국·중국 모두 호조인데 27S 발주에 이 칸 모델이 없다.
  27S는 Oldmoney × Mini 5개로 몰렸다(12/22 새 판정: 중국 Oldmoney × Mini 칸은 주평균 1위지만 재고 주수가 길어 보통).
- 시장: 경쟁사 나일론(nylon_shell) 한 출처 신호, 참고 모델 = 26S 빈티지 나일론 미니.
  NE_PACKS=<abs>/new/r79/override/packs NE_STEM=CRB_28S python scripts/ne_write_CRB.py  →  analysis/new/CRB_28S.json
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from ne_write_bag import build

SO = {
 "I1": "데님 모노그램 미니가 있던 Street × Mini 호조 칸은 27S 발주에 모델이 없어, 28S에 업그레이드 모델 1개를 다시 넣는 안을 PART 5 결정에 올렸습니다.",
 "I2": "같은 Oldmoney × Mini 칸이라도 지역마다 등급이 달라, 28S 물량은 칸 계산식으로 한국과 중국을 따로 정했습니다.",
 "I3": "27S 발주에서 늘어난 Oldmoney × Mini 모델은 중국에서 모델 한 주당 기간 판매가 가장 많지만 재고 주수가 길어 보통인 칸이라, 28S 물량은 칸 계산식으로 정했습니다.",
 "I4": "28S 가격은 26S 정가를 기준으로 두고, 27S 발주 가격이 확정되면 무신사 가격대와 다시 비교합니다.",
 "I5": "Nylon 소재는 경쟁사 한 출처 신호라서, 26S 나일론 미니 판매로 계산한 시험 상한 안에서 넣을지 PART 5 결정에서 정합니다.",
 "I6": "체인·Messenger 모델은 판매 창이 시작되기 전에 입고되도록 출시 시점을 본발주 때 확인합니다.",
 "I7": "28S 한국 물량은 시장 흐름이 아니라 26S MLB 한국 판매와 목표 재고 주수로 계산했습니다."
}

build("CRB_28S", "크로스백", "CRB", {"insight_so": SO})

"""12/22 새 판 신발 SMS_28S(썸머 슈즈) 원고 — 26S 판매(마감) → 27S 발주(확정 결과) → 28S 가이드.
공용 생성기 scripts/ne_write_shoes.py(신발) → scripts/ne_write_acc.py(용품) → scripts/ne_fw_lower.py 를 쓴다. 이 파일은 analysis/new/SMS_28S.json 만 쓴다.
SMS_28S 사정(12/22 기준, 숫자는 매번 자료에서 다시 읽음): 27S 모델 다수의 굽 높이·갑피 소재가 TBA. Flip-flop·Slide는 한 출처 신호만.
  NE_PACKS=<abs>/new/r79/override/packs NE_STEM=SMS_28S python scripts/ne_write_SMS.py  →  analysis/new/SMS_28S.json
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from ne_write_shoes import build

# AI 판단 카드(옛 원고 insights)의 "그래서" — 옛 이니셜 숫자 대신 새 판(칸 계산식·시험 상한·PART 5 결정) 문장
ISO = {
    "I1": "28S 중국 물량은 칸 계산식으로 정하고, 굽 높이 라벨이 빈 모델은 품목 모델당 평균 물량으로 계산합니다.",
    "I2": "28S 한국 물량은 26S 기간 판매와 목표 재고 주수로 계산하고, 호조 칸 모델만 늘립니다.",
    "I3": "28S는 27S 플랫폼 플립플롭 모델을 유지하고, Flip-flop은 한 출처 신호라 시장 추가로 넣지 않고 결정에 올립니다.",
    "I4": "28S 가격대는 지역마다 26S 모델 한 주당 기간 판매가 많았던 가격대를 기준으로 본발주 때 정합니다.",
    "I5": "28S Daily × Mid 칸은 확대 후보 모델을 먼저 늘리고, 중국 리커버리 뮬을 다시 넣을지 PART 5에서 정합니다.",
    "I6": "28S 한국은 27S 기간 판매가 26S 같은 기간보다 적은 모델에 리오더를 내지 않습니다.",
}

build("SMS_28S", "썸머 슈즈", "썸머 슈즈", extra={"insight_so": ISO})

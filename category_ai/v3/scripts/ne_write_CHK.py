"""12/22 새 판 신발 CHK_28S(청키) 원고 — 26S 판매(마감) → 27S 발주(확정 결과) → 28S 가이드.
공용 생성기 scripts/ne_write_shoes.py(신발) → scripts/ne_write_acc.py(용품) → scripts/ne_fw_lower.py 를 쓴다. 이 파일은 analysis/new/CHK_28S.json 만 쓴다.
CHK_28S 사정(12/22 기준, 숫자는 매번 자료에서 다시 읽음): 한국 27S 발주 0(중국·동남아 발주만). 시장 디자인 비교는 하지 않는다(시장 라벨에 청키 구분 없음). 시장 추가 Street × Ultra Height mesh.
  NE_PACKS=<abs>/new/r79/override/packs NE_STEM=CHK_28S python scripts/ne_write_CHK.py  →  analysis/new/CHK_28S.json
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from ne_write_shoes import build

# AI 판단 카드(옛 원고 insights)의 "그래서" — 옛 이니셜 숫자 대신 새 판(칸 계산식·시험 상한·PART 5 결정) 문장
ISO = {
    "I1": "28S 중국 물량은 27S 진행분이 아니라 칸 계산식으로 정하고, 27S 중국 기간 판매가 26S 같은 기간보다 적으면 Ultra Height 모델부터 줄입니다.",
    "I2": "28S는 27S 발주 모델을 유지하고, 낮은 가격대 Volume 모델을 더할지 PART 5에서 정합니다.",
    "I3": "28S 한국은 27S처럼 발주를 두지 않고, 무신사 청키 상품이 늘면 한국 시험 모델을 정합니다.",
    "I4": "28S는 청키 데님 모노그램 모델을 유지하고, 27S 기간 판매를 보고 Monogram 모델을 더할지 정합니다.",
    "I5": "28S 본발주 전에는 연초 출시분의 중국 기간 판매를 26S 같은 기간과 비교해 칸 등급을 다시 봅니다.",
}

build("CHK_28S", "청키", "청키", extra={"insight_so": ISO})

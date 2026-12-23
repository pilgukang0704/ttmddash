"""12/22 새 판 신발 RUN_28S(러너·아웃도어) 원고 — 26S 판매(마감) → 27S 발주(확정 결과) → 28S 가이드.
공용 생성기 scripts/ne_write_shoes.py(신발) → scripts/ne_write_acc.py(용품) → scripts/ne_fw_lower.py 를 쓴다. 이 파일은 analysis/new/RUN_28S.json 만 쓴다.
RUN_28S 사정(12/22 기준, 숫자는 매번 자료에서 다시 읽음): 27S 발주 5개 중 4개가 같은 칸 판매 이력 없음. 시장 추가는 Performance Runner mesh.
  NE_PACKS=<abs>/new/r79/override/packs NE_STEM=RUN_28S python scripts/ne_write_RUN.py  →  analysis/new/RUN_28S.json
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from ne_write_shoes import build

# AI 판단 카드(옛 원고 insights)의 "그래서" — 옛 이니셜 숫자 대신 새 판(칸 계산식·시험 상한·PART 5 결정) 문장
ISO = {
    "I1": "28S에는 26S 호조였던 Volume × Mesh 러너를 업그레이드 모델로 다시 넣을지 PART 5에서 정하고, 시장에 많은 Mesh 구성은 시험 상한 안에서 추가해 테스트해 봅니다.",
    "I2": "청키형 27S 모델은 칸 계산식 물량으로 두고, 27S 중국 기간 판매가 26S 같은 기간보다 적으면 Street 중국 모델을 줄입니다.",
    "I3": "28S 한국 물량은 26S 기간 판매와 목표 재고 주수로 계산해, 재고 주수가 긴 칸의 물량을 줄입니다.",
    "I4": "28S 물량은 판매량 감소율이 아니라 26S 기간 판매와 목표 재고 주수로 계산합니다.",
    "I5": "28S에 Volume × Mesh 러너를 다시 넣으면 가격은 DNA 가격대 안에서 정합니다.",
    "I6": "27S 진행 이니셜은 참고로만 두고, 플레어 러너의 굽 높이가 입력되면 칸을 옮겨 물량을 다시 계산합니다.",
    "I7": "Premium 러너형의 낮은 밑창은 MLB에 같은 칸 모델이 없어 물량 없이 후보로 두고, 27S 판매를 본 뒤 정합니다.",
}

build("RUN_28S", "러너·아웃도어", "러너·아웃도어", extra={"insight_so": ISO})

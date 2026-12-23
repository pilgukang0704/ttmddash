"""12/22 새 판 신발 SNK_28S(스니커즈) 원고 — 26S 판매(마감) → 27S 발주(확정 결과) → 28S 가이드.
공용 생성기 scripts/ne_write_shoes.py(신발) → scripts/ne_write_acc.py(용품) → scripts/ne_fw_lower.py 를 쓴다. 이 파일은 analysis/new/SNK_28S.json 만 쓴다.
SNK_28S 사정(12/20 기준, 숫자는 매번 자료에서 다시 읽음):
- 26S 판매 모델 18개, 27S 발주 9개(모두 새 품번). 27S 모델 5개는 굽 높이 라벨이 TBA라 칸 등급을 못 찾아 품목 모델당 평균 물량으로 계산된다.
- 26S Daily × Semi Low(클러비·럭키)·Street × Low(슬릭 레이스·슬릭)는 호조 지역이 있는데 27S 같은 칸 모델이 없다.
- 시장: Low-top Sneaker·mesh가 두 출처 이상에서 MLB보다 많다(Street × Low mesh 1묶음).
  NE_PACKS=<abs>/new/r79/override/packs NE_STEM=SNK_28S python scripts/ne_write_SNK.py  →  analysis/new/SNK_28S.json
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from ne_write_shoes import build

# AI 판단 카드(옛 원고 insights)의 "그래서" — 옛 이니셜 숫자 대신 새 판(칸 계산식·시험 상한·PART 5 결정) 문장
ISO = {
    "I1": "28S 중국 Wellness 메리제인 플랫은 26S에 같은 칸 판매 이력이 없어 품목 모델당 평균 물량으로 계산하고, 27S 중국 모델 한 주당 기간 판매가 중국 가운데값보다 적으면 모델 수를 줄입니다.",
    "I2": "28S는 27S 새 갑피 모델을 유지하고, 26S 호조 칸에 Satin·Suede 갑피 업그레이드 모델을 다시 넣을지 PART 5에서 정합니다.",
    "I3": "28S는 27S 발주 가격대를 유지하고, 가장 비싼 가격대 모델은 26S 한국에서 가장 덜 팔려(판매율 기준) 다시 넣지 않습니다.",
    "I4": "28S에 Satin 갑피 모델을 다시 넣으면 중국 물량부터 싣고, 한국 물량은 칸 계산식대로 둡니다.",
    "I5": "28S 러너형은 27S 발주 모델을 유지하고, 27S 중국 판매를 본 뒤 한국 출시를 정합니다.",
    "I6": "28S Wellness 메리제인 모델은 입고일부터 센 모델 한 주당 기간 판매를 보고, 늦여름 수요에 맞춘 입고 시점은 본발주 때 정합니다.",
}

build("SNK_28S", "스니커즈", "스니커즈", extra={"insight_so": ISO})

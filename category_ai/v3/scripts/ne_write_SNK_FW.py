"""12/22 새 판 신발 SNK(FW, 스니커즈) 원고 — 26F 판매(마감 전, 같은 주 비교) + 27F RAW → 27FW 방향.
공용 생성기 scripts/ne_write_shoes.py(신발) → scripts/ne_write_acc.py(용품) → scripts/ne_fw_lower.py 를 쓴다. 이 파일은 analysis/new/SNK.json 만 쓴다.
SNK 사정(12/22 기준, 숫자는 매번 자료에서 다시 읽음): 27F RAW 모델 라벨(라이프스타일·굽 높이)이 모두 TBA이고 선발주가 없어, 12/22 규칙 변경 후 모든 모델이 품목 모델당 평균 물량으로 계산된다.
  NE_PACKS=<abs>/new/r79/override/packs NE_STEM=SNK python scripts/ne_write_SNK_FW.py  →  analysis/new/SNK.json
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from ne_write_shoes import build

# AI 판단 카드(옛 원고 insights)의 "그래서" — 옛 이니셜 숫자 대신 새 판(칸 계산식·시험 상한·PART 5 결정) 문장
ISO = {
    "I1": "26F 판매 1위 베이스 로우 라인은 27F RAW에 플리스 뮬로만 이어져 있어, 27FW에 기본형을 다시 넣을지 PART 5에서 정하고 출시 첫 달 판매가 빠르면 리오더로 물량을 더합니다.",
    "I2": "27F RAW 플랫폼 모델은 라벨이 채워지면 칸 등급으로 다시 판정하고, 그 전까지 물량은 품목 모델당 평균 물량으로 계산합니다.",
    "I3": "중국에서 판매가 좋았던 Olle 라인은 27FW 중국 구성에 이어서 넣을지 PART 5에서 정합니다.",
    "I4": "27FW 한국 물량은 26F 마감 판매율로 칸 계산식을 다시 돌려 정합니다.",
    "I5": "27FW 중국 Daily 물량은 26F 칸 등급대로 정하고, 27F RAW 라벨이 채워지면 다시 판정합니다.",
    "I6": "플리스 뮬 같은 겨울 신발은 1월 말 한국 판매율을 보고 물량을 다시 정합니다.",
}

build("SNK", "스니커즈", "스니커즈", extra={"insight_so": ISO})

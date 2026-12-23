"""12/22 새 판 신발 LNR(FW, 라이너) 원고 — 26F 판매(마감 전, 같은 주 비교) + 27F RAW → 27FW 방향.
공용 생성기 scripts/ne_write_shoes.py(신발) → scripts/ne_write_acc.py(용품) → scripts/ne_fw_lower.py 를 쓴다. 이 파일은 analysis/new/LNR.json 만 쓴다.
LNR 사정(12/22 기준, 숫자는 매번 자료에서 다시 읽음): 27F RAW 모델 라벨(라이프스타일·굽 높이)이 모두 TBA이고 선발주가 없어, 12/22 규칙 변경 후 모든 모델이 품목 모델당 평균 물량으로 계산된다.
  NE_PACKS=<abs>/new/r79/override/packs NE_STEM=LNR python scripts/ne_write_LNR_FW.py  →  analysis/new/LNR.json
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from ne_write_shoes import build

# AI 판단 카드(옛 원고 insights)의 "그래서" — 옛 이니셜 숫자 대신 새 판(칸 계산식·시험 상한·PART 5 결정) 문장
ISO = {
    "I1": "27FW Premium × Height 물량은 판매가 검증된 PK·커브 모노그램 후속 모델에 먼저 싣고, 27F RAW 라벨이 채워지면 칸 등급으로 다시 판정합니다.",
    "I2": "새 판은 26F 모델 한 주당 기간 판매와 재고 주수로 칸 등급을 매기고, 26F 마감 판매가 나오면 칸 계산식을 다시 돌립니다.",
    "I3": "27FW 한국 물량은 칸 계산식대로 정하고, 26F 마감 판매가 나오면 한국 물량을 다시 계산합니다.",
    "I4": "중국 루키 라인은 출시 첫 달 모델 한 주당 판매가 중국 가운데값을 넘을 때만 리오더로 물량을 더합니다.",
    "I5": "27FW 물량은 칸 계산식 값에서 더 늘리지 않고, 모델 수도 27F RAW 모델 수를 넘기지 않습니다.",
    "I6": "27FW 한국 Premium 모델은 pink 컬러가 있는지 품평에서 확인하고, brown은 한국에 넣지 않습니다.",
}

# 12/22 용품 v2: 옛 AI 판단 카드의 판매율 앞 문장 → 새 판정(모델 주평균 기간 판매·재고 주수, review/new/LNR_accp.json) 앞·판매율 괄호
FW_FIX = [
    ("굽 높이 Semi Low(루키) 전체 판매율은 27.3%로 Height 40.3%보다 낮습니다.",
     "중국 Street × Semi Low(루키) 칸은 모델 한 주당 기간 판매 513.2pcs로 중국 가운데값 211.7pcs보다 많지만, 재고 주수 59.1주가 가운데값 35.0주보다 길어 보통입니다(Semi Low 전체 판매율 27.3%, Height 40.3%)."),
]

build("LNR", "라이너", "라이너", extra={"insight_so": ISO, "fw_fix": FW_FIX})

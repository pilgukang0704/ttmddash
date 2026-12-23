"""12/22 새 판 신발 LNR_28S(라이너) 원고 — 26S 판매(마감) → 27S 발주(확정 결과) → 28S 가이드.
공용 생성기 scripts/ne_write_shoes.py(신발) → scripts/ne_write_acc.py(용품) → scripts/ne_fw_lower.py 를 쓴다. 이 파일은 analysis/new/LNR_28S.json 만 쓴다.
LNR_28S 사정(12/22 기준, 숫자는 매번 자료에서 다시 읽음): 27S 라이프스타일 Premium·Basic이 26S에 없다(라벨 이름 변경 가능성, 결정 필요). 시장 추가 Court Sneaker canvas·suede.
  NE_PACKS=<abs>/new/r79/override/packs NE_STEM=LNR_28S python scripts/ne_write_LNR.py  →  analysis/new/LNR_28S.json
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from ne_write_shoes import build

# AI 판단 카드(옛 원고 insights)의 "그래서" — 옛 이니셜 숫자 대신 새 판(칸 계산식·시험 상한·PART 5 결정) 문장
ISO = {
    "I1": "28S 중국 물량은 칸 계산식으로 정하고, 27S 새 라벨 조합 모델은 품목 모델당 평균 물량으로 계산합니다.",
    "I2": "28S 한국 모노그램 모델 하나를 엠보 표현과 grey 컬러로 할지 27S 엠보 모노그램 기간 판매로 확인합니다.",
    "I3": "28S 중국 모노그램 모델은 26S 판매 상위 모델 몫만 칸 계산식으로 싣습니다.",
    "I4": "28S Street 물량은 한국과 중국의 칸 등급에 따라 지역별로 다르게 싣습니다.",
    "I5": "28S는 시장에 많은 Court Sneaker 구성을 시험 상한 안에서 추가해 테스트해 보고, 굽을 낮춘 루키라이너는 27S 발주대로 유지합니다.",
    "I6": "27S Premium·Basic 라벨을 26S Oldmoney 판매 이력과 이을지 PART 5에서 정하고, 그 전까지 이 모델들은 품목 모델당 평균 물량으로 계산합니다.",
}

build("LNR_28S", "라이너", "라이너", extra={"insight_so": ISO})

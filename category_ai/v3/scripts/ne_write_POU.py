"""12/22 새 판 용품 POU_28S(파우치) 원고 — 가방 공용 틀 scripts/ne_write_bag.py(ne_write_acc.py 위)를 쓴다. analysis/new/POU_28S.json 만 쓴다.
POU_28S 사정: 크기 칸이 없어 라이프스타일 칸만 쓴다. 파우치는 기타 ACC라 리드타임이 정해지지 않았다 → 파이프라인 기본값 12주로 가정하고 화면에 밝힌다(결정 필요).
무신사 파우치 랭킹에 섞인 노트북 슬리브(Device Sleeve)·패킹 큐브(Packing Cube)는 다른 품목이라 자료 단계에서 뺀다(mu_keep).
  NE_PACKS=<abs>/new/r79/override/packs NE_STEM=POU_28S python scripts/ne_write_POU.py  →  analysis/new/POU_28S.json
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from ne_write_bag import build

SO = {
 "I1": "데님 포인트 파우치가 있던 Street 호조 칸은 27S 발주에 모델이 없어, 28S에 모델을 다시 넣는 안을 PART 5 결정에 올렸습니다.",
 "I2": "베이직 볼캡 파우치는 27S 발주 그대로 두고, 27S 기간 판매를 본 뒤 리오더합니다.",
 "I3": "미니백 키링은 중국에서 모델 한 주당 기간 판매가 적어 28S 중국 구성에 늘리지 않습니다.",
 "I4": "Sportive·Street 칸에 다시 넣는 모델은 소재를 바꾼 업그레이드 모델로 둡니다.",
 "I5": "28S 물량은 칸 계산식으로 정해, 기간 판매가 빨랐던 칸에 입고가 적게 실리지 않게 했습니다.",
 "I6": "중국은 리오더 없이 이니셜이 시즌 물량이었기 때문에, 중국 물량은 칸 계산식의 시즌 전체 물량으로 정했습니다."
}

build("POU_28S", "파우치", "POU", {"mu_keep": "Pouch", "insight_so": SO})

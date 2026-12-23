"""12/22 새 판 신발 SNK(FW, 스니커즈) 원고 — 26F 판매(마감 전, 같은 주 비교) + 27F RAW → 27FW 방향.
공용 생성기 scripts/ne_write_shoes.py(신발) → scripts/ne_write_acc.py(용품) → scripts/ne_fw_lower.py 를 쓴다. 이 파일은 analysis/new/SNK.json 만 쓴다.
SNK 사정(12/22 기준, 숫자는 매번 자료에서 다시 읽음): 27F RAW 모델 라벨(라이프스타일·굽 높이)이 모두 TBA이고 선발주가 없어, 12/22 규칙 변경 후 모든 모델이 품목 모델당 평균 물량으로 계산된다.
12/22 용품 v2: AI 판단 카드(옛 원고)의 판매율이 앞선 문장은 FW_FIX 로 모델 주평균 기간 판매(review/new/SNK_accp.json 값) 앞·판매율 괄호 보조로 바꾼다.
  NE_PACKS=<abs>/new/r79/override/packs NE_STEM=SNK python scripts/ne_write_SNK_FW.py  →  analysis/new/SNK.json
"""
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from ne_write_shoes import build
from ne_fw_lower import f1, n0

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
AP = json.load(open(os.path.join(ROOT, "review/new/SNK_accp.json"), encoding="utf-8"))
RGN = AP["regions"]
STY = {s["part_cd"]: s["regions"] for s in AP["styles"]}


def cellv(r, ls, cell, k):
    return next(o for o in RGN[r]["cells"] if o["lifestyle"] == ls and o["cell"] == cell)["cy"][k]


def sv(code, r, k):
    return STY[code][r][k]


KI, CI = RGN["KOR"]["item"], RGN["CHN"]["item"]
MED_C = RGN["CHN"]["medians"]

# AI 판단 카드(옛 원고 insights)의 "그래서" — 옛 이니셜 숫자 대신 새 판(칸 계산식·시험 상한·PART 5 결정) 문장
ISO = {
    "I1": "26F 판매 1위 베이스 로우 라인은 27F RAW에 플리스 뮬로만 이어져 있어, 27FW에 기본형을 다시 넣을지 PART 5에서 정하고 출시 첫 달 판매가 빠르면 리오더로 물량을 더합니다.",
    "I2": "27F RAW 플랫폼 모델은 라벨이 채워지면 칸 등급으로 다시 판정하고, 그 전까지 물량은 품목 모델당 평균 물량으로 계산합니다.",
    "I3": "중국에서 판매가 좋았던 Olle 라인은 27FW 중국 구성에 이어서 넣을지 PART 5에서 정합니다.",
    "I4": "27FW 한국 물량은 26F 마감 기간 판매로 칸 계산식을 다시 돌려 정하고, 이때 남은 26F 품번 재고가 27FW에도 팔릴지 함께 봅니다.",
    "I5": "27FW 중국 Daily 물량은 26F 칸 등급대로 정하고, 27F RAW 라벨이 채워지면 다시 판정합니다.",
    "I6": "플리스 뮬 같은 겨울 신발은 1월 말 한국 기간 판매를 보고 물량을 다시 정합니다.",
}

# 옛 원고 문장(판매율 주도) → 기간 판매·모델 주평균 기간 판매 앞, 판매율 괄호 보조. 숫자는 accp 에서 읽는다.
FW_FIX = [
    ("Base Low 라인 전체 판매율은 14.3%로 베이스 로우 SD(3ACVWL16N, 전체 25.6%)의 절반 수준입니다.",
     f"같은 Base Low 라인의 베이스 로우 GERMAN(3ACVBG16N)은 한국 모델 한 주당 기간 판매가 {f1(sv('3ACVBG16N', 'KOR', 'wk_avg'))}pcs로 베이스 로우 SD(3ACVWL16N) {f1(sv('3ACVWL16N', 'KOR', 'wk_avg'))}pcs보다 훨씬 적었습니다(판매율은 Base Low 라인 14.3%·베이스 로우 SD 25.6%, 보조)."),
    ("리오더로 들어온 물량이라 입고 시점이 늦어 판매율이 낮게 나왔을 수 있습니다.", "리오더로 들어온 물량이라 입고 시점이 늦어 판매 주수가 짧았을 수 있습니다."),
    ("은 전체 판매율 12.9%·2.7%였고, 굽 Mid 전체 판매율은 8.7%로 Low의 0.39배입니다.",
     f"은 중국 모델 한 주당 기간 판매가 {f1(sv('3ACVST16N', 'CHN', 'wk_avg'))}pcs·{f1(sv('3ACVST26N', 'CHN', 'wk_avg'))}pcs로 중국 가운데값 {f1(MED_C['wk_avg'])}pcs보다 적었고, 굽 Mid 칸은 한국·중국 모두 모델 한 주당 판매가 가장 적은 칸이었습니다(Mid 전체 판매율 8.7%, 보조)."),
    ("는 중국에만 냈고 중국 판매율 40.3%로 26F 품번 가운데 가장 높습니다. Olle 모노그램(3ACVOL26N)도 중국 37.7%입니다. 모델 라인 Olle 전체 중국 판매율 38.9%는 중국 평균의 1.51배입니다. 한국 Street × Low는 한국 예상 마감 판매율 15.7%로 한국 평균의 0.61배였습니다.",
     f"는 중국에만 냈고 중국 기간 판매 {n0(sv('3ACVOL16N', 'CHN', 'sale'))}pcs, 모델 한 주당 {f1(sv('3ACVOL16N', 'CHN', 'wk_avg'))}pcs에 재고 주수 {f1(sv('3ACVOL16N', 'CHN', 'woc'))}주로 26F 품번 가운데 재고 주수가 가장 짧습니다(판매율 40.3%, 보조). "
     f"Olle 모노그램(3ACVOL26N)도 중국 {n0(sv('3ACVOL26N', 'CHN', 'sale'))}pcs, 모델 한 주당 {f1(sv('3ACVOL26N', 'CHN', 'wk_avg'))}pcs입니다. "
     f"한국 Street × Low는 모델 한 주당 기간 판매 {f1(cellv('KOR', 'Street', 'Low', 'wk_avg'))}pcs로 {cellv('KOR', 'Street', 'Low', 'class')}이었습니다."),
    ("한국 판매율 절반은 입고 2.5배와 늦게 팔리는 겨울 신발 탓", f"한국 기간 판매는 25F보다 {f1(KI['growth'])}% 많지만 입고가 2.5배라 재고 주수가 길어졌습니다"),
    ("한국 판매율은 12/20 누적 19.9%로 25F 같은 주 37.8%의 절반이고, 한국 입고는 25F 같은 주의 2.5배입니다. 이니셜 대비 소진은",
     f"한국 기간 판매는 {n0(KI['cy']['sale'])}pcs로 25F 같은 기간 {n0(KI['ly_same']['sale'])}pcs보다 {f1(KI['growth'])}% 많지만, 한국 입고가 25F 같은 주의 2.5배라 재고 주수가 {f1(KI['cy']['woc'])}주로 25F 같은 시점 {f1(KI['ly_same']['woc'])}주보다 깁니다(판매율 19.9%·25F 37.8%, 보조). 이니셜 대비 판매는"),
    ("한국 누적 판매량은 25F 같은 주보다 33.8% 많지만, 이번 주(12/14~12/20) 판매는 25F 같은 주보다 1.7% 적어 주간 증가는 멈췄습니다.",
     f"한국 기간 판매는 25F 같은 기간보다 {f1(KI['growth'])}% 많고, 최근 4주 판매도 {n0(KI['last4'])}pcs로 25F 같은 4주 {n0(KI['last4_ly'])}pcs보다 {f1(KI['last4_growth'])}% 많습니다."),
    ("한국 판매율이 내린 것은 판매가 줄어서가 아니라", "한국 판매율(보조)이 내린 것은 판매가 줄어서가 아니라"),
    ("중국 예상 마감 판매율은 중국 평균의 0.71배이고, 같은 조합 한국은 한국 평균의 1.02배였습니다.",
     f"중국 Daily × Low 칸은 모델 한 주당 기간 판매 {f1(cellv('CHN', 'Daily', 'Low', 'wk_avg'))}pcs로 가운데값 {f1(MED_C['wk_avg'])}pcs를 넘었지만 재고 주수가 {f1(cellv('CHN', 'Daily', 'Low', 'woc'))}주로 가운데값 {f1(MED_C['woc'])}주보다 길어 {cellv('CHN', 'Daily', 'Low', 'class')}이고, 같은 칸 한국은 {cellv('KOR', 'Daily', 'Low', 'class')}였습니다."),
    ("(GERMAN LEOPARD 중국 9.5%·슬릭 파우더(3ACVSP16N) 10.0%·GERMAN SNAKE 16.0%)",
     f"(중국 모델 한 주당 기간 판매 GERMAN LEOPARD {f1(sv('3ACVBG26N', 'CHN', 'wk_avg'))}pcs·슬릭 파우더(3ACVSP16N) {f1(sv('3ACVSP16N', 'CHN', 'wk_avg'))}pcs·GERMAN SNAKE {f1(sv('3ACVBG36N', 'CHN', 'wk_avg'))}pcs)"),
    ("중국 Daily 중 슬릭 LT(3ACVSP26N)는 중국 판매율 33.9%로 중국 평균 22.8%보다 높았습니다 — 같은 Daily라도",
     f"중국 Daily 중 슬릭 파우더 LT(3ACVSP26N)는 중국 모델 한 주당 기간 판매 {f1(sv('3ACVSP26N', 'CHN', 'wk_avg'))}pcs·재고 주수 {f1(sv('3ACVSP26N', 'CHN', 'woc'))}주로 {sv('3ACVSP26N', 'CHN', 'class')}였습니다. 같은 Daily라도"),
    ("은 한국 판매율 12.8%로 느렸습니다.", f"은 한국 입고 {n0(sv('3ASXPM16N', 'KOR', 'stor'))}pcs씩에 기간 판매 {n0(sv('3ASXPM16N', 'KOR', 'sale'))}pcs·{n0(sv('3ASXPM26N', 'KOR', 'sale'))}pcs로 느렸습니다."),
    ("ASXPM26N, 한국 10.8%)이 느렸던", f"ASXPM26N, 한국 기간 판매 {n0(sv('3ASXPM16N', 'KOR', 'sale'))}pcs·{n0(sv('3ASXPM26N', 'KOR', 'sale'))}pcs)이 느렸던"),
]

build("SNK", "스니커즈", "스니커즈", extra={"insight_so": ISO, "fw_fix": FW_FIX})

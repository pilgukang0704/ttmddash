#!/bin/bash
# 12/21 새 판 앞 단계(자료 묶음 → 판매·RED·계산·컬러·시장 차이·티몰)
#   28S: bash scripts/ne_run_front.sh <ITEM>        (예: WJ → WJ_28S, 판매 26S · 출발 27S 발주 · 제안 28S)
#   FW : bash scripts/ne_run_front.sh <ITEM> FW     (예: DJ → DJ, 판매 26F 진행 중 · 출발 27F 선발주 RAW · 제안 27FW)
# 12/21 A2: 시즌 글자는 scripts/ne_season.py(팩 meta.seasons)가 정한다. NE_STEM 으로 품목 코드만 받는 스크립트에도 스템을 알린다.
IT=$1; KIND=${2:-28S}
cd "$(dirname "$0")/.."
PY="C:/Users/AC1122/Desktop/FNF_DATA/venv_py311/Scripts/python.exe"
export NE_PACKS="$(pwd)/new/r79/override/packs"
set -e
# 12/22 ACC(용품): plan/acc_groups.json pages 의 품목이면 build_pack 에 ACC:<IT>, 팩에 용품 물량 규칙(acc_v2: 목표 재고 주수 = 리드타임) 붙임
ACC=$($PY -X utf8 -c "import json;print('1' if any(p.get('item')=='$IT' for p in json.load(open('plan/acc_groups.json',encoding='utf-8'))['pages']) else '')" </dev/null)
PIT=$IT; if [ -n "$ACC" ]; then PIT="ACC:$IT"; export NE_ACC=1; fi
if [ "$KIND" = "FW" ]; then
  STEM=$IT; export NE_STEM=$STEM
  $PY -X utf8 scripts/build_pack.py --items $PIT --sales 26F --out-dir new/r79/override/packs
  $PY -X utf8 scripts/ne_fw_pack.py $IT   # FW: 물량 비교 기준을 27F 선발주로(26F 입고는 참고)
  # 12/22 FW: 점수표(plan/label_pick.json)에 이 품목이 없으면 ne_label_pick 을 먼저 돌린다(없으면 ne_calc 가 옛 고정 칸으로 판정)
  if ! $PY -X utf8 -c "import json,sys;sys.exit(0 if '$STEM' in json.load(open('plan/label_pick.json',encoding='utf-8'))['items'] else 1)" </dev/null; then
    echo "label_pick 없음 → ne_label_pick $STEM"; $PY -X utf8 scripts/ne_label_pick.py $STEM
  fi
  BASE=27F; SALES=26F
else
  STEM=${IT}_28S; export NE_STEM=$STEM
  if [ -n "$ACC" ]; then $PY -X utf8 scripts/build_pack.py --items $PIT --sales 26S --plan 28S --out-dir new/r79/override/packs
  else NE_INNER=$IT $PY -X utf8 scripts/build_pack.py --items $IT --sales 26S --plan 28S --out-dir new/r79/override/packs; fi
  # 12/22 ACC 28S: 점수표에 이 스템이 없으면 ne_label_pick 을 먼저(FW 와 같은 규칙)
  if [ -n "$ACC" ] && ! $PY -X utf8 -c "import json,sys;sys.exit(0 if '$STEM' in json.load(open('plan/label_pick.json',encoding='utf-8'))['items'] else 1)" </dev/null; then
    echo "label_pick 없음 → ne_label_pick $STEM"; $PY -X utf8 scripts/ne_label_pick.py $STEM
  fi
  BASE=27S; SALES=26S
fi
if [ -n "$ACC" ]; then $PY -X utf8 scripts/ne_acc_pack.py $STEM; fi   # 12/22 ACC: acc_v2(기간 판매율·재고 주수·목표 재고 주수 물량)를 새 판 팩에만 붙임
$PY -X utf8 scripts/style_color_sales.py $STEM
$PY -X utf8 scripts/red_trend.py $STEM
$PY -X utf8 scripts/ne_tmall_fetch.py $IT   # 12/22 ne_calc 앞으로(티몰 자료가 계산·시장 차이보다 먼저 있어야 함)
$PY -X utf8 scripts/ne_calc.py $STEM
$PY -X utf8 scripts/ne_color27.py $IT $BASE
$PY -X utf8 scripts/ne_color.py $STEM
$PY -X utf8 scripts/ne_market_gap.py $STEM
echo "front ok $STEM (판매 $SALES · 출발 $BASE)"

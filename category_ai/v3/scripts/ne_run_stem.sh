#!/usr/bin/env bash
# 12/20 새 판 한 품목 화면 전체 실행(원고 analysis/new/<STEM>.json 이 있어야 함)
#   bash scripts/ne_run_stem.sh MT_28S
set -e
STEM=$1
cd "$(dirname "$0")/.."
FROZEN28=" DK_28S DP_28S DR_28S DS_28S HD_28S JP_28S MT_28S OP_28S PQ_28S PT_28S RS_28S SK_28S SM_28S SP_28S SWT_28S TO_28S TR_28S TS_28S WJ_28S WP_28S WS_28S "; if [[ "$FROZEN28" == *" $STEM "* && -z "$NE_ALLOW_28S" ]]; then echo "중지: 28S 의류 새 판은 게시본으로 고정(12/22). FW 실행이 품목 공용 자료를 바꿔 다시 만들면 게시본과 달라짐(TS_28S RED 81→133건). 꼭 다시 만들 때만 NE_ALLOW_28S=1, 결과를 게시본과 비교"; exit 3; fi
PY="C:/Users/AC1122/Desktop/FNF_DATA/venv_py311/Scripts/python.exe"
if [ "$STEM" != "TS_28S" ]; then export NE_PACKS="$(pwd)/new/r79/override/packs"; fi
run() { echo "== $*"; "$PY" -X utf8 "$@" 2>&1 | tail -3; test ${PIPESTATUS[0]} -eq 0; }
if [[ "$STEM" != *_* ]]; then run scripts/ne_fw_plan.py $STEM; fi   # 12/22 FW: 라벨 조합별 구성 판(plan/<IT>.json)을 새 판 계획으로
run scripts/ne_build_ui.py $STEM
run scripts/ne_r79_override.py $STEM
run scripts/ne_r79_humanize.py $STEM
run scripts/ne_red_point.py $STEM   # 12/21 RED 문장·검수 사진 인용(TS는 건너뜀)
run scripts/ne_build_ui.py $STEM
run scripts/ne_fill_cites.py $STEM   # 12/21 인용 상품이 새 판 묶음에 빠지면 화면이 다른 사진으로 채움
echo "== build_site"; NE_EXACT=1 CAT_OVERRIDE_DIR=new/r79/override "$PY" -X utf8 scripts/build_site.py $STEM --ui47 --out new/r79 2>&1 | tail -2; if [ ${PIPESTATUS[0]} -ne 0 ]; then echo "중지: build_site 실패($STEM) — 옛 화면이 섞이지 않게 다음 단계로 넘어가지 않음"; exit 4; fi   # 12/22 코디네이터 결정 5
for s in ne_merge_r79 ne_r80_layout ne_r81_trim ne_r82_trim ne_r83_digest ne_r84_fix; do run scripts/$s.py $STEM; done

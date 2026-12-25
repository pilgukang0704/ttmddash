#!/usr/bin/env bash
# ne_run_stem.sh 의 합치기부터(빌드 결과가 있을 때)
set -e
STEM=$1
cd "$(dirname "$0")/.."
FROZEN28=" DK_28S DP_28S DR_28S DS_28S HD_28S JP_28S MT_28S OP_28S PQ_28S PT_28S RS_28S SK_28S SM_28S SP_28S SWT_28S TO_28S TR_28S TS_28S WJ_28S WP_28S WS_28S "; if [[ "$FROZEN28" == *" $STEM "* && -z "$NE_ALLOW_28S" ]]; then echo "중지: 28S 의류 새 판은 게시본으로 고정(12/22). FW 실행이 품목 공용 자료를 바꿔 다시 만들면 게시본과 달라짐(TS_28S RED 81→133건). 꼭 다시 만들 때만 NE_ALLOW_28S=1, 결과를 게시본과 비교"; exit 3; fi
PY="C:/Users/AC1122/Desktop/FNF_DATA/venv_py311/Scripts/python.exe"
if [ "$STEM" != "TS_28S" ]; then export NE_PACKS="$(pwd)/new/r79/override/packs"; fi
for s in ne_merge_r79 ne_r80_layout ne_r81_trim ne_r82_trim ne_r83_digest ne_r84_fix ne_insight ne_deck_v7 ne_photo_strip ne_pres_entry ne_index_fix; do echo "== $s"; "$PY" -X utf8 scripts/$s.py $STEM 2>&1 | tail -3; done

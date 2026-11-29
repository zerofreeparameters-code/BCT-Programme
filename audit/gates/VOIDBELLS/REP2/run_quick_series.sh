#!/bin/bash
cd /home/claude/gate_VOIDBELLS_rep2
for g in 30 37.5 45 52.5 60 67.5; do
  python3 vb_pw.py --gmax $g --tau 1e-10 --quick --out work/quick_G${g}.json > work/quick_G${g}.stdout 2>&1
done
echo ALLDONE > work/quick_series.done

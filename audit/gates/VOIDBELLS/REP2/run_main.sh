#!/bin/bash
# main production sequence (checkpointed: each run writes its own JSON; skip if present)
cd /home/claude/gate_VOIDBELLS_rep2
run() { out=$1; shift; if [ ! -s "$out" ]; then python3 vb_pw.py "$@" --out "$out" > "$out.stdout" 2>&1; fi; }
run work/full_G52.5.json --gmax 52.5
run work/full_G67.5.json --gmax 67.5
run work/full_G82.5.json --gmax 82.5
run work/quick_G75.json  --gmax 75 --quick
run work/quick_G67.5_tau1e-12.json --gmax 67.5 --tau 1e-12 --quick
run work/quick_G67.5_tau1e-8.json --gmax 67.5 --tau 1e-8 --quick
run work/quick_G60_R0.4995.json --gmax 60 --R 0.4995 --quick
run work/quick_G60_R0.495.json --gmax 60 --R 0.495 --quick
echo ALLDONE > work/main.done

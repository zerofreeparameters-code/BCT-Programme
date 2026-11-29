#!/bin/bash
# extra finest resolution (quick mode), started after the main queue finishes
cd /home/claude/gate_VOIDBELLS_rep2
while [ ! -f work/main.done ]; do sleep 20; done
out=work/quick_G90.json
[ -s $out ] || python3 vb_pw.py --gmax 90 --quick --out $out > $out.stdout 2>&1
echo ALLDONE > work/extra.done

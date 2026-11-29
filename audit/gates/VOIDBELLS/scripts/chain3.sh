#!/bin/bash
# after the convergence studies: path + IBZ at rc=0.045
cd /home/claude/gate_VOIDBELLS
while pgrep -f "run_conv.sh" >/dev/null; do sleep 10; done
python3 scripts/bands.py 0.045 0.06 1.5 path 8 > out/bands_path_C.log 2>&1
python3 scripts/bands.py 0.045 0.06 1.5 ibz 6 > out/bands_ibz_C.log 2>&1
echo CHAIN3DONE >> out/bands_ibz_C.log

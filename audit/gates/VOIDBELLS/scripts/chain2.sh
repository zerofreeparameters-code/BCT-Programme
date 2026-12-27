#!/bin/bash
# after the rc=0.08 IBZ run: path + IBZ at rc=0.06
cd /home/claude/gate_VOIDBELLS
while pgrep -f "bands.py 0.08 0.06 1.5 ibz" >/dev/null; do sleep 10; done
python3 scripts/bands.py 0.06 0.06 1.5 path 8 > out/bands_path_B.log 2>&1
python3 scripts/bands.py 0.06 0.06 1.5 ibz 6 > out/bands_ibz_B.log 2>&1
python3 scripts/bands.py 0.06 0.06 1.5 local 4 > out/bands_local_B.log 2>&1
echo CHAIN2DONE >> out/bands_ibz_B.log

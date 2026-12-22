#!/bin/bash
# Step 2: exact numbers, both engines against exact answers, and the scoring rules on made-up data.  About 6 minutes.  Every line below must say PASS.
cd "$(dirname "$0")"; mkdir -p ../geom ../init ../runs ../logs ../ann ../raw
for x in classical gfmc pigs; do gcc -O3 -march=native -ffast-math -w -o $x $x.c -lm || exit 1; done
python3 step1_step2_ed.py > ../raw/check_exact.txt; python3 check_walkers.py > ../raw/check_walkers.txt; python3 check_lines.py > ../raw/check_lines.txt; python3 score2.py selftest > ../raw/check_scoring.txt
grep -h "PASS\|FAIL" ../raw/check_*.txt

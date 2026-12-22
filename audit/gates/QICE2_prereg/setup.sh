#!/bin/bash
# run once, in the scripts folder.  Compiles, makes tables and starting states.   usage: bash setup.sh dia   |   bash setup.sh void
set -e; cd "$(dirname "$0")"; mkdir -p ../geom ../init ../runs ../logs ../ann ../raw
for x in classical gfmc pigs; do gcc -O3 -march=native -ffast-math -w -o $x $x.c -lm; done
python3 prep2.py $1 | tee ../raw/prep_$1.txt

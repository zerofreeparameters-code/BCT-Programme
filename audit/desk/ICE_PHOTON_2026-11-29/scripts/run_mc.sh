#!/bin/bash
cd "$(dirname "$0")"
for L in 4 6 8 10 12; do python3 ice2_mc.py void $L 2000 10000 $((100+L)); done > ../output/ice2_mc_void.txt 2>&1
for L in 4 6 8 10 12 14; do python3 ice2_mc.py pyro $L 2000 10000 $((200+L)); done > ../output/ice2_mc_pyro.txt 2>&1
echo FINISHED >> ../output/ice2_mc_pyro.txt

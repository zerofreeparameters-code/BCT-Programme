#!/bin/bash
# convergence studies at the high-symmetry points (sequential; each writes out/study_*.json)
cd "$(dirname "$0")"
for cfg in "0.10 0.06 1.5" "0.08 0.06 1.5" "0.06 0.06 1.5" "0.045 0.06 1.5" "0.06 0.06 1.0" "0.06 0.06 2.5" "0.06 0.045 1.5" "0.06 0.035 1.5" "0.035 0.06 1.5"; do
  set -- $cfg
  [ -f ../out/study_rc$1_h$2_b$3.json ] && continue
  echo "=== rc=$1 h=$2 beta=$3 $(date -u +%T)"
  python3 study.py $1 $2 $3 10 2>&1 | grep -v Warning
done
echo ALLDONE

# Gate QICE scripts

Needs gcc (AVX-512 machine; the vector code in `gfmc.c` uses it), python3, numpy, scipy.

    mkdir -p ~/qice/work/{scripts,geom,init,runs,raw,logs,ann,gate}
    # put ice_complex.py in ~/qice and these files in ~/qice/work/scripts, then in that folder:
    gcc -O3 -march=native -ffast-math -o gfmc gfmc.c -lm
    gcc -O3 -march=native -o classical classical.c -lm
    python3 geom.py                                        # lattice tables
    python3 step1_step2_ed.py                              # Step 1 check, Step 2 counts and exact energies
    for m in 1 2; do ./classical state ../geom/void_c$m.txt ../init/void_c${m}_z.state 1$m 0 0 0; done
    python3 step1_check.py
    bash step2_mc.sh; python3 step2_mc.py; python3 step2_fw.py
    python3 cellsearch.py dia 1 10; python3 cellsearch.py dia 11 18     # most flippable patterns
    python3 prep.py dia; python3 jobs3.py
    python3 runq.py ../jobs3.json 570                      # repeat until every job is finished; it resumes
    python3 tests.py dia                                   # scores the control
    python3 diag_ed_flux.py; python3 posthoc.py            # checks after the fact, not used for the verdict

`gfmc mode=selftest` checks every move rate by brute force. `gfmc mode=tune` tunes the guiding function.

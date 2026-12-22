"""block means behind every line-engine energy, for the record.  usage: export2.py out.csv"""
import glob, os, sys, numpy as np
sys.path.append('.'); import ana2
with open(sys.argv[1], 'w') as f:
    f.write('run,sweeps,discarded,E,sigma,' + ','.join(f'block{i}' for i in range(15)) + '\n')
    for fn in sorted(glob.glob('../runs/*_E[AB].E') + glob.glob('../runs/*_L[AB].E')):
        d = ana2.loadE(fn[:-2]); neq = max(2000, len(d) // 10)
        if len(d) < 2 * neq: continue
        e = ana2.energy(d, neq, nb=15)[3]; f.write(f'{os.path.basename(fn)[:-2]},{len(d)},{neq},{e[0]:.6f},{e[1]:.6f},' + ','.join(f'{b.mean():.6f}' for b in np.array_split(d[neq:, 1], 15)) + '\n')

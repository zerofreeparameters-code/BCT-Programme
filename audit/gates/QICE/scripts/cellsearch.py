"""mu -> -infinity limit: search every periodic cell of up to nmax primitive cells for the ice state with the largest share of flippable loops."""
import sys, subprocess, itertools, os
import numpy as np
from multiprocessing import Pool
sys.path.append('.'); import geom
name, nmin, nmax = sys.argv[1], int(sys.argv[2]), int(sys.argv[3])
def job(H):
    T = geom.Torus(name, H); fn = f'/tmp/cs_{name}_{"_".join(map(str, np.ravel(H)))}'; T.write(fn)
    o = subprocess.run(['./classical', 'anneal', fn, fn, '7', '600', '6'], capture_output=True, text=True).stdout.split()
    st = open(fn + '_best.state').read().strip()
    for x in (fn, fn + '_best.state', fn + '_sectors.txt'): os.remove(x)
    i = o.index('Nf'); nf = int(o[i + 1]); P = tuple(map(int, o[o.index('P') + 1:o.index('P') + 4]))
    return nf / T.N2, T.Nc, H, P, st
if __name__ == '__main__':
    jobs = []
    for n in range(nmin, nmax + 1):
        for a in range(1, n + 1):
            if n % a: continue
            for b in range(1, n // a + 1):
                if (n // a) % b: continue
                c = n // a // b
                for x, y, z in itertools.product(range(b), range(c), range(c)): jobs.append([[a, x, y], [0, b, z], [0, 0, c]])
    with Pool(2) as p: R = p.map(job, jobs, chunksize=8)
    R.sort(key=lambda r: (-round(r[0], 6), r[1])); print(name, 'cells tried', len(jobs))
    for r in R[:12]: print('density %.5f' % r[0], 'primitive cells', r[1], 'H', r[2], 'Phi/(cells)', tuple(round(x / r[1], 4) for x in r[3]))
    byn = {}
    for r in R: byn[r[1]] = max(byn.get(r[1], 0), r[0])
    print('best density by cell size', {k: round(v, 5) for k, v in sorted(byn.items())})
    with open(f'../ann/cells_{name}_{nmin}_{nmax}.txt', 'w') as f:
        for r in R[:200]: f.write(f'{r[0]:.6f} {r[1]} {r[2]} {r[3]} {r[4]}\n')

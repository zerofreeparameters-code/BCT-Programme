"""clusters, random starts (A) and most-flippable starts (B) for every sector.  usage: prep.py dia|void"""
import sys, os, subprocess, itertools
import numpy as np
from multiprocessing import Pool
sys.path.append('.'); import geom
name = sys.argv[1]; SECT = [(0, 0, 0), (2, 0, 0), (2, 2, 0), (2, 2, 2), (4, 0, 0)]
CL = {f'c{m}': geom.conv(m) for m in (2, 3, 4, 5)}
if name == 'dia':
    for n, h in ((2, 3), (3, 5)): CL[f'sq{n}{h}'] = np.array([[-h, h, h], [2 * n, -n, n], [n, 2 * n, -2 * n]])
def nflip(T, E): c = (E[T.pl] * T.ps > 0).sum(1); return int(np.sum((c == 0) | (c == T.nl)))
def save(fn, E): open(fn, 'w').write(''.join('+' if e > 0 else '-' for e in E) + '\n')
def tile(T, H, st):
    """lay the pattern of the small cell H over the cluster T, if it fits"""
    S = geom.Torus(name, np.array(H)); P = np.linalg.inv(S.H); X = T.M @ P
    if not np.allclose(X, np.rint(X)): return None
    e = np.array([1 if ch == '+' else -1 for ch in st]).reshape(S.Nc, S.n1); return e[S.index(T.cells)].ravel()
def job(k):
    T = geom.Torus(name, CL[k]); g = f'../geom/{name}_{k}.txt'; T.write(g); log = []
    m = int(k[1:]) if k[0] == 'c' else None
    out = subprocess.run(['./classical', 'anneal', g, f'../ann/{name}_{k}', '31', '3000', '12'], capture_output=True, text=True).stdout.strip(); log.append(out)
    best = {}
    for l in open(f'../ann/{name}_{k}_sectors.txt'):
        a = l.split(); best[tuple(map(int, a[:3]))] = (int(a[3]), a[4])
    for W in (SECT if m else [(0, 0, 0)]):
        P = tuple(4 * m * w for w in W) if m else W; tag = f'{name}_{k}_w' + ''.join(map(str, W))
        r = subprocess.run(['./classical', 'state', g, f'../init/{tag}_A.state', str(100 + sum(W))] + list(map(str, P)), capture_output=True, text=True).stdout.strip(); log.append('A ' + r)
        E = None
        o = subprocess.run(['./classical', 'anneal', g, f'/tmp/{tag}', '57', '3000', '6'] + list(map(str, P)), capture_output=True, text=True); log.append('sector ' + o.stdout.strip() + o.stderr)
        E = np.array([1 if ch == '+' else -1 for ch in open(f'/tmp/{tag}_best.state').read().strip()]); assert tuple(T.Phi(E)) == tuple(P)
        if P in best and best[P][0] > nflip(T, E): E = np.array([1 if ch == '+' else -1 for ch in best[P][1]])
        if W == (0, 0, 0) and name == 'void':                      # the crystal fits exactly: use the perfect one
            for l in open('../ann/cells_void_1_10.txt'):
                d, n, rest = l.split(' ', 2); H = eval(rest[:rest.index(']]') + 2]); Et = tile(T, H, l.split()[-1])
                if int(n) == 1 and Et is not None: E = Et; break
        save(f'../init/{tag}_B.state', E); log.append(f'B {tag} Phi {T.Phi(E)} flippable {nflip(T, E)} / {T.N2} = {nflip(T, E)/T.N2:.4f}')
    if name == 'dia':                                                # squiggle sector where it fits
        for l in open('../ann/cells_dia_1_10.txt'):
            d, n, rest = l.split(' ', 2); H = eval(rest[:rest.index(']]') + 2])
            if int(n) != 5: continue
            E = tile(T, H, l.split()[-1])
            if E is None: continue
            P = T.Phi(E); tag = f'{name}_{k}_wS'; save(f'../init/{tag}_B.state', E)
            log.append(f'B {tag} Phi {P} flippable {nflip(T, E)} / {T.N2} = {nflip(T, E)/T.N2:.4f}')
            r = subprocess.run(['./classical', 'state', g, f'../init/{tag}_A.state', '99'] + list(map(str, P)), capture_output=True, text=True); log.append('A ' + r.stdout.strip() + r.stderr); break
    return '\n'.join(log)
if __name__ == '__main__':
    with Pool(2) as p:
        for r in p.imap(job, list(CL)[::-1]): print(r, flush=True)

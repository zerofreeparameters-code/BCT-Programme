"""clusters and starting states.  A = random ice state of the sector, B = most flippable state found for the sector."""
import sys, subprocess, numpy as np
from multiprocessing import Pool
sys.path.append('.'); import geom
name = sys.argv[1]; SECT = [(0, 0, 0), (2, 0, 0), (2, 2, 0), (2, 2, 2), (4, 0, 0)]
CL = {f'c{m}': geom.conv(m) for m in (3, 4, 5, 6)}
if name == 'dia':
    for n, h in ((2, 3), (3, 5)): CL[f'sq{n}{h}'] = np.array([[-h, h, h], [2 * n, -n, n], [n, 2 * n, -2 * n]])
PAT = [l.split() for l in open('patterns.txt') if l.startswith(name)]
arr = lambda s: np.array([1 if ch == '+' else -1 for ch in s])
def nflip(T, E): c = (E[T.pl] * T.ps > 0).sum(1); return int(np.sum((c == 0) | (c == T.nl)))
def save(fn, E): open(fn, 'w').write(''.join('+' if e > 0 else '-' for e in E) + '\n')
def tile(T, H, st):
    S = geom.Torus(name, np.array(H)); X = T.M @ np.linalg.inv(S.H)
    return arr(st).reshape(S.Nc, S.n1)[S.index(T.cells)].ravel() if np.allclose(X, np.rint(X)) else None
def run(*a): r = subprocess.run(['./classical', *map(str, a)], capture_output=True, text=True); return r.stdout.strip() + r.stderr
def job(k):
    T = geom.Torus(name, CL[k]); g = f'../geom/{name}_{k}.txt'; T.write(g); log = []; m = int(k[1:]) if k[0] == 'c' else None
    log.append('free anneal over all sectors: ' + run('anneal', g, f'../ann/{name}_{k}', 31, 3000, 8)); free = arr(open(f'../ann/{name}_{k}_best.state').read().strip())
    best = free
    for _, H, st in PAT:
        E = tile(T, eval(H), st)
        if E is not None and nflip(T, E) >= nflip(T, best): best = E; break
    P = T.Phi(best)
    if np.any(P != 0) and (name == 'void' or k in ('c5', 'sq23', 'sq35')):
        tag = f'{name}_{k}_wS'; save(f'../init/{tag}_B.state', best); log.append(f'B {tag} Phi {P} flippable {nflip(T, best)}/{T.N2}'); log.append('A ' + run('state', g, f'../init/{tag}_A.state', 99, *P))
    for W in (SECT if m else [(0, 0, 0)]):
        P = tuple(4 * m * w for w in W) if m else W; tag = f'{name}_{k}_w' + ''.join(map(str, W)); log.append('A ' + run('state', g, f'../init/{tag}_A.state', 100 + sum(W), *P))
        run('anneal', g, f'../ann/{tag}', 57, 3000, 4, *P); E = arr(open(f'../ann/{tag}_best.state').read().strip()); assert tuple(T.Phi(E)) == tuple(P)
        if W == (0, 0, 0) and np.all(T.Phi(best) == 0): E = best
        save(f'../init/{tag}_B.state', E); log.append(f'B {tag} flippable {nflip(T, E)}/{T.N2} = {nflip(T, E)/T.N2:.4f}')
    return '\n'.join(log)
if __name__ == '__main__':
    with Pool(2) as p:
        for r in p.imap(job, list(CL)): print(r, flush=True)

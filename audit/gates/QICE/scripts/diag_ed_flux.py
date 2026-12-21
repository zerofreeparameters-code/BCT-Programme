"""diagnostic (after the mu = 0 control was scored): is the spin-ice code right in sectors that carry flux?
exact diagonalisation against the same Monte Carlo + scoring code on small diamond clusters."""
import sys, subprocess, numpy as np, scipy.sparse as sp, scipy.sparse.linalg as sla
from scipy.sparse.csgraph import connected_components
sys.path.append('.'); import geom, ana, step1_step2_ed as ed
worst = 0; n = 0; chi = 0
for nm, M in (('p222', np.diag([2, 2, 2])), ('p223', np.diag([2, 2, 3])), ('conv1x1x3', np.array([[-1, 1, 1], [1, -1, 1], [3, 3, -3]]))):
    T = geom.Torus('dia', M); g = f'../geom/dbg_{nm}.txt'; T.write(g)
    if any(len(set(p)) < 6 for p in T.pl): print(nm, 'has self-overlapping loops, skipped'); continue
    st = ed.ice_states(T); E = 2 * ed.bits(st, T.N1) - 1; P = E @ np.rint(T.dvec * 4 / geom.ic.Lc).astype(int); fl = ed.flips(T, st); nf = np.sum([f for f, _ in fl], axis=0)
    secs, cnt = np.unique(P, axis=0, return_counts=True); print(nm, 'links', T.N1, 'ice states', len(st), 'flux sectors', len(secs)); done = set()
    for s, c in sorted(zip(map(tuple, secs), cnt), key=lambda x: (sum(a * a for a in x[0]), x[0])):
        z = np.where(np.all(P == s, axis=1))[0]
        if c < 20 or nf[z].max() == 0 or len(done) >= 6: continue
        rows, cols = [], []
        for f, t in fl: i = z[f[z]]; rows.append(np.searchsorted(z, i)); cols.append(np.searchsorted(z, np.searchsorted(st, t[i])))
        r, cc = np.concatenate(rows), np.concatenate(cols); K = sp.csr_matrix((np.ones(len(r)), (r, cc)), shape=(len(z),) * 2); nc, lab = connected_components(K)
        big = np.argmax(np.bincount(lab)); w = np.where(lab == big)[0]                      # the piece the walkers start in
        if len(w) < 20: continue
        H = -K[w][:, w]; e = sla.eigsh(H.tocsr(), k=1, which='SA', return_eigenvectors=False)[0]; key = (round(e, 6), len(w))
        if key in done: continue
        done.add(key); fn = f'/tmp/dbg_{nm}.state'; open(fn, 'w').write(''.join('+' if x > 0 else '-' for x in E[z[w[0]]]) + '\n'); out = f'../runs/dbg_{nm}_{len(done)}'
        subprocess.run(f'rm -f {out}.*; ./gfmc geom={g} init={fn} mu=0 nw=200 par=0.2355,0.0390,0.0125 steps=12000 eq=600 seed={900+len(done)} out={out}', shell=True, check=True, stdout=subprocess.DEVNULL)
        m, sg = ana.energy(ana.load(out), 600, 0.05, (60,))[60]; zz = (m - e) / max(sg, 1e-9); worst = max(worst, abs(zz)); chi += zz * zz; n += 1
        print(f'   Phi {s}  states {len(w)}  exact {e:.5f}  Monte Carlo {m:.5f}({sg:.5f})  {zz:+.1f} sigma')
print(f'{n} sectors, chi2 {chi:.1f}, worst {worst:.1f} sigma')

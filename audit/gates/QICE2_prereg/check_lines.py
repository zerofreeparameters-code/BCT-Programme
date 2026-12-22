"""v2 engine against exact numbers: 32-link void at several mu, small diamond clusters with flux, flippable count, and end/line estimators"""
import sys, subprocess, numpy as np, scipy.sparse as sp, scipy.sparse.linalg as sla
from scipy.sparse.csgraph import connected_components
sys.path.append('.'); import geom, ana2, step1_step2_ed as ed
chi = n = 0; worst = 0
def case(name, tag, M, mus, par, nsec, beta):
    global chi, n, worst
    T = geom.Torus(name, M); g = f'../geom/v2_{tag}.txt'; T.write(g); st = ed.ice_states(T); E = 2 * ed.bits(st, T.N1) - 1; P = E @ np.rint(T.dvec * 4 / geom.ic.Lc).astype(int); fl = ed.flips(T, st); nf = np.sum([f for f, _ in fl], axis=0)
    secs = sorted({tuple(map(int, p)) for p in P}, key=lambda s: (sum(a * a for a in s), s)); used = 0; seen = set()
    for s in secs:
        z = np.where(np.all(P == s, axis=1))[0]
        if len(z) < 20 or used >= nsec: continue
        r, c = [], []
        for f, t in fl: i = z[f[z]]; r.append(np.searchsorted(z, i)); c.append(np.searchsorted(z, np.searchsorted(st, t[i])))
        r, c = np.concatenate(r), np.concatenate(c); K = sp.csr_matrix((np.ones(len(r)), (r, c)), shape=(len(z),) * 2); lab = connected_components(K)[1]; w = np.where(lab == np.argmax(np.bincount(lab)))[0]
        if len(w) < 20 or len(w) in seen: continue
        seen.add(len(w)); used += 1; fn = f'/tmp/v2_{tag}.state'; open(fn, 'w').write(''.join('+' if x > 0 else '-' for x in E[z[w[0]]]) + '\n')
        for mu in mus:
            v0 = sla.eigsh((-K[w][:, w] + mu * sp.diags(nf[z[w]].astype(float))).tocsr(), k=1, which='SA'); e = v0[0][0]; out = f'../runs/v2ed_{tag}'
            subprocess.run(f'rm -f {out}.*; ./pigs geom={g} init={fn} mu={mu} par={par} beta={beta} steps=60000 eq=1000 audit=5000 seed={600+n} out={out}', shell=True, check=True, stdout=subprocess.DEVNULL)
            d = ana2.loadE(out); _, _, a, b = ana2.energy(d, 1000); m, sg = b; zz = (m - e) / sg; chi += zz * zz; n += 1; worst = max(worst, abs(zz))
            print(f'{tag:9s} Phi {s} states {len(w):5d} mu {mu:5.2f}: exact {e:10.5f}  engine {m:10.5f}({sg:.5f}) {zz:+.1f} sigma   time-average estimator {a[0]:.4f}({a[1]:.4f})', flush=True)
case('void', 'void32', geom.conv(1), (1.0, 0.5, 0.25, 0.0, -0.5, -1.0), '0.25,0.04', 1, 16)
case('dia', 'p223', np.diag([2, 2, 3]), (0.5, 0.0, -1.0), '0.23,0.04,0.012', 4, 16)
case('dia', 'conv113', np.array([[-1, 1, 1], [1, -1, 1], [3, 3, -3]]), (0.0, -1.0), '0.23,0.04,0.012', 3, 16)
print(f'{n} cases, chi2 {chi:.1f}, worst {worst:.1f} sigma ', 'LINE ENGINE PASS' if worst < 4 and chi < n + 3 * (2 * n) ** .5 else 'LINE ENGINE FAIL')

"""Step 2 exact checks (enumeration + exact diagonalisation) and the Step 1 numerical check of the second-order
effective Hamiltonian on every ice state of the 32-link void cluster."""
import itertools, sys, json
import numpy as np, scipy.sparse as sp, scipy.sparse.linalg as sla
from scipy.sparse.csgraph import connected_components
import geom

def ice_states(T):
    """all E in {0,1}^N1 (1 means E=+1) with zero divergence at every node, by extending over tail nodes"""
    tails = sorted(set(T.tail)); links = {v: np.where(T.tail == v)[0] for v in tails}
    hd = sorted(set(T.head)); hidx = {h: i for i, h in enumerate(hd)}
    deg = np.array([np.sum(T.head == h) for h in hd])
    st = np.zeros(1, np.uint64); cnt = np.zeros((1, len(hd)), int); seen = np.zeros(len(hd), int)
    for v in tails:
        L = links[v]; opts = list(itertools.combinations(L, len(L) // 2)); ns, nc = [], []
        for l in L: seen[hidx[T.head[l]]] += 1
        for o in opts:
            c = cnt.copy()
            for l in o: c[:, hidx[T.head[l]]] += 1
            ok = np.all((c <= deg // 2) & (seen - c <= deg // 2), axis=1)
            ns.append(st[ok] | np.uint64(sum(1 << int(l) for l in o))); nc.append(c[ok])
        st, cnt = np.concatenate(ns), np.concatenate(nc)
    return np.sort(st)

def bits(st, n): return ((st[:, None] >> np.arange(n, dtype=np.uint64)) & np.uint64(1)).astype(int)

def flips(T, st):
    """list over loops: (mask of flippable states, target states)"""
    out = []
    for p in range(T.N2):
        a = np.uint64(sum(1 << int(l) for l, s in zip(T.pl[p], T.ps[p]) if s > 0)); b = np.uint64(sum(1 << int(l) for l, s in zip(T.pl[p], T.ps[p]) if s < 0))
        m = a | b; f = ((st & m) == a) | ((st & m) == b)
        out.append((f, st ^ m))
    return out

def run(name, T, mus):
    st = ice_states(T); E = 2 * bits(st, T.N1) - 1
    for v in range(T.N0):
        s = np.where(T.tail == v, 1, 0) - np.where(T.head == v, 1, 0); assert np.all(E @ s == 0)
    Phi = E @ np.rint(T.dvec * 4 / geom.ic.Lc).astype(int); z = st[np.all(Phi == 0, axis=1)]
    print(f"{name}: links {T.N1} loops {T.N2} ice states {len(st)} zero-flux {len(z)}")
    fl = flips(T, z); rows, cols = [], []; nf = np.zeros(len(z))
    for f, tgt in fl:
        i = np.where(f)[0]; j = np.searchsorted(z, tgt[i]); assert np.all(z[j] == tgt[i]); rows.append(i); cols.append(j); nf[i] += 1
    r, c = np.concatenate(rows), np.concatenate(cols)
    K = sp.csr_matrix((np.ones(len(r)), (r, c)), shape=(len(z),) * 2)
    ncomp, lab = connected_components(K); print('   connected pieces of the zero-flux sector:', ncomp, 'sizes', np.sort(np.bincount(lab))[::-1][:6])
    res = {}
    for mu in mus:
        H = (-K + mu * sp.diags(nf)).tocsr()
        e = np.sort(sla.eigsh(H, k=3, which='SA', return_eigenvectors=False)); res[mu] = e[0]
        print(f"   mu = {mu:5.2f}  E0 = {e[0]:.6f}   next {e[1]:.6f} {e[2]:.6f}")
    return st, res

def step1(T, st, tO=1.0, tT=0.6, J=1.0):
    """second-order energy of every ice state: H0 = J sum_v Q_v^2, hops t_O / t_T between any two windows of one void."""
    n = bits(st, T.N1); diag = np.zeros(len(st)); ndE = set()
    for v in range(T.N0):
        isO = v % T.n0 == 0; t = tO if isO else tT; L = np.where((T.tail == v) | (T.head == v))[0]; other = T.head if isO else T.tail
        for a in L:
            for b in L:
                if a == b: continue
                hop = (n[:, a] == 1) & (n[:, b] == 0)            # boson a -> b : the far voids get charge -1 and +1
                dE = 2 * J if other[a] != other[b] else 0; ndE.add(dE)
                diag -= hop * t * t / dE
    pred = -(np.sum(np.arange(T.N0) % T.n0 == 0) * 16 * tO**2 + np.sum(np.arange(T.N0) % T.n0 != 0) * 4 * tT**2) / (2 * J)
    print(f"Step 1 check: diagonal second-order energy over all {len(st)} ice states: min {diag.min():.12f} max {diag.max():.12f}; formula {pred:.12f}; energy denominators {ndE}")

if __name__ == '__main__':
    T = geom.Torus('void', geom.conv(1)); st, r1 = run('void, 1 conventional cube', T, (1.0, 0.5, 0.0))
    step1(T, st)
    D = geom.Torus('dia', 2 * np.eye(3, dtype=int)); _, r2 = run('diamond, 2x2x2 primitive', D, (1.0, 0.5, 0.0))
    ref = [(r1, {1.0: 0, 0.5: -4.482714, 0.0: -9.451161}), (r2, {1.0: 0, 0.5: -4.0, 0.0: -8.0})]
    ok = all(abs(r[m] - e) < 1e-5 for r, d in ref for m, e in d.items()); print('EXACT CHECKS', 'PASS' if ok else 'FAIL')

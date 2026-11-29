#!/usr/bin/env python3
"""
ICE_PHOTON desk-check, part 2 — is the ice-rule manifold on the FCC void network a Coulomb phase?

Classical ensemble: every ice state (E_l = +-1 on each window, zero divergence at every void: 2-in-2-out at T,
4-in-4-out at O) with equal weight — the T -> 0 limit of a large void charging energy, and (by the Rokhsar-Kivelson
argument) the equal-time correlations of the quantum ground state at the RK point.
Update: Barkema-Newman short-loop algorithm (follow outgoing arrows from a random void, choosing uniformly; stop at the
first revisited void; reverse the closed directed cycle).  Detailed balance holds for mixed out-degrees because every
void on the cycle keeps its out-degree after the flip (argument in the note).  Loops that wrap the torus change the
flux sector, so winding is sampled.

Coulomb-phase tests (Henley 2010):
  (1) flux stiffness: torus winding numbers n_i (integers), <n.n>/L -> constant  (ordered/confined: -> 0; free: ~ L)
  (2) pinch points: polarisation P(q) = sum E_l d_l e^{-iq.r_l}; S_long(q)/S_trans(q) -> 0 as q -> 0 with S_trans finite
  (3) exact ice checks: link-pair correlation at a node = -1/(z-1)  (-1/3 at a 4-void, -1/7 at an 8-void)
  plus the fraction of flippable plaquettes (directed 4-loops / 6-loops) — the terms ring exchange acts on.
Control: pyrochlore spin ice (diamond gauge complex), where the Coulomb phase is established.
Usage: python3 ice2_mc.py <void|pyro> L sweeps_equil sweeps_meas seed
"""
import os, sys, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
from numba import njit
from ice_complex import void_complex, pyrochlore_complex, torus, PRIM, PRIM_INV

@njit(cache=True)
def loop_update_fixed(E, tail, head, nl, deg, nattempt, stamp, order, path_n, path_l, mark):
    N0 = deg.shape[0]
    total_len = 0
    for it in range(nattempt):
        n = np.random.randint(N0)
        stamp[0] += 1; st = stamp[0]
        m = 0
        mark[n] = st
        while True:
            order[n] = m; path_n[m] = n
            cnt = 0
            for q in range(deg[n]):
                l = nl[n, q]
                if (tail[l] == n and E[l] == 1) or (head[l] == n and E[l] == -1):
                    cnt += 1
            r = np.random.randint(cnt)
            c = 0; lsel = -1
            for q in range(deg[n]):
                l = nl[n, q]
                if (tail[l] == n and E[l] == 1) or (head[l] == n and E[l] == -1):
                    if c == r:
                        lsel = l; break
                    c += 1
            path_l[m] = lsel
            nxt = head[lsel] if tail[lsel] == n else tail[lsel]
            m += 1
            if mark[nxt] == st:
                start = order[nxt]
                for i in range(start, m):
                    E[path_l[i]] = -E[path_l[i]]
                total_len += m - start
                break
            mark[nxt] = st
            n = nxt
    return total_len

@njit(cache=True)
def seed(s):
    np.random.seed(s)

def divergence(E, T):
    div = np.zeros(T['N0'], int)
    np.add.at(div, T['tail'], E); np.add.at(div, T['head'], -E)
    return div

def main():
    which, L, neq, nmeas, sd = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]), int(sys.argv[4]), int(sys.argv[5])
    cx = void_complex() if which == 'void' else pyrochlore_complex()
    T = torus(cx, L)
    E = np.where(T['dv'][:, 0] > 0, 1, -1).astype(np.int64)        # an ice state (polarised along x: maximal flux)
    assert np.all(divergence(E, T) == 0)
    seed(sd)
    N0, N1 = T['N0'], T['N1']
    stamp = np.zeros(1, np.int64); order = np.zeros(N0, np.int64); path_n = np.zeros(N0 + 2, np.int64)
    path_l = np.zeros(N0 + 2, np.int64); mark = np.zeros(N0, np.int64)
    args = (T['tail'], T['head'], T['nl'], T['deg'])
    # node-pair correlation bookkeeping: for each node, all pairs of incident links, signed outward
    sgn_out = np.zeros((N0, T['nl'].shape[1]), np.int64)
    for nd in range(N0):
        for q in range(T['deg'][nd]):
            l = T['nl'][nd, q]; sgn_out[nd, q] = 1 if T['tail'][l] == nd else -1
    # q points for the pinch-point test: q = m . b / L, b = reciprocal primitive vectors
    B = 2 * np.pi * PRIM_INV.T
    qlist = []
    for m in [(1, 0, 0), (1, 1, 0), (2, 0, 0), (1, 1, 1), (2, 2, 0)]:
        qlist.append(np.array(m) @ B / L)
    phase = np.exp(-1j * (T['mid'] @ np.array(qlist).T))            # N1 x nq
    t0 = time.time()
    tot = loop_update_fixed(E, *args, N0 * neq, stamp, order, path_n, path_l, mark)
    nn, flip, cpair, SL, ST, lens = [], [], [], [], [], []
    pl, ps = T['plinks'], T['psign']
    for sweep in range(nmeas):
        ln = loop_update_fixed(E, *args, N0, stamp, order, path_n, path_l, mark)
        lens.append(ln / N0)
        M = E @ T['dv']
        n = M @ PRIM_INV / L
        nn.append(n)
        circ = (E[pl] * ps)
        flip.append(np.mean(np.all(circ == circ[:, :1], axis=1)))
        if sweep % 5 == 0:
            # pair correlation at each node type
            Es = E[T['nl'].clip(0)] * sgn_out
            for typ in range(cx.n0):
                idx = np.where(T['ntype'] == typ)[0]; z = T['deg'][idx[0]]
                x = Es[idx, :z].astype(float)
                cpair.append((typ, ((x.sum(1) ** 2 - z) / (z * (z - 1))).mean()))
            P = (E[:, None] * T['dv'])                                 # N1 x 3
            Pq = P.T @ phase                                           # 3 x nq
            for iq, q in enumerate(qlist):
                qh = q / np.linalg.norm(q)
                lon = abs(qh @ Pq[:, iq]) ** 2; tot2 = np.sum(abs(Pq[:, iq]) ** 2)
                SL.append((iq, lon / N1)); ST.append((iq, (tot2 - lon) / (2 * N1)))
    assert np.all(divergence(E, T) == 0)
    nn = np.array(nn)
    assert np.allclose(nn, np.round(nn), atol=1e-6), "winding numbers not integer"
    nn = np.round(nn)
    w2 = (nn ** 2).sum(1)
    # block errors
    def blockerr(x, nb=20):
        x = np.asarray(x); b = len(x) // nb
        bm = x[:b * nb].reshape(nb, b).mean(1); return x.mean(), bm.std(ddof=1) / np.sqrt(nb)
    w2m, w2e = blockerr(w2); fm, fe = blockerr(flip)
    print(f"{cx.name}  L = {L}  links {N1}  voids {N0}  equil {neq} + meas {nmeas} sweeps  ({time.time()-t0:.0f}s)")
    q1, q4 = w2[: len(w2) // 4].mean(), w2[3 * len(w2) // 4:].mean()
    print(f"  mean loop length per attempt {np.mean(lens):.2f};  <|n|^2> = {w2m:.3f} +- {w2e:.3f}  (first quarter {q1:.2f}, last quarter {q4:.2f}: equilibration check)")
    print(f"  <n.n>/L = {w2m/L:.4f} +- {w2e/L:.4f}      flippable plaquette fraction = {fm:.5f} +- {fe:.5f}")
    for typ in range(cx.n0):
        v = [c for (t, c) in cpair if t == typ]; z = T['deg'][np.where(T['ntype'] == typ)[0][0]]
        print(f"  link-pair correlation at {cx.node_type[typ]} (z = {z}): {np.mean(v):+.6f}   exact ice value {-1/(z-1):+.6f}")
    for iq, q in enumerate(qlist):
        sl = np.mean([s for (i, s) in SL if i == iq]); st = np.mean([s for (i, s) in ST if i == iq])
        print(f"  |q| = {np.linalg.norm(q):.4f}:  S_long = {sl:.5f}   S_trans = {st:.5f}   ratio {sl/st:.4f}")

if __name__ == "__main__":
    main()

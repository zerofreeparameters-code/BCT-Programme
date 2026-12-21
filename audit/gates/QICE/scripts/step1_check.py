"""Step 1 extras. (i) every two-hop process out of an ice state is either 'back again' or one four-window loop flip, amplitude (t_O^2+t_T^2)/J.
(ii) what changes if the O-void hopping is not the same for every pair of windows."""
import sys, numpy as np
sys.path.append('.'); import geom, step1_step2_ed as ed
T = geom.Torus('void', geom.conv(2)); E = np.array([1 if c == '+' else -1 for c in open('../init/void_c2_z.state').read().strip()]); n0 = (E > 0).astype(int); J, tO, tT = 1.0, 1.0, 0.6
at = [np.where((T.tail == v) | (T.head == v))[0] for v in range(T.N0)]; far = lambda l, v: T.head[l] if T.tail[l] == v else T.tail[l]
hops = [(a, b, v, tO if v % 3 == 0 else tT) for v in range(T.N0) for a in at[v] for b in at[v] if a != b]
loops = {frozenset(p): i for i, p in enumerate(T.pl)}; amp = {}; back = 0.0
for a, b, v, t in hops:
    if not (n0[a] and not n0[b]): continue
    n = n0.copy(); n[a], n[b] = 0, 1; m, p = far(a, v), far(b, v)                    # void m lost a boson, void p gained one
    for v2 in range(T.N0):
        for c in at[v2]:
            if n[c] and far(c, v2) == p:
                for d in at[v2]:
                    if not n[d] and d != c and far(d, v2) == m:
                        t2 = tO if v2 % 3 == 0 else tT; w = -t * t2 / (2 * J); ch = frozenset(x for x in (a, b, c, d) if (x in (a,)) != 0 or True); f = n.copy(); f[c], f[d] = 0, 1
                        diff = frozenset(np.where(f != n0)[0])
                        if not diff: back += w
                        else: amp[diff] = amp.get(diff, 0) + w
c = (E[T.pl] * T.ps > 0).sum(1); fl = {frozenset(T.pl[p]) for p in range(T.N2) if c[p] in (0, 4)}
print('distinct final states', len(amp), '; flippable loops', len(fl), '; the two sets are the same:', set(amp) == fl); print('loop amplitude: min', min(amp.values()), 'max', max(amp.values()), ' formula -(tO^2+tT^2)/J =', -(tO**2 + tT**2) / J)
T1 = geom.Torus('void', geom.conv(1)); st = ed.ice_states(T1); n = ed.bits(st, 32); fl = ed.flips(T1, st); nf = np.sum([f for f, _ in fl], axis=0)
dirs = np.rint(T1.dvec * 4 / geom.ic.Lc).astype(int); D = np.zeros(len(st))
for v in range(0, T1.N0, 3):
    L = np.where(T1.tail == v)[0]
    for a in L:
        for b in L:
            if a != b and np.sum(dirs[a] != dirs[b]) == 1: D -= (n[:, a] == 1) * (n[:, b] == 0) / (2 * J)      # windows sharing an edge only
A = np.stack([np.ones(len(st)), nf], 1); co, *_ = np.linalg.lstsq(A, D, rcond=None); r = D - A @ co
print(f'edge-sharing O hops only: diagonal energy ranges {D.min():.2f} to {D.max():.2f} t_O^2/J per 4 O voids (not constant); best fit V = {co[1]:+.3f} t_O^2/J per flippable loop, leftover rms {r.std():.3f} of {D.std():.3f}')

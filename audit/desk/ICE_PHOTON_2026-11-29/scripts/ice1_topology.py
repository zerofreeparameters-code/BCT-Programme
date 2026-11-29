#!/usr/bin/env python3
"""
ICE_PHOTON desk-check, part 1 — is the FCC void network a proper home for a lattice gauge field?
Counts, orientation consistency (d1 d0 = 0, d2 d1 = 0), exactness (no spurious zero modes) at generic k,
cohomology at k = 0, and the Pauling estimate of the ice-rule entropy.  Pyrochlore spin ice as the control.
"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
from math import comb, log
from ice_complex import void_complex, pyrochlore_complex

def rank(M, tol=1e-9):
    return int(np.sum(np.linalg.svd(M, compute_uv=False) > tol))

rng = np.random.default_rng(20261129)
for cx in (void_complex(), pyrochlore_complex()):
    print(f"=== {cx.name}")
    n3 = cx.n3 if cx.n3 is not None else '-'
    print(f"per primitive cell: nodes {cx.n0} {cx.node_type}, links {cx.n1}, plaquettes {cx.n2} (length {len(cx.plaqs[0])}), 3-cells {n3}")
    deg = {}
    for (t, R, h) in cx.links:
        deg[t] = deg.get(t, 0) + 1; deg[h] = deg.get(h, 0) + 1
    print("node degrees:", {cx.node_type[b]: d for b, d in sorted(deg.items())}, " link lengths:", sorted(set(np.round(np.linalg.norm(cx.dvec, axis=1), 6))))
    if cx.n3 is not None:
        print(f"Euler characteristic per cell n0 - n1 + n2 - n3 = {cx.n0 - cx.n1 + cx.n2 - cx.n3}  (3-torus requires 0)")
    worst10 = worst21 = 0.0
    ranks = []
    for _ in range(25):
        k = rng.normal(size=3) * 2.0
        D0, D1 = cx.d0(k), cx.d1(k)
        worst10 = max(worst10, abs(D1 @ D0).max())
        r = [rank(D0), rank(D1)]
        if cx.n3 is not None:
            D2 = cx.d2(k); worst21 = max(worst21, abs(D2 @ D1).max()); r.append(rank(D2))
        ranks.append(tuple(r))
    print(f"max |d1 d0| over 25 random k = {worst10:.1e}" + (f";  max |d2 d1| = {worst21:.1e}" if cx.n3 is not None else ""))
    print(f"ranks at generic k (d0, d1{', d2' if cx.n3 is not None else ''}): {sorted(set(ranks))}")
    r0, r1 = ranks[0][0], ranks[0][1]
    print(f"  exactness: dim ker d1 = {cx.n1 - r1} vs dim im d0 = {r0}  -> {'EXACT (no local zero-energy magnetic modes)' if cx.n1 - r1 == r0 else 'NOT exact'}")
    print(f"  physical (transverse) gauge components per cell = links - rank d0 = {cx.n1 - r0}: 2 photon polarisations + {cx.n1 - r0 - 2} optical branches")
    k0 = np.zeros(3)
    a0, a1 = rank(cx.d0(k0)), rank(cx.d1(k0))
    print(f"  at k = 0: rank d0 = {a0}, rank d1 = {a1};  H^1 = ker d1 / im d0 has dimension {cx.n1 - a1 - a0}  (3-torus: 3 = the three global flux sectors)")
    # Pauling estimate for the ice manifold: E_l = +-1, zero divergence at every node
    logW = cx.n1 * log(2)
    for b in range(cx.n0):
        z = deg[b]; logW += log(comb(z, z // 2) / 2 ** z)
    print(f"  Pauling ice entropy: S/cell = {logW:.5f} = ln({np.exp(logW):.5f});  S/link = {logW / cx.n1:.5f}"
          + ("   (spin ice: 0.5 ln 1.5 = %.5f per spin)" % (0.5 * log(1.5)) if cx.n1 == 4 else ""))
    print()
print("Reading: both complexes are proper (orientation-consistent, exact) gauge complexes.  The void network carries")
print("5 transverse gauge components per cell where the cubic Maxwell lattice carries 2: the photon plus 3 optical branches.")

#!/usr/bin/env python3
"""
ICE_PHOTON desk-check, part 4 — where the magnetic term comes from, and the speed problem.

Microscopic picture: hard-core bosons on the windows (n_w = 0/1, E_w = n_w - 1/2 oriented O -> T), a large charging
energy J per void, J * sum_v (N_v - z_v/2)^2, so every void holds exactly half its windows (the ice rule = each void
neutral), and hopping -t_v between two windows of the same void (t_O in octahedral voids, t_T in tetrahedral).
A single hop breaks the ice rule at two voids (cost 2J); a second hop around a 4-window loop restores it.
=> ring exchange on every 4-loop at SECOND order:  g = (t_O^2 + t_T^2) / J   (pyrochlore needs third order).
This script checks that by exact diagonalisation of the minimal cluster (one loop: 4 voids O,T,O,T, its 4 windows,
2 bosons, the other windows frozen), and then states the speed ratio it implies.
"""
import itertools
import numpy as np

def ring_splitting(tO, tT, J):
    # windows w0..w3 around the loop; voids v0(O): w3,w0  v1(T): w0,w1  v2(O): w1,w2  v3(T): w2,w3
    voids = [((3, 0), tO), ((0, 1), tT), ((1, 2), tO), ((2, 3), tT)]
    states = [s for s in itertools.combinations(range(4), 2)]
    idx = {s: i for i, s in enumerate(states)}
    H = np.zeros((6, 6))
    for s in states:
        occ = set(s)
        H[idx[s], idx[s]] = J * sum((len(occ & set(w)) - 1) ** 2 for (w, _) in voids)
        for (a, b), t in voids:
            for x, y in ((a, b), (b, a)):
                if x in occ and y not in occ:
                    new = tuple(sorted((occ - {x}) | {y}))
                    H[idx[new], idx[s]] += -t
    ev = np.linalg.eigvalsh(H)
    return ev[1] - ev[0]            # splitting of the two ice states = 2 g

print("Exact diagonalisation of one 4-window loop: splitting of the two ice states (= 2 g) vs 2 (tO^2 + tT^2)/J")
print("   t/J      tO/J    tT/J      2g (ED)        2(tO^2+tT^2)/J    ratio")
for r in (0.2, 0.1, 0.05, 0.02, 0.01):
    for (fo, ft) in ((1.0, 1.0), (1.0, 0.5)):
        tO, tT, J = r * fo, r * ft, 1.0
        ed = ring_splitting(tO, tT, J); pt = 2 * (tO**2 + tT**2) / J
        print(f"   {r:5.2f}    {tO:6.3f}  {tT:6.3f}    {ed:.6e}    {pt:.6e}      {ed/pt:.5f}")
print()
print("Speed problem (order of magnitude):")
print("  a charge (a void with one boson too many) moves at FIRST order:   v_charge ~ t a / hbar")
print("  the photon speed comes from the ring term at SECOND order:        c ~ g a / hbar = (t/J) t a / hbar  (times O(1), Part 3: c = (1/2) sqrt(UK) a)")
print("  so v_charge / c ~ J / t, which must be >> 1 for the ice rule (hard constraint) to hold at all.")
for JT in (5, 10, 30, 100):
    print(f"    J/t = {JT:4d}:  charges outrun the emergent light by a factor ~ {JT}")
print("  The emergent charges are faster than the emergent light: Cherenkov emission, no common light cone.")
print("  (Same in quantum spin ice, where spinons hop at first order in J_pm and the photon is third order.)")

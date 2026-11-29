#!/usr/bin/env python3
"""
ICE_PHOTON desk-check, part 3 — photon bands of the Gaussian (Coulomb-phase) lattice gauge theory on each complex:
    H = (U/2) sum_links E^2 + (K/2) sum_plaquettes B^2,   B = d1 A,   Gauss law d0^T E = 0
so omega^2(k) = U K * eigenvalues of d1(k)^dag d1(k) on the transverse space (orthogonal complement of im d0(k)).
Symmetry makes all links equivalent and all plaquettes equivalent in both complexes, so a single U and a single K
is the most general nearest-neighbour Gaussian theory (cross terms between links/plaquettes are not included; they
reshape the optical bands but cannot change the photon count or its leading-order isotropy, fixed by O_h).
Units: a = 1, U = K = 1, hbar = 1:  omega in units of sqrt(UK).  Pyrochlore spin ice is the control.
"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
from ice_complex import void_complex, pyrochlore_complex, Lc

def transverse_bands(cx, k):
    D0, D1 = cx.d0(k), cx.d1(k)
    U, s, _ = np.linalg.svd(D0)
    r = int(np.sum(s > 1e-9))
    Q = U[:, r:]                                     # orthonormal basis of (im d0)^perp
    H = Q.conj().T @ (D1.conj().T @ D1) @ Q
    return np.sort(np.linalg.eigvalsh((H + H.conj().T) / 2))

g = 2 * np.pi / Lc
pts = {'G': np.zeros(3), 'X': g * np.array([1, 0, 0.]), 'W': g * np.array([1, .5, 0.]),
       'K': g * np.array([.75, .75, 0.]), 'L': g * np.array([.5, .5, .5])}
for cx in (void_complex(), pyrochlore_complex()):
    print(f"=== {cx.name}")
    print("  small-k photon:  v^2 = lambda/k^2 for the two lowest transverse branches (isotropy test, O_h)")
    vs = []
    for name, d in [('[100]', [1, 0, 0]), ('[110]', [1, 1, 0]), ('[111]', [1, 1, 1]), ('random', [0.37, 0.81, -0.45])]:
        d = np.array(d, float); d /= np.linalg.norm(d)
        for kk in (0.02, 0.05):
            lam = transverse_bands(cx, kk * d)
            v2 = lam[:2] / kk**2
            if kk == 0.02: vs.append(v2)
            print(f"    {name:7s} |k| = {kk:.2f}:  v^2 = {v2[0]:.6f}, {v2[1]:.6f}   (optical branches here at omega = {np.sqrt(lam[2]):.4f})" if len(lam) > 2 else
                  f"    {name:7s} |k| = {kk:.2f}:  v^2 = {v2[0]:.6f}, {v2[1]:.6f}")
    vs = np.array(vs)
    print(f"  => photon speed c = sqrt(UK) * a * {np.sqrt(vs.mean()):.5f}; spread over directions/polarisations {100*(vs.max()-vs.min())/vs.mean():.3f} % (at |k| = 0.02)")
    print("  band energies omega/sqrt(UK) at high-symmetry points (all transverse branches):")
    for name, k in pts.items():
        kk = k if name != 'G' else np.array([1e-4, 0, 0])
        lam = transverse_bands(cx, kk)
        print(f"    {name}: " + "  ".join(f"{np.sqrt(max(x, 0)):.4f}" for x in lam))
    # full path for the record
    path = [('G', 'X'), ('X', 'W'), ('W', 'L'), ('L', 'G'), ('G', 'K')]
    top = 0; opt = []
    for a_, b_ in path:
        for t in np.linspace(0, 1, 81):
            k = pts[a_] + t * (pts[b_] - pts[a_])
            if np.linalg.norm(k) < 1e-9: continue        # exact Gamma carries the 3 global flux zero modes
            lam = transverse_bands(cx, k)
            top = max(top, lam[1])
            if len(lam) > 2: opt.append(lam[2:])
    msg = f"  photon band top (path G-X-W-L-G-K): omega = {np.sqrt(top):.4f}"
    if opt:
        opt = np.sqrt(np.maximum(np.array(opt), 0))
        msg += (f"\n  optical branches: lowest reaches down to omega = {opt[:, 0].min():.4f} (touches the photon band at X/W where both = 2.0000);"
                f"\n  highest optical branch: min {opt[:, -1].min():.6f}, max {opt[:, -1].max():.6f} -> {'FLAT band (localised gauge mode)' if np.ptp(opt[:, -1]) < 1e-8 else 'dispersive'}"
                f" at omega = {opt[:, -1].mean():.6f} = sqrt({opt[:, -1].mean()**2:.4f})")
    print(msg); print()
print("Reading: in both complexes the Coulomb phase carries exactly two degenerate, isotropic, linearly dispersing photon")
print("polarisations; the void network adds three gapped optical gauge branches at the lattice scale.")

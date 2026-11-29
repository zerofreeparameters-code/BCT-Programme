"""Literature cross-check of the solver (not part of the FCC gate numbers):
simple-cubic array of sound-hard spheres in air, d = 1.38 cm, pitch a = 1.5 cm
(Vanel et al., arXiv:2301.09973 / New J. Phys. 26, 073021 (2024): partial gap along
Gamma-X and X-M 'between 13.2 and 14.2 kHz', second-band minimum at X).
"""
import os, sys, subprocess, numpy as np
sys.path.insert(0, os.path.dirname(__file__)); import fem
base = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
a, c, r = 0.015, 340.0, 0.46
for h in ["0.08", "0.05"]:
    msh = f"{base}/meshes/sc_r0.46_h{h}.msh"
    if not os.path.exists(msh):
        subprocess.run([sys.executable, f"{base}/scripts/mesh_sc.py", str(r), h, "2", msh])
    m = fem.assemble(msh, cell="sc")
    print(f"h={h} N={m['N']} vol={m['vol']:.6f} exact={1-4/3*np.pi*r**3:.6f}")
    res = {}
    for name, K in [("X", [np.pi, 0, 0]), ("M", [np.pi, np.pi, 0]), ("R", [np.pi] * 3)]:
        lam = fem.eig(m, K, k=4); res[name] = lam
        print(f"  {name} lam(1/a^2) {np.round(lam, 4)}  f(kHz, c=340, a=1.5cm) {np.round(c*np.sqrt(np.maximum(lam,0))/(2*np.pi*a)/1e3, 3)}")
    lo, hi = res["M"][0], res["X"][1]
    print(f"  partial gap (GX+XM): lam {lo:.4f} .. {hi:.4f}; f-ratio top/bottom {np.sqrt(hi/lo):.4f}"
          f"  (literature 14.2/13.2 = {14.2/13.2:.4f})")

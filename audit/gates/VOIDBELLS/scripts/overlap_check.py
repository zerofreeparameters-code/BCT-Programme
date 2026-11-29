"""Independent cross-check of the touching limit by a DIFFERENT regularisation, cell and mesh:
primitive rhombohedral cell, spheres enlarged to R' = (1+eps)/2 (slight overlap), eps -> 0.
Asymptotics: uniform sphere growth -> O(eps) (Hadamard); the contact now a circle of radius
~ sqrt(2 eps) R  ->  O(eps^{sqrt 2}) from the m=1 film term (rc^{2 sqrt2} with rc^2 ~ eps).
Fit lam(eps) = lam* + c1 eps + c2 eps^{sqrt2} + c3 eps^2 on eps = 0.02,0.01,0.005,0.0025.
"""
import os, sys, json, numpy as np
sys.path.insert(0, os.path.dirname(__file__)); import fem
base = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
b = 2 * np.pi / np.sqrt(2)
pts = {"G": [0, 0, 0], "X": [b, 0, 0], "L": [b / 2] * 3, "W": [b, b / 2, 0]}
eps = ["0.02", "0.01", "0.005", "0.0025"]
res = {}
for e in eps:
    m = fem.assemble(f"{base}/meshes/prim_eps{e}.msh", cell="prim")
    res[e] = {n: list(map(float, fem.eig(m, K, k=7))) for n, K in pts.items()}
    res[e]["N"] = int(m["N"]); res[e]["vol"] = float(m["vol"])
    print(e, m["N"], {n: np.round(v[:6], 4).tolist() for n, v in res[e].items() if n in pts}, flush=True)
x = np.array([float(e) for e in eps])
def fit(y, cols, xx=None):
    xx = x[-len(y):] if xx is None else xx
    Mx = np.array([np.ones_like(xx)] + [xx ** p for p in cols]).T
    c, *_ = np.linalg.lstsq(Mx, y, rcond=None); return c[0]
out = {"raw": res, "star": {}}
for n, idx, lab in [("X", 0, "lam_ac(X)"), ("L", 0, "lam_ac(L)"), ("W", 0, "lam_ac(W)"), ("X", 1, "lam1(X)"),
                    ("G", 1, "lam1(G)"), ("G", 2, "lam2(G)"), ("G", 3, "triplet(G)")]:
    y = np.array([res[e][n][idx] for e in eps])
    a = fit(y, [1, np.sqrt(2), 2]); bb = fit(y[1:], [1, np.sqrt(2)], x[1:]); cc = fit(y, [1, np.sqrt(2)])
    out["star"][lab] = [float(a), float(max(abs(a - bb), abs(a - cc)))]
    print(f"{lab:12s} " + " ".join(f"{v:9.4f}" for v in y) + f"  -> {a:9.4f}  (alt {bb:9.4f}, {cc:9.4f})")
json.dump(out, open(f"{base}/out/overlap_check.json", "w"), indent=1)

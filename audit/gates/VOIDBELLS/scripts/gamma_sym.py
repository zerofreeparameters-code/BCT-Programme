"""Gate VOID_BELLS -- Gamma-point eigenvectors: degeneracy and O_h symmetry content.
Projects each Gamma eigenspace onto polynomial bases of O_h irreps (about the sphere centre,
which is the centre of the inversion-symmetric Wigner-Seitz cell):
   <f, u> = sum_e f(x_e)^T Me_e u(cd_e)   (element-wise, with true node coordinates)
Usage: python gamma_sym.py rc h beta nev
"""
import sys, os, json, numpy as np
sys.path.insert(0, os.path.dirname(__file__))
import fem
rc, h, beta = sys.argv[1:4]; nev = int(sys.argv[4])
base = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
m = fem.assemble(f"{base}/meshes/rd_rc{rc}_h{h}_b{beta}.msh", keep=True)
lam, V = fem.eig(m, [0, 0, 0], k=nev, vecs=True)
X, conn, cd, Me = m["X"], m["conn"], m["cd"], m["Me"]
x, y, z = X[:, 0], X[:, 1], X[:, 2]
irreps = {
    "A1g": [np.ones_like(x), x * x + y * y + z * z],
    "Eg": [x * x - y * y, 2 * z * z - x * x - y * y],
    "T1u": [x, y, z],
    "T2g": [x * y, y * z, z * x],
    "A2u": [x * y * z],
    "T2u": [x * (y * y - z * z), y * (z * z - x * x), z * (x * x - y * y)],
    "T1g": [y * z * (y * y - z * z), z * x * (z * z - x * x), x * y * (x * x - y * y)],
    "Eu": [x * y * z * (x * x - y * y), x * y * z * (2 * z * z - x * x - y * y)],
    "A2g": [(x * x - y * y) * (y * y - z * z) * (z * z - x * x)],
}
def ip(f, u):  # <f,u> over the cell
    return np.einsum('ea,eab,eb->', f[conn], Me, u[cd])
# group near-degenerate levels
groups = []; i = 0
while i < len(lam):
    j = i + 1
    while j < len(lam) and abs(lam[j] - lam[i]) < 1e-3 * max(1, abs(lam[i])):
        j += 1
    groups.append(list(range(i, j))); i = j
out = []
for g in groups:
    Ug = V[:, g]
    nrm = np.sqrt(np.real(np.einsum('ia,ia->a', Ug.conj(), m["M"] @ Ug)))
    Ug = Ug / nrm
    row = {"lam": [float(lam[k]) for k in g], "deg": len(g), "spread": float(lam[g[-1]] - lam[g[0]])}
    for name, fs in irreps.items():
        # weight: sum over basis fns of |<f,u>|^2 / <f,f>, summed over the eigenspace
        wsum = 0.0
        for f in fs:
            ff = np.real(ip(f, f.astype(complex) * 0 + f)) if False else np.einsum('ea,eab,eb->', f[conn], Me, f[conn])
            for k in range(len(g)):
                wsum += abs(ip(f, Ug[:, k])) ** 2 / ff
        row[name] = float(wsum)
    out.append(row)
    best = max(irreps, key=lambda n: row[n])
    print(f"lam {np.round(row['lam'],5)} deg {row['deg']} spread {row['spread']:.2e}  best {best}  ",
          " ".join(f"{n}:{row[n]:.2e}" for n in irreps), flush=True)
json.dump(out, open(f"{base}/out/gamma_sym_rc{rc}_h{h}_b{beta}.json", "w"), indent=1)

# --- where the Gamma modes live: |u|^2 weight in octahedral vs tetrahedral hole regions
s_ = np.sqrt(2) / 2; t_ = np.sqrt(2) / 4
sites = [np.array(v) * s_ for v in [(1,0,0),(-1,0,0),(0,1,0),(0,-1,0),(0,0,1),(0,0,-1)]]
sites += [t_ * np.array([i, j, k]) for i in (1, -1) for j in (1, -1) for k in (1, -1)]
sites = np.array(sites); isoct = np.r_[np.ones(6, bool), np.zeros(8, bool)]
cen = X[conn[:, :4]].mean(axis=1)
near = np.argmin(((cen[:, None, :] - sites[None]) ** 2).sum(-1), axis=1)
ev = np.einsum('eab->e', Me)                    # element volumes
voct = ev[isoct[near]].sum() / ev.sum()
print(f"volume fraction of octahedral-hole region: {voct:.4f}  (tetrahedral: {1-voct:.4f})")
rows = []
for g in groups:
    w_oct = 0.0; w_all = 0.0
    for k in g:
        u = V[:, k][cd]
        we = np.real(np.einsum('ea,eab,eb->e', u.conj(), Me, u))
        w_oct += we[isoct[near]].sum(); w_all += we.sum()
    rows.append((float(lam[g[0]]), len(g), w_oct / w_all))
    print(f"lam {lam[g[0]]:9.4f} deg {len(g)}  |u|^2 fraction in oct-hole region {w_oct/w_all:.3f}"
          f"  (enhancement over volume share {w_oct/w_all/voct:.2f})")
json.dump(rows, open(f"{base}/out/gamma_loc_rc{rc}_h{h}_b{beta}.json", "w"))

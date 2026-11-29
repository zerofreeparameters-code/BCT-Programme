#!/usr/bin/env python3
"""Independent cross-check (written separately from vb_pw.py): K-centred plane-wave set
{G : |K+G| <= Gmax}, plain generalised Ritz problem A x = lam B x with B-truncation, no
K-affine reduction, no Shirley basis.  Evaluated at X, L and W."""
import numpy as np, scipy.linalg as sl, sys, json
ac = np.sqrt(2); u = 2*np.pi/ac; V = ac**3/4; R = 0.5; f = (4*np.pi/3)*R**3/V
def chif(Q):
    x = np.linalg.norm(Q, axis=-1)*R
    out = np.where(x > 1e-12, -f*3*(np.sin(x) - x*np.cos(x))/np.maximum(x, 1e-12)**3, 1 - f)
    return out
def run(Kfrac, Gmax, tau=1e-10):
    K = np.array(Kfrac)*u
    n = int(Gmax/u) + 3; r = np.arange(-n, n+1)
    h, k, l = np.meshgrid(r, r, r, indexing='ij')
    m = ((h-k) % 2 == 0) & ((k-l) % 2 == 0)
    G = np.stack([h[m], k[m], l[m]], 1)*u
    G = G[np.linalg.norm(K + G, axis=1) <= Gmax]
    B = chif(G[:, None, :] - G[None, :, :])
    P = K + G
    A = (P @ P.T)*B
    b, Q = sl.eigh(B)
    keep = b > tau
    Wm = Q[:, keep]/np.sqrt(b[keep])
    C = Wm.T @ A @ Wm
    lam = sl.eigh(0.5*(C + C.T), eigvals_only=True, subset_by_index=[0, 5])
    return len(G), lam
out = {}
for nm, kf in [('X', (1, 0, 0)), ('L', (.5, .5, .5)), ('W', (1, .5, 0))]:
    N, lam = run(kf, float(sys.argv[1]))
    out[nm] = dict(N=N, lam=lam.tolist()); print(nm, N, np.round(lam, 5), flush=True)
json.dump(out, open(sys.argv[2], 'w'), indent=1)

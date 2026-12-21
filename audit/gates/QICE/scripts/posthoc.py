"""POST HOC, NOT USED FOR THE VERDICT: what the mu = 0 control looks like if the 128-link cluster is left out of T1."""
import sys, numpy as np
from scipy.stats import chi2
sys.path.append('.'); import tests as t
for ms in ((2, 3, 4, 5), (3, 4, 5), (4, 5)):
    pts = []; 
    for m in ms:
        e0 = t.energies('dia', f'c{m}', '000', '0')
        for W in t.SMALL: e = t.energies('dia', f'c{m}', W, '0'); pts.append((m, W, e[0] - e0[0], e[1], e0[1]))
    f = np.array([p[0] / t.W2[p[1]] for p in pts]); y = np.array([p[2] for p in pts]) * f; n = len(y)
    C = np.array([[(pts[i][3] ** 2 if i == j else 0) + (pts[i][4] ** 2 if pts[i][0] == pts[j][0] else 0) for j in range(n)] for i in range(n)]) * np.outer(f, f)
    for fl in (0.0, 0.03):
        k = 0.21
        for _ in range(20): Ci = np.linalg.inv(C + np.eye(n) * (fl * k) ** 2); k = np.sum(Ci @ y) / np.sum(Ci)
        c = (y - k) @ Ci @ (y - k); print(f'sizes {ms} floor {fl:.2f}: kappa {k:.4f}({1/np.sqrt(Ci.sum()):.4f}) chi2/dof {c:.1f}/{n-1} p {chi2.sf(c, n-1):.3g}')
    if len(ms) > 2:
        for W in t.SMALL:
            q = [p for p in pts if p[1] == W]; x = np.log([p[0] for p in q]); d = np.array([p[2] for p in q]); s = np.array([np.hypot(p[3], p[4]) for p in q]) / d
            b, Cb, _ = t.wls(np.stack([np.ones(len(x)), -x], 1), np.log(d), s); print(f'    W={W}: power p = {b[1]:.3f}({np.sqrt(Cb[1,1]):.3f})')
print('order-parameter items at mu = 0, straight line in 1/volume through m = 3, 4, 5')
O = [t.orders('dia', f'c{m}', '000', '0') for m in (3, 4, 5)]; x = np.array([1 / m ** 3 for m in (3, 4, 5)])
for k in 'ABC':
    y, s = np.array([o[k][0] for o in O]), np.array([o[k][1] for o in O]); b, Cb, c2 = t.wls(np.stack([np.ones(3), x], 1), y, s); print(f'   {k}: {b[0]:+.6f}({np.sqrt(Cb[0,0]*max(1,c2)):.6f})  value at m=5 {y[-1]:.6f}')

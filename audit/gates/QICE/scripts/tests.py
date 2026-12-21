"""scores T1, T2, T3 exactly as fixed in ANALYSIS_PLAN.md.   usage: tests.py dia|void [mu ...]"""
import sys, os, json
import numpy as np
from scipy.stats import chi2
sys.path.append('.'); import geom, ana; np.seterr(all="ignore")
R = '../runs/'; EQ, DT, GL = 600, 0.05, 60
CONVM = (2, 3, 4, 5); SMALL = ['200', '220', '222', '400']; W2 = {'200': 4, '220': 8, '222': 12, '400': 16}
np.set_printoptions(precision=4, suppress=True, linewidth=160)

_T = {}
def torus(name, cl):
    if (name, cl) not in _T:
        if cl[0] == 'c': M = geom.conv(int(cl[1:]))
        elif cl.startswith('sq'): n, h = int(cl[2]), int(cl[3]); M = np.array([[-h, h, h], [2 * n, -n, n], [n, 2 * n, -2 * n]])
        _T[name, cl] = geom.Torus(name, M)
    return _T[name, cl]

def energies(name, cl, W, mu):
    """returns (E0, sigma, dict of the separate runs)"""
    out = {}
    for k in 'ABQ':
        fn = f'{R}{name}_{cl}_w{W}_mu{mu}_{k}'
        if os.path.exists(fn + '.E'):
            d = ana.load(fn)
            if len(d) > EQ + 400: out[k] = ana.energy(d, EQ, DT, (GL,), nb=40)[GL]
    if not all(k in out for k in 'ABQ'): return (np.nan, np.nan, out)
    a, b, q = out['A'], out['B'], out['Q']; E = (4 * (a[0] + b[0]) / 2 - q[0]) / 3
    return E, np.sqrt((4 / 6) ** 2 * (a[1] ** 2 + b[1] ** 2) + q[1] ** 2 / 9), out

def wls(X, y, s):
    A = X / s[:, None]; C = np.linalg.inv(A.T @ A); b = C @ (A.T @ (y / s)); c2 = float(np.sum(((y - X @ b) / s) ** 2)); return b, C, c2

def T1(name, mu, order=()):
    """order = clusters carrying the ordered-flux sector 'S'"""
    print(f'  T1  mu = {mu}'); E = {}; pairs = []
    for m in CONVM:
        for W in ['000'] + SMALL:
            e = energies(name, f'c{m}', W, mu); E[m, W] = e
            if 'A' in e[2] and 'B' in e[2]: pairs.append(((e[2]['A'][0] - e[2]['B'][0]) / np.hypot(e[2]['A'][1], e[2]['B'][1]), f'c{m} w{W}'))
    dS = {}
    for cl in order:
        e0, eS = energies(name, cl, '000', mu), energies(name, cl, 'S', mu); dS[cl] = (eS[0] - e0[0], np.hypot(eS[1], e0[1]))
        for e, W in ((e0, '000'), (eS, 'S')):
            if 'A' in e[2] and 'B' in e[2] and not (cl[0] == 'c' and W == '000'): pairs.append(((e[2]['A'][0] - e[2]['B'][0]) / np.hypot(e[2]['A'][1], e[2]['B'][1]), f'{cl} w{W}'))
    pts, y, idx = [], [], []
    for m in CONVM:
        e0 = E[m, '000']; print(f'     m={m}  E0(0) = {e0[0]:.4f}({e0[1]:.4f})', end='')
        for W in SMALL:
            e = E[m, W]; d = e[0] - e0[0]; s = np.hypot(e[1], e0[1]); print(f'   dE({W}) = {d:+.4f}({s:.4f}) y={d*m/W2[W]:+.4f}({s*m/W2[W]:.4f})', end=''); pts.append((m, W, d, s, e[1], e0[1]))
        print()
    for cl, (d, s) in dS.items(): print(f'     ordered-flux sector, {cl}: dE = {d:+.4f}({s:.4f})')
    res = dict(pts=pts, dS=dS)
    if any(np.isnan(p[2]) for p in pts): print('     (not complete yet)'); return None
    f = np.array([p[0] / W2[p[1]] for p in pts]); y = np.array([p[2] for p in pts]) * f; n = len(y)
    C = np.array([[(pts[i][4] ** 2 if i == j else 0) + (pts[i][5] ** 2 if pts[i][0] == pts[j][0] else 0) for j in range(n)] for i in range(n)]) * np.outer(f, f)
    def gls(C): Ci = np.linalg.inv(C); k = np.sum(Ci @ y) / np.sum(Ci); return k, 1 / np.sqrt(np.sum(Ci)), float((y - k) @ Ci @ (y - k))
    k0, s0, c0 = gls(C); k1 = k0
    for _ in range(20): k1, s1, c1 = gls(C + np.eye(n) * (0.03 * k1) ** 2)
    p0, p1 = chi2.sf(c0, n - 1), chi2.sf(c1, n - 1)
    print(f'     constant fit: with 3 % floor kappa = {k1:.4f}({s1:.4f}) chi2/dof {c1:.1f}/{n-1} p = {p1:.3g};   statistical errors only kappa = {k0:.4f}({s0:.4f}) chi2 {c0:.1f} p = {p0:.3g}')
    okp = True; P = {}; up = 0
    for W in SMALL:
        q = [p for p in pts if p[1] == W]
        if min(p[2] for p in q) <= 0: okp = False; P[W] = (np.nan, np.nan); print(f'     power for W={W}: undefined (a gap is not positive)'); continue
        x = np.log([p[0] for p in q]); ly = np.log([p[2] for p in q]); s = np.array([p[3] / p[2] for p in q]); b, Cb, c = wls(np.stack([np.ones(4), -x], 1), ly, s)
        P[W] = (b[1], np.sqrt(Cb[1, 1])); good = abs(b[1] - 1) < 0.3 and b[1] > 3 * P[W][1]; okp &= good; print(f'     power for W={W}: p = {b[1]:.3f}({P[W][1]:.3f}) {"ok" if good else "OUT"}')
    for W in SMALL:
        a, b = [p for p in pts if p[1] == W][-2:]; ya, sa, yb, sb = a[2] * a[0] / W2[W], a[3] * a[0] / W2[W], b[2] * b[0] / W2[W], b[3] * b[0] / W2[W]; up += (yb - ya) > 3 * np.hypot(sa, sb)
    pos = all(p[2] > 0 for p in pts) and all(d > 0 for d, s in dS.values())
    big = [dS[c] for c in list(order)[-2:]]; negS = len(big) == 2 and all(d < -3 * s for d, s in big)
    negW = any(all(p[2] < -3 * p[3] for p in pts if p[1] == W and p[0] in CONVM[-2:]) for W in SMALL)
    conf = up >= 3 and all(v[0] < 0.7 - 3 * v[1] for v in P.values() if v[0] == v[0]) and len([v for v in P.values() if v[0] == v[0]]) > 0
    z = np.array([p[0] for p in pairs]); ps = chi2.sf(np.sum(z ** 2), len(z)); agree = np.max(np.abs(z)) < 4 and ps > 1e-3
    print(f'     starts A vs B: {len(z)} pairs, largest {pairs[int(np.argmax(np.abs(z)))]}, chi2 p = {ps:.3g} -> {"agree" if agree else "DISAGREE"}')
    res.update(PASS=bool(pos and p1 > 0.01 and okp), FAIL=bool(negS or negW or conf), agree=bool(agree), kappa=(k1, s1), p=(p1, p0), literal=bool(pos and p0 > 0.01 and okp), power=P)
    print(f'     T1 -> {"PASS" if res["PASS"] else ("FAIL (>3 sigma)" if res["FAIL"] else "neither")}   [all gaps positive: {pos}; literal, statistics-only: {"pass" if res["literal"] else "no pass"}]')
    return res

def fwd(name, cl, W, mu, kinds='AB', K=5, drop=2):
    """block-resolved forward-walked matrices, starts pooled: den[b,k], mF, SL, SF, keep"""
    T = torus(name, cl); D = []
    for k in kinds:
        fn = f'{R}{name}_{cl}_w{W}_mu{mu}_{k}'
        if os.path.exists(fn + '.S') and os.path.getsize(fn + '.S') > 0:
            den, mF, SL, SF, keep = ana.loadS(fn, T, K)
            if not np.all(np.isfinite(den)): print(f'     note: {name}_{cl}_w{W}_mu{mu}_{k} was still relaxing when its reference energy was frozen; its population weights overflowed, so its S(q) file is not used'); continue
            g = den[:, :1].mean() if den.size else 1; ok = den[:, -1] > 0
            D.append((den[ok] / g, mF[ok] / g, SL[ok] / g, SF[ok] / g))
    if not D: return None
    return T, [np.concatenate([d[i] for d in D]) for i in range(4)], keep

def jackmean(num, den):
    """mean and leave-one-block-out means"""
    N, d = num.sum(0), den.sum(0); return N / d, np.array([(N - num[b]) / (d - den[b]) for b in range(len(den))])
def jerr(J, axis=0): n = J.shape[0]; return np.sqrt((n - 1) / n * np.sum((J - J.mean(0)) ** 2, axis=0))

def orders(name, cl, W, mu, k=3):
    """A, B, C, D of the plan, each (value, sigma)"""
    r = fwd(name, cl, W, mu)
    if r is None or len(r[1][0]) < 6: return None
    T, (den, mF, SL, SF), keep = r; Nc = T.Nc; d = den[:, k]; i0 = keep.index(0) if isinstance(keep, list) else int(np.where(keep == 0)[0][0])
    nz = [i for i in range(len(keep)) if i != i0]; lam = lambda M: np.linalg.eigvalsh(M)[..., -1]; out = {}
    m, J = jackmean(SL[:, k], d); v = lam(m[nz]); q = nz[int(np.argmax(v))]; out['A'] = (v.max() / (Nc * T.N1), jerr(lam(J[:, q])) / (Nc * T.N1), T.qcart[keep[q]])
    out['D'] = (lam(m[i0]) / (Nc * T.N1), jerr(lam(J[:, i0])) / (Nc * T.N1), 0)
    m, J = jackmean(SF[:, k], d); v = lam(m[nz]); q = nz[int(np.argmax(v))]; out['B'] = (v.max() / (Nc * T.N2), jerr(lam(J[:, q])) / (Nc * T.N2), T.qcart[keep[q]])
    P = np.eye(T.n2) - 1 / T.n2; out['C'] = (lam(P @ m[i0] @ P) / (Nc * T.N2), jerr(lam(P @ J[:, i0] @ P)) / (Nc * T.N2), 0)
    return out

def T2(name, mu, sizes, W='000', tags='ABCD', quad=True):
    print(f'  T2  mu = {mu}, sector {W}, clusters {sizes}'); O = [(cl, orders(name, cl, W, mu)) for cl in sizes]
    if any(o is None for _, o in O): print('     (not complete yet)'); return None
    x = np.array([1 / torus(name, cl).vol for cl in sizes]); ok, bad = True, False; res = {}
    for t in tags:
        y = np.array([o[t][0] for _, o in O]); s = np.array([max(o[t][1], 1e-12) for _, o in O]); X = np.stack([np.ones(len(x)), x] + ([x * x] if quad else []), 1)
        b, C, c2 = wls(X, y, s); dof = len(x) - X.shape[1]; st = np.sqrt(C[0, 0]) * np.sqrt(max(1, c2 / dof if dof > 0 else 1))
        x4, x5 = x[-2], x[-1]; a2 = (y[-1] * x4 - y[-2] * x5) / (x4 - x5); s2 = np.hypot(s[-1] * x4, s[-2] * x5) / abs(x4 - x5); a0 = b[0]; sig = np.hypot(st, a0 - a2); sig2 = np.hypot(s2, a0 - a2)
        g = abs(a0) < 2 * sig; f = a2 > 3 * sig2; ok &= g; bad |= f; res[t] = (a0, sig, a2, sig2, y, s)
        print(f'     {t}: ' + '  '.join(f'{cl} {v:.5f}({e:.5f})' for cl, v, e in zip(sizes, y, s)) + f'   -> size-infinite {a0:+.5f}({sig:.5f}); two largest {a2:+.5f}({sig2:.5f})  {"to zero" if g else "NOT to zero"}{"  ORDERED >3 sigma" if f else ""}')
    q = O[-1][1]; print('     peak q at the largest size (in 2pi/cube edge): links', q['A'][2] * geom.ic.Lc / 2 / np.pi, ' loops', q['B'][2] * geom.ic.Lc / 2 / np.pi)
    print(f'     T2 -> {"PASS" if ok else ("FAIL (>3 sigma)" if bad else "neither")}'); return dict(PASS=bool(ok), FAIL=bool(bad), detail=res)

def ST(name, cl, mu, W='000', kinds='AB'):
    """star-averaged transverse structure factor at small q for every forward time: list of (|q|, label, mean[K], blocks jack[K])"""
    r = fwd(name, cl, W, mu, kinds)
    if r is None or len(r[1][0]) < 6: return None
    T, (den, mF, SL, SF), keep = r; Lc = geom.ic.Lc; dh = T.dvec[:T.n1] / np.linalg.norm(T.dvec[0]); shells = {}
    for i, k in enumerate(keep):
        q0 = T.qcart[k]                                                     # fold into the first zone: shortest representative
        G = [2 * np.pi * (geom.ic.PRIM_INV @ np.array(n)) for n in np.ndindex(5, 5, 5)]; G0 = 2 * np.pi * (geom.ic.PRIM_INV @ np.array([2, 2, 2]))
        c = np.array([q0 + g - G0 for g in G]); L = np.linalg.norm(c, axis=1); q = c[np.argmin(L)]; qn = L.min()
        if qn < 1e-9 or qn > 2.0: continue
        # cell phase uses exp(-i q0.R) which equals exp(-i q.R); add the sublattice phase exp(-i q.r_j)
        ph = np.exp(-1j * T.lpos @ q); Q = np.eye(3) - np.outer(q, q) / qn ** 2; V = (dh * ph[:, None]) @ Q                 # n1 x 3
        M = np.real(np.einsum('ax,tkab,bx->tk', V, SL[:, :, i], V.conj())) / (2 * T.N1)
        lab = tuple(sorted(np.abs(np.rint(q * Lc / 2 / np.pi * torus_m(cl)).astype(int)), reverse=True)); shells.setdefault((round(qn, 6), lab), []).append(M)
    out = []
    for (qn, lab), L in sorted(shells.items()):
        m, J = jackmean(np.mean(L, axis=0), den); out.append((qn, lab, m, J))
    return out
def torus_m(cl): return int(cl[1:]) if cl[0] == 'c' else 1

def T3(name, mu, k=3, kchk=2, kinds='AB'):
    print(f'  T3  mu = {mu}'); pts = []; conv = []
    for m in (3, 4, 5):
        s = ST(name, f'c{m}', mu, kinds=kinds)
        if s is None: print('     (not complete yet)'); return None
        for qn, lab, mean, J in s:
            e = jerr(J); d = J[:, k] - J[:, kchk]; ed = jerr(d[:, None])[0]; conv.append((mean[k] - mean[kchk]) / ed if ed > 0 else 0.0)
            pts.append((qn, mean[k], e[k], m, lab)); print(f'     m={m} q={lab} |q|a={qn:.3f}  S_T by forward time: ' + ' '.join(f'{a:.4f}({b:.4f})' for a, b in zip(mean, e)))
    q, y, s = (np.array([p[i] for p in pts], float) for i in range(3)); r = {}
    for nm, pw in (('q^3', 3), ('q^2', 2)):
        b, C, c2 = wls(np.stack([np.ones(len(q)), q, q ** pw], 1), y, s); sc = np.sqrt(max(1, c2 / (len(q) - 3))); r[nm] = (b, np.sqrt(np.diag(C)) * sc, c2)
        print(f'     fit A + Bq + C{nm}: A = {b[0]:+.4f}({r[nm][1][0]:.4f})  B = {b[1]:+.4f}({r[nm][1][1]:.4f})  C = {b[2]:+.4f}  chi2/dof {c2:.1f}/{len(q)-3}')
    A, sA = r['q^3'][0][0], np.hypot(r['q^3'][1][0], r['q^3'][0][0] - r['q^2'][0][0]); B, sB = r['q^3'][0][1], np.hypot(r['q^3'][1][1], r['q^3'][0][1] - r['q^2'][0][1])
    ok = abs(A) < 2 * sA and B > 3 * sB; cv = np.max(np.abs(conv)) if conv else 0
    print(f'     A = {A:+.4f}({sA:.4f}), B = {B:+.4f}({sB:.4f}); forward-time convergence 4/g vs 6/g: largest {cv:.1f} sigma {"ok" if cv < 3 else "NOT CONVERGED"}'); print(f'     T3 -> {"PASS" if ok else "no pass"}')
    return dict(PASS=bool(ok), A=(A, sA), B=(B, sB), pts=pts, conv=float(cv), constant=bool(A > 3 * sA))

if __name__ == '__main__':
    name = sys.argv[1]; V = {}
    if name == 'dia':
        for mu in (sys.argv[2:] or ['0', '-1']):
            print(f'==== spin-ice control, mu = {mu}'); t1 = T1('dia', mu, order=('sq23', 'sq35', 'c5')); t2 = T2('dia', mu, ['c2', 'c3', 'c4', 'c5'])
            tS = T2('dia', mu, ['sq23', 'sq35', 'c5'], W='S', tags='ABC', quad=False); t3 = T3('dia', mu)
            if None in (t1, t2, tS, t3): continue
            low = 'S' if t1['dS']['c5'][0] < 0 else '000'; tt = tS if low == 'S' else t2
            liq = t1['PASS'] and tt['PASS'] and t3['PASS'] and t1['agree']; notl = t1['FAIL'] or tt['FAIL']
            V[mu] = 'LIQUID' if liq and not notl else ('NOT LIQUID' if notl else 'UNDETERMINED'); print(f'  ==> mu = {mu}: lowest sector {low}; {V[mu]}\n')
        if len(sys.argv) == 2:
            print('==== RK point check, mu = 1'); r = T3('dia', '1', kinds='A')
            if r: print('     S_T goes to a constant:', r['constant'])
            if len(V) == 2: print('\nCONTROL', 'PASSED' if V['0'] == 'LIQUID' and V['-1'] == 'NOT LIQUID' else 'FAILED', V)

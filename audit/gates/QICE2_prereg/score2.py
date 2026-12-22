"""Gate QICE2 scoring.  The rules are those of the card, sections 5 and 6; this file is hashed with the card and must not be edited after the control starts.
usage: score2.py control | void MU | selftest"""
import os, sys
import numpy as np
from scipy.stats import chi2
sys.path.append('.'); np.seterr(all='ignore'); import geom, ana, ana2
R = '../runs/'; SMALL = ['200', '220', '222', '400']; W2 = {'200': 4, '220': 8, '222': 12, '400': 16}; MS = (3, 4, 5, 6); ALLOW = 0.05; FW = 3; FWCHK = 2
_T = {}
def torus(name, cl):
    if (name, cl) not in _T:
        if cl[0] == 'c': M = geom.conv(int(cl[1:]))
        else: n, h = int(cl[2]), int(cl[3]); M = np.array([[-h, h, h], [2 * n, -n, n], [n, 2 * n, -2 * n]])
        _T[name, cl] = geom.Torus(name, M)
    return _T[name, cl]
def wls(X, y, s): A = X / s[:, None]; C = np.linalg.inv(A.T @ A); b = C @ (A.T @ (y / s)); return b, C, float(np.sum(((y - X @ b) / s) ** 2))

# ---------------------------------------------------------------- energies (line engine)
def Epair(name, cl, W, mu, tag='E'):
    """starts A and B: mean, sigma, z of the difference, |difference|"""
    e = []
    for st in 'AB':
        fn = f'{R}{name}_{cl}_w{W}_mu{mu}_{tag}{st}'
        if not os.path.exists(fn + '.E'): return None
        d = ana2.loadE(fn); neq = max(2000, len(d) // 10)
        if len(d) < 2 * neq: return None
        e.append(ana2.energy(d, neq, nb=15)[3])                                   # estimator at the two ends of the line
    (a, sa), (b, sb) = e; w = np.array([sa ** -2, sb ** -2]); w /= w.sum(); return w @ [a, b], (sa ** -2 + sb ** -2) ** -.5, (a - b) / np.hypot(sa, sb), abs(a - b), min(a, b)

def linecheck(name, mu):
    """time line 16/g against 24/g at m = 4"""
    z = []
    for W in ('000', '400'):
        a, b = Epair(name, 'c4', W, mu), Epair(name, 'c4', W, mu, 'L')
        if a is None or b is None: print('     (line-length check not complete yet)'); return None
        z.append((a[0] - b[0]) / np.hypot(a[1], b[1]))
    ok = bool(max(map(abs, z)) < 4); print(f'     time line 16/g against 24/g at m = 4: {z[0]:+.1f}, {z[1]:+.1f} sigma {"ok" if ok else "DISAGREE"}'); return ok

def T1_from(E, dS, quiet=False):
    """E[m, W] = (value, sigma); dS = [(cluster, dE, sigma)] for the ordered-flux sector, smallest cluster first"""
    say = (lambda *a: None) if quiet else print; pts = [(m, W, E[m, W][0] - E[m, '000'][0], E[m, W][1], E[m, '000'][1]) for m in MS for W in SMALL]; n = len(pts)
    f = np.array([p[0] / W2[p[1]] for p in pts]); y = np.array([p[2] for p in pts]) * f; s = np.array([np.hypot(p[3], p[4]) for p in pts])
    for m in MS: say(f'     m={m}  E0(0) = {E[m,"000"][0]:.4f}({E[m,"000"][1]:.4f})  ' + '  '.join(f'dE({p[1]}) = {p[2]:+.4f}({np.hypot(p[3],p[4]):.4f}) y={p[2]*m/W2[p[1]]:+.4f}' for p in pts if p[0] == m))
    for c, d, e in dS: say(f'     ordered-flux sector, {c}: dE = {d:+.4f}({e:.4f})')
    C = np.array([[(pts[i][3] ** 2 if i == j else 0) + (pts[i][4] ** 2 if pts[i][0] == pts[j][0] else 0) for j in range(n)] for i in range(n)]) * np.outer(f, f)
    def gls(C): Ci = np.linalg.inv(C); k = np.sum(Ci @ y) / np.sum(Ci); return k, np.sum(Ci) ** -.5, float((y - k) @ Ci @ (y - k))
    k0, _, c0 = gls(C); k = k0
    for _ in range(30): Cf = C + np.eye(n) * (ALLOW * k) ** 2; k, sk, c1 = gls(Cf)
    pv, pv0 = chi2.sf(c1, n - 1), chi2.sf(c0, n - 1)
    # joint power law  y = kappa * m^(1-p), fitted on y itself so that small or negative gaps are allowed
    p, K = 1.0, k; ms = np.array([q[0] for q in pts], float); Ci = np.linalg.inv(Cf); best = None
    for p0 in np.arange(-2, 4.001, 0.01): g = (ms / 4.5) ** (1 - p0); a = (g @ Ci @ y) / (g @ Ci @ g); r = y - a * g; c = r @ Ci @ r; best = (c, p0, a) if best is None or c < best[0] else best
    c2, p, a = best; g = a * (ms / 4.5) ** (1 - p); Jm = np.stack([g / a, -g * np.log(ms / 4.5)], 1); cov = np.linalg.inv(Jm.T @ Ci @ Jm); sp = float(np.sqrt(cov[1, 1])); sharp = a > 3 * np.sqrt(cov[0, 0])
    say(f'     constant fit with {ALLOW:.0%} allowance: kappa = {k:.4f}({sk:.4f}), chi2/dof {c1:.1f}/{n-1}, p-value {pv:.3g};  statistical errors only: p-value {pv0:.3g}')
    say(f'     joint power law dE ~ W^2 m^-p: p = {p:.2f}({sp:.2f})')
    a_ok = all(q[2] > -2 * e for q, e in zip(pts, s)) and all(d > 3 * e for _, d, e in dS); b_ok = pv > 0.01 and k > 3 * sk; c_ok = abs(p - 1) < 0.3 and p > 3 * sp and sp <= 0.15 and sharp
    big = dS[-2:]; negS = len(big) == 2 and all(d < -3 * e for _, d, e in big); negW = any(all(q[2] < -3 * e for q, e in zip(pts, s) if q[1] == W and q[0] in MS[-2:]) for W in SMALL); conf = sharp and p + 3 * sp < 0.3
    say(f'     (a) no negative gap: {a_ok}   (b) one constant: {b_ok}   (c) power 1: {c_ok}   |  flux order: {negS or negW}   confinement: {conf}')
    PASS, FAIL = bool(a_ok and b_ok and c_ok), bool(negS or negW or conf); say(f'     T1 -> {"PASS" if PASS else ("FAIL" if FAIL else "neither")}'); return dict(PASS=PASS and not FAIL, FAIL=FAIL, kappa=(k, sk), p=(p, sp), pv=pv, pv0=pv0)

def T1(name, mu, order):
    print(f'  T1  mu = {mu}'); E = {}; z = []; ok = True
    for m in MS:
        for W in ['000'] + SMALL:
            e = Epair(name, f'c{m}', W, mu)
            if e is None: ok = False; continue
            E[m, W] = (e[0], e[1]); z.append((abs(e[2]), f'c{m} w{W}'))
    dS = []
    for cl in order:
        a, b = Epair(name, cl, '000', mu), Epair(name, cl, 'S', mu)
        if a is None or b is None: ok = False; continue
        dS.append((cl, b[0] - a[0], float(np.sqrt(a[1] ** 2 + b[1] ** 2)))); z += [(abs(x[2]), f'{cl} {t}') for x, t in ((a, 'w000'), (b, 'wS'))]
    if not ok: print('     (not complete yet)'); return None
    zz = np.array([x[0] for x in z]); pz = chi2.sf(np.sum(zz ** 2), len(zz)); agree = bool(zz.max() < 4 and pz > 1e-3); r = T1_from(E, dS)
    print(f'     starts A vs B: {len(z)} pairs, largest {max(z)[0]:.1f} sigma at {max(z)[1]}, chi2 p-value {pz:.3g} -> {"agree" if agree else "DISAGREE"}'); L = linecheck(name, mu); r['agree'] = agree and bool(L); return r if L is not None else None
def fluxorder(name, mu, order):
    """mu far below: only asks whether the flux-carrying pattern lies below zero flux; a projected energy can only lie above the true one, so the
    lower start is used, and the zero-flux A-B difference counts as error"""
    print(f'  T1  mu = {mu} (ordered-flux sector only)'); D = []
    for cl in order:
        a, b = Epair(name, cl, '000', mu), Epair(name, cl, 'S', mu)
        if a is None or b is None: print('     (not complete yet)'); return None
        e = float(np.sqrt(a[1] ** 2 + b[1] ** 2 + a[3] ** 2)); d = b[4] - a[4]; D.append((d, e)); print(f'     {cl}: dE = {d:+.3f}({e:.3f}) (error includes the zero-flux difference between starts, {a[3]:.3f})')
    F = all(d < -3 * e for d, e in D[-2:]); print(f'     T1 -> {"FAIL" if F else "neither"}'); return dict(PASS=False, FAIL=F, agree=True)

# ---------------------------------------------------------------- correlations (walker engine)
def fwd(name, cl, W, mu, tags=('SA', 'SB'), K=5):
    T = torus(name, cl); D = []; keep = None
    for k in tags:
        fn = f'{R}{name}_{cl}_w{W}_mu{mu}_{k}'
        if not os.path.exists(fn + '.S') or os.path.getsize(fn + '.S') == 0: continue
        den, mF, SL, SF, keep = ana.loadS(fn, T, K); ok = den[:, -1] > 0
        if not np.all(np.isfinite(den)) or ok.sum() < 3: print(f'     note: {os.path.basename(fn)} not usable (weights overflowed or too short)'); continue
        g = den[ok][:, :1].mean(); D.append((den[ok] / g, mF[ok] / g, SL[ok] / g, SF[ok] / g))
    return (T, [np.concatenate([d[i] for d in D]) for i in range(4)], list(keep)) if D else None
def jackmean(num, den): N, d = num.sum(0), den.sum(0); return N / d, np.array([(N - num[b]) / (d - den[b]) for b in range(len(den))])
def jerr(J): n = J.shape[0]; return np.sqrt((n - 1) / n * np.sum((J - J.mean(0)) ** 2, axis=0))
def orders(name, cl, W, mu, k=FW, tags=('SA', 'SB'), nmin=6):
    r = fwd(name, cl, W, mu, tags)
    if r is None or len(r[1][0]) < nmin: return None
    T, (den, mF, SL, SF), keep = r; Nc = T.Nc; d = den[:, k]; i0 = keep.index(0); nz = [i for i in range(len(keep)) if i != i0]; lam = lambda M: np.linalg.eigvalsh(M)[..., -1]; o = {}
    m, J = jackmean(SL[:, k], d); v = lam(m[nz]); q = nz[int(np.argmax(v))]; o['A'] = (v.max() / (Nc * T.N1), jerr(lam(J[:, q])) / (Nc * T.N1)); o['D'] = (lam(m[i0]) / (Nc * T.N1), jerr(lam(J[:, i0])) / (Nc * T.N1)); o['q'] = T.qcart[keep[q]] * geom.ic.Lc / 2 / np.pi
    m, J = jackmean(SF[:, k], d); v = lam(m[nz]); q = nz[int(np.argmax(v))]; o['B'] = (v.max() / (Nc * T.N2), jerr(lam(J[:, q])) / (Nc * T.N2)); P = np.eye(T.n2) - 1 / T.n2; o['C'] = (lam(P @ m[i0] @ P) / (Nc * T.N2), jerr(lam(P @ J[:, i0] @ P)) / (Nc * T.N2)); return o
def T2_from(sizes, vol, tab, quiet=False):
    """tab[tag] = (values, sigmas).  Straight line in 1/volume through the three largest clusters; a0 = infinite-size value."""
    say = (lambda *a: None) if quiet else print; ok, bad = True, False
    for t, (y, s) in tab.items():
        y, s = np.array(y, float), np.maximum(np.array(s, float), 1e-12)
        if y.max() < 1e-9: say(f'     {t}: zero on this graph'); continue
        b, C, c2 = wls(np.stack([np.ones(3), 1 / np.array(vol[-3:], float)], 1), y[-3:], s[-3:]); e = np.sqrt(C[0, 0] * max(1, c2)); fr, fe = b[0] / y[-1], e / y[-1]
        g = b[0] < 2 * e or b[0] < 0.30 * y[-1]; f = b[0] > 3 * e and b[0] > 0.5 * y[-1]; ok &= bool(g and fe < 0.35); bad |= bool(f)
        say(f'     {t}: ' + '  '.join(f'{c} {v:.5f}({x:.5f})' for c, v, x in zip(sizes, y, s)) + f'  -> infinite size {b[0]:+.5f}({e:.5f}) = {fr:+.2f}({fe:.2f}) of the largest cluster: {"ORDER" if f else ("no order" if g and fe < 0.35 else "unclear")}')
    say(f'     T2 -> {"FAIL" if bad else ("PASS" if ok else "neither")}'); return dict(PASS=ok and not bad, FAIL=bad)
def T2(name, mu, sizes, W='000'):
    print(f'  T2  mu = {mu}, sector {W}'); O = [orders(name, c, W, mu) for c in sizes]
    if any(o is None for o in O): print('     (not complete yet)'); return None
    print('     strongest wave vector at the largest size (2pi/cube edge):', np.round(O[-1]['q'], 3)); R2 = T2_from(sizes, [torus(name, c).vol for c in sizes], {t: ([o[t][0] for o in O], [o[t][1] for o in O]) for t in ('ABCD' if W == '000' else 'ABC')})
    if W == '000':
        z = 0
        for c in sizes:
            a, b = orders(name, c, W, mu, tags=('SA',), nmin=3), orders(name, c, W, mu, tags=('SB',), nmin=3)
            z = max([z] + [abs(a[t][0] - b[t][0]) / np.hypot(a[t][1], b[t][1]) for t in 'ABC' if a[t][0] > 1e-9]) if a and b else 99
        print(f'     starts A vs B: largest {z:.1f} sigma {"ok" if z < 5 else "DISAGREE"}'); R2['PASS'] = R2['PASS'] and z < 5
    return R2
def ST(name, cl, mu, tags=('SA', 'SB')):
    r = fwd(name, cl, '000', mu, tags)
    if r is None or len(r[1][0]) < 6: return None
    T, (den, mF, SL, SF), keep = r; Lc = geom.ic.Lc; dh = T.dvec[:T.n1] / np.linalg.norm(T.dvec[0]); sh = {}; G = np.array([2 * np.pi * (geom.ic.PRIM_INV @ (np.array(n) - 2)) for n in np.ndindex(5, 5, 5)])
    for i, k in enumerate(keep):
        c = T.qcart[k] + G; L = np.linalg.norm(c, axis=1); q, qn = c[np.argmin(L)], L.min()
        if qn < 1e-9 or qn > 2.0: continue
        V = (dh * np.exp(-1j * T.lpos @ q)[:, None]) @ (np.eye(3) - np.outer(q, q) / qn ** 2); lab = tuple(sorted((int(x) for x in np.abs(np.rint(q * Lc / 2 / np.pi * int(cl[1:])))), reverse=True))
        sh.setdefault((round(qn, 6), lab), []).append(np.real(np.einsum('ax,tkab,bx->tk', V, SL[:, :, i], V.conj())) / (2 * T.N1))
    return [(qn, lab, *jackmean(np.mean(L, axis=0), den)) for (qn, lab), L in sorted(sh.items())]
def T3_from(q, y, s, quiet=False):
    say = (lambda *a: None) if quiet else print; r = {}
    for pw in (3, 2): b, C, c2 = wls(np.stack([np.ones(len(q)), q, q ** pw], 1), y, s); r[pw] = (b, np.sqrt(np.diag(C) * max(1, c2 / (len(q) - 3))))
    A, B = r[3][0][0], r[3][0][1]; sA, sB = np.hypot(r[3][1][0], A - r[2][0][0]), np.hypot(r[3][1][1], B - r[2][0][1]); top = np.sum(r[3][0] * np.array([1, 2.0, 8.0]))
    ok = (abs(A) < 2 * sA or abs(A) < 0.05 * top) and B > 3 * sB and sA < 0.25 * top; const = A > 3 * sA and A > 0.5 * top; say(f'     A = {A:+.4f}({sA:.4f})  B = {B:+.4f}({sB:.4f})  S_T at |q| = 2: {top:.4f}   T3 -> {"PASS" if ok else ("constant, not linear" if const else "no pass")}'); return dict(PASS=bool(ok), const=bool(const), A=(A, sA), B=(B, sB))
def T3(name, mu, ms=MS, tags=('SA', 'SB')):
    print(f'  T3  mu = {mu}'); P = []; cv = 0
    for m in ms:
        s = ST(name, f'c{m}', mu, tags)
        if s is None: print('     (not complete yet)'); return None
        for qn, lab, mean, J in s:
            e = jerr(J); d = jerr((J[:, FW] - J[:, FWCHK])[:, None])[0]; cv = max(cv, abs(mean[FW] - mean[FWCHK]) / d if d > 1e-12 else 0); P.append((qn, mean[FW], e[FW])); print(f'     m={m} q={lab} |q|a={qn:.3f}  S_T at 0,2,4,6,8 /g: ' + ' '.join(f'{a:.4f}({b:.4f})' for a, b in zip(mean, e)))
    q, y, s = np.array(P).T; r = T3_from(q, y, s); print(f'     forward time 4/g against 6/g: largest {cv:.1f} sigma {"ok" if cv < 4 else "NOT CONVERGED"}'); r['PASS'] = r['PASS'] and cv < 4; Q = ST(name, 'c5', mu, ('QA',)) if mu != '1' else None
    if Q:
        a = ST(name, 'c5', mu, tags); z = max(abs(x[2][FW] - w[2][FW]) / np.hypot(jerr(x[3])[FW], jerr(w[3])[FW]) for x, w in zip(a, Q)); print(f'     800 against 3200 walkers at m = 5: largest {z:.1f} sigma {"ok" if z < 4 else "DISAGREE"}'); r['PASS'] = r['PASS'] and z < 4
    return r
def verdict(t1, t2, t3): return 'incomplete' if None in (t1, t2, t3) else ('NOT LIQUID' if t1['FAIL'] or t2['FAIL'] else ('LIQUID' if t1['PASS'] and t2['PASS'] and t3['PASS'] and t1['agree'] else 'UNDETERMINED'))

def selftest():
    """made-up data with known answers: the rules must say yes and no in the right places"""
    g = np.random.default_rng(5); good = {}
    def mk(f, sig): return {(m, W): (-500.0 + (f(m, W2[W], W) if W != '000' else 0) + sig * m / 3 * g.normal(), sig * m / 3) for m in MS for W in ['000'] + SMALL}
    cases = {'liquid, kappa 0.15': (lambda m, w, W: .15 * w / m, 'PASS'), 'liquid with 3 % lattice corrections': (lambda m, w, W: .2 * w / m * (1 + .25 / m ** 2 + .1 * w / m ** 4), 'PASS'), 'confining, string tension 0.1': (lambda m, w, W: .1 * m * w ** .5, 'FAIL'), 'flux order': (lambda m, w, W: -.1 * w / m, 'FAIL'), 'nothing resolved': (lambda m, w, W: 0, 'neither')}
    allok = True
    for nm, (f, want) in cases.items():
        r = [T1_from(mk(f, .012), [], quiet=True) for _ in range(200)]; got = [x['PASS'] and 'PASS' or (x['FAIL'] and 'FAIL' or 'neither') for x in r]; fr = np.mean([x == want for x in got]); wrong = np.mean([x == ('FAIL' if want == 'PASS' else 'PASS') for x in got]); good = fr > .9 and wrong < .02; allok &= good; print(f'  T1 {nm}: right {fr:.0%}, opposite answer {wrong:.1%} {"ok" if good else "BAD"}')
    V = [27, 64, 125, 216]; T = lambda f, e: {'A': ([f(v) * (1 + e * g.normal()) for v in V], [f(v) * e for v in V])}
    for nm, f, want in (('liquid 1/volume', lambda v: .3 / v, 'PASS'), ('liquid, peak growing 10 % per size', lambda v: .3 / v * v ** .1, 'PASS'), ('crystal', lambda v: .2, 'FAIL'), ('weak crystal 0.01', lambda v: .01 + .3 / v, 'FAIL')):
        r = [T2_from([''] * 4, V, T(f, .04), quiet=True) for _ in range(200)]; fr = np.mean([x[want] for x in r]); wrong = np.mean([x['FAIL' if want == 'PASS' else 'PASS'] for x in r]); good = fr > .9 and wrong < .02; allok &= good; print(f'  T2 {nm}: right {fr:.0%}, opposite answer {wrong:.1%} {"ok" if good else "BAD"}')
    q = np.array([1.48, 1.11, 1.57, 1.92, .89, 1.26, 1.54, 1.78, 1.99, .74, 1.05, 1.28, 1.48, 1.66, 1.81])
    for nm, f, want in (('photon', lambda q: .28 * q - .006 * q ** 3, True), ('RK constant', lambda q: .67 + 0 * q, False), ('gapped, S ~ q^2', lambda q: .15 * q ** 2, False)):
        r = [T3_from(q, f(q) * (1 + .03 * g.normal(size=len(q))), f(q) * .03, quiet=True)['PASS'] for _ in range(200)]; fr = np.mean([x == want for x in r]); good = fr > .9; allok &= good; print(f'  T3 {nm}: right {fr:.0%} {"ok" if good else "BAD"}')
    print('SCORING SELF-TEST', 'PASS' if allok else 'FAIL'); return allok
if __name__ == '__main__':
    what = sys.argv[1]
    if what == 'selftest': sys.exit(0 if selftest() else 1)
    if what == 'control':
        print('==== spin ice, mu = 0 (must be LIQUID)'); v0 = verdict(T1('dia', '0', ['sq23', 'sq35', 'c5']), T2('dia', '0', ['c3', 'c4', 'c5', 'c6']), T3('dia', '0')); print('  ==>', v0)
        print('==== spin ice, mu = -1 (must be NOT LIQUID)'); t1 = fluxorder('dia', '-1', ['sq23', 'sq35', 'c5']); t2 = T2('dia', '-1', ['sq23', 'sq35', 'c5'], W='S'); v1 = verdict(t1, t2, dict(PASS=False)); print('  ==>', v1)
        rk = [T3(n, '1', ms=(3, 4, 5), tags=('SA',)) for n in ('dia', 'void')]; print('==== RK point, S_T goes to a constant: ', [r and r['const'] for r in rk])
        ok = v0 == 'LIQUID' and v1 == 'NOT LIQUID' and all(r and r['const'] for r in rk); print('\nCONTROL', 'PASSED' if ok else ('INCOMPLETE' if 'incomplete' in (v0, v1) or None in rk else 'FAILED'))
    else:
        mu = sys.argv[2]; order = [f'c{m}' for m in MS if os.path.exists(f'../init/void_c{m}_wS_B.state')]; print(f'==== void network, mu = {mu}'); print('  ==>', verdict(T1('void', mu, order), T2('void', mu, ['c3', 'c4', 'c5', 'c6']), T3('void', mu)))

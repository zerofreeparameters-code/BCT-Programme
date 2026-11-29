#!/usr/bin/env python3
"""
Gate VOID_BELLS REP2 -- restricted Fourier-Galerkin (plane-wave Ritz) solver for the
Neumann Laplacian on the void network of touching FCC spheres.

Geometry (card §0): spheres radius R = 1/2, nearest-neighbour spacing a = 2R = 1,
FCC conventional cube edge a_c = sqrt(2). Fluid = complement of the union of balls.

Method. Trial space V_N = span{ exp(i(K+G).r) : |G| <= Gmax }, G in the (BCC) reciprocal
lattice, restricted to the fluid region Omega_f. Rayleigh-Ritz for the Neumann form
      a(u,v) = int_f grad u* . grad v ,   m(u,v) = int_f u* v
(Neumann is the natural BC, so no boundary terms are imposed).  With normalised plane
waves, per unit cell volume V:
      B_GG'    = chi_f^(G - G')                       (Gram/mass matrix, K-independent)
      A_GG'(K) = (K+G).(K+G') chi_f^(G - G')
chi_f^(Q) = delta_Q0 - f * 3 j1(QR)/(QR), f = (4/3)pi R^3 / V  (exact, analytic; the union
of touching balls has indicator = sum of ball indicators a.e., so contacts are exact).
A, B are real symmetric (inversion centre at the sphere centre).

B is nearly singular (plane-wave combinations living in the solid).  Canonical
orthogonalisation: B = Q diag(beta) Q^T, keep beta > tau, W = Q_k beta_k^{-1/2}.  This only
restricts the trial space, so the Ritz values remain upper bounds of the exact Neumann
eigenvalues (min-max).  Because the G-set is fixed, the reduced matrices are affine-
quadratic in K:
      C(K) = C0 + sum_i K_i S_i + |K|^2 T,   T = W^T B W (= I to rounding)
so each K-point costs one small k x k eigen-solve.
"""
import numpy as np, scipy.linalg as sl, json, time, sys, os, argparse

AC = np.sqrt(2.0)            # cube edge in units of a
U = 2*np.pi/AC               # reciprocal-lattice unit (Cartesian, 1/a)
V = AC**3/4                  # primitive cell volume
R0 = 0.5


def gset(Gmax):
    n = int(np.ceil(Gmax/U)) + 1
    r = np.arange(-n, n+1)
    h, k, l = np.meshgrid(r, r, r, indexing='ij')
    m = ((h - k) % 2 == 0) & ((k - l) % 2 == 0)          # BCC: all even or all odd
    H = np.stack([h[m], k[m], l[m]], 1).astype(np.int32)
    q = (H**2).sum(1)
    H = H[q*U*U <= Gmax**2 + 1e-9]
    q = (H**2).sum(1)
    o = np.lexsort((H[:, 2], H[:, 1], H[:, 0], q))
    return H[o]


def chi_f_table(mmax, R):
    f = (4*np.pi/3)*R**3/V
    m = np.arange(mmax+1, dtype=float)
    x = np.sqrt(m)*U*R
    s = np.empty_like(x)
    s[0] = 1.0
    xx = x[1:]
    s[1:] = 3*(np.sin(xx) - xx*np.cos(xx))/xx**3
    t = -f*s
    t[0] += 1.0
    return t


def build_B(H, R, cs=400):
    N = len(H)
    mmax = int(((2*np.abs(H).max())**2)*3) + 1
    tab = chi_f_table(mmax, R)
    B = np.empty((N, N))
    for i0 in range(0, N, cs):
        i1 = min(N, i0+cs)
        D = H[i0:i1, None, :] - H[None, :, :]
        mm = (D.astype(np.int64)**2).sum(-1)
        B[i0:i1] = tab[mm]
    return B


def reduce_problem(H, R, tau, log=print):
    t0 = time.time()
    B = build_B(H, R)
    log(f"  built B N={len(H)} in {time.time()-t0:.1f}s")
    t0 = time.time()
    # keep the constant (G=0) exactly: B-orthogonal complement of e0 has Gram
    # S_B = B11 - b b^T / phi ; truncate S_B, then prepend e0/sqrt(phi).
    phi = B[0, 0]; b = B[1:, 0].copy()
    SB = B[1:, 1:] - np.outer(b, b)/phi
    beta, Q = sl.eigh(SB, subset_by_value=(tau, np.inf), driver='evr', overwrite_a=True)
    del SB
    k = len(beta) + 1
    log(f"  eigh(S_B): kept {k-1} of {len(H)-1} (beta>{tau:g}), min/max beta {beta.min():.3e}/{beta.max():.6f}  {time.time()-t0:.1f}s; phi={phi:.6f}")
    W = np.zeros((len(H), k))
    W[0, 0] = 1/np.sqrt(phi)
    Qs = Q / np.sqrt(beta)[None, :]
    del Q
    W[1:, 1:] = Qs
    W[0, 1:] = -(b @ Qs)/phi
    del Qs
    G = H.astype(float)*U                 # Cartesian G, 1/a
    t0 = time.time()
    BW = B @ W
    T = W.T @ BW
    T = 0.5*(T + T.T)
    Tdev = np.abs(T - np.eye(k)).max()
    L = np.linalg.cholesky(T)            # standard form via L = chol(W^T B W)
    del T
    def tr(M):
        X = sl.solve_triangular(L, M, lower=True, overwrite_b=True)
        X = sl.solve_triangular(L, X.T, lower=True, overwrite_b=True)
        X += X.T; X *= 0.5
        return X
    C0 = np.zeros((k, k)); Ss = []
    for i in range(3):
        GWi = G[:, i:i+1]*W
        BGW = B @ GWi
        C0 += GWi.T @ BGW
        del GWi
        Si = W.T @ BGW
        del BGW
        Si += Si.T
        Ss.append(tr(Si))
        del Si
    C0s = tr(C0)
    log(f"  reduced matrices in {time.time()-t0:.1f}s")
    log(f"  |T-I|max = {Tdev:.2e}")
    del B
    return dict(C0=C0s, S=Ss, k=k, N=len(H), Tdev=float(Tdev), W=W, BW=BW, L=L)


def eig_at(red, K, nb=8, vecs=False):
    K = np.asarray(K, float)
    C = red['C0'] + K[0]*red['S'][0] + K[1]*red['S'][1] + K[2]*red['S'][2]
    C[np.diag_indices_from(C)] += K @ K
    if vecs:
        return sl.eigh(C, subset_by_index=[0, nb-1], driver='evr')
    return sl.eigh(C, subset_by_index=[0, nb-1], eigvals_only=True, driver='evr')


# --- symmetry (O_h about the sphere centre) for Gamma-point labels -------------------
def oh_class_reps():
    I = np.eye(3, dtype=int)
    C3 = np.array([[0, 0, 1], [1, 0, 0], [0, 1, 0]])             # about (111)
    C2 = np.diag([1, -1, -1])                                  # about x (C4^2)
    C4 = np.array([[1, 0, 0], [0, 0, -1], [0, 1, 0]])          # about x
    C2p = np.array([[0, 1, 0], [1, 0, 0], [0, 0, -1]])         # about (110)
    reps = [I, C3, C2, C4, C2p]
    reps = reps + [-g for g in reps]                            # i, S6, sigma_h, S4, sigma_d
    names = ['E', 'C3', 'C2', 'C4', "C2'", 'i', 'S6', 'sh', 'S4', 'sd']
    return names, reps

CHAR = {  # order: E C3 C2 C4 C2' | i S6 sh S4 sd
 'A1g': [1, 1, 1, 1, 1, 1, 1, 1, 1, 1], 'A2g': [1, 1, 1, -1, -1, 1, 1, 1, -1, -1],
 'Eg': [2, -1, 2, 0, 0, 2, -1, 2, 0, 0], 'T1g': [3, 0, -1, 1, -1, 3, 0, -1, 1, -1],
 'T2g': [3, 0, -1, -1, 1, 3, 0, -1, -1, 1], 'A1u': [1, 1, 1, 1, 1, -1, -1, -1, -1, -1],
 'A2u': [1, 1, 1, -1, -1, -1, -1, -1, 1, 1], 'Eu': [2, -1, 2, 0, 0, -2, 1, -2, 0, 0],
 'T1u': [3, 0, -1, 1, -1, -3, 0, 1, -1, 1], 'T2u': [3, 0, -1, -1, 1, -3, 0, 1, 1, -1]}


def gamma_labels(red, H, lam, Y, groups):
    """groups: list of index lists (degenerate sets). Returns characters and labels."""
    names, reps = oh_class_reps()
    idx = {tuple(h): n for n, h in enumerate(H)}
    perms = []
    for g in reps:
        Hg = H @ g.T                                # g acting on G
        perms.append(np.array([idx[tuple(h)] for h in Hg]))
    # eigenvectors in original plane-wave basis: v = W L^{-T} y ; B v = BW L^{-T} y
    Linv_T_Y = sl.solve_triangular(red['L'], Y, lower=True, trans='T')
    Vv = red['W'] @ Linv_T_Y
    BV = red['BW'] @ Linv_T_Y
    out = []
    for gr in groups:
        ch = []
        for p in perms:
            # (P_g u)(r) = u(g^-1 r) has coefficients c'(G) = c(g^-1 G); trace invariant
            ch.append(float(sum(BV[:, n] @ Vv[p, n] for n in gr)))
        ch = np.array(ch)
        best = None
        for lab, c in CHAR.items():
            if len(gr) != c[0]:
                continue
            d = np.abs(ch - np.array(c)).max()
            if best is None or d < best[1]:
                best = (lab, d)
        out.append(dict(levels=[float(lam[n]) for n in gr], chars=ch.round(4).tolist(),
                        label=best[0] if best else None, char_err=float(best[1]) if best else None))
    return out


# --- K-points --------------------------------------------------------------------------
SP = {'G': (0, 0, 0), 'X': (1, 0, 0), 'W': (1, .5, 0), 'K': (.75, .75, 0), 'L': (.5, .5, .5)}


def path_points(seq=('G', 'X', 'W', 'K', 'G', 'L'), n_per_unit=40):
    pts, lab, s = [], [], []
    acc = 0.0
    for a, b in zip(seq[:-1], seq[1:]):
        A = np.array(SP[a])*U; Bp = np.array(SP[b])*U
        L = np.linalg.norm(Bp - A)
        n = max(4, int(np.ceil(n_per_unit*L/U)))
        for j in range(n + (1 if b == seq[-1] else 0)):
            t = j/n
            pts.append(A + t*(Bp - A)); s.append(acc + t*L)
            lab.append(a if j == 0 else (b if j == n else ''))
        acc += L
    return np.array(pts), lab, np.array(s)


def ibz_grid(step=1/8):
    """Irreducible wedge of the FCC BZ: 1>=x>=y>=z>=0, x+y+z<=3/2 (units U)."""
    pts = []
    n = int(round(1/step))
    for i in range(n+1):
        for j in range(i+1):
            for l in range(j+1):
                x, y, z = i*step, j*step, l*step
                if x + y + z <= 1.5 + 1e-12:
                    pts.append((x, y, z))
    return np.array(pts)*U


def in_ibz(p):
    x, y, z = p/U
    return (1 + 1e-12 >= x >= y >= z >= -1e-12) and (x + y + z <= 1.5 + 1e-12)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--gmax', type=float, required=True)
    ap.add_argument('--tau', type=float, default=1e-10)
    ap.add_argument('--R', type=float, default=R0)
    ap.add_argument('--step', type=float, default=1/8)
    ap.add_argument('--npath', type=int, default=20)
    ap.add_argument('--fine_step', type=float, default=1/16)
    ap.add_argument('--out', required=True)
    ap.add_argument('--quick', action='store_true')
    a = ap.parse_args()
    logf = open(a.out + '.log', 'w')
    def log(*x):
        s = ' '.join(str(y) for y in x); print(s, flush=True); logf.write(s + '\n'); logf.flush()
    t00 = time.time()
    H = gset(a.gmax)
    log(f"Gmax={a.gmax} N={len(H)} tau={a.tau} R={a.R}")
    red = reduce_problem(H, a.R, a.tau, log)
    res = dict(gmax=a.gmax, N=red['N'], k=red['k'], tau=a.tau, R=a.R, Tdev=red['Tdev'])
    nb = 8
    # Step 1: K -> 0 slope (alpha) along 3 directions, two |K| for Richardson
    al = {}
    for d in [(1, 0, 0), (1, 1, 0), (1, 1, 1)]:
        dv = np.array(d, float); dv /= np.linalg.norm(dv)
        vals = []
        for q in (0.02, 0.04):
            l0 = eig_at(red, q*dv, 2)[0]
            vals.append(q*q/l0)
        al[str(d)] = dict(a_002=vals[0], a_004=vals[1], a_rich=(4*vals[0] - vals[1])/3)
    res['alpha'] = al
    log("  alpha:", json.dumps(al))
    # special points
    spv = {}
    for nm, p in SP.items():
        spv[nm] = eig_at(red, np.array(p)*U, nb).tolist()
    res['special'] = spv
    log("  special:", json.dumps({k: [round(x, 4) for x in v[:6]] for k, v in spv.items()}))
    # Gamma labels
    lam, Y = eig_at(red, np.zeros(3), 24, vecs=True)
    groups, i = [], 0
    while i < len(lam):
        j = i
        while j + 1 < len(lam) and abs(lam[j+1] - lam[i]) < 1e-6*max(1, abs(lam[i])):
            j += 1
        groups.append(list(range(i, j+1))); i = j + 1
    groups = groups[:-1]  # last group may be cut by subset
    res['gamma'] = gamma_labels(red, H, lam, Y, groups)
    log("  Gamma levels:", [(g['label'], [round(x, 4) for x in g['levels']]) for g in res['gamma']])
    if a.quick:
        import resource
        res['walltime_s'] = time.time() - t00
        res['peak_rss_GB'] = resource.getrusage(resource.RUSAGE_SELF).ru_maxrss/1e6
        log(f"done in {time.time()-t00:.1f}s; peak RSS {res['peak_rss_GB']:.2f} GB")
        json.dump(res, open(a.out, 'w'), indent=1); return
    # ---------------- full mode ----------------
    nbv = 12
    # (b) direct solves on the IBZ grid (with eigenvectors: also the Shirley basis)
    Z = ibz_grid(a.step)
    t0 = time.time()
    ez, Ys = [], []
    for p in Z:
        lam_, Y_ = eig_at(red, p, nbv, vecs=True)
        ez.append(lam_); Ys.append(Y_)
    ez = np.array(ez)
    res['ibz'] = dict(K_U=(Z/U).tolist(), ev=ez[:, :8].tolist())
    log(f"  IBZ direct {len(Z)} pts in {time.time()-t0:.1f}s; max l0={ez[:,0].max():.5f} min l1={ez[:,1].min():.5f}")
    # Shirley-type reduced basis from the IBZ eigenvectors (a sub-space of the Ritz space,
    # so its eigenvalues are still upper bounds; validated against direct solves below)
    Ymat = np.hstack(Ys); del Ys
    Uq, sv, _ = np.linalg.svd(Ymat, full_matrices=False); del Ymat
    Yr = Uq[:, sv > 1e-7*sv[0]]; del Uq
    shr = dict(C0=Yr.T @ red['C0'] @ Yr, S=[Yr.T @ Si @ Yr for Si in red['S']])
    log(f"  Shirley basis dim {Yr.shape[1]}")
    # (a) path, direct
    P, lab, s_ = path_points(n_per_unit=a.npath)
    t0 = time.time()
    ev = np.array([eig_at(red, p, nb) for p in P])
    evs = np.array([eig_at(shr, p, nb) for p in P])
    dev = (evs - ev)[:, :6]
    res['path'] = dict(K_U=(P/U).tolist(), lab=lab, s=s_.tolist(), ev=ev.tolist())
    res['shirley_check_path'] = dict(max_dev_per_band=dev.max(0).tolist(), min_dev_per_band=dev.min(0).tolist())
    log(f"  path {len(P)} pts direct in {time.time()-t0:.1f}s; Shirley-direct max dev bands0-5: {np.round(dev.max(0),6).tolist()}")
    # dense IBZ grid on the Shirley model
    Zf = ibz_grid(a.fine_step)
    ef = np.array([eig_at(shr, p, 6) for p in Zf])
    res['ibz_fine_shirley'] = dict(step=a.fine_step, n=len(Zf), max_l0=float(ef[:, 0].max()),
                                   argmax_l0_U=(Zf[np.argmax(ef[:, 0])]/U).tolist(),
                                   min_l1=float(ef[:, 1].min()), argmin_l1_U=(Zf[np.argmin(ef[:, 1])]/U).tolist())
    log("  fine IBZ (Shirley):", json.dumps(res['ibz_fine_shirley']))
    # local refinement on the Shirley model, then verified directly
    from scipy.optimize import minimize
    def pen(p):
        x, y, z = p/U
        v = max(0, y-x) + max(0, z-y) + max(0, -z) + max(0, x-1) + max(0, x+y+z-1.5)
        return 1e3*v
    allK = np.vstack([Z, P, Zf]); allE = np.vstack([ez[:, :6], ev[:, :6], ef[:, :6]])
    ref = {}
    for band, sign, nm in [(0, -1, 'max_l0'), (1, +1, 'min_l1')]:
        best = None
        for i0 in np.argsort(sign*allE[:, band])[:6]:
            fobj = lambda p: sign*eig_at(shr, p, 3)[band] + pen(p)
            r = minimize(fobj, allK[i0], method='Nelder-Mead', options=dict(xatol=1e-5, fatol=1e-9, maxiter=600))
            if pen(r.x) > 0:
                continue
            if best is None or sign*r.fun < sign*best[0]*sign*sign:
                pass
            val = sign*r.fun
            if best is None or (sign < 0 and val > best[0]) or (sign > 0 and val < best[0]):
                best = (val, r.x)
        direct = float(eig_at(red, best[1], 3)[band])
        ref[nm] = dict(shirley_value=float(best[0]), direct_value=direct, K_U=(best[1]/U).tolist())
    res['extrema'] = ref
    log("  extrema:", json.dumps(ref))
    # Step 3: track the Gamma triplet along Gamma-X and Gamma-L (Shirley model, overlap tracking)
    g = [gg for gg in res['gamma'] if len(gg['levels']) == 3 and 40 < gg['levels'][0] < 55]
    trk = {}
    if g:
        lam0, Z0 = eig_at(shr, np.zeros(3), 12, vecs=True)
        i3 = [i for i in range(12) if abs(lam0[i] - g[0]['levels'][0]) < 1e-3*lam0[i]]
        for nmK, end in [('GX', SP['X']), ('GL', SP['L']), ('GK', SP['K'])]:
            Ecur = Z0[:, i3]; branches = [[lam0[i]] for i in i3]; labs = []
            nst = 200
            for j in range(1, nst+1):
                Kp = np.array(end)*U*j/nst
                lam_, Z_ = eig_at(shr, Kp, 14, vecs=True)
                O = np.abs(Ecur.T @ Z_)**2           # 3 x 14 overlaps
                pick = []
                for r_ in range(3):
                    order = np.argsort(-O[r_])
                    for c_ in order:
                        if c_ not in pick:
                            pick.append(c_); break
                Ecur = Z_[:, pick]
                for r_ in range(3):
                    branches[r_].append(float(lam_[pick[r_]]))
            br = np.array(branches)
            trk[nmK] = dict(end_values=br[:, -1].tolist(), min=float(br.min()), max=float(br.max()),
                            per_branch_minmax=[[float(b_.min()), float(b_.max())] for b_ in br],
                            branches_every10=br[:, ::10].tolist())
        allb = np.array([[trk[k_]['min'], trk[k_]['max']] for k_ in ('GX', 'GL')])
        G3 = g[0]['levels'][0]
        res['triplet'] = dict(gamma=G3, gamma_levels=g[0]['levels'], label=g[0]['label'], tracks=trk,
                              bw_GX_GL=float(allb[:, 1].max() - allb[:, 0].min()),
                              bw_frac=float((allb[:, 1].max() - allb[:, 0].min())/G3))
        log("  triplet:", json.dumps({k_: (v_['end_values'], v_['min'], v_['max']) for k_, v_ in trk.items()}))
    res['walltime_s'] = time.time() - t00
    json.dump(res, open(a.out, 'w'), indent=1)
    import resource
    log(f"done in {time.time()-t00:.1f}s; peak RSS {resource.getrusage(resource.RUSAGE_SELF).ru_maxrss/1e6:.2f} GB")


if __name__ == '__main__':
    main()

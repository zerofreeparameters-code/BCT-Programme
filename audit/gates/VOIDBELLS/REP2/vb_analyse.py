#!/usr/bin/env python3
"""Collect all resolutions, extrapolate, apply the card's verdict rules, write numbers."""
import json, glob, os, numpy as np
from vb_extrap import extrap

W0 = os.path.dirname(os.path.abspath(__file__))
WK = os.path.join(W0, 'work')
MU = 0.18618
U2 = (2*np.pi/np.sqrt(2))**2


def load_series():
    runs = {}
    for f in glob.glob(os.path.join(WK, 'quick_G*.json')) + glob.glob(os.path.join(WK, 'full_G*.json')):
        b = os.path.basename(f)
        if '_tau' in b or '_R' in b or 'test' in b:
            continue
        r = json.load(open(f))
        if abs(r['tau'] - 1e-10) > 1e-15 or abs(r['R'] - 0.5) > 1e-12:
            continue
        key = r['N']
        if key in runs and 'path' in runs[key]:
            continue
        runs[key] = r
    return [runs[k] for k in sorted(runs)]


def triplet_of(r):
    g = [gg for gg in r['gamma'] if len(gg['levels']) == 3 and 40 < gg['levels'][0] < 55]
    return g[0] if g else None


def main():
    rs = load_series()
    full = [r for r in rs if 'path' in r]
    N = [r['N'] for r in rs]
    Nf = [r['N'] for r in full]
    q = {}
    def add(name, Ns, vals):
        q[name] = extrap(Ns, vals)
    # alpha = |K|^2/lambda_0 with lambda_0 a Ritz upper bound -> alpha_N is a LOWER bound
    q['alpha_100'] = extrap(N, [r['alpha']['(1, 0, 0)']['a_rich'] for r in rs], upper_bound=False)
    q['alpha_111'] = extrap(N, [r['alpha']['(1, 1, 1)']['a_rich'] for r in rs], upper_bound=False)
    for nm in ('X', 'L', 'W', 'K'):
        add(f'l0_{nm}', N, [r['special'][nm][0] for r in rs])
    add('l1_X', N, [r['special']['X'][1] for r in rs])
    add('l1_G', N, [r['special']['G'][1] for r in rs])
    add('l2_G_A1g', N, [r['special']['G'][2] for r in rs])
    add('trip_G', N, [triplet_of(r)['levels'][0] for r in rs])
    add('l3_X', N, [r['special']['X'][3] for r in rs])        # flat doublet at X (Delta5 end)
    add('l3_L', N, [r['special']['L'][3] for r in rs])        # flat doublet at L (Lambda3 end)
    add('l3_W', N, [r['special']['W'][3] for r in rs])
    add('l2_X', N, [r['special']['X'][2] for r in rs])
    # zone extrema: located by the full runs (direct IBZ grid + path + refinement); at every
    # full resolution the maximiser of lambda_0 is W and the minimiser of lambda_1 is X (checked
    # below), so the long W / X series carry the extrapolation; the offset between the refined
    # zone extremum and the W / X value is added to the error.
    off0 = max(abs(r['extrema']['max_l0']['direct_value'] - max(r['special']['W'][0], r['special']['X'][0])) for r in full)
    off1 = max(abs(r['extrema']['min_l1']['direct_value'] - r['special']['X'][1]) for r in full)
    add('max_l0', N, [max(r['special']['W'][0], r['special']['X'][0]) for r in rs]); q['max_l0']['err'] += off0
    add('min_l1', N, [r['special']['X'][1] for r in rs]); q['min_l1']['err'] += off1
    q['max_l0']['offset_vs_refined'] = off0; q['min_l1']['offset_vs_refined'] = off1
    # dispersive branch of the triplet: tracked maxima sit at X (band 7) and L (band 5)
    add('trip_disp_GX_max', N, [r['special']['X'][7] for r in rs])
    add('trip_disp_GL_max', N, [r['special']['L'][5] for r in rs])
    q['trip_disp_GX_max']['track_check'] = [(r['N'], r['triplet']['tracks']['GX']['max'], r['special']['X'][7]) for r in full]
    q['trip_disp_GL_max']['track_check'] = [(r['N'], r['triplet']['tracks']['GL']['max'], r['special']['L'][5]) for r in full]
    where = dict(max_l0=[r['extrema']['max_l0']['K_U'] for r in full],
                 min_l1=[r['extrema']['min_l1']['K_U'] for r in full],
                 grid_max_l0_minus_W=[max(r['ibz']['ev'][i][0] for i in range(len(r['ibz']['ev']))) - r['special']['W'][0] for r in full],
                 fine_shirley=[r['ibz_fine_shirley'] for r in full],
                 shirley_path_dev=[r['shirley_check_path'] for r in full])
    # gap completeness at every resolution, every sampled K (direct IBZ grid + path + refined)
    gapchk = []
    for r in full:
        ib = np.array(r['ibz']['ev']); pa = np.array(r['path']['ev'])
        mx0 = max(ib[:, 0].max(), pa[:, 0].max(), r['extrema']['max_l0']['direct_value'])
        mn1 = min(ib[:, 1].min(), pa[:, 1].min(), r['extrema']['min_l1']['direct_value'])
        gapchk.append(dict(N=r['N'], nK_direct=len(ib)+len(pa), max_l0=mx0, min_l1=mn1, ratio=mn1/mx0,
                           complete=bool(mn1 > mx0)))
    # second gap (band 2 max vs band 3 min)
    gap2 = []
    for r in full:
        ib = np.array(r['ibz']['ev']); pa = np.array(r['path']['ev'])
        gap2.append(dict(N=r['N'], max_l2=float(max(ib[:, 2].max(), pa[:, 2].max())),
                         min_l3=float(min(ib[:, 3].min(), pa[:, 3].min()))))
    # triplet degeneracy and label at Gamma (finest)
    tr = triplet_of(rs[-1])
    trip_info = dict(levels_finest=tr['levels'], spread=max(tr['levels']) - min(tr['levels']), label=tr['label'],
                     char_err=tr['char_err'], labels_all=[(r['N'], triplet_of(r)['label']) for r in rs])
    ftr = full[-1]['triplet']
    trip_info['tracks_finest'] = {k: dict(min=v['min'], max=v['max'], ends=v['end_values'], per_branch=v['per_branch_minmax'])
                                  for k, v in ftr['tracks'].items()}
    gl = [(g['label'], [round(x, 4) for x in g['levels']]) for g in rs[-1]['gamma']]
    out = dict(resolutions=[dict(N=r['N'], k=r['k'], gmax=r['gmax'], full=('path' in r)) for r in rs],
               q=q, where=where, gap_check=gapchk, gap2=gap2, triplet=trip_info, gamma_levels_finest=gl)
    # ---- derived numbers and verdict -------------------------------------------------
    M0, m1 = q['max_l0'], q['min_l1']
    ratio = m1['est']/M0['est']
    ratio_err = ratio*np.hypot(m1['err']/m1['est'], M0['err']/M0['est'])
    T = q['trip_G']
    # triplet bandwidth: all three tracked branches over Gamma-X and Gamma-L
    bw_lo = min(q['l3_X']['est'], q['l3_L']['est'])
    bw_hi = max(q['trip_disp_GX_max']['est'], q['trip_disp_GL_max']['est'])
    bw3 = (bw_hi - bw_lo)/T['est']
    bw2 = (T['est'] - bw_lo)/T['est']        # the flat doublet only (Delta5 / Lambda3)
    lX = q['l0_X']
    c1 = abs(lX['est'] - 9.6)/9.6 <= 0.10
    c_gap = all(g['complete'] for g in gapchk) and (m1['est'] - m1['err']) > 1.20*(M0['est'] + M0['err'])
    kill = (lX['est'] < 7.5) or (lX['est'] > 11) or (not all(g['complete'] for g in gapchk))
    a1 = q['alpha_100']
    K1 = abs(a1['est'] - 1.64)/1.64 <= 0.05
    trip_ok_val = abs(T['est'] - 46.2)/46.2 <= 0.03
    trip_ok_bw = bw3 < 0.10
    if not K1:
        code = 'SC-VB-0'
    elif kill:
        code = 'SC-VB-3'
    elif c1 and c_gap:
        code = 'SC-VB-1' + (' (with triplet)' if (trip_ok_val and trip_ok_bw) else '')
    else:
        code = 'SC-VB-2'
    out['derived'] = dict(gap_ratio=ratio, gap_ratio_err=ratio_err, trip_bw3_frac=bw3, trip_bw2_frac=bw2,
                          trip_bw_lo=bw_lo, trip_bw_hi=bw_hi,
                          shift_l0X_vs_9p6=(lX['est'] - 9.6)/9.6,
                          shift_minl1_vs_15p1=(m1['est'] - 15.1)/15.1, shift_minl1_vs_15p3=(m1['est'] - 15.3)/15.3,
                          K1_pass=K1, K1_dev=(a1['est'] - 1.64)/1.64, crit_l0X=c1, crit_gap=c_gap, kill=kill,
                          trip_val_ok=trip_ok_val, trip_bw_ok=trip_ok_bw, verdict=code)
    def bog(l):
        return np.sqrt(l*(l + 2*MU))
    tab = []
    rows = [('lambda_ac(X)', 'l0_X'), ('lambda_ac(L)', 'l0_L'), ('lambda_ac(W)', 'l0_W'), ('lambda_ac(K)', 'l0_K'),
            ('max_K lambda_0', 'max_l0'), ('min_K lambda_1', 'min_l1'), ('lambda_1(Gamma)', 'l1_G'),
            ('lambda_2(Gamma) A1g', 'l2_G_A1g'), ('triplet(Gamma) T1u', 'trip_G'),
            ('triplet flat doublet at X', 'l3_X'), ('triplet flat doublet at L', 'l3_L'),
            ('triplet dispersive branch max on Gamma-X', 'trip_disp_GX_max'),
            ('triplet dispersive branch max on Gamma-L', 'trip_disp_GL_max')]
    for lab, k in rows:
        v = q[k]
        tab.append(dict(name=lab, key=k, val=v['est'], err=v['err'], finest=v['finest'], N=v['N_finest'],
                        over_mu=v['est']/MU, over_mu_err=v['err']/MU,
                        eps_over_mu=bog(v['est'])/MU,
                        eps_over_mu_err=abs(bog(v['est'] + v['err']) - bog(v['est'] - v['err']))/2/MU))
    out['table'] = tab
    json.dump(out, open(os.path.join(W0, 'vb_numbers.json'), 'w'), indent=1)
    # console summary
    print('resolutions:', [(r['N'], r['k'], r['gmax'], 'path' in r) for r in rs])
    for t in tab:
        print(f"{t['name']:45s} {t['val']:10.4f} ± {t['err']:.4f}  (finest {t['finest']:.4f} @N={t['N']})  "
              f"λ/μ={t['over_mu']:.2f}±{t['over_mu_err']:.2f}  ε/μ={t['eps_over_mu']:.2f}")
    for k in ('alpha_100', 'alpha_111'):
        print(k, q[k]['est'], '±', q[k]['err'], 'finest', q[k]['finest'])
    print('gap checks:', gapchk)
    print('gap2:', gap2)
    print('where:', json.dumps(where['max_l0']), json.dumps(where['min_l1']))
    print('triplet:', json.dumps(trip_info)[:600])
    print('derived:', json.dumps(out['derived'], indent=0))


if __name__ == '__main__':
    main()

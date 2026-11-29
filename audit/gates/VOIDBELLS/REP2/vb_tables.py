#!/usr/bin/env python3
"""Print markdown tables for the result file from vb_numbers.json and the raw run JSONs."""
import json, os, glob, numpy as np
W0 = os.path.dirname(os.path.abspath(__file__))
d = json.load(open(os.path.join(W0, 'vb_numbers.json')))
MU = 0.18618


def f(x, n=4):
    return f"{x:.{n}f}"


print("### Convergence of the special-point values (direct Ritz values, upper bounds)\n")
print("| G_max (1/a) | N | k | α (100) | λ₀(X) | λ₀(W) | λ₀(L) | λ₀(K) | λ₁(X) | λ₁(Γ) | λ₂(Γ) A1g | T1u(Γ) | λ₃(X) | λ₃(L) |")
print("|---|---|---|---|---|---|---|---|---|---|---|---|---|---|")
rs = {}
for fn in glob.glob(os.path.join(W0, 'work', 'quick_G*.json')) + glob.glob(os.path.join(W0, 'work', 'full_G*.json')):
    b = os.path.basename(fn)
    if '_tau' in b or '_R' in b:
        continue
    r = json.load(open(fn)); rs.setdefault(r['N'], r)
for N in sorted(rs):
    r = rs[N]; s = r['special']
    t = [g for g in r['gamma'] if len(g['levels']) == 3 and 40 < g['levels'][0] < 55][0]['levels'][0]
    print(f"| {r['gmax']:g} | {N} | {r['k']} | {r['alpha']['(1, 0, 0)']['a_rich']:.5f} | {f(s['X'][0])} | {f(s['W'][0])} | {f(s['L'][0])} | {f(s['K'][0])} | "
          f"{f(s['X'][1])} | {f(s['G'][1])} | {f(s['G'][2])} | {f(t)} | {f(s['X'][3])} | {f(s['L'][3])} |")
print()
print("### Extrapolation detail\n")
print("| quantity | finest (N) | M1 h^2√2 (quoted) | M2 p free (p) | M3 h^3 | M4 3-pt (p) | quoted ± err |")
print("|---|---|---|---|---|---|---|")
for k, v in d['q'].items():
    m4 = f"{v['M4_3pt']:.4f} ({v['M4_p']:.2f})" if v.get('M4_3pt') is not None else "n/a"
    print(f"| {k} | {v['finest']:.4f} ({v['N_finest']}) | {v['M1_p2sqrt2']:.4f} | {v['M2_pfree']:.4f} ({v['M2_p']:.2f}) | {v['M3_p3']:.4f} | {m4} | {v['est']:.4f} ± {v['err']:.4f} |")
print()
print("### Step 5 number table\n")
print("| quantity | λ (1/a²) | λ/μ | ε(λ)/μ = √(λ(λ+2μ))/μ |")
print("|---|---|---|---|")
for t in d['table']:
    print(f"| {t['name']} | {t['val']:.3f} ± {t['err']:.3f} | {t['over_mu']:.2f} ± {t['over_mu_err']:.2f} | {t['eps_over_mu']:.2f} ± {t['eps_over_mu_err']:.2f} |")
dv = d['derived']
print(f"| gap ratio min_K λ₁ / max_K λ₀ | {dv['gap_ratio']:.4f} ± {dv['gap_ratio_err']:.4f} | (same) | ε-ratio {np.sqrt(d['q']['min_l1']['est']*(d['q']['min_l1']['est']+2*MU))/np.sqrt(d['q']['max_l0']['est']*(d['q']['max_l0']['est']+2*MU)):.4f} |")
print(f"| triplet bandwidth, all 3 branches, Γ–X ∪ Γ–L | {dv['trip_bw_hi']-dv['trip_bw_lo']:.3f} ({100*dv['trip_bw3_frac']:.1f} % of Γ value) | {(dv['trip_bw_hi']-dv['trip_bw_lo'])/MU:.1f} | |")
print(f"| triplet bandwidth, flat doublet only | {d['q']['trip_G']['est']-dv['trip_bw_lo']:.3f} ({100*dv['trip_bw2_frac']:.2f} % of Γ value) | {(d['q']['trip_G']['est']-dv['trip_bw_lo'])/MU:.2f} | |")
print()
print("gap checks:", json.dumps(d['gap_check']))
print("gap2:", json.dumps(d['gap2']))
print("where:", json.dumps(d['where']))
print("derived:", json.dumps(dv))
print("gamma levels finest:", d['gamma_levels_finest'])
print("triplet:", json.dumps(d['triplet']))

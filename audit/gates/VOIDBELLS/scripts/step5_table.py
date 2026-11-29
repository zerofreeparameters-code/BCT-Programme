"""Step 5 number list: 1/a^2 and Bogoliubov units of mu (mu = 1/xi^2, xi = 2.31754 a)."""
import json, os, numpy as np
base = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
d = json.load(open(f"{base}/out/final_numbers.json")); hs = json.load(open(f"{base}/out/extrap_highsym.json"))
mu = 1 / 2.31754 ** 2
def eps(l): return np.sqrt(l * (l + 2 * mu))
def row(name, v, e, where=""):
    E = eps(v); dE = (v + mu) / E * e
    return dict(name=name, lam=v, err=e, lam_mu=v / mu, err_mu=e / mu, eps_mu=E / mu, eps_err_mu=dE / mu, where=where)
T = d["triplet_G"]; tb = d["triplet_branches"]
rows = [row("lam_ac(X)", *d["lam_ac"]["X"]), row("lam_ac(L)", *d["lam_ac"]["L"]), row("lam_ac(W)", *d["lam_ac"]["W"]),
        row("max_K lam0", d["max_lam0"][0], d["max_lam0"][1], "W (X-W line flat to 3e-4)"),
        row("min_K lam1", d["min_lam1"][0], d["min_lam1"][1], "X"),
        row("lam1(Gamma)", *d["lam1_G"]), row("triplet(Gamma), T1u", T[0], T[1])]
gr = d["gap_ratio"]
out = dict(rows=rows, gap_ratio=gr, mu=mu,
           triplet_bw=dict(flat_pair_GX=tb["GX"]["flat_pair_bw"], flat_pair_GL=tb["GL"]["flat_pair_bw"],
                           third_branch_first_step_GX=tb["GX"]["third_branch_first_step"],
                           third_branch_first_step_GL=tb["GL"]["third_branch_first_step"]))
json.dump(out, open(f"{base}/out/step5_numbers.json", "w"), indent=1)
print(f"mu = {mu:.5f} /a^2")
print(f"{'quantity':22s} {'lam (1/a^2)':>18s} {'lam/mu':>16s} {'eps(lam)/mu':>16s}")
for r in rows:
    print(f"{r['name']:22s} {r['lam']:9.3f} ± {r['err']:.3f} {r['lam_mu']:8.2f} ± {r['err_mu']:.2f} {r['eps_mu']:8.2f} ± {r['eps_err_mu']:.2f}  {r['where']}")
print(f"gap ratio min lam1 / max lam0 = {gr[0]:.4f} ± {gr[1]:.4f};  in eps: {eps(d['min_lam1'][0])/eps(d['max_lam0'][0]):.4f}")
print("triplet bandwidths:", out["triplet_bw"])

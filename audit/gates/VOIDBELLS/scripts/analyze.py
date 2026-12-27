"""Gate VOID_BELLS -- final analysis: pointwise rc -> 0 extrapolation of the band data,
zone extremes, gap, triplet; writes out/final_numbers.json and prints the tables.
Data: bands_{path,ibz,local}_rc{rc}_h0.06_b1.5.json for rc in RCS (local only at 0.06).
Error per value: extrapolation spread (extrap.extrapolate on the 3 rc values) + mesh error
(relative 3e-4, from the h = 0.06/0.045/0.035 and beta = 1.0/1.5/2.5 study at rc = 0.06).
"""
import json, os, sys, numpy as np
sys.path.insert(0, os.path.dirname(__file__)); import extrap
base = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
RCS = ["0.08", "0.06", "0.045"]
MESH_REL = 3e-4
b = 2 * np.pi / np.sqrt(2)
mu = 1 / 2.31754 ** 2

def load(kset, rcs):
    D = {}
    for rc in rcs:
        fn = f"{base}/out/bands_{kset}_rc{rc}_h0.06_b1.5.json"
        if os.path.exists(fn):
            D[rc] = {tuple(np.round(p["K"], 8)): p for p in json.load(open(fn))["pts"]}
            fr = fn.replace(".json", "_rev.json")      # second worker (reverse order), if used
            if os.path.exists(fr):
                for p in json.load(open(fr))["pts"]:
                    D[rc].setdefault(tuple(np.round(p["K"], 8)), p)
    return D

def combine(kset, nb, rcs=RCS):
    D = load(kset, rcs)
    keys = [k for k in D[rcs[0]] if all(k in D[r] for r in rcs)]
    rows = []
    for k in keys:
        lam_rc = np.array([D[r][k]["lam"][:nb] for r in rcs])        # (nrc, nb)
        star = np.zeros(nb); err = np.zeros(nb)
        for n in range(nb):
            c, e, _ = extrap.extrapolate([float(r) for r in rcs], lam_rc[:, n])
            star[n] = c; err[n] = e + MESH_REL * abs(c)
        p0 = D[rcs[0]][k]
        rows.append(dict(K=np.array(k), Kb=np.array(k) / b, s=p0.get("s"), label=p0.get("label", ""),
                         lam_rc=lam_rc, star=star, err=err))
    return rows

if __name__ == "__main__":
    out = {}
    path = combine("path", 6); ibz = combine("ibz", 5)
    for r in path:
        if np.allclose(r["Kb"], 0):
            r["s"] = 0.0; r["label"] = "G"
    path.sort(key=lambda r: r["s"])
    allz = path + ibz
    try:
        loc = combine("local", 4, rcs=["0.06"])   # single rc: used only to locate extremes
    except Exception:
        loc = []
    # high-symmetry values
    def at(rows, Kb):
        for r in rows:
            if np.allclose(r["Kb"], Kb, atol=1e-6):
                return r
    G = at(path, [0, 0, 0]); X = at(path, [1, 0, 0]); L = at(path, [.5, .5, .5]); W = at(path, [1, .5, 0])
    Kp = at(path, [.75, .75, 0])
    L0 = np.array([r["star"][0] for r in allz]); L1 = np.array([r["star"][1] for r in allz])
    i0 = int(L0.argmax()); i1 = int(L1.argmin())
    out["lam_ac"] = {n: [float(r["star"][0]), float(r["err"][0])] for n, r in
                     [("X", X), ("L", L), ("W", W), ("K", Kp)]}
    out["max_lam0"] = [float(L0[i0]), float(allz[i0]["err"][0]), allz[i0]["Kb"].tolist()]
    out["min_lam1"] = [float(L1[i1]), float(allz[i1]["err"][1]), allz[i1]["Kb"].tolist()]
    out["lam1_G"] = [float(G["star"][1]), float(G["err"][1])]
    out["lam2_G"] = [float(G["star"][2]), float(G["err"][2])]
    T = float(np.mean(G["star"][3:6])); Te = float(np.max(G["err"][3:6]))
    out["triplet_G"] = [T, Te, float(G["star"][5] - G["star"][3])]
    # per-rc gap check
    for j, rc in enumerate(RCS):
        a0 = max(r["lam_rc"][j, 0] for r in allz); a1 = min(r["lam_rc"][j, 1] for r in allz)
        out[f"gap_rc{rc}"] = [float(a0), float(a1), float(a1 / a0)]
    ratio = L1[i1] / L0[i0]
    rerr = ratio * np.hypot(allz[i1]["err"][1] / L1[i1], allz[i0]["err"][0] / L0[i0])
    out["gap_ratio"] = [float(ratio), float(rerr)]
    # triplet branches along G-X and G-L
    # branches selected geometrically (Gamma is stored once; sort by |K|)
    GX = sorted([r for r in path if abs(r["Kb"][1]) < 1e-9 and abs(r["Kb"][2]) < 1e-9],
                key=lambda r: r["Kb"][0])
    GL = sorted([r for r in path if np.allclose(r["Kb"], r["Kb"][0]) and r["Kb"][0] <= 0.5 + 1e-9],
                key=lambda r: r["Kb"][0])
    tri = {}
    for name, rows in (("GX", GX), ("GL", GL)):
        d3 = np.array([r["star"][3] for r in rows]); d4 = np.array([r["star"][4] for r in rows])
        d5 = np.array([r["star"][5] for r in rows])
        flat_bw = (max(d3.max(), d4.max()) - min(d3.min(), d4.min())) / T
        full_bw = (max(d5.max(), d4.max(), d3.max()) - min(d3.min(), d4.min())) / T
        nwin = [int(np.sum(np.abs(r["star"][:6] - T) < 0.06 * T)) for r in rows]
        tri[name] = dict(flat_pair_bw=float(flat_bw), third_branch_end=float(d5[-1]),
                         third_branch_first_step=float(d5[1]), full_bw_if_third_counted=float(full_bw),
                         n_in_pm6pct_window=nwin, pair_end=[float(d3[-1]), float(d4[-1])])
    out["triplet_branches"] = tri
    # local refinement (rc = 0.06 only): extremes near X / X-W / W
    if loc:
        l0 = max(r["star"][0] for r in loc); l1 = min(r["star"][1] for r in loc)
        out["local_rc0.06"] = dict(max_lam0=float(l0), min_lam1=float(l1), npts=len(loc))
    out["mu"] = mu
    json.dump(out, open(f"{base}/out/final_numbers.json", "w"), indent=1)
    # tables
    print("PATH (touching-limit extrapolation, 1/a^2)")
    for r in path:
        print(f"{r['label']:2s} s={r['s']:7.4f} K/b={np.round(r['Kb'],4)} " +
              " ".join(f"{x:8.3f}" for x in r["star"]))
    print(json.dumps(out, indent=1))

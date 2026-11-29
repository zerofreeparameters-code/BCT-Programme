"""Re-derive the verdict from raw outputs (independent of analyze.py's bookkeeping)."""
import json, glob, os, numpy as np
base = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
for rc in ["0.08", "0.06", "0.045"]:
    pts = {}
    for f in glob.glob(f"{base}/out/bands_*_rc{rc}_h0.06_b1.5*.json"):
        for p in json.load(open(f))["pts"]:
            pts[tuple(np.round(p["K"], 8))] = p["lam"]
    l0 = max(v[0] for v in pts.values()); l1 = min(v[1] for v in pts.values())
    print(f"rc={rc}: unique K = {len(pts)}, max lam0 = {l0:.4f}, min lam1 = {l1:.4f}, ratio = {l1/l0:.4f}")
fin = json.load(open(f"{base}/out/final_numbers.json"))
X = fin["lam_ac"]["X"][0]; M0 = fin["max_lam0"][0]; m1 = fin["min_lam1"][0]; T = fin["triplet_G"][0]
c1 = abs(X / 9.6 - 1) < 0.10; c2 = m1 > 1.20 * M0; kill = (m1 <= M0) or not (7.5 <= X <= 11)
tri_val = abs(T / 46.2 - 1) < 0.03
bw_pair = max(fin["triplet_branches"]["GX"]["flat_pair_bw"], fin["triplet_branches"]["GL"]["flat_pair_bw"])
print(f"lam_ac(X)={X:.4f} within10%={c1} ; min1={m1:.4f} > 1.2*max0={1.2*M0:.4f}: {c2} ; SC-VB-3 kill={kill}")
print(f"triplet {T:.4f} within3%={tri_val} ; flat-pair bw={bw_pair:.4f} ; third-branch first step GX={fin['triplet_branches']['GX']['third_branch_first_step']:.3f}")
print("VERDICT:", "SC-VB-1" if (c1 and c2 and not kill) else "not SC-VB-1")

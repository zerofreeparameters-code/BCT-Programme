"""Gate VOID_BELLS -- convergence study at the high-symmetry points.
Usage: python study.py rc h beta [k]   -> out/study_rc{rc}_h{h}_b{beta}.json
"""
import sys, os, json, time, resource, subprocess, numpy as np
sys.path.insert(0, os.path.dirname(__file__))
import fem
rc, h, beta = sys.argv[1], sys.argv[2], sys.argv[3]
k = int(sys.argv[4]) if len(sys.argv) > 4 else 10
base = os.path.join(os.path.dirname(__file__), "..")
msh = f"{base}/meshes/rd_rc{rc}_h{h}_b{beta}.msh"
if not os.path.exists(msh):
    log = subprocess.run([sys.executable, f"{base}/scripts/mesh_rd.py", rc, h, beta, "2", msh],
                         capture_output=True, text=True).stdout
    open(msh + ".log", "w").write("\n".join(l for l in log.splitlines() if not l.startswith("Info")))
t0 = time.time()
m = fem.assemble(msh)
ta = time.time() - t0
b = 2 * np.pi / np.sqrt(2)          # 2 pi / a_c
pts = {"G": [0, 0, 0], "X": [b, 0, 0], "L": [b / 2] * 3, "W": [b, b / 2, 0], "K": [0.75 * b, 0.75 * b, 0],
       "s100_0.05": [0.05 * b, 0, 0], "s100_0.10": [0.10 * b, 0, 0],
       "s111_0.05": [0.05 * b / np.sqrt(3)] * 3, "s111_0.10": [0.10 * b / np.sqrt(3)] * 3}
res = {"rc": float(rc), "h": float(h), "beta": float(beta), "N": int(m["N"]), "ne": int(m["ne"]), "vol": float(m["vol"]),
       "t_assemble": ta, "eig": {}}
for name, K in pts.items():
    t1 = time.time()
    lam = fem.eig(m, K, k=k if not name.startswith("s") else 3)
    res["eig"][name] = list(map(float, lam))
    print(f"{name:10s} {time.time()-t1:6.1f}s", " ".join(f"{x:9.4f}" for x in lam), flush=True)
res["maxrss_MB"] = resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / 1024
res["t_total"] = time.time() - t0
print("N", m["N"], "ne", m["ne"], "vol", m["vol"], "maxrss MB", res["maxrss_MB"], "t", res["t_total"])
json.dump(res, open(f"{base}/out/study_rc{rc}_h{h}_b{beta}.json", "w"), indent=1)

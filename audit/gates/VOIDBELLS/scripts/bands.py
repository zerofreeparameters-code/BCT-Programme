"""Gate VOID_BELLS -- band structure on the path G-X-W-K-G-L and on an IBZ grid.
Usage: python bands.py rc h beta {path|ibz} nev   -> out/bands_{set}_rc.._h.._b...json
Checkpointed: re-running skips K-points already done.
"""
import sys, os, json, time, subprocess, numpy as np
sys.path.insert(0, os.path.dirname(__file__))
import fem
rc, h, beta, kset = sys.argv[1:5]
nev = int(sys.argv[5])
rev = len(sys.argv) > 6 and sys.argv[6] == "rev"   # second worker: reverse order, own file
base = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
b = 2 * np.pi / np.sqrt(2)
G = np.zeros(3); X = b * np.array([1, 0, 0.]); W = b * np.array([1, .5, 0]); Kp = b * np.array([.75, .75, 0])
L = b * np.array([.5, .5, .5])

def kpath():
    segs = [("G", G, "X", X, 12), ("X", X, "W", W, 6), ("W", W, "K", Kp, 4), ("K", Kp, "G", G, 12),
            ("G", G, "L", L, 10)]
    out = []; s = 0.0
    for (na, A, nb, B, n) in segs:
        for i in range(n + 1):
            if i == 0 and out and np.allclose(out[-1]["K"], A):
                continue
            K = A + (B - A) * i / n
            if out:
                s += np.linalg.norm(K - np.array(out[-1]["K"])) if i > 0 else 0.0
            lab = na if i == 0 else (nb if i == n else "")
            out.append({"K": list(map(float, K)), "s": float(s), "label": lab})
    return out

def kibz(n=8):
    out = []
    for i in range(n + 1):
        for j in range(i + 1):
            for l in range(j + 1):
                if i + j + l <= 1.5 * n + 1e-9:
                    out.append({"K": list(map(float, b * np.array([i, j, l]) / n)), "ijl": [i, j, l]})
    return out

def klocal():
    """refinement next to the extremal lines found on the IBZ grid (X, the X-W line, W)"""
    out = []
    for kx in (0.95, 1.0):
        for ky in (0.0, 0.1, 0.2, 0.3, 0.4, 0.5):
            for kz in (0.0, 0.05, 0.1):
                if kz <= ky + 1e-12 and kx + ky + kz <= 1.5 + 1e-12:
                    out.append({"K": list(map(float, b * np.array([kx, ky, kz])))})
    return out

pts = {"path": kpath, "ibz": kibz, "local": klocal}[kset]()
msh = f"{base}/meshes/rd_rc{rc}_h{h}_b{beta}.msh"
if not os.path.exists(msh):
    subprocess.run([sys.executable, f"{base}/scripts/mesh_rd.py", rc, h, beta, "2", msh],
                   capture_output=True, text=True)
fn = f"{base}/out/bands_{kset}_rc{rc}_h{h}_b{beta}" + ("_rev" if rev else "") + ".json"
if rev:
    pts = pts[::-1]
done = json.load(open(fn)) if os.path.exists(fn) else {"pts": []}
m = fem.assemble(msh)
done.update({"rc": float(rc), "h": float(h), "beta": float(beta), "N": int(m["N"]), "ne": int(m["ne"]),
             "vol": float(m["vol"]), "nev": nev})
have = {tuple(np.round(p["K"], 10)) for p in done["pts"]}
for p in pts:
    if tuple(np.round(p["K"], 10)) in have:
        continue
    t = time.time()
    lam = fem.eig(m, p["K"], k=nev)
    p["lam"] = list(map(float, lam)); p["t"] = time.time() - t
    done["pts"].append(p)
    json.dump(done, open(fn + ".tmp", "w")); os.replace(fn + ".tmp", fn)
    print(len(done["pts"]), "/", len(pts), np.round(np.array(p["K"]) / b, 4), np.round(lam[:6], 4),
          f"{p['t']:.1f}s", flush=True)
print("DONE", fn)

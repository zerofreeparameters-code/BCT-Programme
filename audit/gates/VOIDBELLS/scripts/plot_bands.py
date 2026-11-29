"""Band-structure figure from the touching-limit (rc -> 0) extrapolated path data."""
import os, sys, json, numpy as np
import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
sys.path.insert(0, os.path.dirname(__file__)); import analyze
base = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
path = analyze.combine("path", 6)
for r in path:
    if np.allclose(r["Kb"], 0):
        r["s"] = 0.0; r["label"] = "G"
path.sort(key=lambda r: r["s"])
fin = json.load(open(f"{base}/out/final_numbers.json"))
# rebuild the K-G segment end (Gamma appears twice on the path; dict-merge kept one copy)
s = [r["s"] for r in path]; lam = np.array([r["star"] for r in path])
G = [r for r in path if np.allclose(r["Kb"], 0)][0]
iK = [i for i, r in enumerate(path) if r["label"] == "K"][0]
sK = path[iK]["s"]; sG2 = sK + np.linalg.norm(path[iK]["K"])
iL = [i for i, r in enumerate(path) if r["label"] == "L"][0]
# split into the 5 segments for drawing
segs = []
order = sorted(range(len(path)), key=lambda i: path[i]["s"])
xs = []; ys = []
for r in path:
    if np.allclose(r["Kb"], 0):
        continue
    if r["Kb"][0] == r["Kb"][1] == r["Kb"][2]:      # G-L segment, shift by G position
        xs.append(sG2 + np.linalg.norm(r["K"])); ys.append(r["star"])
    else:
        xs.append(r["s"]); ys.append(r["star"])
xs = np.array(xs + [0.0, sG2]); ys = np.array(ys + [G["star"], G["star"]])
o = np.argsort(xs); xs, ys = xs[o], ys[o]
fig, ax = plt.subplots(figsize=(7.2, 4.6), dpi=200)
top0, bot1 = fin["max_lam0"][0], fin["min_lam1"][0]
ax.axhspan(top0, bot1, color="#e8e8e8", zorder=0, lw=0)
ax.text(xs[-1] * 0.995, (top0 + bot1) / 2, f"complete gap\n{top0:.2f} – {bot1:.2f}", ha="right", va="center",
        fontsize=8, color="#444444")
def draw(xx, yy, **kw):
    # break the line at the G point between K-G and G-L (same x, both are drawn)
    ax.plot(xx, yy, **kw)
for n in range(6):
    col = "#257de0" if n == 0 else ("#f47230" if n == 1 else "#8a8a8a")
    lw = 2.0 if n < 2 else 1.2
    lab = {0: "band 0 (acoustic)", 1: "band 1", 2: "bands 2–5"}.get(n)
    draw(xs, ys[:, n], color=col, lw=lw, label=lab, solid_capstyle="round")
ticks = {"Γ": 0.0, "X": [r["s"] for r in path if r["label"] == "X"][0],
         "W": [r["s"] for r in path if r["label"] == "W"][0], "K": sK, "Γ ": sG2, "L": sG2 + np.linalg.norm(path[iL]["K"])}
for t in ticks.values():
    ax.axvline(t, color="#cccccc", lw=0.8, zorder=0)
ax.set_xticks(list(ticks.values())); ax.set_xticklabels([k.strip() for k in ticks])
ax.set_xlim(0, ticks["L"]); ax.set_ylim(0, 72)
ax.set_ylabel("λ  (1/a²),  touching limit")
T = fin["triplet_G"][0]
ax.annotate(f"T1u triplet {T:.2f}\n(2 flat branches + 1 dispersive)", xy=(0.0, T), xytext=(5.0, 33),
            fontsize=8, color="#444444", arrowprops=dict(arrowstyle="-", color="#999999", lw=0.8))
ax.set_title("FCC touching-sphere void, Neumann Laplacian (P2 FEM, rc→0)", fontsize=10)
for sp in ("top", "right"):
    ax.spines[sp].set_visible(False)
ax.legend(loc="upper right", fontsize=8, frameon=False)
fig.tight_layout(); fig.savefig(f"{base}/out/bands_touching_limit.png")
print("saved")

"""Gate VOID_BELLS -- body-fitted periodic tetrahedral mesh of the FCC void network.

Primitive rhombohedral cell of the FCC lattice (nearest-neighbour spacing a = 1),
origin on a sphere centre, spheres of radius R' = (1+eps)/2 at the 8 corners.
eps > 0 (slight overlap) regularises the point contacts so OpenCASCADE booleans and
the mesher are non-degenerate; the touching limit eps -> 0 is taken by extrapolation.
The mesh is made periodic on the three pairs of cell faces (translations a1,a2,a3).
Usage: python mesh_fcc.py eps h hw order out.msh
"""
import sys, numpy as np, gmsh

eps = float(sys.argv[1]); h = float(sys.argv[2]); hw = float(sys.argv[3])
order = int(sys.argv[4]); out = sys.argv[5]
s2 = np.sqrt(2.0)
A = np.array([[0, 1, 1], [1, 0, 1], [1, 1, 0]], float).T / s2   # columns a1,a2,a3 ; |a_i| = 1
Ainv = np.linalg.inv(A)
Rp = 0.5 * (1.0 + eps)

gmsh.initialize()
gmsh.option.setNumber("General.Terminal", 1)
gmsh.option.setNumber("General.NumThreads", 2)
gmsh.model.add("fccvoid")
occ = gmsh.model.occ
P = {}
for i in (0, 1):
    for j in (0, 1):
        for k in (0, 1):
            x = A @ np.array([i, j, k], float)
            P[(i, j, k)] = occ.addPoint(*x)
L = {}
def line(p, q):
    key = tuple(sorted((p, q)))
    if key not in L:
        L[key] = occ.addLine(P[key[0]], P[key[1]])
    return L[key] if key == (p, q) else -L[key]
def face(c):  # c: list of 4 corner keys in cyclic order
    loop = occ.addCurveLoop([line(c[n], c[(n + 1) % 4]) for n in range(4)])
    return occ.addPlaneSurface([loop])
F = []
for ax in range(3):
    for v in (0, 1):
        o = [a for a in range(3) if a != ax]
        cs = []
        for (p, q) in ((0, 0), (1, 0), (1, 1), (0, 1)):
            key = [0, 0, 0]; key[ax] = v; key[o[0]] = p; key[o[1]] = q
            cs.append(tuple(key))
        F.append(face(cs))
sl = occ.addSurfaceLoop(F)
vol = occ.addVolume([sl])
balls = [(3, occ.addSphere(*(A @ np.array(key, float)), Rp)) for key in P]
res, _ = occ.cut([(3, vol)], balls)
occ.synchronize()
vols = gmsh.model.getEntities(3)
assert len(vols) == 1, vols
vtag = vols[0][1]
gmsh.model.addPhysicalGroup(3, [vtag], 1)

# classify boundary surfaces: cell-face windows vs sphere patches
bnd = gmsh.model.getBoundary([(3, vtag)], oriented=False)
faces = {(ax, v): [] for ax in range(3) for v in (0, 1)}
sph = []
for (d, t) in bnd:
    c = np.array(occ.getCenterOfMass(2, t))
    u = Ainv @ c
    typ = gmsh.model.getType(2, t)
    hit = None
    if typ == "Plane":
        for ax in range(3):
            for v in (0, 1):
                if abs(u[ax] - v) < 1e-7:
                    hit = (ax, v)
    if hit is None:
        sph.append(t)
    else:
        faces[hit].append((t, c))
for ax in range(3):
    for (ts, cs) in faces[(ax, 1)]:
        best = min(faces[(ax, 0)], key=lambda m: np.linalg.norm(m[1] + A[:, ax] - cs))
        assert np.linalg.norm(best[1] + A[:, ax] - cs) < 1e-6
        T = np.eye(4); T[:3, 3] = A[:, ax]
        gmsh.model.mesh.setPeriodic(2, [ts], [best[0]], list(T.ravel()))
nwin = sum(len(v) for v in faces.values())
print("windows on cell faces:", nwin, "sphere patches:", len(sph))

# size field: refine near sphere-sphere intersection circles (the regularised contacts)
win_curves = set()
for key, lst in faces.items():
    for (t, c) in lst:
        for (d, ct) in gmsh.model.getBoundary([(2, t)], oriented=False):
            win_curves.add(abs(ct))
cc = set()
for t in sph:
    for (d, ct) in gmsh.model.getBoundary([(2, t)], oriented=False):
        cc.add(abs(ct))
contact_curves = sorted(c for c in cc if c not in win_curves)
print("contact curves:", len(contact_curves))
fd = gmsh.model.mesh.field.add("Distance")
gmsh.model.mesh.field.setNumbers(fd, "CurvesList", contact_curves)
gmsh.model.mesh.field.setNumber(fd, "Sampling", 200)
ft = gmsh.model.mesh.field.add("Threshold")
gmsh.model.mesh.field.setNumber(ft, "InField", fd)
gmsh.model.mesh.field.setNumber(ft, "SizeMin", hw)
gmsh.model.mesh.field.setNumber(ft, "SizeMax", h)
gmsh.model.mesh.field.setNumber(ft, "DistMin", 0.0)
gmsh.model.mesh.field.setNumber(ft, "DistMax", 0.12)
gmsh.model.mesh.field.setAsBackgroundMesh(ft)
gmsh.option.setNumber("Mesh.MeshSizeExtendFromBoundary", 0)
gmsh.option.setNumber("Mesh.MeshSizeFromPoints", 0)
gmsh.option.setNumber("Mesh.MeshSizeFromCurvature", 0)
gmsh.option.setNumber("Mesh.Algorithm", 6)
gmsh.option.setNumber("Mesh.Algorithm3D", 1)
gmsh.option.setNumber("Mesh.Optimize", 1)
gmsh.option.setNumber("Mesh.OptimizeNetgen", 1)
gmsh.model.mesh.generate(3)
if order > 1:
    gmsh.option.setNumber("Mesh.HighOrderOptimize", 2)
    gmsh.model.mesh.setOrder(order)
gmsh.option.setNumber("Mesh.MshFileVersion", 4.1)
gmsh.option.setNumber("Mesh.SaveAll", 0)
gmsh.write(out)
et, etags, _ = gmsh.model.mesh.getElements(3)
print("tets:", sum(len(x) for x in etags))
gmsh.finalize()

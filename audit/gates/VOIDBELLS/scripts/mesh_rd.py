"""Gate VOID_BELLS -- body-fitted periodic tetrahedral mesh of the FCC void network,
Wigner-Seitz (rhombic-dodecahedron) cell centred on one sphere.

Units: a = 1 = nearest-neighbour spacing = sphere diameter (cube edge a_c = sqrt 2).
Sphere radius R = 1/2 (times 1 - 1e-6, so the sphere is not exactly tangent to the
cell faces -- a 5e-7 change, numerically irrelevant, that keeps OpenCASCADE away from a
tangency).  The 12 contact points are the 12 face centres of the cell.  Each contact is
regularised by a coaxial cylindrical "plug" of radius rc (Neumann wall) removing the
part of the thin contact film with rho < rc; removed volume = 6 pi rc^4 per cell
(to leading order), so the touching limit rc -> 0 is approached as rc^4.
Usage: python mesh_rd.py rc h beta order out.msh
   h    : bulk element size;   beta : film sizing, size = beta * (local film thickness)
"""
import sys, numpy as np, gmsh, itertools

rc = float(sys.argv[1]); h = float(sys.argv[2]); beta = float(sys.argv[3])
order = int(sys.argv[4]); out = sys.argv[5]
ac = np.sqrt(2.0)
R = 0.5 * (1 - 1e-6)

# 12 nearest-neighbour vectors (|t| = 1)
NN = []
for p, q in ((0, 1), (0, 2), (1, 2)):
    for sp_, sq in itertools.product((1, -1), repeat=2):
        t = np.zeros(3); t[p] = sp_; t[q] = sq
        NN.append((t * ac / 2, p, q, sp_, sq))

gmsh.initialize()
gmsh.option.setNumber("General.Terminal", 1)
gmsh.option.setNumber("General.NumThreads", 2)
gmsh.model.add("rdvoid")
occ = gmsh.model.occ
PT = {}
def pt(x):
    key = tuple(np.round(x, 9))
    if key not in PT:
        PT[key] = occ.addPoint(*x)
    return PT[key]
LN = {}
def ln(a, b):
    k = (min(a, b), max(a, b))
    if k not in LN:
        LN[k] = occ.addLine(k[0], k[1])
    return LN[k] if a == k[0] else -LN[k]
faces = []
for (t, p, q, sp_, sq) in NN:
    r = 3 - p - q
    e = np.eye(3)
    op = ac / 2 * sp_ * e[p]; oq = ac / 2 * sq * e[q]
    tp = ac / 4 * (sp_ * e[p] + sq * e[q] + e[r]); tm = ac / 4 * (sp_ * e[p] + sq * e[q] - e[r])
    vs = [pt(op), pt(tp), pt(oq), pt(tm)]
    loop = occ.addCurveLoop([ln(vs[n], vs[(n + 1) % 4]) for n in range(4)])
    faces.append(occ.addPlaneSurface([loop]))
vol = occ.addVolume([occ.addSurfaceLoop(faces)])
ball = occ.addSphere(0, 0, 0, R)
plugs = []
seen = []
for (t, *_) in NN:
    u = t / np.linalg.norm(t)
    if any(np.allclose(u, -v) for v in seen):
        continue
    seen.append(u)
    # one cylinder through the centre per +-t pair: its seam generator hits both faces at
    # points related by the translation t, so the rim circles are exact periodic images
    plugs.append((3, occ.addCylinder(*(-0.7 * u), *(1.4 * u), rc)))
tool, _ = occ.fuse([(3, ball)], plugs)
res, _ = occ.cut([(3, vol)], tool)
occ.synchronize()
vols = gmsh.model.getEntities(3)
assert len(vols) == 1, vols
vtag = vols[0][1]
gmsh.model.addPhysicalGroup(3, [vtag], 1)
volume = occ.getMass(3, vtag)
print("void volume in cell:", volume, " touching value:", (1 - np.pi / (3 * np.sqrt(2))) * ac ** 3 / 4,
      " expected removed ~6 pi rc^4 =", 6 * np.pi * rc ** 4)

# periodic face pairs: face with normal +t <-> face with normal -t
bnd = [t for (d, t) in gmsh.model.getBoundary([(3, vtag)], oriented=False)]
cellf = {}
others = []
for s in bnd:
    c = np.array(occ.getCenterOfMass(2, s))
    hit = None
    if gmsh.model.getType(2, s) == "Plane":
        for n, (t, *_) in enumerate(NN):
            if abs(c @ t - 0.5) < 1e-7:
                hit = n
    if hit is None:
        others.append(s)
    else:
        cellf.setdefault(hit, []).append((s, c))
assert len(cellf) == 12 and all(len(v) == 1 for v in cellf.values()), cellf
done = set()
for n, (t, *_) in enumerate(NN):
    m = [k for k, (tt, *_) in enumerate(NN) if np.allclose(tt, -t)][0]
    if n in done or m in done:
        continue
    # slave = face with normal +t (n), master = face with normal -t (m); x_slave = x_master + t
    T = np.eye(4); T[:3, 3] = t
    gmsh.model.mesh.setPeriodic(2, [cellf[n][0][0]], [cellf[m][0][0]], list(T.ravel()))
    done |= {n, m}
print("periodic pairs:", len(done) // 2)

# film sizing: distance to the plug rims on the cell faces
rims = set()
for n in cellf:
    for (d, ct) in gmsh.model.getBoundary([(2, cellf[n][0][0])], oriented=False):
        if gmsh.model.getType(1, abs(ct)) != "Line":
            rims.add(abs(ct))
rims = sorted(rims)
print("rim curves:", len(rims))
fd = gmsh.model.mesh.field.add("Distance")
gmsh.model.mesh.field.setNumbers(fd, "CurvesList", rims)
gmsh.model.mesh.field.setNumber(fd, "Sampling", 400)
fm = gmsh.model.mesh.field.add("MathEval")
# film thickness at radius rho from contact, rho ~ rc + d : T = rho^2 (R = 1/2)
gmsh.model.mesh.field.setString(fm, "F", f"Min({h}, Max({beta}*({rc}+F{fd})^2, {0.6*beta*rc*rc}))")
gmsh.model.mesh.field.setAsBackgroundMesh(fm)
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
gmsh.write(out)
et, etags, _ = gmsh.model.mesh.getElements(3)
print("tets:", sum(len(x) for x in etags))
q = gmsh.model.mesh.getElementQualities(etags[0], "minSICN")
print("minSICN min/1%%: %.3f %.3f" % (q.min(), np.percentile(q, 1)))
gmsh.finalize()

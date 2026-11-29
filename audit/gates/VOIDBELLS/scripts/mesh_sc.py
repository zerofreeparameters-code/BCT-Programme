"""Validation geometry (literature check): simple-cubic array of rigid spheres, pitch a = 1,
sphere radius r (no contacts), periodic cube cell with the sphere at its centre.
Usage: python mesh_sc.py r h order out.msh
"""
import sys, numpy as np, gmsh
r = float(sys.argv[1]); h = float(sys.argv[2]); order = int(sys.argv[3]); out = sys.argv[4]
gmsh.initialize(); gmsh.option.setNumber("General.Terminal", 0)
occ = gmsh.model.occ
box = occ.addBox(0, 0, 0, 1, 1, 1); sph = occ.addSphere(.5, .5, .5, r)
occ.cut([(3, box)], [(3, sph)]); occ.synchronize()
v = gmsh.model.getEntities(3)[0][1]
for ax in range(3):
    lo = hi = None
    for (d, s) in gmsh.model.getBoundary([(3, v)], oriented=False):
        c = occ.getCenterOfMass(2, s)
        if gmsh.model.getType(2, s) == "Plane":
            if abs(c[ax]) < 1e-9: lo = s
            if abs(c[ax] - 1) < 1e-9: hi = s
    T = np.eye(4); T[ax, 3] = 1
    gmsh.model.mesh.setPeriodic(2, [hi], [lo], list(T.ravel()))
gmsh.option.setNumber("Mesh.MeshSizeMax", h); gmsh.option.setNumber("Mesh.MeshSizeMin", h / 3)
gmsh.option.setNumber("Mesh.MeshSizeFromCurvature", 24)
gmsh.model.mesh.generate(3)
if order > 1:
    gmsh.option.setNumber("Mesh.HighOrderOptimize", 2); gmsh.model.mesh.setOrder(order)
gmsh.write(out); gmsh.finalize()

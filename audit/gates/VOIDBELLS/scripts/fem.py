"""Gate VOID_BELLS -- isoparametric P2 (10-node tet) FEM for the Neumann Laplacian on the
FCC void with Bloch conditions.  u = exp(iK.x) w, w periodic on the primitive cell:
   A(K) = S + i sum_k K_k (D_k - D_k^T) + |K|^2 M ,   A w = lambda M w
S_ij = int grad phi_i . grad phi_j,  M_ij = int phi_i phi_j,  D_k[i,j] = int phi_i d_k phi_j.
Neumann (no-flow) on sphere surfaces is the natural condition of this weak form.
Basis functions, quadrature and Jacobians come from the gmsh API (no hand node ordering).
"""
import numpy as np, scipy.sparse as sp, gmsh
from scipy.spatial import cKDTree

s2 = np.sqrt(2.0)
AL = np.array([[0, 1, 1], [1, 0, 1], [1, 1, 0]], float).T / s2   # columns a1,a2,a3
ALinv = np.linalg.inv(AL)

def assemble(msh, quad="Gauss6", cell="rd", keep=False):
    gmsh.initialize(); gmsh.option.setNumber("General.Terminal", 0)
    gmsh.open(msh)
    ntags, ncoord, _ = gmsh.model.mesh.getNodes()
    X = ncoord.reshape(-1, 3)
    idx = {t: n for n, t in enumerate(ntags)}
    etype = 11
    etags, enodes = gmsh.model.mesh.getElementsByType(etype)
    ne = len(etags); nb = 10
    conn = np.array([idx[t] for t in enodes]).reshape(ne, nb)
    lc, w = gmsh.model.mesh.getIntegrationPoints(etype, quad)
    nq = len(w)
    _, bf, _ = gmsh.model.mesh.getBasisFunctions(etype, lc, "Lagrange")
    _, gbf, _ = gmsh.model.mesh.getBasisFunctions(etype, lc, "GradLagrange")
    bf = bf.reshape(nq, nb); gbf = gbf.reshape(nq, nb, 3)
    jac, det, _ = gmsh.model.mesh.getJacobians(etype, lc)
    gmsh.finalize()
    jac = jac.reshape(ne, nq, 3, 3); det = det.reshape(ne, nq)
    assert (det > 0).all(), "non-positive Jacobian"
    # gmsh stores jac[e,q,i,j] = d x_j / d u_i ; inv(jac)[j,i] = d u_i / d x_j.
    Se = np.empty((ne, nb, nb)); Me = np.empty((ne, nb, nb)); De = [np.empty((ne, nb, nb)) for _ in range(3)]
    ch = 4000
    for c0 in range(0, ne, ch):
        sl = slice(c0, min(ne, c0 + ch))
        Jinv = np.linalg.inv(jac[sl])
        G = np.einsum('eqji,qbi->eqbj', Jinv, gbf)    # physical gradients (e,q,b,3)
        if c0 == 0:   # check: gradient of the coordinate field must be the identity
            gx = np.einsum('eqbj,ebk->eqjk', G, X[conn[sl]])
            err = np.abs(gx - np.eye(3)).max(); assert err < 1e-8, err
        wd = det[sl] * w[None, :]
        Se[sl] = np.einsum('eq,eqaj,eqbj->eab', wd, G, G)
        Me[sl] = np.einsum('eq,qa,qb->eab', wd, bf, bf)
        for k in range(3):
            De[k][sl] = np.einsum('eq,qa,eqb->eab', wd, bf, G[..., k])
    vol = (det * w[None, :]).sum()
    del jac
    # periodic identification by coordinates: union-find over all lattice translations t
    # that map a mesh node onto another mesh node (cell faces, edges, vertices)
    if cell == "prim":
        T = [AL[:, k] for k in range(3)]
    elif cell == "sc":   # validation case: simple cubic, pitch 1
        T = [np.eye(3)[k] for k in range(3)]
    else:  # Wigner-Seitz cell: the 12 nearest-neighbour vectors
        T = [AL @ np.array(v, float) for v in
             [(1,0,0),(0,1,0),(0,0,1),(1,-1,0),(1,0,-1),(0,1,-1)]]
    T = T + [-t for t in T]
    tree = cKDTree(X)
    par = np.arange(len(X))
    def find(i):
        while par[i] != i:
            par[i] = par[par[i]]; i = par[i]
        return i
    nmatch = 0
    for t in T:
        d, j = tree.query(X - t, distance_upper_bound=1e-7)
        ok = np.where(np.isfinite(d))[0]
        nmatch += len(ok)
        for i in ok:
            a, b = find(i), find(j[i])
            if a != b:
                par[max(a, b)] = min(a, b)
    rep = np.array([find(i) for i in range(len(X))])
    used = np.zeros(len(X), bool); used[rep[conn].ravel()] = True
    dof = -np.ones(len(X), int); dof[np.where(used)[0]] = np.arange(used.sum())
    cd = dof[rep[conn]]                           # (ne,nb)
    N = used.sum()
    I = np.repeat(cd, nb, axis=1).ravel(); J = np.tile(cd, (1, nb)).ravel()
    mk = lambda E: sp.csr_matrix((E.ravel(), (I, J)), shape=(N, N))
    S = mk(Se); M = mk(Me); C = [mk(De[k] - De[k].transpose(0, 2, 1)) for k in range(3)]
    if keep:
        return dict(S=S, M=M, C=C, vol=vol, N=N, ne=ne, nmatch=nmatch, nnodes=len(X),
                    X=X, conn=conn, cd=cd, Me=Me)
    del Se, Me, De
    return dict(S=S, M=M, C=C, vol=vol, N=N, ne=ne, nmatch=nmatch, nnodes=len(X))

def save(m, fn):
    sp.save_npz(fn + "_S.npz", m["S"]); sp.save_npz(fn + "_M.npz", m["M"])
    for k in range(3):
        sp.save_npz(fn + f"_C{k}.npz", m["C"][k])
    np.save(fn + "_meta.npy", np.array([m["vol"], m["N"], m["ne"]]))

def load(fn):
    S = sp.load_npz(fn + "_S.npz"); M = sp.load_npz(fn + "_M.npz")
    C = [sp.load_npz(fn + f"_C{k}.npz") for k in range(3)]
    vol, N, ne = np.load(fn + "_meta.npy")
    return dict(S=S, M=M, C=C, vol=vol, N=int(N), ne=int(ne))

def eig(m, K, k=8, sigma=-1.0, tol=1e-10, vecs=False):
    from sksparse.cholmod import cho_factor
    from scipy.sparse.linalg import eigsh, LinearOperator
    K = np.asarray(K, float)
    A = (m["S"] + 1j * (K[0] * m["C"][0] + K[1] * m["C"][1] + K[2] * m["C"][2])
         + (K @ K) * m["M"]).tocsc()
    F = cho_factor((A - sigma * m["M"]).tocsc())
    N = A.shape[0]
    op = LinearOperator((N, N), matvec=lambda x: F.solve(x.astype(complex)), dtype=complex)
    rng = np.random.default_rng(0)
    v0 = rng.standard_normal(N) + 1j * rng.standard_normal(N)
    r = eigsh(A, k=k, M=m["M"].astype(complex), sigma=sigma, OPinv=op, which="LM",
              tol=tol, v0=v0, ncv=max(3 * k, 40), return_eigenvectors=vecs)
    del F, op
    import gc; gc.collect()
    if vecs:
        lam, V = r; o = np.argsort(lam.real); return lam.real[o], V[:, o]
    return np.sort(np.real(r))

"""QICE geometry: turns the two cell complexes of ice_complex.py into finite tori with ANY period lattice.
M = 3x3 integer matrix, rows = period vectors in primitive FCC coordinates.  conv(m) = m conventional cubes per side.
Writes plain-text tables for the C codes."""
import sys, itertools, os
import numpy as np
QICE = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'))   # the folder that holds ice_complex.py
sys.path.append(QICE)                       # append, never insert: nothing there can shadow the standard library
import ice_complex as ic

CX = {'void': ic.void_complex(), 'dia': ic.pyrochlore_complex()}
CONV = np.array([[-1, 1, 1], [1, -1, 1], [1, 1, -1]])      # conventional cube edges in primitive coordinates

def conv(m): return m * CONV

def hnf(M):
    """row-style Hermite normal form (upper triangular, positive diagonal) of an integer matrix"""
    A = [list(map(int, r)) for r in M]; n = 3; row = 0
    for c in range(n):
        while True:
            nz = [r for r in range(row, n) if A[r][c] != 0]
            if len(nz) == 0: raise ValueError('singular')
            p = min(nz, key=lambda r: abs(A[r][c])); A[row], A[p] = A[p], A[row]
            done = True
            for r in range(row + 1, n):
                f = A[r][c] // A[row][c]
                A[r] = [x - f * y for x, y in zip(A[r], A[row])]
                if A[r][c] != 0: done = False
            if done: break
        if A[row][c] < 0: A[row] = [-x for x in A[row]]
        for r in range(row):
            f = A[r][c] // A[row][c]; A[r] = [x - f * y for x, y in zip(A[r], A[row])]
        row += 1
    return np.array(A)

class Torus:
    def __init__(self, name, M):
        cx = CX[name]; self.cx, self.name = cx, name
        self.M = np.array(M, int); H = self.H = hnf(self.M)
        self.cells = np.array(list(itertools.product(range(H[0, 0]), range(H[1, 1]), range(H[2, 2]))))
        self.Nc = len(self.cells); nc = self.Nc
        self.n0, self.n1, self.n2, self.nl = cx.n0, cx.n1, cx.n2, len(cx.plaqs[0])
        self.N0, self.N1, self.N2 = nc * cx.n0, nc * cx.n1, nc * cx.n2
        base = np.arange(nc)
        def idx(off): return self.index(self.cells + np.asarray(off))
        self.tail = np.zeros((nc, cx.n1), int); self.head = np.zeros((nc, cx.n1), int)
        for j, (t, R, h) in enumerate(cx.links):
            self.tail[:, j] = idx(R) * cx.n0 + t; self.head[:, j] = base * cx.n0 + h
        self.tail, self.head = self.tail.ravel(), self.head.ravel()
        self.dvec = np.tile(cx.dvec, (nc, 1))
        self.pl = np.zeros((nc, cx.n2, self.nl), int); self.ps = np.zeros((nc, cx.n2, self.nl), int)
        for p, lst in enumerate(cx.plaqs):
            for q, (j, R, s) in enumerate(lst):
                self.pl[:, p, q] = idx(R) * cx.n1 + j; self.ps[:, p, q] = s
        self.pl, self.ps = self.pl.reshape(-1, self.nl), self.ps.reshape(-1, self.nl)
        # sublattice positions relative to the cell origin
        self.lpos = np.array([cx.node_pos[h] - cx.dvec[j] / 2 for j, (t, R, h) in enumerate(cx.links)])
        pp = []
        for lst in cx.plaqs:
            pp.append(np.mean([ic.cart(R) + self.lpos[j] for (j, R, s) in lst], axis=0))
        self.ppos = np.array(pp)
        self.vol = nc / 4.0                                   # in conventional cubes
        # wave vectors: characters exp(2 pi i r M^-1 n)
        HT = hnf(self.H.T)
        ns = np.array(list(itertools.product(range(HT[0, 0]), range(HT[1, 1]), range(HT[2, 2]))))
        Hinv = np.linalg.inv(self.H.astype(float))
        self.qred = (Hinv @ ns.T).T                           # phase = 2 pi * cells . qred
        self.qcart = 2 * np.pi * (ic.PRIM_INV @ self.qred.T).T
        assert len(self.qred) == nc
        ph = np.exp(2j * np.pi * (self.M @ self.qred.T)); assert np.allclose(ph, 1)
    def index(self, n):
        n = np.array(n, int).reshape(-1, 3).copy(); H = self.H
        for r in range(3):
            f = np.floor_divide(n[:, r], H[r, r]); n -= f[:, None] * H[r][None, :]
        return (n[:, 0] * H[1, 1] + n[:, 1]) * H[2, 2] + n[:, 2]
    def Phi(self, E):
        """total polarisation in units of Lc/4 (integers)"""
        return np.rint(E @ self.dvec * 4 / ic.Lc).astype(int)
    def write(self, fn):
        with open(fn, 'w') as f:
            f.write(f"{self.N0} {self.N1} {self.N2} {self.nl} {self.Nc} {self.n1} {self.n2}\n")
            d = np.rint(self.dvec * 4 / ic.Lc).astype(int)
            for l in range(self.N1): f.write(f"{self.tail[l]} {self.head[l]} {d[l,0]} {d[l,1]} {d[l,2]}\n")
            for p in range(self.N2):
                f.write(' '.join(map(str, self.pl[p])) + ' ' + ' '.join(map(str, self.ps[p])) + '\n')
            # one q of each +-q pair, first entry q = 0
            keep = self.qhalf()
            f.write(f"{len(keep)}\n")
            for k in keep: f.write(f"{k} " + ' '.join('%.17g' % x for x in self.qred[k]) + '\n')
            for c in self.cells: f.write(f"{c[0]} {c[1]} {c[2]}\n")
    def qhalf(self):
        seen = {}; keep = []
        key = lambda v: tuple(np.rint(np.mod(v * 1.0, 1.0) * 1e6).astype(int) % 1000000)
        for k, v in enumerate(self.qred):
            if key(-v) in seen: continue
            seen[key(v)] = k; keep.append(k)
        return keep

if __name__ == '__main__':
    out = os.path.join(QICE, 'work', 'geom')
    for nm, ms in (('void', (1, 2, 3, 4, 5)), ('dia', (1, 2, 3, 4, 5, 6))):
        for m in ms:
            T = Torus(nm, conv(m)); T.write(f"{out}/{nm}_c{m}.txt")
            print(nm, m, T.N0, T.N1, T.N2, 'len d', np.linalg.norm(T.dvec[0]))
    T = Torus('dia', 2 * np.eye(3, dtype=int)); T.write(f"{out}/dia_p2.txt"); print('dia p2', T.N1, T.N2)

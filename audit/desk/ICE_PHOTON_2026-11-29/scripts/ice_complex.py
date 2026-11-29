#!/usr/bin/env python3
"""
ICE_PHOTON desk-check (29 Nov 2026) — shared module: the two cell complexes.

(1) VOID complex: the FCC void network as the gauge complex.
      nodes      = voids (1 octahedral O + 2 tetrahedral T+, T- per primitive cell)
      links      = triangular windows between an O and a T void (8 per cell), oriented O -> T
      plaquettes = the 4-window loops O-T-O-T around each FCC nearest-neighbour bond (6 per cell)
      3-cells    = FCC sites (1 per cell; the dual cell is a rhombic dodecahedron with 12 rhombic plaquettes)
    This is the dual of the tetrahedral-octahedral honeycomb; it is the graph used by Gates ICE (CN-ICE-01),
    DL and DL-BETA (3 nodes, 8 spatial links per cell).
(2) PYROCHLORE control: quantum spin ice in gauge language — nodes = diamond sites (the tetrahedra of the
    pyrochlore lattice), links = diamond bonds (the pyrochlore spins), plaquettes = hexagonal rings.

Units: FCC nearest-neighbour distance a = 1 (sphere diameter 2R = a), conventional cube edge Lc = sqrt 2.
Bloch convention: a field on (basis b, cell R) carries exp(i k . R).
"""
import itertools
import numpy as np

Lc = np.sqrt(2.0)
PRIM = Lc * np.array([[0.0, 0.5, 0.5], [0.5, 0.0, 0.5], [0.5, 0.5, 0.0]])   # rows a1, a2, a3 ; |a_i| = 1
PRIM_INV = np.linalg.inv(PRIM)
OFFS = [np.array(n) for n in itertools.product(range(-2, 3), repeat=3)]

def cart(n):
    return np.asarray(n, float) @ PRIM

class Complex:
    """nodes: basis positions; links: (tail_basis, tail_off, head_basis, head_off=0);
    plaqs: list of [(link_j, cell_off, sign), ...]; cells: list of [(plaq_p, cell_off, sign), ...] (optional)"""
    def __init__(self, name, node_pos, node_type, links, plaqs, cells=None):
        self.name, self.node_pos, self.node_type = name, node_pos, node_type
        self.links, self.plaqs, self.cells = links, plaqs, cells
        self.n0, self.n1, self.n2 = len(node_pos), len(links), len(plaqs)
        self.n3 = len(cells) if cells is not None else None
        # link displacement vectors (tail -> head), Cartesian
        self.dvec = np.array([node_pos[h] - (node_pos[t] + cart(R)) for (t, R, h) in links])

    def d0(self, k):
        M = np.zeros((self.n1, self.n0), complex)
        for j, (t, R, h) in enumerate(self.links):
            M[j, h] += 1.0
            M[j, t] -= np.exp(1j * k @ cart(R))
        return M

    def d1(self, k):
        M = np.zeros((self.n2, self.n1), complex)
        for p, lst in enumerate(self.plaqs):
            for (j, R, s) in lst:
                M[p, j] += s * np.exp(1j * k @ cart(R))
        return M

    def d2(self, k):
        M = np.zeros((self.n3, self.n2), complex)
        for c, lst in enumerate(self.cells):
            for (p, R, s) in lst:
                M[c, p] += s * np.exp(1j * k @ cart(R))
        return M

def _find_link(links, tail_b, tail_cell, head_b, head_cell):
    """locate the link instance joining (tail_b, tail_cell) -> (head_b, head_cell); returns (j, cell_offset_of_instance)"""
    for j, (t, R, h) in enumerate(links):
        if t == tail_b and h == head_b and np.array_equal(np.asarray(tail_cell) - np.asarray(head_cell), R):
            return j, np.asarray(head_cell)
    raise KeyError("link not found")

def void_complex():
    node_pos = [Lc * np.array([0.5, 0.5, 0.5]), Lc * np.array([0.25, 0.25, 0.25]), Lc * np.array([0.75, 0.75, 0.75])]
    node_type = ['O', 'T+', 'T-']
    rOT = np.sqrt(6) / 4                         # O-T window-to-window centre distance (a = 1)
    links = []
    for t in (1, 2):
        for R in OFFS:
            if abs(np.linalg.norm(node_pos[0] + cart(R) - node_pos[t]) - rOT) < 1e-9:
                links.append((0, R, t))
    assert len(links) == 8, len(links)
    # plaquettes: 4-cycles around the 6 FCC bonds from the site at the origin
    bonds = []
    for n in OFFS:
        if abs(np.linalg.norm(cart(n)) - 1.0) < 1e-9:
            first = next(x for x in n if x != 0)
            if first > 0: bonds.append(n)
    assert len(bonds) == 6
    r_void = {0: Lc / 2, 1: np.sqrt(3) / 4 * Lc, 2: np.sqrt(3) / 4 * Lc}   # centre-to-vertex distances
    plaqs = []
    for b in bonds:
        s0, s1 = np.zeros(3), cart(b)
        u = s1 / np.linalg.norm(s1); m = s1 / 2
        e1 = np.cross(u, [1.0, 0.3, 0.1]); e1 /= np.linalg.norm(e1); e2 = np.cross(u, e1)
        around = []
        for bt in range(3):
            for R in OFFS:
                pos = node_pos[bt] + cart(R)
                if abs(np.linalg.norm(pos - s0) - r_void[bt]) < 1e-9 and abs(np.linalg.norm(pos - s1) - r_void[bt]) < 1e-9:
                    w = pos - m
                    around.append((np.arctan2(w @ e2, w @ e1), bt, R))
        assert len(around) == 4 and sorted(x[1] == 0 for x in around).count(True) == 2, around
        around.sort(key=lambda x: x[0])                       # counter-clockwise about u
        lst = []
        for i in range(4):
            _, b1, R1 = around[i]; _, b2, R2 = around[(i + 1) % 4]
            if b1 == 0:   j, cell = _find_link(links, 0, R1, b2, R2); s = +1     # traversal O -> T
            else:         j, cell = _find_link(links, 0, R2, b1, R1); s = -1     # traversal T -> O
            lst.append((j, cell, s))
        plaqs.append(lst)
    # 3-cell: the rhombic dodecahedron around the site at the origin: 12 rhombi = 6 bonds x (outward, inward)
    cell = []
    for p, b in enumerate(bonds):
        cell.append((p, np.zeros(3, int), +1))                # bond 0 -> b : normal u points away from the site
        cell.append((p, -np.asarray(b), -1))                  # bond -b -> 0 : normal points into the site
    return Complex('void (FCC O/T network)', node_pos, node_type, links, plaqs, [cell])

def pyrochlore_complex():
    """quantum spin ice in gauge language: diamond sites (A at 0, B at Lc/4 (1,1,1)), links A -> B, hexagon plaquettes."""
    node_pos = [np.zeros(3), Lc * np.array([0.25, 0.25, 0.25])]
    node_type = ['A', 'B']
    rAB = np.sqrt(3) / 4 * Lc
    links = [(0, R, 1) for R in OFFS if abs(np.linalg.norm(cart(R) - node_pos[1]) - rAB) < 1e-9]
    assert len(links) == 4
    # enumerate hexagonal rings through the A site at the origin, then reduce modulo translation
    def nbrs(b, R):
        out = []
        for (t, Rl, h) in links:
            if b == 1 and h == 1: out.append((0, tuple(np.asarray(R) + Rl)))
            if b == 0 and t == 0: out.append((1, tuple(np.asarray(R) - Rl)))
        return out
    start = (0, (0, 0, 0)); rings = set()
    def dfs(path):
        if len(path) == 6:
            if start in nbrs(*path[-1]): rings.add(frozenset(path))
            return
        for nb in nbrs(*path[-1]):
            if nb not in path: dfs(path + [nb])
    dfs([start])
    # canonical representative modulo translation: shift so that the lexicographically smallest A node sits at the origin
    canon = set()
    for ring in rings:
        As = sorted(R for (b, R) in ring if b == 0)
        shift = np.asarray(As[0])
        canon.add(frozenset((b, tuple(np.asarray(R) - shift)) for (b, R) in ring))
    canon = sorted(canon, key=lambda r: sorted(r))
    plaqs = []
    for ring in canon:
        # order the ring as a cycle
        ring = list(ring); cyc = [ring[0]]
        while len(cyc) < 6:
            for nb in nbrs(*cyc[-1]):
                if nb in ring and nb not in cyc: cyc.append(nb); break
        lst = []
        for i in range(6):
            (b1, R1), (b2, R2) = cyc[i], cyc[(i + 1) % 6]
            if b1 == 0:   j, c = _find_link(links, 0, R1, 1, R2); s = +1
            else:         j, c = _find_link(links, 0, R2, 1, R1); s = -1
            lst.append((j, c, s))
        plaqs.append(lst)
    return Complex('pyrochlore spin ice (diamond gauge complex)', node_pos, node_type, links, plaqs, None)

def torus(cx, L):
    """explicit L x L x L torus of primitive cells: node/link incidence and plaquettes, for Monte Carlo."""
    ncell = L ** 3
    def cidx(n): n = np.mod(n, L); return (n[0] * L + n[1]) * L + n[2]
    cells = [np.array(c) for c in itertools.product(range(L), repeat=3)]
    N0, N1, N2 = ncell * cx.n0, ncell * cx.n1, ncell * cx.n2
    tail = np.zeros(N1, np.int64); head = np.zeros(N1, np.int64); dv = np.zeros((N1, 3)); mid = np.zeros((N1, 3))
    for c in cells:
        ci = cidx(c)
        for j, (t, R, h) in enumerate(cx.links):
            l = ci * cx.n1 + j
            tail[l] = cidx(c + R) * cx.n0 + t; head[l] = ci * cx.n0 + h
            dv[l] = cx.dvec[j]; mid[l] = cart(c) + cx.node_pos[h] - cx.dvec[j] / 2
    plinks = np.zeros((N2, len(cx.plaqs[0])), np.int64); psign = np.zeros((N2, len(cx.plaqs[0])), np.int64)
    for c in cells:
        ci = cidx(c)
        for p, lst in enumerate(cx.plaqs):
            for q, (j, R, s) in enumerate(lst):
                plinks[ci * cx.n2 + p, q] = cidx(c + R) * cx.n1 + j; psign[ci * cx.n2 + p, q] = s
    deg = np.zeros(N0, np.int64)
    for l in range(N1): deg[tail[l]] += 1; deg[head[l]] += 1
    maxdeg = deg.max()
    nl = -np.ones((N0, maxdeg), np.int64); fill = np.zeros(N0, np.int64)
    for l in range(N1):
        nl[tail[l], fill[tail[l]]] = l; fill[tail[l]] += 1
        nl[head[l], fill[head[l]]] = l; fill[head[l]] += 1
    ntype = np.array([i % cx.n0 for i in range(N0)])
    return dict(L=L, N0=N0, N1=N1, N2=N2, tail=tail, head=head, dv=dv, mid=mid, plinks=plinks, psign=psign,
                nl=nl, deg=deg, ntype=ntype)

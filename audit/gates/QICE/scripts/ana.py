import numpy as np
def load(prefix): return np.fromfile(prefix + '.E').reshape(-1, 4)     # ln wbar, mixed energy, mixed N_flippable, Eref
def energy(d, neq, dt, GLs, nb=40):
    """mixed estimator with a sliding population-control correction of GL steps; jackknife over blocks"""
    lw, e = d[neq:, 0], d[neq:, 1]; out = {}
    cs = np.concatenate([[0], np.cumsum(d[:, 0])]); n = np.arange(neq, len(d))
    for GL in GLs:
        g = cs[n + 1] - cs[np.maximum(n + 1 - GL, 0)] if GL > 0 else np.zeros(len(n))
        g = np.exp(g - g.mean()); B = np.array_split(np.arange(len(n)), nb)
        a = np.array([np.sum(g[b] * e[b]) for b in B]); w = np.array([np.sum(g[b]) for b in B])
        E = a.sum() / w.sum(); J = (a.sum() - a) / (w.sum() - w); out[GL] = (E, np.sqrt((nb - 1) / nb * np.sum((J - J.mean()) ** 2)))
    return out
def loadS(prefix, T, K):
    """returns den[block,K], mean flippable per sublattice, SL[block,K,q,n1,n1], SF[...] (complex hermitian, un-normalised)"""
    keep = T.qhalf(); nq = len(keep); a, b = T.n1, T.n2; nst = a * a + b * b; rec = 1 + b + nq * nst
    x = np.fromfile(prefix + '.S', np.float32).astype(float).reshape(-1, K, rec)
    den, mF, M = x[..., 0], x[..., 1:1 + b], x[..., 1 + b:].reshape(x.shape[0], K, nq, nst)
    def herm(v, m):
        v = v.reshape(v.shape[:-1] + (m, m)); u = np.triu(v); lo = np.tril(v, -1)
        re = u + np.swapaxes(np.triu(v, 1), -1, -2); im = lo - np.swapaxes(lo, -1, -2); return re + 1j * im
    return den, mF, herm(M[..., :a * a], a), herm(M[..., a * a:], b), np.array(keep)

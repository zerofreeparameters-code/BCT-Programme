import numpy as np
def loadE(prefix): return np.fromfile(prefix + '.E').reshape(-1, 4)      # line energy, end energy, flippable (time average), flippable (ends)
def tau_int(x, c=6):
    x = x - x.mean(); n = len(x); f = np.fft.rfft(x, 2 * n); a = np.fft.irfft(f * np.conj(f))[:n] / n; 
    if a[0] <= 0: return .5
    r = a / a[0]; t = .5
    for w in range(1, n // 3):
        t += r[w]
        if w > c * t: break
    return max(t, .5)
def energy(d, neq, nb=40):
    """inverse-variance combination of the two estimators; block errors.  returns (E, sigma, (line, s), (ends, s))"""
    x = d[neq:, :2]; B = np.array([b.mean(0) for b in np.array_split(x, nb)]); m = x.mean(0); C = np.cov(B.T) / nb + 1e-18 * np.eye(2); w = np.linalg.solve(C, np.ones(2)); w /= w.sum()
    return float(w @ m), float(np.sqrt(w @ C @ w)), (m[0], np.sqrt(C[0, 0])), (m[1], np.sqrt(C[1, 1]))

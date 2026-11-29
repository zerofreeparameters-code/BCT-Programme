#!/usr/bin/env python3
"""Extrapolation of the plane-wave Ritz values to infinite basis.

Resolution variable h = N^(-1/3)  (N = number of plane waves; h is proportional to 1/Gmax).

Expected error law.  Near each contact the fluid is a thin gap of thickness t(rho) = rho^2/R.
The thin-film (Reynolds) equation div(t grad u) = 0 has solutions u ~ rho^s e^{i m phi} with
s(s+2) = m^2, i.e. s = sqrt(1+m^2) - 1; for m = 1, s = sqrt(2)-1 = 0.414 (a weak singularity
of every eigenfunction that has an in-plane gradient at the contact).  A trial space of
resolution delta ~ 1/Gmax misses the fluid energy int_{rho<delta} t |grad u|^2 rho drho
~ delta^(2s+2), so the Ritz eigenvalue error is ~ h^p with p = 2s+2 = 2*sqrt(2) = 2.83.

Models (all on the finest resolutions):
  M1  lam = lam_inf + c h^(2 sqrt 2)        last 4 points, linear LSQ      <- quoted value
  M2  lam = lam_inf + c h^p, p free in [1.5, 6]   last 5 points, nonlinear LSQ
  M3  lam = lam_inf + c h^3                  last 4 points
  M4  lam = lam_inf + c h^p                  exact 3-point fit on the last 3 points
Error = max(|M1-Mi|, i=2..4) + rms residual of M1 + 10% of the extrapolation step |finest-M1|.
"""
import numpy as np
from scipy.optimize import least_squares, brentq

P_TH = 2*np.sqrt(2.0)


def fit_free(h, y, lo=1.5, hi=6.0):
    def r(x):
        return x[0] + x[1]*h**x[2] - y
    best = None
    for p0 in (2, 2.83, 3.5, 4.5):
        x0 = [y[-1], (y[0]-y[-1])/(h[0]**p0 - h[-1]**p0 + 1e-300), p0]
        s = least_squares(r, x0, bounds=([-np.inf, -np.inf, lo], [np.inf, np.inf, hi]))
        if best is None or s.cost < best.cost:
            best = s
    return best.x, np.sqrt(2*best.cost/len(y))


def fit_p(h, y, p):
    A = np.vstack([np.ones_like(h), h**p]).T
    x, *_ = np.linalg.lstsq(A, y, rcond=None)
    rms = np.sqrt(np.mean((A @ x - y)**2))
    return x, rms


def three_point(h, y):
    h1, h2, h3 = h[-3:]; y1, y2, y3 = y[-3:]
    d12, d23 = y1 - y2, y2 - y3
    if d12 == 0 or d23 == 0 or np.sign(d12) != np.sign(d23):
        return None
    f = lambda p: (h1**p - h2**p)/(h2**p - h3**p) - d12/d23
    try:
        p = brentq(f, 0.2, 20)
    except Exception:
        return None
    c = d23/(h2**p - h3**p)
    return y3 - c*h3**p, p


def extrap(N, y, upper_bound=True):
    """upper_bound=True: the values are Ritz upper bounds (decreasing with N); the estimate is
    not allowed above the finest value.  For a lower-bound quantity (alpha) pass False."""
    N = np.asarray(N, float); y = np.asarray(y, float)
    o = np.argsort(N); N = N[o]; y = y[o]
    h = N**(-1/3)
    x1, rms1 = fit_p(h[-4:], y[-4:], P_TH)
    x2, rms2 = fit_free(h[-5:], y[-5:])
    x3, _ = fit_p(h[-4:], y[-4:], 3.0)
    t4 = three_point(h, y)
    est = x1[0]
    models = dict(M1_p2sqrt2=float(x1[0]), M2_pfree=float(x2[0]), M2_p=float(x2[2]), M3_p3=float(x3[0]),
                  M4_3pt=(float(t4[0]) if t4 else None), M4_p=(float(t4[1]) if t4 else None))
    dev = [abs(est - x2[0]), abs(est - x3[0])]
    if t4 is not None:
        dev.append(abs(est - t4[0]))
    err = max(dev) + rms1 + 0.1*abs(y[-1] - est)
    if upper_bound and est > y[-1]:
        err += est - y[-1]; est = y[-1]
    if (not upper_bound) and est < y[-1]:
        err += y[-1] - est; est = y[-1]
    return dict(finest=float(y[-1]), N_finest=int(N[-1]), est=float(est), err=float(err), rms=float(rms1),
                **models, series=[[int(n), float(v)] for n, v in zip(N, y)])

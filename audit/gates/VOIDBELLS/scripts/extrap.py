"""Gate VOID_BELLS -- touching-limit extrapolation rc -> 0.
Asymptotics (lubrication theory of the contact film, gap g = rho^2/R): local film solutions
rho^s e^{i m phi} with s(s+2) = m^2; a Neumann plug at rho = rc perturbs an eigenvalue by
O(rc^{s+ - s-}) = O(rc^{2 sqrt(1+m^2)}):  m=1 -> rc^{2 sqrt 2}=rc^2.83 (leading), m=0 -> rc^4.
Model:  lam(rc) = lam* - A rc^{2 sqrt2} + B rc^4
"""
import numpy as np
P1 = 2 * np.sqrt(2.0)

def fit(rcs, lams, model="AB"):
    rcs = np.asarray(rcs, float); lams = np.asarray(lams, float)
    if model == "AB":
        Mx = np.c_[np.ones_like(rcs), -rcs ** P1, rcs ** 4]
    elif model == "A":
        Mx = np.c_[np.ones_like(rcs), -rcs ** P1]
    elif model == "A4":
        Mx = np.c_[np.ones_like(rcs), -rcs ** 4]
    c, *_ = np.linalg.lstsq(Mx, lams, rcond=None)
    return c[0], c, lams - Mx @ c

def freefit(rcs, lams):
    """lam* - A rc^p with free p (3 points or more), grid search over p"""
    best = None
    for p in np.linspace(1.0, 5.0, 4001):
        Mx = np.c_[np.ones(len(rcs)), -np.asarray(rcs) ** p]
        c, *_ = np.linalg.lstsq(Mx, lams, rcond=None)
        r = np.sum((np.asarray(lams) - Mx @ c) ** 2)
        if best is None or r < best[0]:
            best = (r, p, c[0])
    return best[2], best[1]

def extrapolate(rcs, lams):
    """returns (lam*, err, details). Central: model AB on all points (or exact 3-pt).
    err = max spread among alternative estimates (AB on smallest-3, A on smallest-2,
    free-exponent fit), floored at the AB fit residual."""
    rcs = np.asarray(rcs, float); lams = np.asarray(lams, float)
    o = np.argsort(rcs); rcs, lams = rcs[o], lams[o]
    est = {}
    est["AB_all"], cAB, res = fit(rcs, lams, "AB")
    if len(rcs) > 3:
        est["AB_small3"] = fit(rcs[:3], lams[:3], "AB")[0]
    est["A_small2"] = fit(rcs[:2], lams[:2], "A")[0]
    if len(rcs) >= 3:
        est["free"], pfree = freefit(rcs[:3], lams[:3])
    else:
        pfree = np.nan
    central = est["AB_all"]
    err = max(abs(v - central) for v in est.values())
    err = max(err, np.abs(res).max() if len(res) else 0.0)
    return central, err, dict(est=est, pfree=pfree, coef=cAB.tolist(), resid=res.tolist())

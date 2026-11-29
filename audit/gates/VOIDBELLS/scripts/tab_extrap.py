import json, extrap, numpy as np, sys, os
rcs = ["0.10", "0.08", "0.06", "0.045", "0.035"]
rcs = [r for r in rcs if os.path.exists(f'../out/study_rc{r}_h0.06_b1.5.json')]
D = {r: json.load(open(f'../out/study_rc{r}_h0.06_b1.5.json'))['eig'] for r in rcs}
x = [float(r) for r in rcs]
out = {}
def q(name, f):
    lams = [f(D[r]) for r in rcs]
    c, e, d = extrap.extrapolate(x, lams)
    out[name] = dict(vals=lams, star=c, err=e, **d)
    print(f'{name:10s}', ' '.join(f'{v:9.4f}' for v in lams), f' -> {c:9.4f} +- {e:.4f}  pfree={d["pfree"]:.2f} ',
          {k: round(v, 4) for k, v in d['est'].items()})
b = 4.442882938158366
K2 = (0.05 * b) ** 2; K2b = (0.10 * b) ** 2
q('X0', lambda e: e['X'][0]); q('W0', lambda e: e['W'][0]); q('L0', lambda e: e['L'][0]); q('K0', lambda e: e['K'][0])
q('X1', lambda e: e['X'][1]); q('L1', lambda e: e['L'][1]); q('W1', lambda e: e['W'][1]); q('K1', lambda e: e['K'][1])
q('G1', lambda e: e['G'][1]); q('G2', lambda e: e['G'][2]); q('Tri', lambda e: np.mean(e['G'][3:6]))
q('X3', lambda e: e['X'][3]); q('L3', lambda e: e['L'][3])
q('a100_.05', lambda e: K2 / e['s100_0.05'][0]); q('a100_.10', lambda e: K2b / e['s100_0.10'][0])
q('a111_.05', lambda e: K2 / e['s111_0.05'][0]); q('a111_.10', lambda e: K2b / e['s111_0.10'][0])
json.dump(out, open('../out/extrap_highsym.json', 'w'), indent=1)

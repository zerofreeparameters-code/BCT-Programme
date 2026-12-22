"""job lists.  usage: jobs2.py control | rk | void MU [x4]      (x4: four times longer energy runs, allowed once, see the card)"""
import json, os, sys
SECT = ['000', '200', '220', '222', '400']
PAR = {('dia', '0'): '0.2355,0.0390,0.0125', ('dia', '-1'): '0.4430,0.0630,0.0188', ('void', '0'): '0.341,0.058', ('void', '0.25'): '0.255,0.043', ('void', '0.5'): '0.181,0.030', ('void', '-0.5'): '0.502,0.086'}
SIZE = dict(c3=27, c4=64, c5=125, c6=216, sq23=30, sq35=112.5); J = []; what = sys.argv[1]; seed = {'control': 100000, 'void': 200000, 'rk': 300000}[what] + (int(1000 * (float(sys.argv[2]) + 1)) * 100 if what == 'void' else 0)
X4 = 4 if sys.argv[-1] == 'x4' else 1
def E(name, cl, W, mu, st, steps, beta=16, tag='E'):                                        # line engine: energy
    global seed; seed += 1; J.append(dict(engine='pigs', id=f'{name}_{cl}_w{W}_mu{mu}_{tag}{st}', geom=f'../geom/{name}_{cl}.txt', init=f'../init/{name}_{cl}_w{W}_{st}.state', mu=mu, par=PAR[name, mu], beta=beta, npart=4, tw=1.5, cap=1024, steps=steps * X4, eq=2000, seed=seed, cost=SIZE[cl] * (1 + 3 * abs(float(mu))) * beta / 16))
def S(name, cl, W, mu, st, nw=3200, T=None, tag='S', par=None):            # walker engine: structure factors by forward walking
    T = T or (200 if name == 'void' else 100)
    global seed; seed += 1; J.append(dict(engine='gfmc', id=f'{name}_{cl}_w{W}_mu{mu}_{tag}{st}', geom=f'../geom/{name}_{cl}.txt', init=f'../init/{name}_{cl}_w{W}_{st}.state', mu=mu, par=par or PAR[name, mu], nw=nw, steps=600 + 20 * T, eq=600, dt=0.05, GL=60, snap=20, fw='0,40,80,120,160', block=100 * 3200 // nw if nw < 3200 else 100, seed=seed, cost=SIZE[cl] * nw / 300))
if what == 'control':
    for cl in ('c3', 'c4', 'c5', 'c6'):
        for W in SECT:
            for st in 'AB': E('dia', cl, W, '0', st, 20000)
    for cl in ('sq23', 'sq35', 'c5'):
        for mu in ('0', '-1'):
            for W in (['S'] if cl == 'c5' and mu == '0' else ['000', 'S']):
                for st in 'AB': E('dia', cl, W, mu, st, 20000 if mu == '0' else 5000)
            for st in 'AB':
                if mu == '-1': S('dia', cl, 'S', mu, st)
    for cl in ('c3', 'c4', 'c5', 'c6'):
        for st in 'AB': S('dia', cl, '000', '0', st)
    S('dia', 'c5', '000', '0', 'A', nw=800, T=400, tag='Q')
    for W in ('000', '400'):
        for st in 'AB': E('dia', 'c4', W, '0', st, 20000, beta=24, tag='L')
elif what == 'void':
    mu = sys.argv[2]
    for cl in ('c3', 'c4', 'c5', 'c6'):
        for st in 'AB': S('void', cl, '000', mu, st)
        for W in SECT + (['S'] if os.path.exists(f'../init/void_{cl}_wS_B.state') else []):
            for st in 'AB': E('void', cl, W, mu, st, 60000)
    S('void', 'c5', '000', mu, 'A', nw=800, T=400, tag='Q')
    for W in ('000', '400'):
        for st in 'AB': E('void', 'c4', W, mu, st, 60000, beta=24, tag='L')
else:
    for name in ('dia', 'void'):
        for cl in ('c3', 'c4', 'c5'): S(name, cl, '000', '1', 'A', nw=800, T=200, par='0,0')
fn = f'../jobs_{what}{"_" + sys.argv[2] if what == "void" else ""}.json'; json.dump(J, open(fn, 'w'), indent=0); print(fn, len(J), 'jobs')

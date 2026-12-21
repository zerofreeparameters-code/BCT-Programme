import json, sys
SECT = ['000', '200', '220', '222', '400']; PAR = {'0': '0.2355,0.0390,0.0125', '-1': '0.4430,0.0630,0.0188', '1': '0,0,0'}
size = dict(c2=128, sq23=480, c3=432, c4=1024, sq35=1800, c5=2000); J = []; seed = 30000
def add(cl, W, mu, kind, meas):
    global seed; seed += 1; nw = 200 if kind == 'Q' else 800; st = 'B' if kind == 'B' else 'A'
    J.append(dict(id=f'dia_{cl}_w{W}_mu{mu}_{kind}', geom=f'../geom/dia_{cl}.txt', init=f'../init/dia_{cl}_w{W}_{st}.state', mu=mu, par=PAR[mu], nw=nw, seed=seed,
        steps=600 + 8000 * (800 // nw), eq=600, dt=0.05, GL=60, cost=size[cl] * nw, **(dict(snap=20, fw='0,40,80,120,160', block=400) if meas else {})))
for mu in ('0', '-1'):
    for cl in ('c5', 'sq35', 'c4', 'c3', 'sq23', 'c2'):
        for W in (SECT if cl[0] == 'c' else ['000']) + (['S'] if cl in ('c5', 'sq35', 'sq23') else []):
            for k in 'ABQ': add(cl, W, mu, k, k != 'Q' and W in ('000', 'S'))
for cl in ('c5', 'c4', 'c3'): add(cl, '000', '1', 'A', True)
json.dump(J, open('../jobs3.json', 'w'), indent=0); print(len(J), 'jobs')

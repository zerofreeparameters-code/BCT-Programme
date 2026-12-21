"""block sums behind every control energy: E = sum(num)/sum(den), errors by leaving one block out"""
import json, sys, numpy as np
sys.path.append('.'); import ana
with open(sys.argv[1], 'w') as f:
    f.write('job,seed,walkers,E0,sigma,' + ','.join(f'num{i},den{i}' for i in range(40)) + '\n')
    for j in json.load(open('../jobs3.json')):
        d = ana.load('../runs/' + j['id']); neq, GL = 600, 60; E, s = ana.energy(d, neq, .05, (GL,))[GL]
        cs = np.concatenate([[0], np.cumsum(d[:, 0])]); n = np.arange(neq, len(d)); g = cs[n + 1] - cs[n + 1 - GL]; g = np.exp(g - g.mean()); e = d[neq:, 1]; e0 = 0
        B = np.array_split(np.arange(len(n)), 40); f.write(f"{j['id']},{j['seed']},{j['nw']},{E:.6f},{s:.6f}," + ','.join(f'{np.sum(g[b]*e[b]):.8g},{np.sum(g[b]):.8g}' for b in B) + '\n')

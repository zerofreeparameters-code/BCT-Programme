"""extra check: forward walking (N_flippable and the full link structure-factor matrix) against the exact 32-link ground state"""
import numpy as np, scipy.sparse as sp, scipy.sparse.linalg as sla, subprocess, sys
sys.path.append('.')
import geom, ana, step1_step2_ed as ed
T = geom.Torus('void', geom.conv(1)); st = ed.ice_states(T); E = 2 * ed.bits(st, 32) - 1
z = st[np.all(E @ np.rint(T.dvec * 4 / geom.ic.Lc).astype(int) == 0, axis=1)]; Ez = 2 * ed.bits(z, 32) - 1
r, c, nf, F = [], [], np.zeros(len(z)), np.zeros((len(z), T.N2))
for p, (f, t) in enumerate(ed.flips(T, z)):
    i = np.where(f)[0]; r.append(i); c.append(np.searchsorted(z, t[i])); nf[i] += 1; F[i, p] = 1
good = True
K = sp.csr_matrix((np.ones(sum(map(len, r))), (np.concatenate(r), np.concatenate(c))), shape=(len(z),) * 2)
for mu, par in (('0', '0.3,0.05'), ('0.5', '0.17,0.03')):
    open('../init/void_c1_z.state', 'w').write(''.join('+' if x > 0 else '-' for x in Ez[int(np.argmax(nf))]) + '\n'); T.write('../geom/void_c1.txt'); subprocess.run(f'rm -f ../runs/s2fw_mu{mu}.*', shell=True)
    w, v = sla.eigsh((-K + float(mu) * sp.diags(nf)).tocsr(), k=1, which='SA'); P = v[:, 0] ** 2
    fw = '0,20,40,80,120'; out = f'../runs/s2fw_mu{mu}'
    subprocess.run(f'./gfmc geom=../geom/void_c1.txt init=../init/void_c1_z.state mu={mu} nw=400 par={par} steps=20000 eq=400 block=500 snap=10 GL=60 fw={fw} seed=77 out={out}', shell=True, check=True)
    den, mF, SL, SF, keep = ana.loadS(out, T, 5); nb = len(den)
    ph = np.exp(-2j * np.pi * (T.cells @ T.qred[keep].T))                     # cells x q
    A = np.einsum('sca,cq->sqa', Ez.reshape(-1, T.Nc, 8).astype(float), ph); Sx = np.einsum('s,sqa,sqb->qab', P, A, A.conj())
    B = np.einsum('sca,cq->sqa', F.reshape(-1, T.Nc, 6), ph); Fx = np.einsum('s,sqa,sqb->qab', P, B, B.conj())
    for k, f in enumerate(fw.split(',')):
        jk = lambda x: ((x[:, k].sum(0) - x[:, k]).T / (den[:, k].sum() - den[:, k])).T
        def z_(x, ex):
            J = jk(x); m = x[:, k].sum(0) / den[:, k].sum(); s = np.sqrt((nb - 1) * np.mean(np.abs(J - J.mean(0)) ** 2, axis=0)); return m, s, np.abs(m - ex) / np.maximum(s, 1e-9)
        n = mF.sum(-1); m, s, zz = z_(n, P @ nf); ok = np.abs(Sx) > -1
        zl = z_(SL, Sx)[2]; zf = z_(SF, Fx)[2]
        print(f"mu {mu} forward steps {f:>4}: <N_f> {m:.4f}({s:.4f}) exact {P@nf:.4f};  link matrix: rms z {np.sqrt(np.mean(zl[zl>1e-6]**2)):.2f} max {zl.max():.1f};  loop matrix rms z {np.sqrt(np.mean(zf[zf>1e-6]**2)):.2f} max {zf.max():.1f}")
        if int(f) >= 80: good &= bool(abs(m - P @ nf) < 4 * s and np.sqrt(np.mean(zl[zl > 1e-6] ** 2)) < 1.5 and np.sqrt(np.mean(zf[zf > 1e-6] ** 2)) < 1.5)
    e, se = ana.energy(ana.load(out), 400, .05, (60,))[60]; good &= bool(abs(e - w[0]) < 3 * se and se < 1e-3 * abs(w[0])); print(f"mu {mu}: energy {e:.5f}({se:.5f}) exact {w[0]:.5f}")
print('WALKER ENGINE', 'PASS' if good else 'FAIL')

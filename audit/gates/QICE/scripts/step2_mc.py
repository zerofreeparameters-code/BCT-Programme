import sys; sys.path.append('.'); import ana
ok=True
for mu,ex in (('0.5',-4.482714),('0',-9.451161)):
    for nw in (50,200):
        E,s=ana.energy(ana.load(f'../runs/s2_mu{mu}_nw{nw}'),400,0.05,(60,))[60]; good=abs(E-ex)<3*s and s<=1e-3*abs(ex); ok&=good
        print(f'mu {mu} N_w {nw}: E0 {E:.5f} +- {s:.5f}  exact {ex}  {(E-ex)/s:+.1f} sigma, sigma/E {s/abs(ex)*100:.3f} %  {"PASS" if good else "FAIL"}')
d=ana.load('../runs/s2_mu1_nw50'); print('mu 1: largest |local energy|', abs(d[:,1]).max()); print('MONTE CARLO CHECKS','PASS' if ok else 'FAIL')

"""Gate SCRATCH sec.6 base rate. RULE WRITTEN BEFORE THE COUNT.
Form M (as GP route):  x = q * pi^i * 2^(j/2) * r_oct^k * r_tet^m * L
Form A (as App AZ / L127v2):  x = 1/3 + q * pi^i * r_oct^k * r_tet^m   (|second term| < 0.02, k+m>=1)
q = p/s reduced, p,s in {1,2,3,4,5,6,7,8,9,12,16,24,32}   (integers printed in the corpus formulas)
i in -5..5 ; j in -1..1 ; k,m in 0..2
L in {1, 1+-NLO, 1+-N a0 (N=1,2,3,4,5,6,8,9), 1+-a0 r_oct/pi}
Window 0.01% (+-). Chance control: same count for 200 decoy targets log-uniform in [0.30,0.37].
Distinct values only (1e-12 relative)."""
import numpy as np, math, itertools
ro=(2**.5-1)/2; rt=(6**.5-2)/4; pi=math.pi; a0=ro*rt/pi; nlo=a0*(4*pi+1)/pi**2
I=[1,2,3,4,5,6,7,8,9,12,16,24,32]; Q=sorted({p/s for p in I for s in I})
L=[1,1+nlo,1-nlo,1+a0*ro/pi,1-a0*ro/pi]+[1+s*n*a0 for n in(1,2,3,4,5,6,8,9) for s in(1,-1)]
def uniq(v):
  v=np.sort(np.array(v)); return v[np.r_[True,np.diff(v)/v[1:]>1e-12]]
C=[pi**i*2**(j/2)*ro**k*rt**m for i in range(-5,6) for j in(-1,0,1) for k in range(3) for m in range(3)]
M0=uniq([q*c for q in Q for c in C]); M=uniq((M0[:,None]*np.array(L)).ravel())
B=[q*pi**i*ro**k*rt**m for q in Q for i in range(-5,6) for k in range(3) for m in range(3) if k+m]
A=uniq([1/3+s*b for b in B if b<.02 for s in(1,-1)])
rng=np.random.default_rng(20261222); dec=np.exp(rng.uniform(math.log(.30),math.log(.37),200))
decA=rng.uniform(.333,.345,200)
cnt=lambda V,t,e:int(np.searchsorted(V,t*(1+e))-np.searchsorted(V,t*(1-e)))
for n,V,d in(("M, no loop factor",M0,dec),("M, with loop factor",M,dec),("A, 1/3 + small",A,decA)):
  print(f"{n:<22s} pool={len(V)}")
  for t,l in((.339345,"target 0.339345"),(.33665,"def-2 value 0.33665")):
    print(f"   hits within 0.01% of {l}: {cnt(V,t,1e-4)}   within 0.001%: {cnt(V,t,1e-5)}")
  h=[cnt(V,t,1e-4) for t in d]; print(f"   decoys: mean {np.mean(h):.1f}, median {np.median(h):.0f}, min {min(h)}, decoys with >=1 hit {np.mean(np.array(h)>0)*100:.0f}%")
# the fitted dS term: q*pi^i*r_oct^k*r_tet^m matching the residual on baseline L244-A
S=pi**5/12; NN=(4*pi**3*ro/3)/S*(1+nlo)*(1+a0*ro/pi); need=(0.339345-NN)*S/(1-NN)**2
b=uniq(B); print("residual dS needed (rounded target):",need," 5r^2/32pi^2 =",5*ro**2/32/pi**2)
for e in(1e-2,1e-3,1e-4,1e-5): print(f"   forms q*pi^i*r_oct^k*r_tet^m within {e:g} of it: {cnt(b,need,e)}")
need2=(0.33934519-NN)*S/(1-NN)**2; print("residual dS needed (App AX unrounded target 0.33934519):",need2," mismatch of 5r^2/32pi^2: %.2f%%"%((5*ro**2/32/pi**2/need2-1)*100))

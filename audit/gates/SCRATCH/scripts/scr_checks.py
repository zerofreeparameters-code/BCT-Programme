"""Gate SCRATCH - Step 0 support, target audit, sec.6 cross-check. NO determinant is computed (STOP at 2.1)."""
from mpmath import mp, mpf, pi, sqrt, exp, log, zeta, nstr
import sympy as sp
mp.dps=60
P=lambda n,v:print(f"{n:<58s} {nstr(v,40) if isinstance(v,mpf) else v}")
ro=(sqrt(2)-1)/2; rt=(sqrt(6)-2)/4; a0=ro*rt/pi; SD=pi**5/6; S=pi**5/12
nlo=a0*(4*pi+1)/pi**2; xl=4*a0/pi; xs=mpf('0.339345')
print("== A. WHERE DOES 0.339345 COME FROM? ==")
Ssc=SD/(1-xl); P("S_D4sc = (pi^5/6)/(1-4a0/pi)",Ssc)
SEW=mpf('38.443365'); P("S_EW(obs), as printed in App AM",SEW)
P("definition 1 (App AF/AM.3): S_D4sc/S_EW - 1",Ssc/SEW-1)
P("definition 2 (AM.1/AS/AY):  1 - (pi^5/12)/S_EW",1-S/SEW)
P("App AM 'required' S_bare = S_EW(1-0.339345)",SEW*(1-xs))
x2=1-S/SEW; P("target vs definition 2, percent",(xs/x2-1)*100)
for mPs in ('1.2209e19','1.220890e19'):
  mP=mpf(mPs)
  for v in ('246','246.21965'):
    P(f"def-2 back-solve, mP={mPs}, v={v}",1-S/log(mP/mpf(v)))
mP=mpf('1.220890e19'); vx=lambda x:mP*exp(-S/(1-x))
print("\n== B. v (GeV) IMPLIED BY EACH PRINTED x_EW, scale = mP exp(-(pi^5/12)/(1-x)) ==")
LO=4*pi**3*ro/3/S; NL=LO*(1+nlo); NN=NL*(1+a0*ro/pi); dS=5*ro**2/(32*pi**2); N3=NN+dS*(1-NN)**2/S
forms=[("TARGET 0.339345",xs),("1/3 (App AX)",mpf(1)/3),("(pi+8a0)/(3pi) (App AZ, L244-B)",mpf(1)/3+2*xl/3),
("GP LO 4pi^3 r_oct/(3S)",LO),("GP NLO x(1+NLO) (L127 v1)",NL),("GP NNLO x(1+a0 r_oct/pi) (L244-A)",NN),("N3LO + '5r^2/32pi^2' (L244-A)",N3),
("1/3 + pi a0/7 (L127 v2, L128)",mpf(1)/3+pi*a0/7)]
for n,x in forms: print(f"{n:<40s} x={nstr(x,16):<20s} v={nstr(vx(x),7):<9s} vs target {nstr((x/xs-1)*100,5):>10s}%  vs def-2 {nstr((x/x2-1)*100,5):>10s}%")
for n,x in forms[1:]: pass
print("\n== C. THE FITTED 'APS' TERM ==")
P("dS = 5 r_oct^2/(32 pi^2)",dS); P("N3LO",N3)
P("N3LO minus rounded target 0.339345",N3-xs); P("N3LO minus App AX unrounded target 0.33934519",N3-mpf('0.33934519'))
P("N3LO relative to unrounded target",N3/mpf('0.33934519')-1)
P("correction the determinant must supply on baseline L244-A",xs-NN)
P("correction the determinant must supply on baseline L244-B",xs-(mpf(1)/3+2*xl/3))
P("ratio",(xs-(mpf(1)/3+2*xl/3))/(xs-NN))
P("same, in dS units: baseline A",(xs-NN)*S/(1-xs)**2); P("same, in dS units: baseline B",(xs-(mpf(1)/3+2*xl/3))*S/(1-xs)**2)
print("\n== D. MODE SUM IN THE JUNE HANDOVER ==")
P("-2 zeta'(-1)+zeta'(0)",-2*zeta(-1,derivative=1)+zeta(0,derivative=1))
P("handover 'required Oh correction' = |delta| S_bare",abs(xs-(mpf(1)/3+2*xl/3))*S)
part=lambda N:sum(mpf(k)**2*log(mpf(k)/(k+1)) for k in range(1,N+1))
for N in (10,100,1000): P(f"raw partial sum, N={N} (diverges)",part(N))
print("Oh branching: H_l of dimension (l+1)^2 splits into irreps whose dimensions still add to (l+1)^2.")
print("On a round ball with a centred instanton h_l is the same for all of them -> Oh correction to the sum = 0 exactly.")
print("\n== E. BOUNDARY DIRAC OPERATOR ON S^3 (sec.2.4) ==")
f=sp.symbols('f',real=True)
# D_f = 2 sigma.L + f sigma.tau + 3/2  (unit S^3, left-invariant frame; A = f g^-1 dg, f = R^2/(R^2+rho^2))
sx=sp.Matrix([[0,1],[1,0]]);sy=sp.Matrix([[0,-sp.I],[sp.I,0]]);sz=sp.Matrix([[1,0],[0,-1]])
def spin(j2):
  d=j2+1; j=sp.Rational(j2,2); m=[j-i for i in range(d)]
  Z=sp.diag(*m); Pm=sp.zeros(d)
  for i in range(d-1): Pm[i,i+1]=sp.sqrt(j*(j+1)-m[i+1]*(m[i+1]+1))
  return (Pm+Pm.T)/2,(Pm-Pm.T)/(2*sp.I),Z
K=sp.kronecker_product
def D(j2,ff):
  L=spin(j2); d=j2+1; I2=sp.eye(2)
  M=sp.zeros(4*d)
  for s,l in zip((sx,sy,sz),L): M+=2*K(l,s,I2)+ff*K(sp.eye(d),s,s)
  return (M+sp.Rational(3,2)*sp.eye(4*d)).applyfunc(sp.simplify)
print("l=0 block eigenvalues(f):",D(0,f).eigenvals())
for ff in (0,sp.Rational(1,2),1):
  ev={}
  for j2 in range(0,5):
    for e,m in D(j2,ff).eigenvals().items():
      e=sp.nsimplify(e); ev[e]=ev.get(e,0)+m*(j2+1)
  print("f =",ff,"(l<=2) |lambda|<=3:",{str(k):v for k,v in sorted(ev.items(),key=lambda t:float(t[0])) if abs(float(k))<=3})
print("zero of singlet level 3/2-3f: f=1/2 <=> rho = R. So the 'natural' choice rho=r_oct sits exactly ON a boundary zero mode.")

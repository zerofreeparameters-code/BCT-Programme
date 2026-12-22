// QICE v2 engine: path-integral ground-state projection, <psi| exp(-beta H) |psi>, for H = -sum(flip+h.c.) + mu*N_flippable.
// Continuous imaginary time, no population of walkers.  A configuration is the list of flips of every loop on [0,beta].
// One update takes loop p and redraws its whole time line exactly from the conditional distribution (heat bath):
//   between two events of neighbouring loops the state of p at both ends is fixed, so only the parity of its flips is fixed;
//   the number of flips is Poisson(length) restricted to that parity.  The potential is sampled by marker events:
//   mu<0: rate |mu| while a loop is flippable;  mu>0: rate mu while it is not (energy shift mu*N_loops).
// psi = exp(sum_k a_k O_k) as in gfmc.c.  Energy = -d ln Z / d beta (conditional expectation of the event count) and the mixed estimator at both ends.
#include "common.h"
static double mu,beta,par[8],amu;static int npar,CAP,off,nc1;
static float*fac;static int*nfi;static u64*ev;static int*ne;static int8_t*cA,*cB,*EA;
static inline int isf(int x){return x==0||x==NL;}
static double u_of(int c){int k=c<NL-c?c:NL-c;return k<npar?par[k]:0.;}
static double ratio(const int8_t*c,int p){const float*F=fac+(c[p]==NL?(2*off+1)*nc1:0);const int*q=nbr+p*maxnb,*o=nfi+p*maxnb;double r=1;for(int i=0;i<nnb[p];i++)r*=F[o[i]+c[q[i]]];return r;}
// event word: time (42 bits) | index in list (12) | neighbour index (5) | type (2) | circulation count before the event (3)
#define SH 22
#define TOPT (1ULL<<42)
#define TM(k) ((k)>>SH)
#define MK(t,c,ty) (((u64)(t)<<SH)|((u64)(ty)<<3)|(u64)(c))
#define EC(k) ((int)((k)&7))
#define ETY(k) ((int)(((k)>>3)&3))
#define ENB(k) ((int)(((k)>>5)&31))
#define EIX(k) ((int)(((k)>>10)&4095))
static double sEn,sFl;static u64 nev; // running sums for the energy estimator
static int merge_all(const int*q,int n,u64**out,u64 lo,u64 hi){ // merged, time-ordered events of all neighbours, tagged with neighbour index and list index
  static u64 *b0,*b1;static int cap=0;int tot=0;int ja[32],jb[32];for(int i=0;i<n;i++){const u64*e=ev+(size_t)q[i]*CAP;int a=0,b=ne[q[i]];if(lo)while(a<b&&TM(e[a])<lo)a++;if(hi<TOPT){int x=a;while(x<b&&TM(e[x])<hi)x++;b=x;}ja[i]=a;jb[i]=b;tot+=b-a;}if(tot+8>cap){cap=2*tot+1024;b0=realloc(b0,8*cap);b1=realloc(b1,8*cap);}
  int st[66],r=0,m=0;for(int i=0;i<n;i++){if(ja[i]==jb[i])continue;const u64*e=ev+(size_t)q[i]*CAP;st[r++]=m;for(int j=ja[i];j<jb[i];j++)b0[m++]=e[j]|((u64)i<<5)|((u64)j<<10);}st[r]=m;
  u64*a=b0,*b=b1;while(r>1){int w=0;for(int k=0;k<r;k+=2){int lo=st[k],mi=st[k+1],hi=k+2<=r?st[k+2>r?r:k+2]:mi;if(k+1>=r){memcpy(b+lo,a+lo,8*(mi-lo));st[w++]=lo;continue;}
      const u64*x=a+lo,*xe=a+mi,*y=xe,*ye=a+hi;u64*o=b+lo;while(x<xe&&y<ye){u64 vx=*x,vy=*y;int t=vx<=vy;*o++=t?vx:vy;x+=t;y+=!t;}while(x<xe)*o++=*x++;while(y<ye)*o++=*y++;st[w++]=lo;}
    st[w]=m;r=w;u64*t=a;a=b;b=t;}
  *out=a;return m;}
static inline void isort(u64*a,int n){for(int i=1;i<n;i++){u64 v=a[i];int j=i-1;while(j>=0&&a[j]>v){a[j+1]=a[j];j--;}a[j+1]=v;}}
static const u64*TB;static const int*PB;static int PN; // merged neighbour events and the pending ones inside the current segment
static void place(u64*a,int f,int f0,u64 lo,u64 hi){ // f fresh distinct times strictly inside (lo,hi), distinct from a[-f0..-1] and from pending markers
  for(int j=0;j<f;j++){again:;u64 t=lo+1+(u64)(rnd()*(double)(hi-lo-1));if(t>=hi||t<=lo)goto again;for(int z=-f0;z<j;z++)if(TM(a[z])==t)goto again;for(int z=0;z<PN;z++)if(TM(TB[PB[z]])==t)goto again;a[j]=t<<SH;}}
static int poiss(double L){if(L<=0)return 0;double g=exp(-L),x=rnd();int n=0;double c=g,s=g;while(x>s&&n<100000){n++;c*=L/n;s+=c;}return n;}
static int parpoiss(double L,int odd){ // Poisson(L) given its parity
  if(!odd){double x=rnd();if(x<1-.5*L*L)return 0;x*=cosh(L);double c=1,s=1;int n=0;while(x>s&&n<100000){n+=2;c*=L*L/(n*(n-1.));s+=c;}return n;}
  double x=rnd()*sinh(L),c=L,s=L;int n=1;while(x>s&&n<100000){n+=2;c*=L*L/(n*(n-1.));s+=c;}return n;}
static void update(int p,int mode,u64 lo,u64 hi){ // mode 0: whole line; 1: only [0,hi); 2: only [lo,beta]
  const int*q=nbr+p*maxnb,*sg=nbs+p*maxnb;int n=nnb[p];u64*M;int m=merge_all(q,n,&M,lo,hi);
  static u64*old=NULL,*nw=NULL;static int*pend=NULL;static int pcap=0;if(!old){old=malloc(8*(size_t)CAP);nw=malloc(8*(size_t)CAP*4);}if(m+1>pcap){pcap=2*m+64;pend=realloc(pend,4*pcap);}
  u64*own=ev+(size_t)p*CAP;int no=0,keepA=0,tail0=ne[p];for(int i=0;i<ne[p];i++){u64 t=TM(own[i]);if(t<lo){keepA=i+1;continue;}if(t>=hi){tail0=i;break;}if(!ETY(own[i]))old[no++]=own[i];} // flips only; own markers are redrawn
  int ntail=ne[p]-tail0;
  const double tu=beta/(double)TOPT;int nn=0,io=0,cs=cA[p],cur=cs,np=0;u64 tpi=0;int first=1;
  if(mode==2){int a=no-1,b=m-1,c=cB[p];while(a>=0||b>=0){if(b<0||(a>=0&&TM(old[a])>TM(M[b]))){c=NL-c;a--;}else{if(!ETY(M[b]))c+=(EC(M[b])==NL?1:-1)*sg[ENB(M[b])];b--;}}cs=cur=c;tpi=lo;first=0;}
  double r0=1,rb=1;
  for(int k=0;k<=m;k++){u64 key=k<m?M[k]:0;u64 ti=k<m?TM(key):hi;
    while(io<no&&TM(old[io])<ti){cur=NL-cur;io++;}
    int i=ENB(key),ty=ETY(key);
    if(k<m&&ty==1&&mu>0){int cq=EC(key);if(isf(cur)){int c2=cq-(cur==NL?1:-1)*sg[i];if(!isf(c2)){pend[np++]=k;continue;}}else continue;} // marker that does not pin p
    else if(k<m&&ty==1&&!isf(cur)){continue;}
    // segment [tp,ti) : start state cs, end state cur
    double L=(ti-tpi)*tu;
    if(isf(cs)){int odd=cs!=cur,ns=cs,last=k==m&&mode!=1,tg0=0,tgb=0;
      if(first||last){double C=cosh(L),Si=sinh(L),same=odd?Si:C,opp=odd?C:Si;double w0=same,w1=0,w2=0,w3=0;if(first){r0=ratio(cA,p);w1=r0*opp;}if(last){rb=ratio(cB,p);w2=rb*opp;}if(first&&last)w3=r0*rb*same;
        double x=rnd()*(w0+w1+w2+w3);if(x<w0){}else if(x<w0+w1)tg0=1;else if(x<w0+w1+w2)tgb=1;else tg0=tgb=1;odd^=tg0^tgb;}
      if(tg0)ns=NL-cs;
      int f=parpoiss(L,odd);if(nn+f>=CAP*3)die("event list overflow: raise cap=");u64*a=nw+nn;
      TB=M;PB=pend;PN=np;place(a,f,0,tpi,ti);if(f>1)isort(a,f);
      int c=ns;for(int j=0;j<f;j++){a[j]|=c;c=NL-c;}
      sEn+=L>1e-6?(odd?L/tanh(L):L*tanh(L)):(odd?1:0);sFl+=L;
      // pending neighbour markers inside this segment: did p change state there?
      for(int j=0;j<np;j++){u64 K=M[pend[j]];u64 t=TM(K);int co=cs,cn=ns;for(int z=0;z<no;z++)if(TM(old[z])>=tpi&&TM(old[z])<t)co=NL-co;for(int z=0;z<f;z++)if(TM(a[z])<t)cn=NL-cn;
        if(co!=cn){int ii=ENB(K),jx=EIX(K);int cq=EC(K);cq-=(co==NL?1:-1)*sg[ii];u64*e=ev+(size_t)q[ii]*CAP+jx;*e=(*e&~7ULL)|(u64)cq;}}
      nn+=f;
      if(mu<0){int g=poiss(amu*L);if(nn+g>=CAP*3)die("event list overflow: raise cap=");place(nw+nn,g,f,tpi,ti);for(int j=0;j<g;j++)nw[nn++]|=MK(0,NL,1);if(g)isort(a,f+g);sEn+=amu*L;}
      if(tg0){int d=cA[p]==NL?1:-1;for(int j=0;j<n;j++)cA[q[j]]-=d*sg[j];cA[p]=NL-cA[p];for(int j=0;j<NL;j++)EA[pl[p*NL+j]]*=-1;}
      if(tgb){int d=cB[p]==NL?1:-1;for(int j=0;j<n;j++)cB[q[j]]-=d*sg[j];cB[p]=NL-cB[p];}
    }else if(mu>0){int g=poiss(mu*L);if(nn+g>=CAP*3)die("event list overflow: raise cap=");u64*a=nw+nn;PN=0;place(nw+nn,g,0,tpi,ti);for(int j=0;j<g;j++)nw[nn++]|=MK(0,cs,1);if(g>1)isort(a,g);sEn+=mu*L;}
    np=0;first=0;
    if(k<m){if(ty==0){int dq=EC(key)==NL?1:-1;cur-=dq*sg[i];}cs=cur;tpi=ti;}
  }
  if(keepA+nn+ntail>=CAP)die("event list overflow: raise cap=");if(ntail)memmove(own+keepA+nn,own+tail0,8*ntail);memcpy(own+keepA,nw,8*nn);ne[p]=keepA+nn+ntail;nev+=nn+m;
}
static double elocal(const int8_t*c,int*nf){double K=0;int f=0;for(int p=0;p<N2;p++)if(isf(c[p])){K+=ratio(c,p);f++;}*nf=f;return -K+mu*f;}
static void slice(double t,int8_t*E){memcpy(E,EA,N1);u64 T=(u64)(t/beta*(double)TOPT);for(int p=0;p<N2;p++){int s=0;const u64*e=ev+(size_t)p*CAP;for(int i=0;i<ne[p]&&TM(e[i])<T;i++)s^=!ETY(e[i]);if(s)for(int k=0;k<NL;k++)E[pl[p*NL+k]]*=-1;}}
static void audit(void){ // rebuild every loop's history from scratch and compare with all stored senses, end states and markers
  long tot=0;for(int p=0;p<N2;p++)tot+=ne[p];u64(*a)[2]=malloc(16*(tot+1));long n=0;for(int p=0;p<N2;p++)for(int i=0;i<ne[p];i++){a[n][0]=ev[(size_t)p*CAP+i];a[n++][1]=p;}
  int cmp(const void*x,const void*y){u64 A=TM(*(const u64*)x),B=TM(*(const u64*)y);return A<B?-1:A>B;}
  qsort(a,n,16,cmp);int8_t*E=malloc(N1),*c=malloc(N2);memcpy(E,EA,N1);if(checkice(E))die("audit: ice rule");counts(E,c);if(memcmp(c,cA,N2))die("audit: left end");
  for(long k=0;k<n;k++){int p=a[k][1],ty=ETY(a[k][0]),s=EC(a[k][0]);if(ty==0){if(c[p]!=s||!isf(s))die("audit: flip of a non-flippable loop");for(int j=0;j<NL;j++)E[pl[p*NL+j]]*=-1;c[p]=NL-c[p];for(int j=0;j<nnb[p];j++)c[nbr[p*maxnb+j]]-=(s==NL?1:-1)*nbs[p*maxnb+j];}
    else if(mu<0){if(!isf(c[p]))die("audit: marker");}else if(c[p]!=s||isf(c[p]))die("audit: marker value");}
  counts(E,c);if(memcmp(c,cB,N2))die("audit: right end");free(a);free(E);free(c);}
typedef float v16 __attribute__((vector_size(64)));static float*cs_c,*cs_s;static int nv;
static void mkphase(void){cs_c=malloc(4*(size_t)Nq*Nc);cs_s=malloc(4*(size_t)Nq*Nc);for(int k=0;k<Nq;k++)for(int c=0;c<Nc;c++){double a=0;for(int d=0;d<3;d++)a+=cells[3*c+d]*qred[3*k+d];a*=2*M_PI;cs_c[(size_t)k*Nc+c]=cos(a);cs_s[(size_t)k*Nc+c]=-sin(a);}nv=n1+n2;if(nv>16)die("nv");}
static void ftconf(const int8_t*E,float*out){static v16*A=NULL;if(!A)A=aligned_alloc(64,64*(size_t)Nc);static int8_t*c=NULL;if(!c)c=malloc(N2);counts(E,c);
  for(int k=0;k<Nc;k++){float t[16]={0};for(int a=0;a<n1;a++)t[a]=E[k*n1+a];for(int a=0;a<n2;a++)t[n1+a]=isf(c[k*n2+a]);memcpy(A+k,t,64);}
  for(int k=0;k<Nq;k++){v16 a={0},b={0};const float*x=cs_c+(size_t)k*Nc,*y=cs_s+(size_t)k*Nc;for(int c0=0;c0<Nc;c0++){a+=x[c0]*A[c0];b+=y[c0]*A[c0];}memcpy(out+32*k,&a,64);memcpy(out+32*k+16,&b,64);}}
static char*arg(int ac,char**av,const char*k,const char*d){size_t n=strlen(k);for(int i=1;i<ac;i++)if(!strncmp(av[i],k,n)&&av[i][n]=='=')return av[i]+n+1;return (char*)d;}
static double now(void){struct timespec t;clock_gettime(CLOCK_MONOTONIC,&t);return t.tv_sec+1e-9*t.tv_nsec;}
int main(int ac,char**av){
  readgeom(arg(ac,av,"geom",""));mu=atof(arg(ac,av,"mu","0"));amu=fabs(mu);beta=atof(arg(ac,av,"beta","16"));CAP=atoi(arg(ac,av,"cap","256"));seedrng(strtoull(arg(ac,av,"seed","1"),0,10));
  {char b[256];strncpy(b,arg(ac,av,"par","0"),255);b[255]=0;npar=0;for(char*t=strtok(b,",");t;t=strtok(0,","))par[npar++]=atof(t);}
  off=0;for(int p=0;p<N2;p++)for(int i=0;i<nnb[p];i++){int s=abs(nbs[p*maxnb+i]);if(s>off)off=s;}nc1=NL+1;fac=malloc(4*2*(2*off+1)*nc1);nfi=malloc(4*(size_t)N2*maxnb);
  for(int p=0;p<N2;p++)for(int i=0;i<nnb[p];i++)nfi[p*maxnb+i]=(nbs[p*maxnb+i]+off)*nc1;
  for(int d=0;d<2;d++)for(int s=-off;s<=off;s++)for(int c=0;c<=NL;c++){int cn=c-(d?1:-1)*s;fac[(d*(2*off+1)+s+off)*nc1+c]=(cn<0||cn>NL)?0.f:(float)exp(u_of(cn)-u_of(c));}
  if(maxnb>31||CAP>4095)die("neighbours");ev=calloc((size_t)N2*CAP,8);ne=calloc(N2,4);cA=malloc(N2);cB=malloc(N2);EA=malloc(N1);if(readstate(arg(ac,av,"init",""),EA))die("init=");if(checkice(EA))die("ice rule");counts(EA,cA);memcpy(cB,cA,N2);int P0[3],P1[3];phi(EA,P0);
  long nsw=atol(arg(ac,av,"steps","1000")),neq=atol(arg(ac,av,"eq","100")),blk=atol(arg(ac,av,"block","100"));int meas=atoi(arg(ac,av,"meas","0"));double ckint=atof(arg(ac,av,"ck","120")),tlim=atof(arg(ac,av,"tlim","1e18"));int doaud=atoi(arg(ac,av,"audit","0"));int npart=atoi(arg(ac,av,"npart","0"));u64 Tw=(u64)(atof(arg(ac,av,"tw","1.5"))/beta*(double)TOPT);if(npart&&2*Tw>TOPT)die("tw");
  const char*out=arg(ac,av,"out","/tmp/pg");char fe[1100],fs[1100],fc[1100],fk[1100];snprintf(fe,1100,"%s.E",out);snprintf(fs,1100,"%s.S",out);snprintf(fc,1100,"%s.ck",out);snprintf(fk,1100,"%s.ck.tmp",out);
  int nst=n1*n1+n2*n2;size_t rec=1+n2+(size_t)Nq*nst;double*acc=NULL;float*ft=NULL;if(meas){mkphase();acc=calloc(rec,8);ft=aligned_alloc(64,4*32*(size_t)Nq);}
  long n=0,posE=0,posS=0;size_t rr=0;double wall=0;FILE*f=fopen(fc,"rb");
#define RD(p,s) rr+=fread(p,1,s,f)
#define WR(p,s) if(fwrite(p,1,s,f)!=(size_t)(s))die("ck write")
  if(f){long h[4];RD(h,32);if(h[0]!=N1||h[1]!=CAP||h[2]!=meas)die("checkpoint mismatch");n=h[3];if(n>nsw)die("checkpoint is longer than steps=");RD(S,32);RD(&posE,8);RD(&posS,8);RD(&nev,8);RD(&wall,8);RD(EA,N1);RD(cA,N2);RD(cB,N2);RD(ne,4*N2);for(int p=0;p<N2;p++)RD(ev+(size_t)p*CAP,8*ne[p]);if(meas)RD(acc,8*rec);fclose(f);if(truncate(fe,posE)&&posE)die("trunc");if(meas&&truncate(fs,posS)&&posS)die("trunc");}
  FILE*FE=fopen(fe,n?"ab":"wb"),*FS=meas?fopen(fs,n?"ab":"wb"):NULL;double t0=now(),tck=t0;long n0=n;int8_t*E=malloc(N1);
  while(1){int stop=n>=nsw||now()-t0>tlim;
    if(stop||now()-tck>ckint){fflush(FE);posE=ftell(FE);if(FS){fflush(FS);posS=ftell(FS);}f=fopen(fk,"wb");long h[4]={N1,CAP,meas,n};double w2=wall+now()-t0;WR(h,32);WR(S,32);WR(&posE,8);WR(&posS,8);WR(&nev,8);WR(&w2,8);WR(EA,N1);WR(cA,N2);WR(cB,N2);WR(ne,4*N2);for(int p=0;p<N2;p++)WR(ev+(size_t)p*CAP,8*ne[p]);if(meas)WR(acc,8*rec);fclose(f);rename(fk,fc);tck=now();if(stop)break;}
    sEn=sFl=0;for(int p=0;p<N2;p++)update(p,0,0,TOPT);n++;double lineE=sEn,lineF=sFl;
    double sE=0,sF=0;for(int h=0;h<=npart;h++){if(h){for(int p=0;p<N2;p++)update(p,1,0,Tw);for(int p=0;p<N2;p++)update(p,2,TOPT-Tw,TOPT);}int fa,fb;sE+=elocal(cA,&fa)+elocal(cB,&fb);sF+=fa+fb;}
    double o[4]={-lineE/beta+(mu>0?mu*N2:0),.5*sE/(npart+1),lineF/beta,.5*sF/(npart+1)};fwrite(o,8,4,FE); // energy (line), energy (ends), flippable loops (time average), same at the ends
    if(doaud&&n%doaud==0)audit();
    if(meas&&n>neq){if(n%meas==0){slice(beta/2,E);ftconf(E,ft);acc[0]+=1;for(int a=0;a<n2;a++)acc[1+a]+=ft[n1+a];
        for(int q=0;q<Nq;q++){const float*re=ft+32*q,*im=re+16;double*A=acc+1+n2+(size_t)q*nst;int m=0;for(int a=0;a<n1;a++)for(int b=0;b<n1;b++)A[m++]+=a<=b?re[a]*re[b]+im[a]*im[b]:im[a]*re[b]-re[a]*im[b];for(int a=n1;a<nv;a++)for(int b=n1;b<nv;b++)A[m++]+=a<=b?re[a]*re[b]+im[a]*im[b]:im[a]*re[b]-re[a]*im[b];}}
      if((n-neq)%blk==0){static float*fb2=NULL;if(!fb2)fb2=malloc(4*rec);for(size_t i=0;i<rec;i++)fb2[i]=acc[i];fwrite(fb2,4,rec,FS);memset(acc,0,8*rec);}}
  }
  audit();slice(beta*.999999,E);phi(E,P1);if(memcmp(P0,P1,12))die("flux not conserved");
  printf("%s sweeps %ld/%ld P %d %d %d  %.3f ms/sweep  wall %.0f s\n",out,n,nsw,P0[0],P0[1],P0[2],1e3*(now()-t0)/(n-n0>0?n-n0:1),wall+now()-t0);return n>=nsw?0:3;}

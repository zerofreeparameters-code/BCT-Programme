// QICE zero-temperature Green's-function Monte Carlo for H = -sum(flip+h.c.) + mu*N_flippable on any loop graph.
// Continuous imaginary time (no time-step error), guiding function psi = exp(sum_k a_k O_k), O_k = number of loops with k or NL-k
// arrows circulating the same way, fixed walker number with systematic resampling, forward walking by ancestor tracking.
// usage: gfmc key=value ...     modes: run (default) | tune
#include "common.h"
typedef float v16 __attribute__((vector_size(64)));
#define BL 32
#include <immintrin.h>
static int *nq,*no,MN; // padded neighbour tables for the vector version
static int nblk,Nw,npar;static double mu,par[8];
static float *fac;static int off,nc1;        // fac[(dir*(2*off+1)+sigma+off)*nc1+c]
static int *upd,*nupd,maxupd;
static int8_t *Ew,*cw;static size_t CS2;static float *rw,*bw;static int *nfw;
static inline int isf(int x){return x==0||x==NL;}
static int *nfi;                              // neighbour table packed: offset into fac for dir=0
static double u_of(int c){int k=c<NL-c?c:NL-c;return k<npar?par[k]:0.;}
static void mkfac(void){for(int d=0;d<2;d++)for(int s=-off;s<=off;s++)for(int c=0;c<=NL;c++){int dir=d?1:-1,cn=c-dir*s;fac[(d*(2*off+1)+s+off)*nc1+c]=(cn<0||cn>NL)?0.f:(float)exp(u_of(cn)-u_of(c));}}
static inline float ratecalc(const int8_t*c,int p){ // product over neighbour loops of psi-ratio factors (vectorised; checked by mode=selftest)
  int cp=c[p];if(!isf(cp))return 0.f;const float*F=fac+(cp==NL?(2*off+1)*nc1:0);const int*q=nq+(size_t)p*MN,*o=no+(size_t)p*MN;
#ifdef __AVX512F__
  if(MN==8){__m256i v=_mm256_and_si256(_mm256_i32gather_epi32((const int*)c,_mm256_loadu_si256((const void*)q),1),_mm256_set1_epi32(255));
    __m256 f=_mm256_i32gather_ps(F,_mm256_add_epi32(v,_mm256_loadu_si256((const void*)o)),4);__m128 a=_mm_mul_ps(_mm256_castps256_ps128(f),_mm256_extractf128_ps(f,1));a=_mm_mul_ps(a,_mm_movehl_ps(a,a));return _mm_cvtss_f32(_mm_mul_ss(a,_mm_shuffle_ps(a,a,1)));}
  __m512 r=_mm512_set1_ps(1.f);const __m512i m=_mm512_set1_epi32(255);
  for(int i=0;i<MN;i+=16){__m512i v=_mm512_and_si512(_mm512_i32gather_epi32(_mm512_loadu_si512(q+i),(const int*)c,1),m);r=_mm512_mul_ps(r,_mm512_i32gather_ps(_mm512_add_epi32(v,_mm512_loadu_si512(o+i)),F,4));}
  return _mm512_reduce_mul_ps(r);
#else
  float r=1.f;for(int i=0;i<nnb[p];i++)r*=F[o[i]+c[q[i]]];return r;
#endif
}
static void refresh(int w){int8_t*c=cw+(size_t)w*CS2;float*r=rw+(size_t)w*nblk*BL,*b=bw+(size_t)w*nblk;int nf=0;for(int p=0;p<N2;p++){r[p]=ratecalc(c,p);nf+=isf(c[p]);}for(int k=0;k<nblk;k++){float s=0;for(int i=0;i<BL;i++)s+=r[k*BL+i];b[k]=s;}nfw[w]=nf;}
static inline double ksum(const float*b){float s=0;for(int k=0;k<nblk;k++)s+=b[k];return s;}
static void doflip(int w,int p){
  int8_t*c=cw+(size_t)w*CS2,*E=Ew+(size_t)w*N1;float*r=rw+(size_t)w*nblk*BL,*b=bw+(size_t)w*nblk;int dir=c[p]==NL?1:-1,nf=nfw[w];
  c[p]=NL-c[p];const int*q=nbr+p*maxnb,*sg=nbs+p*maxnb;int n=nnb[p];
  for(int i=0;i<n;i++){int x=q[i],o=c[x],m=o-dir*sg[i];c[x]=m;nf+=isf(m)-isf(o);}
  nfw[w]=nf;for(int k=0;k<NL;k++)E[pl[p*NL+k]]^=(int8_t)0xFE; // +1<->-1 : 0x01^0xFE=0xFF
  const int*U=upd+p*maxupd;n=nupd[p];
  for(int i=0;i<n;i++){int x=U[i];if(isf(c[x])||r[x]!=0.f){float v=ratecalc(c,x);b[x/BL]+=v-r[x];r[x]=v;}}
}
static inline int pick(int w,double x){const float*r=rw+(size_t)w*nblk*BL,*b=bw+(size_t)w*nblk;int k=0;float t=(float)x;while(k<nblk-1&&t>=b[k]){t-=b[k];k++;}
  int i=k*BL,e=i+BL,last=-1;for(;i<e;i++){if(r[i]>0){last=i;if(t<r[i])return i;t-=r[i];}}
  if(last>=0)return last;for(i=N2-1;i>=0;i--)if(r[i]>0)return i;return -1;}
static double *obsO;
// propagate walker w for time dt; returns the integral of the local energy; final local energy in *el
static u64 nflips=0;
static double propagate(int w,double dt,double*el){double t=0,I=0;const float*b=bw+(size_t)w*nblk;
  while(1){double K=ksum(b),e=-K+mu*nfw[w];if(K<=1e-12){*el=e;return I+e*(dt-t);}
    double h=-log(rnd())/K;if(t+h>=dt){*el=e;return I+e*(dt-t);}
    t+=h;I+=e*h;int p=pick(w,rnd()*K);doflip(w,p);nflips++;}}
static char*arg(int ac,char**av,const char*k,const char*d){size_t n=strlen(k);for(int i=1;i<ac;i++)if(!strncmp(av[i],k,n)&&av[i][n]=='=')return av[i]+n+1;return (char*)d;}
static double now(void){struct timespec t;clock_gettime(CLOCK_MONOTONIC,&t);return t.tv_sec+1e-9*t.tv_nsec;}
static void setup(void){
  nblk=(N2+BL-1)/BL;off=0;for(int p=0;p<N2;p++)for(int i=0;i<nnb[p];i++){int s=abs(nbs[p*maxnb+i]);if(s>off)off=s;}
  nc1=NL+1;fac=malloc(4*(2*(2*off+1)*nc1+nc1+1));nfi=malloc(4*(size_t)N2*maxnb);for(int p=0;p<N2;p++)for(int i=0;i<nnb[p];i++)nfi[p*maxnb+i]=(nbs[p*maxnb+i]+off)*nc1;
  MN=maxnb<=8?8:(maxnb+15)/16*16;nq=malloc(4*(size_t)N2*MN);no=malloc(4*(size_t)N2*MN);for(int p=0;p<N2;p++)for(int i=0;i<MN;i++){int k=i<nnb[p];nq[(size_t)p*MN+i]=k?nbr[p*maxnb+i]:N2;no[(size_t)p*MN+i]=k?nfi[p*maxnb+i]:off*nc1;} // sigma=0 row is exactly 1
  int*mark=malloc(4*N2);for(int i=0;i<N2;i++)mark[i]=-1;int*tmp=malloc(4*(size_t)N2*(maxnb+1)*(maxnb+1));nupd=malloc(4*N2);maxupd=0;int stride=(maxnb+1)*(maxnb+1);
  for(int p=0;p<N2;p++){int n=0;int*U=tmp+(size_t)p*stride;mark[p]=p;U[n++]=p;for(int i=0;i<nnb[p];i++){int q=nbr[p*maxnb+i];if(mark[q]!=p){mark[q]=p;U[n++]=q;}for(int j=0;j<nnb[q];j++){int z=nbr[q*maxnb+j];if(mark[z]!=p){mark[z]=p;U[n++]=z;}}}nupd[p]=n;if(n>maxupd)maxupd=n;}
  upd=malloc(4*(size_t)N2*maxupd);for(int p=0;p<N2;p++)memcpy(upd+(size_t)p*maxupd,tmp+(size_t)p*stride,4*nupd[p]);free(tmp);free(mark);
  Ew=malloc((size_t)Nw*N1);CS2=(N2+1+7+63)/64*64;cw=calloc((size_t)Nw*CS2,1);rw=calloc((size_t)Nw*nblk*BL,4);bw=calloc((size_t)Nw*nblk,4);nfw=calloc(Nw,4);
  mkfac();
}
// ---- structure factors
static v16 *CS;static float *cs_c,*cs_s;static int nv;
static void mkphase(void){cs_c=malloc(4*(size_t)Nq*Nc);cs_s=malloc(4*(size_t)Nq*Nc);for(int k=0;k<Nq;k++)for(int c=0;c<Nc;c++){double a=0;for(int d=0;d<3;d++)a+=cells[3*c+d]*qred[3*k+d];a*=2*M_PI;cs_c[(size_t)k*Nc+c]=cos(a);cs_s[(size_t)k*Nc+c]=-sin(a);}nv=n1+n2;if(nv>16)die("nv");}
static void ftconf(const int8_t*E,float*out){ // out[Nq][32] : re[16], im[16] of links then loop indicators
  static v16*A=NULL;if(!A)A=aligned_alloc(64,64*(size_t)Nc);static int8_t*c=NULL;if(!c)c=malloc(N2);counts(E,c);
  for(int k=0;k<Nc;k++){float t[16]={0};for(int a=0;a<n1;a++)t[a]=E[k*n1+a];for(int a=0;a<n2;a++)t[n1+a]=isf(c[k*n2+a]);memcpy(A+k,t,64);}
  int k=0;for(;k+1<Nq;k+=2){v16 a={0},b={0},d={0},e={0};const float*x=cs_c+(size_t)k*Nc,*y=cs_s+(size_t)k*Nc,*x2=x+Nc,*y2=y+Nc;for(int c0=0;c0<Nc;c0++){a+=x[c0]*A[c0];b+=y[c0]*A[c0];d+=x2[c0]*A[c0];e+=y2[c0]*A[c0];}
    memcpy(out+32*k,&a,64);memcpy(out+32*k+16,&b,64);memcpy(out+32*k+32,&d,64);memcpy(out+32*k+48,&e,64);}
  for(;k<Nq;k++){v16 a={0},b={0};const float*x=cs_c+(size_t)k*Nc,*y=cs_s+(size_t)k*Nc;for(int c0=0;c0<Nc;c0++){a+=x[c0]*A[c0];b+=y[c0]*A[c0];}memcpy(out+32*k,&a,64);memcpy(out+32*k+16,&b,64);}
}
#define MAXK 8
int main(int ac,char**av){
  readgeom(arg(ac,av,"geom",""));mu=atof(arg(ac,av,"mu","0"));Nw=atoi(arg(ac,av,"nw","200"));double dt=atof(arg(ac,av,"dt","0.05"));
  u64 seed=strtoull(arg(ac,av,"seed","1"),0,10);char*init=arg(ac,av,"init","");const char*out=arg(ac,av,"out","/tmp/g");const char*mode=arg(ac,av,"mode","run");
  {char b[256];strncpy(b,arg(ac,av,"par","0"),255);b[255]=0;npar=0;for(char*t=strtok(b,",");t;t=strtok(0,","))par[npar++]=atof(t);}
  seedrng(seed);setup();
  int8_t*E0=malloc(N1);if(*init){if(readstate(init,E0))die("init state");}else die("init=");if(checkice(E0))die("ice rule");
  for(int w=0;w<Nw;w++){memcpy(Ew+(size_t)w*N1,E0,N1);counts(E0,cw+(size_t)w*CS2);}
  int P0[3];phi(E0,P0);
  if(!strcmp(mode,"tune")){ // stochastic reconfiguration on the zero-flux variational energy
    int iters=atoi(arg(ac,av,"iters","40"));double eta=atof(arg(ac,av,"eta","0.3"));double T=atof(arg(ac,av,"T","5"));int np=npar;double el;for(int w=0;w<Nw;w++)refresh(w);
    for(int w=0;w<Nw;w++)propagate(w,10,&el);
    for(int it=0;it<iters;it++){double eO[8]={0},eOO[8][8]={{0}},eE=0,eE2=0,eEO[8]={0};long n=0;for(int w=0;w<Nw;w++)propagate(w,1.0,&el);
      for(double t=0;t<T;t+=0.25)for(int w=0;w<Nw;w++){propagate(w,0.25,&el);double O[8]={0};int8_t*c=cw+(size_t)w*CS2;for(int p=0;p<N2;p++){int k=c[p]<NL-c[p]?c[p]:NL-c[p];if(k<np)O[k]++;}
        for(int a=0;a<np;a++){eO[a]+=O[a];eEO[a]+=O[a]*el;for(int b=0;b<np;b++)eOO[a][b]+=O[a]*O[b];}eE+=el;eE2+=el*el;n++;}
      eE/=n;eE2/=n;double f[8],M[8][9];for(int a=0;a<np;a++){eO[a]/=n;eEO[a]/=n;}for(int a=0;a<np;a++){f[a]=-(eEO[a]-eE*eO[a]);for(int b=0;b<np;b++)M[a][b]=eOO[a][b]/n-eO[a]*eO[b];M[a][a]*=1.001;M[a][a]+=1e-9;M[a][np]=f[a];}
      printf("it %d E/loop %.6f var/loop %.5f par",it,eE/N2,(eE2-eE*eE)/N2);for(int a=0;a<np;a++)printf(" %.5f",par[a]);printf("\n");fflush(stdout);
      for(int i=0;i<np;i++){for(int j=i+1;j<np;j++){double g=M[j][i]/M[i][i];for(int k=i;k<=np;k++)M[j][k]-=g*M[i][k];}}
      double x[8];for(int i=np-1;i>=0;i--){double s=M[i][np];for(int j=i+1;j<np;j++)s-=M[i][j]*x[j];x[i]=s/M[i][i];}
      for(int a=0;a<np;a++)par[a]+=eta*x[a];mkfac();for(int w=0;w<Nw;w++)refresh(w);}
    return 0;}
  if(!strcmp(mode,"selftest")){ // brute-force check of every rate against psi(x')/psi(x), and of the incremental bookkeeping
    double el,worst=0;for(int w=0;w<Nw;w++)refresh(w);long nt=0;int8_t*c=malloc(N2),*E=malloc(N1);for(int w=0;w<Nw;w++){propagate(w,3.0,&el);counts(Ew+(size_t)w*N1,c);if(memcmp(c,cw+(size_t)w*CS2,N2))die("counts drift");
      double O=0;for(int p=0;p<N2;p++)O+=u_of(c[p]);for(int p=0;p<N2;p++){float r=rw[(size_t)w*nblk*BL+p];if(!isf(c[p])){if(r!=0)die("rate of a non-flippable loop");continue;}
        memcpy(E,Ew+(size_t)w*N1,N1);for(int k=0;k<NL;k++)E[pl[p*NL+k]]*=-1;int8_t*c2=malloc(N2);counts(E,c2);double O2=0;for(int q=0;q<N2;q++)O2+=u_of(c2[q]);free(c2);double x=fabs(r/exp(O2-O)-1);if(x>worst)worst=x;nt++;}}
    printf("selftest: %ld rates, worst relative error %.2e\n",nt,worst);return worst>1e-4;}
  if(!strcmp(mode,"acf")){ // guided walk without branching: growth rate of the log-weight variance, D(t) = var(int E_L)/t
    double T=atof(arg(ac,av,"T","40"));int nt=(int)(T/dt+.5);double*I=calloc((size_t)Nw*(nt+1),8),el;for(int w=0;w<Nw;w++){refresh(w);propagate(w,20,&el);refresh(w);}
    for(int w=0;w<Nw;w++)for(int t=0;t<nt;t++){if(t%25==0)refresh(w);I[(size_t)w*(nt+1)+t+1]=I[(size_t)w*(nt+1)+t]+propagate(w,dt,&el);}
    printf("mean E %.3f ",0.0);for(double x=.25;x<=T/2;x*=2){int L=(int)(x/dt+.5);double m=0,m2=0;long n=0;for(int w=0;w<Nw;w++)for(int t=0;t+L<=nt;t+=L/2>0?L/2:1){double v=I[(size_t)w*(nt+1)+t+L]-I[(size_t)w*(nt+1)+t];m+=v;m2+=v*v;n++;}m/=n;m2=m2/n-m*m;printf(" D(%.2g)=%.2f",x,m2/x);}printf("\n");return 0;}
  // ---- projection run
  long nsteps=atol(arg(ac,av,"steps","1000")),neq=atol(arg(ac,av,"eq","200")),blk=atol(arg(ac,av,"block","200"));
  int snap=atoi(arg(ac,av,"snap","0")),GL=atoi(arg(ac,av,"GL","100"));int fw[MAXK],K=0;
  {char b[256];strncpy(b,arg(ac,av,"fw","0"),255);b[255]=0;for(char*t=strtok(b,",");t;t=strtok(0,","))fw[K++]=atoi(t);}
  double ckint=atof(arg(ac,av,"ck","120")),tlim=atof(arg(ac,av,"tlim","1e18"));
  int fwm=fw[K-1],nslot=snap?fwm/snap+1:0,nst=n1*n1+n2*n2,wb=(N1+7)/8;
  size_t rec=1+n2+(size_t)Nq*nst; // den, mean flippable per sublattice, matrices
  double*acc=NULL;float*ft=NULL;uint8_t*sc=NULL;int*anc=NULL;long*st=NULL;float*cnt=NULL;
  if(snap){mkphase();acc=calloc(rec*K,8);ft=aligned_alloc(64,4*32*(size_t)Nq);sc=malloc((size_t)nslot*Nw*wb);anc=malloc(4*(size_t)nslot*Nw);st=malloc(8*nslot);for(int i=0;i<nslot;i++)st[i]=-1;cnt=calloc((size_t)nslot*K*Nw,4);}
  double*lw=malloc(8*(nsteps+2)),*W=malloc(8*Nw),*el=malloc(8*Nw);double Eref=0;long n=0;int*src=malloc(4*Nw),*tmpi=malloc(4*Nw);
  char fe[1100],fs[1100],fc[1100],ft2[1100];snprintf(fe,1100,"%s.E",out);snprintf(fs,1100,"%s.S",out);snprintf(fc,1100,"%s.ck",out);snprintf(ft2,1100,"%s.ck.tmp",out);
  long posE=0,posS=0;FILE*f=fopen(fc,"rb");size_t rr=0;
#define RD(p,s) rr+=fread(p,1,s,f)
  if(f){long hdr[4];RD(hdr,32);if(hdr[0]!=N1||hdr[1]!=Nw||hdr[2]!=snap||hdr[3]!=K)die("checkpoint mismatch");RD(&n,8);if(n>nsteps)die("checkpoint is longer than steps=");RD(S,32);RD(&Eref,8);RD(&posE,8);RD(&posS,8);RD(&nflips,8);RD(lw,8*n);RD(Ew,(size_t)Nw*N1);
    if(snap){RD(acc,rec*K*8);RD(sc,(size_t)nslot*Nw*wb);RD(anc,4*(size_t)nslot*Nw);RD(st,8*nslot);RD(cnt,4*(size_t)nslot*K*Nw);}
    fclose(f);for(int w=0;w<Nw;w++)counts(Ew+(size_t)w*N1,cw+(size_t)w*CS2);
    if(truncate(fe,posE)&&posE)die("trunc E");if(snap&&truncate(fs,posS)&&posS)die("trunc S");}
  FILE*FE=fopen(fe,n?"ab":"wb"),*FS=snap?fopen(fs,n?"ab":"wb"):NULL;
  int fresh=1;double t0=now(),tck=t0;u64 nf0=nflips;long ndone0=n;
  while(1){
    int stop=(n>=nsteps)||(now()-t0>tlim);
    if(stop||now()-tck>ckint){ // checkpoint
      fflush(FE);posE=ftell(FE);if(FS){fflush(FS);posS=ftell(FS);}
      f=fopen(ft2,"wb");long hdr[4]={N1,Nw,snap,K};
#define WR(p,s) if(fwrite(p,1,s,f)!=(size_t)(s))die("ck write")
      WR(hdr,32);WR(&n,8);WR(S,32);WR(&Eref,8);WR(&posE,8);WR(&posS,8);WR(&nflips,8);WR(lw,8*n);WR(Ew,(size_t)Nw*N1);
      if(snap){WR(acc,rec*K*8);WR(sc,(size_t)nslot*Nw*wb);WR(anc,4*(size_t)nslot*Nw);WR(st,8*nslot);WR(cnt,4*(size_t)nslot*K*Nw);}
      fclose(f);rename(ft2,fc);tck=now();if(stop)break;}
    double sw=0,se=0,snf=0;double mx=-1e300;if(n%25==0||fresh){for(int w=0;w<Nw;w++)refresh(w);fresh=0;}
    for(int w=0;w<Nw;w++){double I=propagate(w,dt,&el[w]);W[w]=-(I-Eref*dt);if(W[w]>mx)mx=W[w];}
    for(int w=0;w<Nw;w++){W[w]=exp(W[w]-mx);sw+=W[w];se+=W[w]*el[w];snf+=W[w]*nfw[w];}
    double l=mx+log(sw/Nw),e=se/sw,o4[4];
    if(n<neq){ // equilibration: let the reference energy follow
      l+=0;double g=n==0?1.0:0.05;double En=(n==0)?e:Eref-l/dt;l=0;Eref+=g*(En-Eref);if(n==0)Eref=e;}
    lw[n]=l;o4[0]=l;o4[1]=e;o4[2]=snf/sw;o4[3]=Eref;fwrite(o4,8,4,FE);
    // systematic resampling, survivors stay in place
    {double u=rnd(),cum=0;int k=0;for(int w=0;w<Nw;w++)tmpi[w]=0;for(int w=0;w<Nw;w++){cum+=W[w]/sw*Nw;while(k<Nw&&k+u<cum){tmpi[w]++;k++;}}while(k<Nw){tmpi[Nw-1]++;k++;}
     int d=0;for(int w=0;w<Nw;w++)src[w]=tmpi[w]?w:-1;for(int w=0;w<Nw;w++)while(tmpi[w]>1){while(src[d]>=0)d++;src[d]=w;tmpi[w]--;}
     for(int w=0;w<Nw;w++)if(src[w]!=w){memcpy(Ew+(size_t)w*N1,Ew+(size_t)src[w]*N1,N1);memcpy(cw+(size_t)w*CS2,cw+(size_t)src[w]*CS2,N2);memcpy(rw+(size_t)w*nblk*BL,rw+(size_t)src[w]*nblk*BL,4*nblk*BL);memcpy(bw+(size_t)w*nblk,bw+(size_t)src[w]*nblk,4*nblk);nfw[w]=nfw[src[w]];}
     for(int s=0;s<nslot;s++)if(st[s]>=0){int*a=anc+(size_t)s*Nw;for(int w=0;w<Nw;w++)tmpi[w]=a[src[w]];memcpy(a,tmpi,4*Nw);}}
    n++;
    if(snap&&n>=neq){
      if((n-neq)%snap==0){int s;for(s=0;s<nslot;s++)if(st[s]<0)break;if(s==nslot)die("slots");st[s]=n;memset(sc+(size_t)s*Nw*wb,0,(size_t)Nw*wb);
        for(int w=0;w<Nw;w++){uint8_t*b=sc+((size_t)s*Nw+w)*wb;const int8_t*E=Ew+(size_t)w*N1;for(int l0=0;l0<N1;l0++)if(E[l0]>0)b[l0>>3]|=1<<(l0&7);anc[(size_t)s*Nw+w]=w;}}
      for(int s=0;s<nslot;s++)if(st[s]>=0){int age=n-st[s];for(int k=0;k<K;k++)if(age==fw[k]){double g=0;long a=st[s]-GL<neq?neq:st[s]-GL;(void)a;for(long j=st[s]-GL;j<n;j++)if(j>=0)g+=lw[j];g=exp(g);float*C=cnt+((size_t)s*K+k)*Nw;memset(C,0,4*Nw);for(int w=0;w<Nw;w++)C[anc[(size_t)s*Nw+w]]+=g/Nw;}
        if(age==fwm){static int8_t*E=NULL;if(!E)E=malloc(N1);float*C=cnt+(size_t)s*K*Nw;
          for(int w=0;w<Nw;w++){float any=0;for(int k=0;k<K;k++)any+=C[(size_t)k*Nw+w];if(any==0)continue;const uint8_t*b=sc+((size_t)s*Nw+w)*wb;for(int l0=0;l0<N1;l0++)E[l0]=(b[l0>>3]>>(l0&7))&1?1:-1;ftconf(E,ft);
            for(int q=0;q<Nq;q++){const float*re=ft+32*q,*im=re+16;float M[256];int m=0; // hermitian: upper triangle re, lower triangle im
              for(int a=0;a<n1;a++)for(int b2=0;b2<n1;b2++)M[m++]=a<=b2?re[a]*re[b2]+im[a]*im[b2]:im[a]*re[b2]-re[a]*im[b2];
              for(int a=n1;a<nv;a++)for(int b2=n1;b2<nv;b2++)M[m++]=a<=b2?re[a]*re[b2]+im[a]*im[b2]:im[a]*re[b2]-re[a]*im[b2];
              for(int k=0;k<K;k++){float c=C[(size_t)k*Nw+w];if(c==0)continue;double*A=acc+rec*k+1+n2+(size_t)q*nst;for(int i=0;i<nst;i++)A[i]+=c*M[i];}}
            for(int k=0;k<K;k++){float c=C[(size_t)k*Nw+w];double*A=acc+rec*k;A[0]+=c;for(int a=0;a<n2;a++)A[1+a]+=c*ft[n1+a];}}
          st[s]=-1;}}
      if(n%blk==0){static float*fb=NULL;if(!fb)fb=malloc(4*rec*K);for(size_t i=0;i<rec*K;i++)fb[i]=acc[i];fwrite(fb,4,rec*K,FS);memset(acc,0,8*rec*K);}
    }
  }
  int P1[3],bad=0;for(int w=0;w<Nw;w++){phi(Ew+(size_t)w*N1,P1);bad+=memcmp(P0,P1,12)!=0;}bad+=checkice(Ew);if(bad)die("conservation law broken");
  double s=0;long c=0;for(long j=neq;j<n;j++){s+=lw[j];c++;}
  printf("%s n %ld/%ld P %d %d %d Eref %.5f Egrowth %.5f flips %.3g rate %.3g/s wall %.0f\n",out,n,nsteps,P0[0],P0[1],P0[2],Eref,c?Eref-s/c/dt:0,(double)nflips,(nflips-nf0)/(now()-t0),now()-t0);
  return n>=nsteps?0:3;
}

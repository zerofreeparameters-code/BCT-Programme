// QICE shared: geometry reader, RNG, loop tables
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <math.h>
#include <stdint.h>
#include <time.h>
#include <unistd.h>
typedef uint64_t u64;
static inline u64 rotl(u64 x,int k){return (x<<k)|(x>>(64-k));}
static u64 S[4];
static inline u64 rnd64(void){u64 r=rotl(S[0]+S[3],23)+S[0],t=S[1]<<17;S[2]^=S[0];S[3]^=S[1];S[1]^=S[2];S[0]^=S[3];S[2]^=t;S[3]=rotl(S[3],45);return r;}
static inline double rnd(void){return ((rnd64()>>11)+0.5)*(1.0/9007199254740992.0);}
static inline int rndi(int n){return (int)(((__uint128_t)rnd64()*(u64)n)>>64);}
static void seedrng(u64 s){for(int i=0;i<4;i++){s+=0x9e3779b97f4a7c15ULL;u64 z=s;z=(z^(z>>30))*0xbf58476d1ce4e5b9ULL;z=(z^(z>>27))*0x94d049bb133111ebULL;S[i]=z^(z>>31);}}
static void die(const char*m){fprintf(stderr,"FATAL %s\n",m);exit(1);}
static int N0,N1,N2,NL,Nc,n1,n2,Nq;
static int *tail_,*head_,*dv,*pl,*ps;      // pl,ps: N2 x NL
static int *lp,*lps,*nlp;                  // loops through each link and sign
static int maxlp;
static int *qid;static double *qred;static int *cells;
static int *nbr,*nbs,*nnb,maxnb;           // neighbour loops and sigma_pq = sum over shared links of s_p s_q
static void readgeom(const char*fn){
  FILE*f=fopen(fn,"r");if(!f)die("geometry file");
  if(fscanf(f,"%d %d %d %d %d %d %d",&N0,&N1,&N2,&NL,&Nc,&n1,&n2)!=7)die("geom header");
  tail_=malloc(4*N1);head_=malloc(4*N1);dv=malloc(12*N1);pl=malloc(4*N2*NL);ps=malloc(4*N2*NL);
  for(int l=0;l<N1;l++)if(fscanf(f,"%d %d %d %d %d",tail_+l,head_+l,dv+3*l,dv+3*l+1,dv+3*l+2)!=5)die("geom links");
  for(int p=0;p<N2;p++){for(int k=0;k<NL;k++)if(fscanf(f,"%d",pl+p*NL+k)!=1)die("geom");for(int k=0;k<NL;k++)if(fscanf(f,"%d",ps+p*NL+k)!=1)die("geom");}
  if(fscanf(f,"%d",&Nq)!=1)die("geom q");qid=malloc(4*Nq);qred=malloc(24*Nq);
  for(int k=0;k<Nq;k++)if(fscanf(f,"%d %lf %lf %lf",qid+k,qred+3*k,qred+3*k+1,qred+3*k+2)!=4)die("geom q");
  cells=malloc(12*Nc);for(int c=0;c<3*Nc;c++)if(fscanf(f,"%d",cells+c)!=1)die("geom cells");
  fclose(f);
  nlp=calloc(N1,4);for(int i=0;i<N2*NL;i++)nlp[pl[i]]++;
  maxlp=0;for(int l=0;l<N1;l++)if(nlp[l]>maxlp)maxlp=nlp[l];
  lp=malloc(4*N1*maxlp);lps=malloc(4*N1*maxlp);memset(nlp,0,4*N1);
  for(int p=0;p<N2;p++)for(int k=0;k<NL;k++){int l=pl[p*NL+k];lp[l*maxlp+nlp[l]]=p;lps[l*maxlp+nlp[l]++]=ps[p*NL+k];}
  // neighbour loops
  maxnb=NL*(maxlp-1);nbr=malloc(4*N2*maxnb);nbs=malloc(4*N2*maxnb);nnb=calloc(N2,4);int mx=0;
  for(int p=0;p<N2;p++){int n=0,*nb=nbr+p*maxnb,*sg=nbs+p*maxnb;
    for(int k=0;k<NL;k++){int l=pl[p*NL+k];for(int a=0;a<nlp[l];a++){int q=lp[l*maxlp+a];if(q==p)continue;
      int s=lps[l*maxlp+a]*ps[p*NL+k],i;for(i=0;i<n;i++)if(nb[i]==q)break;if(i==n){nb[n]=q;sg[n++]=0;}sg[i]+=s;}}
    int m=0;for(int i=0;i<n;i++)if(sg[i]){nb[m]=nb[i];sg[m++]=sg[i];}
    nnb[p]=m;if(m>mx)mx=m;}
  // compact
  int*nb2=malloc(4*N2*mx),*ns2=malloc(4*N2*mx);for(int p=0;p<N2;p++)for(int i=0;i<nnb[p];i++){nb2[p*mx+i]=nbr[p*maxnb+i];ns2[p*mx+i]=nbs[p*maxnb+i];}
  free(nbr);free(nbs);nbr=nb2;nbs=ns2;maxnb=mx;
}
static void counts(const int8_t*E,int8_t*c){for(int p=0;p<N2;p++){int n=0;for(int k=0;k<NL;k++)n+=(E[pl[p*NL+k]]*ps[p*NL+k]>0);c[p]=n;}}
static void phi(const int8_t*E,int*P){P[0]=P[1]=P[2]=0;for(int l=0;l<N1;l++)for(int a=0;a<3;a++)P[a]+=E[l]*dv[3*l+a];}
static int checkice(const int8_t*E){int*d=calloc(N0,4),bad=0;for(int l=0;l<N1;l++){d[tail_[l]]+=E[l];d[head_[l]]-=E[l];}for(int i=0;i<N0;i++)bad+=d[i]!=0;free(d);return bad;}
static int readstate(const char*fn,int8_t*E){FILE*f=fopen(fn,"r");if(!f)return -1;for(int l=0;l<N1;l++){int c;do c=fgetc(f);while(c!='+'&&c!='-'&&c!=EOF);if(c==EOF){fclose(f);return -2;}E[l]=c=='+'?1:-1;}fclose(f);return 0;}
static void writestate(const char*fn,const int8_t*E){FILE*f=fopen(fn,"w");for(int l=0;l<N1;l++)fputc(E[l]>0?'+':'-',f);fputc('\n',f);fclose(f);}

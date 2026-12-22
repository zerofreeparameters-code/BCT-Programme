// QICE classical ice states.  modes:
//  state  geom out seed Px Py Pz        : random ice state with total polarisation (Px,Py,Pz) (units Lc/4)
//  anneal geom outprefix seed sweeps reps : maximise the number of flippable loops over ALL flux sectors reached
#include "common.h"
static int8_t*E,*c;static int Nf,P[3];
static int *nl_,*deg_;static int maxdeg;
static inline int isf(int x){return x==0||x==NL;}
static void euler(void){ // random Eulerian orientation (Hierholzer)
  int*ptr=calloc(N0,4),*used=calloc(N1,4);int*stk=malloc(4*(N1+2));
  for(int v=0;v<N0;v++)for(int i=deg_[v]-1;i>0;i--){int j=rndi(i+1),t=nl_[v*maxdeg+i];nl_[v*maxdeg+i]=nl_[v*maxdeg+j];nl_[v*maxdeg+j]=t;}
  for(int s=0;s<N0;s++){int v=s;while(1){while(ptr[v]<deg_[v]&&used[nl_[v*maxdeg+ptr[v]]])ptr[v]++;
      if(ptr[v]==deg_[v]){if(v!=s)die("euler");break;}
      int l=nl_[v*maxdeg+ptr[v]];used[l]=1;if(tail_[l]==v){E[l]=1;v=head_[l];}else{E[l]=-1;v=tail_[l];}}
  }
  free(ptr);free(used);free(stk);
}
static int*path,*pos;
static int loopprop(void){ // directed walk until a node repeats; returns length, path[] links of the closed loop
  int v=rndi(N0),n=0;static int*nodes=NULL;if(!nodes)nodes=malloc(4*(N0+2));
  while(pos[v]<0){pos[v]=n;nodes[n]=v;int cand[64],k=0;for(int i=0;i<deg_[v];i++){int l=nl_[v*maxdeg+i];int out=(tail_[l]==v)?E[l]>0:E[l]<0;if(out)cand[k++]=l;}
    int l=cand[rndi(k)];path[n++]=l;v=tail_[l]==v?head_[l]:tail_[l];}
  int s=pos[v];for(int i=0;i<n;i++)pos[nodes[i]]=-1;
  memmove(path,path+s,4*(n-s));return n-s;
}
static void flipl(int l){E[l]=-E[l];for(int a=0;a<3;a++)P[a]+=2*E[l]*dv[3*l+a];
  for(int a=0;a<nlp[l];a++){int p=lp[l*maxlp+a];int o=isf(c[p]);c[p]+=(E[l]*lps[l*maxlp+a]>0)?1:-1;Nf+=isf(c[p])-o;}}
static void reset(void){counts(E,c);Nf=0;for(int p=0;p<N2;p++)Nf+=isf(c[p]);phi(E,P);}
int main(int ac,char**av){
  if(ac<5)die("args");readgeom(av[2]);seedrng(strtoull(av[4],0,10));
  E=malloc(N1);c=malloc(N2);path=malloc(4*(N1+2));pos=malloc(4*N0);for(int i=0;i<N0;i++)pos[i]=-1;
  deg_=calloc(N0,4);for(int l=0;l<N1;l++){deg_[tail_[l]]++;deg_[head_[l]]++;}maxdeg=0;for(int i=0;i<N0;i++)if(deg_[i]>maxdeg)maxdeg=deg_[i];
  nl_=malloc(4*N0*maxdeg);memset(deg_,0,4*N0);for(int l=0;l<N1;l++){nl_[tail_[l]*maxdeg+deg_[tail_[l]]++]=l;nl_[head_[l]*maxdeg+deg_[head_[l]]++]=l;}
  euler();reset();
  int fixP=!strcmp(av[1],"anneal")&&ac>7;
  if(!strcmp(av[1],"state")||fixP){int T[3]={atoi(av[fixP?7:5]),atoi(av[fixP?8:6]),atoi(av[fixP?9:7])};
    long it=0;double beta=0;
    while(P[0]!=T[0]||P[1]!=T[1]||P[2]!=T[2]){double o=0,n=0;for(int a=0;a<3;a++)o+=(double)(P[a]-T[a])*(P[a]-T[a]);
      int k=loopprop();for(int i=0;i<k;i++)flipl(path[i]);for(int a=0;a<3;a++)n+=(double)(P[a]-T[a])*(P[a]-T[a]);
      beta=1e-3*(1+it*1e-3);if(n>o&&rnd()>exp(-beta*(n-o)))for(int i=0;i<k;i++)flipl(path[i]);
      if(++it>50000000)die("sector not reached");}
    for(long s=0;s<20L*N1;s++){int k=loopprop();for(int i=0;i<k;i++)flipl(path[i]);if(P[0]!=T[0]||P[1]!=T[1]||P[2]!=T[2])for(int i=0;i<k;i++)flipl(path[i]);}
    if(!fixP){if(checkice(E))die("ice rule");writestate(av[3],E);printf("state %s P %d %d %d Nf %d / %d = %.4f\n",av[3],P[0],P[1],P[2],Nf,N2,(double)Nf/N2);return 0;}}
  // anneal
  int sweeps=atoi(av[5]),reps=atoi(av[6]);int8_t*dup=calloc(N2,1);for(int p=0;p<N2;p++)for(int i=0;i<NL;i++)for(int j=0;j<i;j++)if(pl[p*NL+i]==pl[p*NL+j])dup[p]=1;
  typedef struct{int w[3],nf;}rec;rec*R=malloc(sizeof(rec)*100000);int nr=0;int8_t*best=malloc(N1);int bnf=-1;int8_t**RS=malloc(sizeof(void*)*100000);
  for(int r=0;r<reps;r++){if(r&&!fixP){euler();reset();}int F0[3];memcpy(F0,P,12);
    for(int s=0;s<sweeps;s++){double T=2.5*pow(0.12/2.5,(double)s/(sweeps-1));
      for(int m=0;m<N2;m++){int p=rndi(N2);if(!isf(c[p])||dup[p])continue;int o=Nf;for(int k=0;k<NL;k++)flipl(pl[p*NL+k]);if(Nf<o&&rnd()>exp((Nf-o)/T))for(int k=0;k<NL;k++)flipl(pl[p*NL+k]);}
      for(int m=0;m<N0/4+1;m++){int o=Nf;int k=loopprop();for(int i=0;i<k;i++)flipl(path[i]);if((fixP&&memcmp(F0,P,12))||(Nf<o&&rnd()>exp((Nf-o)/T)))for(int i=0;i<k;i++)flipl(path[i]);}
      if(s>sweeps/2){int w[3];for(int a=0;a<3;a++)w[a]=abs(P[a]);for(int a=0;a<2;a++)for(int b=0;b<2-a;b++)if(w[b]<w[b+1]){int t=w[b];w[b]=w[b+1];w[b+1]=t;}
        int i;for(i=0;i<nr;i++)if(R[i].w[0]==w[0]&&R[i].w[1]==w[1]&&R[i].w[2]==w[2])break;
        if(i==nr&&nr<100000){memcpy(R[i].w,w,12);R[i].nf=-1;RS[i]=malloc(N1);nr++;}
        if(i<nr&&Nf>R[i].nf){R[i].nf=Nf;memcpy(RS[i],E,N1);}
        if(Nf>bnf){bnf=Nf;memcpy(best,E,N1);}}
    }}
  if(checkice(best))die("ice rule");
  char fn[1024];snprintf(fn,1024,"%s_best.state",av[3]);writestate(fn,best);
  snprintf(fn,1024,"%s_sectors.txt",av[3]);FILE*f=fopen(fn,"w");
  for(int i=0;i<nr;i++){fprintf(f,"%d %d %d %d ",R[i].w[0],R[i].w[1],R[i].w[2],R[i].nf);for(int l=0;l<N1;l++)fputc(RS[i][l]>0?'+':'-',f);fputc('\n',f);}
  fclose(f);
  memcpy(E,best,N1);reset();printf("%s best Nf %d / %d = %.6f  P %d %d %d  sectors %d\n",av[3],Nf,N2,(double)Nf/N2,P[0],P[1],P[2],nr);
}

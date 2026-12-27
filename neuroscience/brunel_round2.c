// Brunel 2000 balanced LIF network, round two: exact Poisson external drive.
// Author/director: Muhammad Haseem Ajaz. AI assistance declared: Muse (Meta AI).
// Usage: brunel_round2 g eta seed [T_ms] [burn_ms] [dt_ms] [mode]
// mode: poisson (default, exact count per neuron per step) or gauss (round one control)
// External events in one step are applied as one jump of count*J at that step,
// the same time discretisation as recurrent delivery. This replaces the
// Gaussian increment approximation; it does not change any other parameter.
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <math.h>
#include <stdint.h>
static uint64_t sstate;
static inline uint64_t xr(void){uint64_t x=sstate;x^=x<<13;x^=x>>7;x^=x<<17;sstate=x;return x;}
static inline double unif(void){return (xr()>>11)*(1.0/9007199254740992.0);}
static double gauss(void){double u1=unif()+1e-12,u2=unif();return sqrt(-2*log(u1))*cos(6.283185307179586*u2);}

int main(int argc,char**argv){
 double g=atof(argv[1]), eta=atof(argv[2]); long seed=atol(argv[3]);
 double T=(argc>4)?atof(argv[4]):2000.0;
 double BURN=(argc>5)?atof(argv[5]):500.0;
 double DT=(argc>6)?atof(argv[6]):0.1;
 int poisson=(argc>7)?(strcmp(argv[7],"gauss")!=0):1;
 sstate=seed*2654435761ULL+12345;
 const int NE=10000,NI=2500,N=NE+NI,CE=1000,CI=250;
 const double J=0.1,TAU=20,TH=20,VR=10,TRP=2;
 double nu_thr=TH/(J*CE*TAU/1000.0);          // Hz
 double ext_rate=CE*eta*nu_thr/1000.0;        // spikes/ms/neuron
 double lambda=ext_rate*DT;                   // mean external events/step/neuron
 // Exact Poisson inverse CDF table for this lambda, built from exp(-lambda).
 double cdf[64]; double p=exp(-lambda),cum=p; int ncdf=0;
 cdf[ncdf++]=cum;
 while(cum<1.0-1e-15 && ncdf<63){p*=lambda/ncdf;cum+=p;cdf[ncdf++]=cum;}
 cdf[ncdf-1]=1.0;
 int *outdeg=calloc(N,sizeof(int));
 int total_in=N*(CE+CI);
 int *pre=malloc((size_t)total_in*sizeof(int));
 for(int i=0;i<N;i++){
   for(int k=0;k<CE;k++){int q=(int)(unif()*NE);pre[(size_t)i*(CE+CI)+k]=q;outdeg[q]++;}
   for(int k=0;k<CI;k++){int q=NE+(int)(unif()*NI);pre[(size_t)i*(CE+CI)+CE+k]=q;outdeg[q]++;}
 }
 int *off=malloc((N+1)*sizeof(int)); off[0]=0;
 for(int i=0;i<N;i++)off[i+1]=off[i]+outdeg[i];
 int *targets=malloc((size_t)off[N]*sizeof(int));
 int *cur=malloc(N*sizeof(int)); memcpy(cur,off,N*sizeof(int));
 for(int i=0;i<N;i++)for(int k=0;k<CE+CI;k++){int q=pre[(size_t)i*(CE+CI)+k];targets[cur[q]++]=i;}
 free(pre);free(cur);free(outdeg);
 double *V=malloc(N*sizeof(double)),*refr=calloc(N,sizeof(double));
 for(int i=0;i<N;i++)V[i]=VR+unif()*(TH-VR);
 int dsteps=(int)lround(1.5/DT);
 float *buf=calloc((size_t)(dsteps+1)*N,sizeof(float));
 double decay=exp(-DT/TAU);
 double ext_mean=J*lambda, ext_sd=J*sqrt(lambda);
 long *spk_count=calloc(N,sizeof(long));
 double *last=malloc(N*sizeof(double)); for(int i=0;i<N;i++)last[i]=-1;
 double *isi_sum=calloc(N,sizeof(double)),*isi_sq=calloc(N,sizeof(double)); long *isi_n=calloc(N,sizeof(long));
 long steps=lround(T/DT), burn_step=lround(BURN/DT);
 int popbins=(int)((T-BURN)/2); long *pop=calloc(popbins,sizeof(long));
 int popbins10=(int)((T-BURN)/10); long *pop10=calloc(popbins10,sizeof(long));
 int cbins=(int)((T-BURN)/10); double *counts=calloc(100*cbins,sizeof(double));
 long ext_events=0, ext_events_sq=0, ext_draws=0;
 for(long step=0;step<steps;step++){
   float *inp=&buf[(size_t)(step%(dsteps+1))*N];
   float *dst=&buf[(size_t)((step+dsteps)%(dsteps+1))*N];
   for(int i=0;i<N;i++){
     if(refr[i]>0){refr[i]-=DT;V[i]=VR;}
     else{
       double ext;
       if(poisson){
         double u=unif(); int c=0; while(u>cdf[c])c++;
         ext=J*c;
         if(step>=burn_step && i<1000){ext_events+=c;ext_events_sq+=(long)c*c;ext_draws++;}
       }else ext=ext_mean+ext_sd*gauss();
       V[i]=V[i]*decay+inp[i]+ext;
       if(V[i]>=TH){
         V[i]=VR;refr[i]=TRP;
         double w=(i<NE)?J:-g*J;
         for(int k=off[i];k<off[i+1];k++)dst[targets[k]]+=w;
         if(step>=burn_step){
           spk_count[i]++;
           double t=step*DT;
           if(last[i]>=0){double d=t-last[i];isi_sum[i]+=d;isi_sq[i]+=d*d;isi_n[i]++;}
           last[i]=t;
           if(i<NE){
             pop[(int)((step-burn_step)*DT/2)]++;
             pop10[(int)((step-burn_step)*DT/10)]++;
             if(i<100)counts[i*cbins+(int)((step-burn_step)*DT/10)]++;
           }
         }
       }
     }
     inp[i]=0;
   }
 }
 double dur=(T-BURN)/1000.0,rateE=0,rateI=0,cv=0;int ncv=0;
 for(int i=0;i<NE;i++){rateE+=spk_count[i]/dur; if(isi_n[i]>5){double m=isi_sum[i]/isi_n[i];double v=isi_sq[i]/isi_n[i]-m*m;cv+=sqrt(v>0?v:0)/m;ncv++;}}
 for(int i=NE;i<N;i++)rateI+=spk_count[i]/dur;
 rateE/=NE;rateI/=NI;cv/=ncv;
 double pm=0,pv=0;for(int i=0;i<popbins;i++)pm+=pop[i];pm/=popbins;
 for(int i=0;i<popbins;i++)pv+=(pop[i]-pm)*(pop[i]-pm);pv/=popbins;
 double pm10=0,pv10=0;for(int i=0;i<popbins10;i++)pm10+=pop10[i];pm10/=popbins10;
 for(int i=0;i<popbins10;i++)pv10+=(pop10[i]-pm10)*(pop10[i]-pm10);pv10/=popbins10;
 double pair=0;int np=0;
 for(int a=0;a<100;a++)for(int b=a+1;b<100;b++){
   double ma=0,mb=0;for(int k=0;k<cbins;k++){ma+=counts[a*cbins+k];mb+=counts[b*cbins+k];}ma/=cbins;mb/=cbins;
   double cov=0,va=0,vb=0;for(int k=0;k<cbins;k++){double da=counts[a*cbins+k]-ma,db=counts[b*cbins+k]-mb;cov+=da*db;va+=da*da;vb+=db*db;}
   if(va>0&&vb>0){pair+=cov/sqrt(va*vb);np++;}
 }
 double ext_m=ext_draws?(double)ext_events/ext_draws:0;
 double ext_v=ext_draws?(double)ext_events_sq/ext_draws-ext_m*ext_m:0;
 printf("{\"g\":%.3f,\"eta\":%.3f,\"seed\":%ld,\"mode\":\"%s\",\"T_ms\":%.0f,\"burn_ms\":%.0f,\"dt_ms\":%.3f,\"lambda_ext\":%.4f,\"ext_count_mean\":%.4f,\"ext_count_var\":%.4f,\"rate_E\":%.4f,\"rate_I\":%.4f,\"cv_E\":%.4f,\"pop_fano_2ms\":%.4f,\"pop_fano_10ms\":%.4f,\"pair_corr_10ms\":%.5f}\n",
   g,eta,seed,poisson?"poisson":"gauss",T,BURN,DT,lambda,ext_m,ext_v,rateE,rateI,cv,pv/pm,pv10/pm10,pair/np);
 return 0;
}

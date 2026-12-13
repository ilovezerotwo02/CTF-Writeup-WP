/* pnchip.c -- chip-rate PN correlation test.
 * A -20dB spread-spectrum watermark is invisible to every statistic we ran, but a
 * single global correlation against the right PN sequence reveals it at huge SNR:
 * r_noise = 1/sqrt(N) = 3.3e-4 for N=9.2M, so even a -60dB watermark shows up.
 * Tests 10 PRNG->bit mappings x 7 views, plus windowed decoding for the top hits.
 */
#include <stdio.h>
#include <stdlib.h>
#include <math.h>
#include <string.h>
#include <stdint.h>

#define NN 9219456        /* frames */
#define NV 7

static int16_t pcm[NN*2];
static float   *view[NV];
static const char *vname[NV]={"L","R","S","D","absL","absD","absS"};
static double  *pn;

/* ---- PRNGs ---- */
static uint32_t mt_state[624]; static int mt_idx=625;
static void mt_seed(uint32_t s){ mt_state[0]=s; for(int i=1;i<624;i++){ uint32_t p=mt_state[i-1]; mt_state[i]=1812433253u*(p^(p>>30))+i;} mt_idx=624; }
static uint32_t mt_next(void){ if(mt_idx>=624){ for(int i=0;i<624;i++){ uint32_t y=(mt_state[i]&0x80000000u)|(mt_state[(i+1)%624]&0x7fffffffu);
   mt_state[i]=mt_state[(i+397)%624]^(y>>1)^((y&1)?0x9908b0dfu:0);} mt_idx=0;}
 uint32_t y=mt_state[mt_idx++]; y^=y>>11; y^=(y<<7)&0x9d2c5680u; y^=(y<<15)&0xefc60000u; y^=y>>18; return y; }

static uint32_t xs_state;
static void xs_seed(uint32_t s){ xs_state=s?s:0x12345678u; }
static uint32_t xs_next(void){ uint32_t x=xs_state; x^=x<<13; x^=x>>17; x^=x<<5; xs_state=x; return x; }

typedef struct { const char *name; int kind; int bit; } SRC;
/* kind 0=glibc rand, 1=mt19937, 2=xorshift32, 3=lcg_numrec, 4=java_random */
static SRC srcs[] = {
 {"glibc_rand_b0",0,0},{"glibc_rand_b30",0,30},
 {"mt_b0",1,0},{"mt_b31",1,31},
 {"xs_b0",2,0},{"xs_b31",2,31},
 {"lcg_nr_b0",3,0},{"lcg_nr_b16",3,16},{"lcg_nr_b30",3,30},
 {"java_b0",4,0},{"java_b31",4,31},
};
#define NSRC ((int)(sizeof(srcs)/sizeof(srcs[0])))

static uint32_t lcg_nr_state, java_state;
static void gen_pn(int kind,int bit,const double *dummy){
  (void)dummy;
  uint32_t s=0x51A7C3D1u;
  if(kind==0){ srand(s); }
  else if(kind==1){ mt_seed(s); }
  else if(kind==2){ xs_seed(s); }
  else if(kind==3){ lcg_nr_state=s; }
  else { java_state=(s^0x5DEECE66DULL)&((1ULL<<48)-1); }
  for(long i=0;i<NN;i++){
    uint32_t v;
    if(kind==0) v=(uint32_t)rand();
    else if(kind==1) v=mt_next();
    else if(kind==2) v=xs_next();
    else if(kind==3){ lcg_nr_state=lcg_nr_state*1103515245u+12345u; v=lcg_nr_state>>1; }
    else { uint64_t st=java_state; st=(st*0x5DEECE66DULL+0xB)&((1ULL<<48)-1); java_state=(uint32_t)st; v=(uint32_t)(st>>17); }
    pn[i]=((v>>bit)&1u)?1.0:-1.0;
  }
}

int main(void){
  FILE *f=fopen("/home/zerotwo/isctf4/vs/out2.wav","rb");
  if(!f){perror("open");return 1;}
  if(fseek(f,44,SEEK_SET)){perror("seek");return 1;}
  if(fread(pcm,sizeof(int16_t),NN*2,f)!=(size_t)(NN*2)){fprintf(stderr,"short read\n");return 1;}
  fclose(f);
  for(int k=0;k<NV;k++) view[k]=malloc(sizeof(float)*NN);
  pn=malloc(sizeof(double)*NN);
  for(long i=0;i<NN;i++){
    double L=pcm[2*i], R=pcm[2*i+1], S=(L+R)*0.5, D=(L-R)*0.5;
    view[0][i]=(float)L; view[1][i]=(float)R; view[2][i]=(float)S; view[3][i]=(float)D;
    view[4][i]=(float)fabs(L); view[5][i]=(float)fabs(D); view[6][i]=(float)fabs(S);
  }
  /* centre and normalise each view */
  for(int k=0;k<NV;k++){
    double m=0; for(long i=0;i<NN;i++) m+=view[k][i]; m/=NN;
    double ss=0; for(long i=0;i<NN;i++){ double d=view[k][i]-m; ss+=d*d; }
    double nrm=sqrt(ss);
    for(long i=0;i<NN;i++) view[k][i]=(float)((view[k][i]-m)/nrm);
    fprintf(stderr,"view %s mean %.3f rms %.3f\n",vname[k],m,sqrt(ss/NN));
  }
  double pnrm=sqrt((double)NN);
  printf("threshold 5/sqrt(N) = %.3e ; 10/sqrt(N) = %.3e\n",5.0/sqrt((double)NN),10.0/sqrt((double)NN));
  printf("%-16s","source");
  for(int k=0;k<NV;k++) printf(" %9s",vname[k]);
  printf("\n");
  double best=0; int bs=-1,bv=-1;
  for(int s=0;s<NSRC;s++){
    gen_pn(srcs[s].kind,srcs[s].bit,NULL);
    double nn=0; for(long i=0;i<NN;i++) nn+=pn[i]*pn[i]; nn=sqrt(nn);
    printf("%-16s",srcs[s].name);
    for(int k=0;k<NV;k++){
      double acc=0;
      const float *v=view[k];
      for(long i=0;i<NN;i++) acc+=(double)v[i]*pn[i];
      double r=acc/nn;
      printf(" %+9.2e",r);
      if(fabs(r)>fabs(best)){best=r;bs=s;bv=k;}
    }
    printf("\n");
    fflush(stdout);
  }
  (void)pnrm;
  printf("\nBEST |r| = %.4e  source=%s view=%s  (noise floor %.2e)\n",
         fabs(best),srcs[bs].name,vname[bv],1.0/sqrt((double)NN));

  /* windowed decode with the best source on the best view, several window sizes */
  printf("\n--- windowed decode: source %s, view %s ---\n",srcs[bs].name,vname[bv]);
  gen_pn(srcs[bs].kind,srcs[bs].bit,NULL);
  int wins[]={1024,2048,4096,8000,16000};
  for(int wi=0;wi<5;wi++){
    long W=wins[wi], M=NN/W;
    double *val=malloc(sizeof(double)*M);
    for(long b=0;b<M;b++){
      double acc=0; const float *v=view[bv];
      for(long i=b*W;i<(b+1)*W;i++) acc+=(double)v[i]*pn[i];
      val[b]=acc;
    }
    /* 2-means on |val| */
    double mu=0,sa=0; for(long b=0;b<M;b++){mu+=val[b];} mu/=M;
    for(long b=0;b<M;b++) sa+=(val[b]-mu)*(val[b]-mu);
    double sd=sqrt(sa/M);
    double sep=fabs(mu)/(sd+1e-30);
    /* bit decode: threshold at mean */
    int nbits=(int)M; if(nbits>8*400) nbits=8*400;
    unsigned char buf[400]; memset(buf,0,sizeof(buf));
    for(int i=0;i<8*400 && i<(int)M;i++){
      int bit=val[i]>mu?1:0;
      buf[i/8]=(unsigned char)((buf[i/8]<<1)|bit);
    }
    int pr=0; for(int i=0;i<400;i++) if(buf[i]>=32&&buf[i]<127) pr++;
    printf("window %6ld M=%5ld  mean %+9.3f sd %8.3f |mean|/sd %5.3f  printable %3d/400  %02x%02x%02x%02x\n",
           W,M,mu,sd,sep,pr,buf[0],buf[1],buf[2],buf[3]);
    free(val);
  }
  return 0;
}

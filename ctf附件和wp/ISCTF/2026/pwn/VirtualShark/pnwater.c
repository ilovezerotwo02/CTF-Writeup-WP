// pnwater.c -- blind spread-spectrum watermark DETECTOR
// hypothesis: block i of the audio carries 1 bit as sign(corr(block_i, PN_i))
// PN from seed 0x51A7C3D1.  Detector: histogram of corr should be BIMODAL.
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <stdint.h>
#include <math.h>

static int16_t *pcm; static long NF;
static int32_t *Lv,*Rv,*Sv,*Dv,*Xv,*Av;

static const char *MAG[] = {"ISCTF","ISCTF{","flag{","CTF{","PK\x03\x04","\x89PNG","GIF89a","%PDF","\x1f\x8b\x08"};
#define NMAG 9
static int hits = 0;

static void scan(const char *tag, const unsigned char *b, long n) {
    for (int m = 0; m < NMAG; m++) {
        int ml = (int)strlen(MAG[m]);
        for (long i = 0; i + ml <= n; i++)
            if (!memcmp(b+i, MAG[m], ml)) {
                printf("    *** HIT %s off=%ld %s\n", tag, i, MAG[m]); hits++;
                printf("        ctx: ");
                for (long k = (i>24?i-24:0); k < (i+64<n?i+64:n); k++)
                    putchar((b[k]>=32&&b[k]<127)?b[k]:'.');
                printf("\n");
                break;
            }
    }
}

/* ---------- PRNGs ---------- */
static uint32_t mt[624]; static int mti = 624;
static void mt_s(uint32_t s){ mt[0]=s; for(int i=1;i<624;i++) mt[i]=1812433253u*(mt[i-1]^(mt[i-1]>>30))+i; mti=624; }
static uint32_t mt_n(void){
    if(mti>=624){ for(int i=0;i<624;i++){ uint32_t y=(mt[i]&0x80000000u)+(mt[(i+1)%624]&0x7fffffffu);
        mt[i]=mt[(i+397)%624]^(y>>1)^((y&1)?0x9908b0dfu:0);} mti=0; }
    uint32_t y=mt[mti++]; y^=y>>11; y^=(y<<7)&0x9d2c5680u; y^=(y<<15)&0xefc60000u; y^=y>>18; return y;
}
static uint32_t gs;
static uint32_t xs_n(void){ uint32_t x=gs; x^=x<<13; x^=x>>17; x^=x<<5; return gs=x; }
static uint32_t ls;
static uint32_t lcg_n(void){ ls=ls*1103515245u+12345u; return ls; }
/* glibc TYPE_3 additive feedback, straightforward (non-ring) implementation */
static int32_t *gr; static int gn;
static void gl_s(uint32_t s){
    gn = 34;
    gr = malloc(sizeof(int32_t)*4000000);
    gr[0]=(int32_t)s;
    for(int i=1;i<31;i++){ long long v=(16807LL*gr[i-1])%2147483647LL; if(v<0)v+=2147483647LL; gr[i]=(int32_t)v; }
    for(int i=31;i<34;i++) gr[i]=gr[i-31];
    for(int i=34;i<gn;i++) gr[i]=(int32_t)((uint32_t)gr[i-31]+(uint32_t)gr[i-3]);
}
static uint32_t gl_n(void){ gr[gn]=(int32_t)((uint32_t)gr[gn-31]+(uint32_t)gr[gn-3]); return ((uint32_t)gr[gn++])>>1; }

typedef struct { const char *name; int kind; } G;
static G GENS[4] = {{"mt19937",0},{"glibc_random",1},{"xorshift32",2},{"lcg_nr",3}};
static void gseed(int k,uint32_t s){ if(k==0)mt_s(s); else if(k==1)gl_s(s); else if(k==2)gs=s?s:1; else ls=s; }
static uint32_t gnext(int k){ return k==0?mt_n():(k==1?gl_n():(k==2?xs_n():lcg_n())); }

int main(int argc,char**argv){
    const char *path = argc>1?argv[1]:"/home/zerotwo/isctf4/vs/out2.wav";
    uint32_t SEED = 0x51A7C3D1u;
    FILE*f=fopen(path,"rb"); if(!f){perror("wav");return 1;}
    fseek(f,0,SEEK_END); long sz=ftell(f); fseek(f,44,SEEK_SET);
    NF=(sz-44)/4; printf("frames %ld\n",NF);
    pcm=malloc(NF*4); if(fread(pcm,4,NF,f)!=(size_t)NF) fprintf(stderr,"short read\n"); fclose(f);

    Lv=malloc(NF*4);Rv=malloc(NF*4);Sv=malloc(NF*4);Dv=malloc(NF*4);Xv=malloc(NF*4);Av=malloc(NF*4);
    for(long i=0;i<NF;i++){ Lv[i]=pcm[2*i]; Rv[i]=pcm[2*i+1];
        Sv[i]=(int32_t)(((int64_t)Lv[i]+Rv[i])/2); Dv[i]=Lv[i]-Rv[i];
        Xv[i]=Lv[i]^Rv[i]; Av[i]=abs(Dv[i]); }
    const char*VN[6]={"L","R","S","D","X","absD"}; int32_t*VV[6]={Lv,Rv,Sv,Dv,Xv,Av};

    int BS[]={128,256,512,1024,2048,4096,4800,8192,9600,16384};
    int NBS=sizeof(BS)/sizeof(BS[0]);
    unsigned char *bits=malloc(NF/128+64);

    printf("\n=== PN block-correlation detector ===\n");
    printf("bimodal => separation = |m1-m2| / sqrt((s1^2+s2^2)/2) ; >2.0 is suspicious\n");

    for(int gi=0; gi<4; gi++){
      for(int bi=0; bi<NBS; bi++){
        int B=BS[bi];
        long nb=NF/B;
        double *corr=malloc(sizeof(double)*nb);
        /* ---- mode A: single continuous PRNG stream of +/-1 chips ---- */
        gseed(gi,SEED);
        for(long i=0;i<nb;i++){
            const int32_t *v=VV[0]; (void)v;
            double acc=0; long n=0;
            for(int j=0;j<B;j++){
                int32_t w = (j&1)? (gnext(gi)&1) : (gnext(gi)&1);
                double x = (double)Dv[i*B+j];
                acc += (w? 1.0 : -1.0) * x;
                n++;
            }
            corr[i]=acc/sqrt((double)n);
        }
        /* bimodality via 2-means on corr */
        double mn=1e18,mx=-1e18,su=0; for(long i=0;i<nb;i++){ if(corr[i]<mn)mn=corr[i]; if(corr[i]>mx)mx=corr[i]; su+=corr[i]; }
        double m=su/nb, c1=mn, c2=mx;
        for(int it=0;it<60;it++){
            double s1=0,n1=0,s2=0,n2=0;
            for(long i=0;i<nb;i++){ if(fabs(corr[i]-c1)<fabs(corr[i]-c2)){s1+=corr[i];n1++;} else {s2+=corr[i];n2++;} }
            if(n1<2||n2<2) break;
            c1=s1/n1; c2=s2/n2;
        }
        double v1=0,v2=0; long k1=0,k2=0;
        for(long i=0;i<nb;i++){ if(fabs(corr[i]-c1)<fabs(corr[i]-c2)){v1+=(corr[i]-c1)*(corr[i]-c1);k1++;} else {v2+=(corr[i]-c2)*(corr[i]-c2);k2++;} }
        double sd1=sqrt(v1/(k1>1?k1-1:1)), sd2=sqrt(v2/(k2>1?k2-1:1));
        double pooled=sqrt((sd1*sd1+sd2*sd2)/2)+1e-12;
        double sep=fabs(c1-c2)/pooled;
        printf("  %-13s B=%-6d n=%4ld  c1=%9.1f(n%4ld) c2=%9.1f(n%4ld) sep=%5.2f\n",
               GENS[gi].name,B,nb,c1,k1,c2,k2,sep);
        if(sep>1.6 && k1>20 && k2>20){
            double thr=(c1+c2)/2, lo=(c1<c2?c1:c2);
            long nb2=nb/8;
            for(long i=0;i<nb2;i++){
                unsigned char by=0;
                for(int b=0;b<8;b++){
                    double cv=corr[i*8+b];
                    int bit = (lo==c1)?(cv>thr):(cv<thr);
                    by=(unsigned char)((by<<1)|bit);
                }
                bits[i]=by;
            }
            char tag[96]; snprintf(tag,sizeof(tag),"PN %s B%d",GENS[gi].name,B);
            scan(tag,bits,nb2);
        }
        free(corr);
      }
    }
    printf("\nTOTAL HITS %d\n",hits);
    return 0;
}

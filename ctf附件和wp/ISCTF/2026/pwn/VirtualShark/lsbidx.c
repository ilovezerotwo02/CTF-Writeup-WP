// PRNG-indexed LSB brute force.
// Hypothesis: seed 0x51A7C3D1 drives a PRNG that selects WHICH samples carry
// the payload bits. Because only ~a few hundred samples are touched, the LSB
// plane stays statistically uniform -- exactly what we measured. So the seed
// has to be replayed to find the index sequence.
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <stdint.h>

#define SEED 0x51A7C3D1u

/* ---------------- PRNGs: produce uint32 stream ---------------- */
typedef struct { const char *name; void (*init)(uint32_t); uint32_t (*next)(void); } RNG;

static uint32_t mt[624]; static int mti = 625;
static void mt_seed(uint32_t s){ mt[0]=s; for(mti=1;mti<624;mti++) mt[mti]=1812433253u*(mt[mti-1]^(mt[mti-1]>>30))+(uint32_t)mti; }
static uint32_t mt_next(void){
    uint32_t y;
    if(mti>=624){ for(int k=0;k<624;k++){ y=(mt[k]&0x80000000u)|(mt[(k+1)%624]&0x7fffffffu);
        mt[k]=mt[(k+397)%624]^(y>>1)^((y&1u)?0x9908b0dfu:0u);} mti=0; }
    y=mt[mti++]; y^=y>>11; y^=(y<<7)&0x9d2c5680u; y^=(y<<15)&0xefc60000u; y^=y>>18; return y;
}

static uint32_t lcg_state;
static void lcg_seed(uint32_t s){ lcg_state=s; }
static uint32_t lcg_next(void){ lcg_state=lcg_state*1664525u+1013904223u; return lcg_state; }

static uint32_t xs_state;
static void xs_seed(uint32_t s){ xs_state=s?s:1u; }
static uint32_t xs_next(void){ uint32_t x=xs_state; x^=x<<13; x^=x>>17; x^=x<<5; xs_state=x; return x; }

static uint32_t ansi_state;
static void ansi_seed(uint32_t s){ ansi_state=s; }
static uint32_t ansi_next(void){ ansi_state=(ansi_state*1103515245u+12345u)&0x7fffffffu; return ansi_state; }

static uint32_t ms_state;
static void ms_seed(uint32_t s){ ms_state=s; }
static uint32_t ms_next(void){ ms_state=ms_state*214013u+2531011u; return (ms_state>>16)&0x7fff; }

static void g_rand_seed(uint32_t s){ srand(s); }
static uint32_t g_rand_next(void){ return (uint32_t)rand(); }
static void g_random_seed(uint32_t s){ srandom(s); }
static uint32_t g_random_next(void){ return (uint32_t)random(); }

static RNG rngs[] = {
    {"mt19937",      mt_seed,      mt_next},
    {"lcg_nr",       lcg_seed,     lcg_next},
    {"xorshift32",   xs_seed,      xs_next},
    {"lcg_ansi",     ansi_seed,    ansi_next},
    {"msvc_rand",    ms_seed,      ms_next},
    {"glibc_rand",   g_rand_seed,  g_rand_next},
    {"glibc_random", g_random_seed,g_random_next},
};
#define NRNG ((int)(sizeof(rngs)/sizeof(rngs[0])))

/* ---------------- data ---------------- */
static int16_t *w;      /* interleaved L,R int16 */
static long nfr;        /* frames */
static int16_t *Lv,*Rv,*Sv,*Dv,*Xv;

/* ---------------- views ---------------- */
typedef struct { const char *name; int16_t *p; } VIEW;
static VIEW views[5];

/* ---------------- search ---------------- */
static const char *needles[] = {"ISCTF{","ISCTF","flag{","CTF{","F{","PK\x03\x04"};
#define NN ((int)(sizeof(needles)/sizeof(needles[0])))

static int find_bytes(const uint8_t *b, long n, const char *nd){
    int nl=(int)strlen(nd);
    for(long i=0;i+nl<=n;i++) if(!memcmp(b+i,nd,nl)) return (int)i;
    return -1;
}

static void pack(const uint8_t *bits, long nbits, uint8_t *out, int msb){
    long nb=nbits/8;
    for(long i=0;i<nb;i++){
        uint8_t v=0;
        for(int k=0;k<8;k++){
            int bit=bits[i*8+k];
            if(msb) v=(uint8_t)((v<<1)|bit); else v|=(uint8_t)(bit<<k);
        }
        out[i]=v;
    }
}

#define MAXBITS 200000

int main(int argc,char**argv){
    const char *path = argc>1?argv[1]:"/home/zerotwo/isctf4/vs/out.wav";
    FILE *f=fopen(path,"rb"); if(!f){perror("open");return 1;}
    fseek(f,0,SEEK_END); long fl=ftell(f); fseek(f,0,SEEK_SET);
    uint8_t *raw=malloc((size_t)fl);
    if(fread(raw,1,(size_t)fl,f)!=(size_t)fl){return 1;} fclose(f);
    long i=12; uint8_t *data=NULL; long dl=0;
    while(i+8<=fl){
        uint32_t sz=(uint32_t)raw[i+4]|((uint32_t)raw[i+5]<<8)|((uint32_t)raw[i+6]<<16)|((uint32_t)raw[i+7]<<24);
        if(!memcmp(raw+i,"data",4)){ data=raw+i+8; dl=sz; break; }
        i+=8+sz+(sz&1);
    }
    if(!data){fprintf(stderr,"no data\n");return 1;}
    nfr=dl/4;
    w=(int16_t*)data;
    Lv=malloc((size_t)nfr*2); Rv=malloc((size_t)nfr*2);
    Sv=malloc((size_t)nfr*2); Dv=malloc((size_t)nfr*2); Xv=malloc((size_t)nfr*2);
    for(long k=0;k<nfr;k++){
        int32_t l=w[k*2], r=w[k*2+1];
        Lv[k]=(int16_t)l; Rv[k]=(int16_t)r;
        Sv[k]=(int16_t)((l+r)/2); Dv[k]=(int16_t)((l-r)/2);
        Xv[k]=(int16_t)(l^r);
    }
    views[0]=(VIEW){"L",Lv}; views[1]=(VIEW){"R",Rv}; views[2]=(VIEW){"S",Sv};
    views[3]=(VIEW){"D",Dv}; views[4]=(VIEW){"X",Xv};
    printf("frames=%ld\n",nfr);

    uint8_t *bits=malloc(MAXBITS);
    uint8_t *bytes=malloc(MAXBITS/8+8);
    long hits=0;

    /* strategy A: idx = next()%M ; bit = bit0 of sample[idx]  (with/without replacement implicit) */
    for(int g=0; g<NRNG; g++){
      for(int v=0; v<5; v++){
        for(int mode=0; mode<3; mode++){
          rngs[g].init(SEED);
          long M=nfr;
          long NB=MAXBITS;
          if(mode==0){
            for(long k=0;k<NB;k++){
              uint32_t r=rngs[g].next();
              long idx=(long)(r % (uint32_t)M);
              bits[k]=(uint8_t)(((uint16_t)views[v].p[idx])&1);
            }
          } else if(mode==1){
            /* bit index and sample index both from stream */
            for(long k=0;k<NB;k++){
              uint32_t r1=rngs[g].next(), r2=rngs[g].next();
              long idx=(long)(r1%(uint32_t)M);
              int b=(int)(r2%16);
              bits[k]=(uint8_t)((((uint16_t)views[v].p[idx])>>b)&1);
            }
          } else {
            /* bit taken directly from stream parity */
            for(long k=0;k<NB;k++){
              uint32_t r=rngs[g].next();
              bits[k]=(uint8_t)(r&1u);
            }
          }
          for(int ord=0;ord<2;ord++){
            pack(bits,NB,bytes,ord);
            for(int pol=0;pol<2;pol++){
              if(pol) for(long k=0;k<NB/8;k++) bytes[k]^=0xff;
              for(int nd=0;nd<NN;nd++){
                int p=find_bytes(bytes,NB/8,needles[nd]);
                if(p>=0){
                  hits++;
                  printf("HIT A rng=%s view=%s mode=%d %s pol=%d needle=%s off=%d\n",
                    rngs[g].name,views[v].name,mode,ord?"lsb":"msb",pol,needles[nd],p);
                  printf("   ");
                  for(int z=p>16?p-16:0; z<p+64 && z<NB/8; z++)
                    putchar((bytes[z]>=32&&bytes[z]<127)?bytes[z]:'.');
                  printf("\n");
                }
              }
              if(pol) for(long k=0;k<NB/8;k++) bytes[k]^=0xff;
            }
          }
        }
      }
      printf("done rng=%s hits=%ld\n",rngs[g].name,hits); fflush(stdout);
    }

    /* strategy B: sample WITHOUT replacement (partial Fisher-Yates) */
    long *perm=malloc((size_t)nfr*sizeof(long));
    for(int g=0; g<NRNG; g++){
      for(int v=0; v<5; v++){
        rngs[g].init(SEED);
        for(long k=0;k<nfr;k++) perm[k]=k;
        long NB=MAXBITS;
        for(long k=0;k<NB;k++){
          long j=k+(long)(rngs[g].next()%(uint32_t)(nfr-k));
          long t=perm[k]; perm[k]=perm[j]; perm[j]=t;
          bits[k]=(uint8_t)(((uint16_t)views[v].p[perm[k]])&1);
        }
        for(int ord=0;ord<2;ord++){
          pack(bits,NB,bytes,ord);
          for(int nd=0;nd<NN;nd++){
            int p=find_bytes(bytes,NB/8,needles[nd]);
            if(p>=0){ hits++; printf("HIT B rng=%s view=%s %s needle=%s off=%d\n",
              rngs[g].name,views[v].name,ord?"lsb":"msb",needles[nd],p); }
          }
        }
      }
      printf("done B rng=%s hits=%ld\n",rngs[g].name,hits); fflush(stdout);
    }

    /* strategy C: raw 16-bit word stream (L,R interleaved as one array) */
    for(int g=0; g<NRNG; g++){
      for(int mode=0;mode<2;mode++){
        rngs[g].init(SEED);
        long M=nfr*2, NB=MAXBITS;
        for(long k=0;k<NB;k++){
          uint32_t r=rngs[g].next();
          long idx=(long)(r%(uint32_t)M);
          int b = mode? (int)((rngs[g].next())%16) : 0;
          bits[k]=(uint8_t)(((uint16_t)w[idx]>>b)&1);
        }
        for(int ord=0;ord<2;ord++){
          pack(bits,NB,bytes,ord);
          for(int nd=0;nd<NN;nd++){
            int p=find_bytes(bytes,NB/8,needles[nd]);
            if(p>=0){ hits++; printf("HIT C rng=%s mode=%d %s needle=%s off=%d\n",
              rngs[g].name,mode,ord?"lsb":"msb",needles[nd],p); }
          }
        }
      }
      printf("done C rng=%s hits=%ld\n",rngs[g].name,hits); fflush(stdout);
    }

    printf("TOTAL HITS = %ld\n",hits);
    return 0;
}

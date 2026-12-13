// CRC-oracle cracker for VirtualShark chunks 548 / 589.
// The RWV1 header stores crc32(ORIGINAL body) but the delivered body has been
// transformed, so crc32(body_now) != header_crc for exactly these two chunks.
// => any candidate inverse transform can be validated by recomputing crc32.
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <stdint.h>

#define NF 9219456          /* frames */
#define BODY 52683          /* bytes per chunk body */
#define NCH 700

static uint32_t crc_tab[256];
static void crc_init(void){
    for(uint32_t i=0;i<256;i++){ uint32_t c=i;
        for(int k=0;k<8;k++) c = (c&1)? 0xEDB88320u^(c>>1) : c>>1;
        crc_tab[i]=c; }
}
static uint32_t crc32b(const uint8_t *p, size_t n){
    uint32_t c=0xFFFFFFFFu;
    for(size_t i=0;i<n;i++) c = crc_tab[(c^p[i])&0xFF] ^ (c>>8);
    return c^0xFFFFFFFFu;
}

/* ---------------- RNGs ---------------- */
static uint32_t mt[624]; static int mti=625;
static void mt_seed(uint32_t s){ mt[0]=s; for(mti=1;mti<624;mti++) mt[mti]=1812433253u*(mt[mti-1]^(mt[mti-1]>>30))+(uint32_t)mti; }
static uint32_t mt_next(void){
    uint32_t y;
    if(mti>=624){ for(int k=0;k<624;k++){ y=(mt[k]&0x80000000u)|(mt[(k+1)%624]&0x7fffffffu);
        mt[k]=mt[(k+397)%624]^(y>>1)^((y&1u)?0x9908b0dfu:0u);} mti=0; }
    y=mt[mti++]; y^=y>>11; y^=(y<<7)&0x9d2c5680u; y^=(y<<15)&0xefc60000u; y^=y>>18; return y;
}
static uint32_t st_;
static void lcg_nr_s(uint32_t s){st_=s;} static uint32_t lcg_nr_n(void){st_=st_*1664525u+1013904223u;return st_;}
static void lcg_an_s(uint32_t s){st_=s;} static uint32_t lcg_an_n(void){st_=(st_*1103515245u+12345u)&0x7fffffffu;return st_;}
static void lcg_ms_s(uint32_t s){st_=s;} static uint32_t lcg_ms_n(void){st_=st_*214013u+2531011u;return (st_>>16)&0x7fff;}
static void xs_s(uint32_t s){st_=s?s:1u;} static uint32_t xs_n(void){uint32_t x=st_;x^=x<<13;x^=x>>17;x^=x<<5;st_=x;return x;}
static void gl_r_s(uint32_t s){srand(s);} static uint32_t gl_r_n(void){return (uint32_t)rand();}
static void gl_R_s(uint32_t s){srandom(s);} static uint32_t gl_R_n(void){return (uint32_t)random();}

typedef struct{const char*name;void(*init)(uint32_t);uint32_t(*next)(void);}RNG;
static RNG R[]={
 {"mt19937",mt_seed,mt_next},{"lcg_nr",lcg_nr_s,lcg_nr_n},{"lcg_ansi",lcg_an_s,lcg_an_n},
 {"lcg_msvc",lcg_ms_s,lcg_ms_n},{"xorshift32",xs_s,xs_n},{"glibc_rand",gl_r_s,gl_r_n},
 {"glibc_random",gl_R_s,gl_R_n},
};
#define NR ((int)(sizeof(R)/sizeof(R[0])))

static uint8_t *wav;      /* whole wav file */
static uint8_t *data;     /* PCM data area */
static size_t dlen;
static int16_t *allv;     /* interleaved int16 of data */

static uint32_t tgt[2]={0x153f8128u,0x72d5275f};   /* 548, 589 */
static int tid[2]={548,589};
static uint8_t *bod[2];

static long hits=0;
static void check(const char*what,int c,const uint8_t*p){
    uint32_t v=crc32b(p,BODY);
    if(v==tgt[c]){
        hits++;
        printf("*** CRC MATCH *** %s chunk=%d crc=%08x\n",what,tid[c],v);
        FILE*f=fopen("/home/zerotwo/isctf4/vs/CRACK.bin","wb"); fwrite(p,1,BODY,f); fclose(f);
        for(int i=0;i<200;i++) putchar((p[i]>=32&&p[i]<127)?p[i]:'.');
        printf("\n");
    }
}

int main(void){
    crc_init();
    FILE*f=fopen("/home/zerotwo/isctf4/vs/out.wav","rb");
    fseek(f,0,SEEK_END); long fl=ftell(f); fseek(f,0,SEEK_SET);
    wav=malloc(fl); if(fread(wav,1,fl,f)!=(size_t)fl)return 1; fclose(f);
    /* locate data */
    long i=12; 
    while(i+8<=fl){
        uint32_t sz=(uint32_t)wav[i+4]|((uint32_t)wav[i+5]<<8)|((uint32_t)wav[i+6]<<16)|((uint32_t)wav[i+7]<<24);
        if(!memcmp(wav+i,"data",4)){ data=wav+i+8; dlen=sz; break; }
        i+=8+sz+(sz&1);
    }
    printf("data len %zu\n",dlen);
    for(int c=0;c<2;c++) bod[c]=data+(size_t)tid[c]*BODY;
    printf("identity crc: 548=%08x (target %08x)  589=%08x (target %08x)\n",
        crc32b(bod[0],BODY),tgt[0],crc32b(bod[1],BODY),tgt[1]);

    uint8_t *tmp=malloc(BODY), *tmp2=malloc(BODY);

    /* ---- T1: identity / reverse / not / byte swaps ---- */
    for(int c=0;c<2;c++){
        memcpy(tmp,bod[c],BODY);
        memcpy(tmp2,bod[c],BODY); for(size_t k=0;k<BODY;k++) tmp2[k]=(uint8_t)~tmp2[k]; check("NOT",c,tmp2);
        memcpy(tmp2,bod[c],BODY); for(size_t k=0;k<BODY;k++) tmp2[k]=bod[c][BODY-1-k]; check("REVERSE",c,tmp2);
        memcpy(tmp2,bod[c],BODY);
        for(size_t k=0;k+1<BODY;k+=2){ uint8_t t=tmp2[k]; tmp2[k]=tmp2[k+1]; tmp2[k+1]=t; }
        check("BYTESWAP16",c,tmp2);
        memcpy(tmp2,bod[c],BODY);
        for(size_t k=0;k+3<BODY;k+=4){ uint8_t a=tmp2[k],b=tmp2[k+1]; tmp2[k]=tmp2[k+3]; tmp2[k+1]=tmp2[k+2]; tmp2[k+2]=b; tmp2[k+3]=a; }
        check("BYTESWAP32",c,tmp2);
    }
    printf("T1 done hits=%ld\n",hits); fflush(stdout);

    /* ---- T2: cyclic rotations ---- */
    for(int c=0;c<2;c++){
        uint8_t *rot=malloc(BODY*2); memcpy(rot,bod[c],BODY); memcpy(rot+BODY,bod[c],BODY);
        for(size_t r=1;r<BODY;r++){
            if(crc32b(rot+r,BODY)==tgt[c]){
                hits++; printf("*** CRC MATCH ROTATION r=%zu chunk=%d\n",r,tid[c]);
                FILE*g=fopen("/home/zerotwo/isctf4/vs/CRACK.bin","wb"); fwrite(rot+r,1,BODY,g); fclose(g);
            }
        }
        free(rot);
        printf("T2 rot done chunk=%d hits=%ld\n",tid[c],hits); fflush(stdout);
    }

    /* ---- T3: XOR with every other chunk body (OTP) ---- */
    for(int c=0;c<2;c++){
        for(int j=0;j<NCH;j++){
            if(j==tid[c]) continue;
            const uint8_t *o=data+(size_t)j*BODY;
            for(size_t k=0;k<BODY;k++) tmp[k]=bod[c][k]^o[k];
            check("XOR_CHUNK",c,tmp);
            for(size_t k=0;k<BODY;k++) tmp[k]=(uint8_t)(bod[c][k]+o[k]);
            check("ADD_CHUNK",c,tmp);
            for(size_t k=0;k<BODY;k++) tmp[k]=(uint8_t)(bod[c][k]-o[k]);
            check("SUB_CHUNK",c,tmp);
        }
        printf("T3 otp done chunk=%d hits=%ld\n",tid[c],hits); fflush(stdout);
    }

    /* ---- T4: PRNG keystreams, per-chunk (skip 0) and global (skip=tid*BODY) ---- */
    for(int g=0;g<NR;g++){
      for(int ex=0;ex<6;ex++){          /* byte extraction */
        for(int sk=0;sk<2;sk++){        /* 0 = per chunk, 1 = global stream */
           for(int c=0;c<2;c++){
              R[g].init(0x51A7C3D1u);
              long skip = sk? (long)tid[c]*BODY : 0;
              long need = skip+BODY;
              uint32_t rv=0; int have=0;
              size_t k=0;
              while(k<(size_t)need){
                  if(!have){ rv=R[g].next(); have=4; }
                  uint8_t b;
                  switch(ex){
                    case 0: b=(uint8_t)(rv&0xff); break;
                    case 1: b=(uint8_t)((rv>>8)&0xff); break;
                    case 2: b=(uint8_t)((rv>>16)&0xff); break;
                    case 3: b=(uint8_t)((rv>>24)&0xff); break;
                    case 4: b=(uint8_t)((rv%26)); break;
                    default: b=(uint8_t)(rv%10); break;
                  }
                  have--;
                  if(k>=(size_t)skip) tmp[k-(size_t)skip]=bod[c][k-(size_t)skip]^b;
                  k++;
              }
              check("XOR_KS",c,tmp);
              /* same but subtraction / addition on bytes */
              R[g].init(0x51A7C3D1u); have=0; k=0;
              while(k<(size_t)need){
                  if(!have){ rv=R[g].next(); have=4; }
                  uint8_t b;
                  switch(ex){
                    case 0: b=(uint8_t)(rv&0xff); break;
                    case 1: b=(uint8_t)((rv>>8)&0xff); break;
                    case 2: b=(uint8_t)((rv>>16)&0xff); break;
                    case 3: b=(uint8_t)((rv>>24)&0xff); break;
                    default: b=(uint8_t)(rv&0xff); break;
                  }
                  have--;
                  if(k>=(size_t)skip) tmp[k-(size_t)skip]=(uint8_t)(bod[c][k-(size_t)skip]-b);
                  k++;
              }
              check("SUB_KS",c,tmp);
           }
        }
      }
      printf("T4 rng=%s hits=%ld\n",R[g].name,hits); fflush(stdout);
    }

    /* ---- T5: 16-bit word XOR/ADD/SUB with PRNG ---- */
    for(int g=0;g<NR;g++){
        for(int c=0;c<2;c++){
            R[g].init(0x51A7C3D1u);
            int nw=BODY/2;
            uint16_t *w=(uint16_t*)bod[c];
            uint16_t *o=(uint16_t*)tmp;
            for(int k=0;k<nw;k++) o[k]=(uint16_t)(w[k]^(uint16_t)(R[g].next()&0xffff));
            check("XOR16_KS",c,tmp);
            R[g].init(0x51A7C3D1u);
            for(int k=0;k<nw;k++) o[k]=(uint16_t)(w[k]-(uint16_t)(R[g].next()&0xffff));
            check("SUB16_KS",c,tmp);
            R[g].init(0x51A7C3D1u);
            for(int k=0;k<nw;k++) o[k]=(uint16_t)(w[k]+(uint16_t)(R[g].next()&0xffff));
            check("ADD16_KS",c,tmp);
        }
        printf("T5 rng=%s hits=%ld\n",R[g].name,hits); fflush(stdout);
    }

    printf("TOTAL HITS=%ld\n",hits);
    return 0;
}

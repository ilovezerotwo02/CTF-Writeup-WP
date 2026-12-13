/* prngeq.c -- decisive test: is a channel EXACTLY the PRNG stream from the seed?
 *
 * Rationale.  Lead measured D = L-R as "gaussian white noise" (kurtosis 6.03,
 * top bits entropy 1.00, zlib 0.98+).  That is *exactly* the fingerprint of a
 * PRNG-generated dither/noise stream.  Everybody so far only measured
 * CORRELATION (low-pass corr ~0.0016).  Correlation is the wrong test: if D
 * were the raw PRNG output, correlation with a *low-passed* version would be
 * near zero too.  The right test is EXACT EQUALITY of samples.
 *
 * So: for every generator x mapping, count how many samples match exactly.
 */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <stdint.h>

static uint32_t mt[624]; static int mti = 625;
static void mt_seed(uint32_t s) {
    mt[0] = s;
    for (mti = 1; mti < 624; mti++)
        mt[mti] = 1812433253u * (mt[mti-1] ^ (mt[mti-1] >> 30)) + (uint32_t)mti;
}
static uint32_t mt_next(void) {
    if (mti >= 624) {
        for (int i = 0; i < 624; i++) {
            uint32_t y = (mt[i] & 0x80000000u) | (mt[(i+1) % 624] & 0x7fffffffu);
            mt[i] = mt[(i+397) % 624] ^ (y >> 1) ^ ((y & 1u) ? 0x9908b0dfu : 0u);
        }
        mti = 0;
    }
    uint32_t y = mt[mti++];
    y ^= y >> 11; y ^= (y << 7) & 0x9d2c5680u;
    y ^= (y << 15) & 0xefc60000u; y ^= y >> 18;
    return y;
}
static uint64_t xs_s;
static uint32_t xs_next(void) {
    uint64_t x = xs_s;
    x ^= (x << 13) & 0xffffffffULL; x ^= x >> 17; x ^= (x << 5) & 0xffffffffULL;
    xs_s = x & 0xffffffffULL; return (uint32_t)xs_s;
}
static uint32_t nr_s, an_s, ms_s, java_s;
static uint32_t nr_next(void){ nr_s = nr_s*1664525u+1013904223u; return nr_s; }
static uint32_t an_next(void){ an_s = (an_s*1103515245u+12345u)&0x7fffffffu; return an_s; }
static uint32_t ms_next(void){ ms_s = ms_s*214013u+2531011u; return (ms_s>>16)&0x7fffu; }
static uint64_t java_next(void){
    java_s = (uint32_t)((java_s*0x5DEECE66DULL + 0xB) & 0xFFFFFFFFFFFFULL);
    return (uint32_t)(java_s >> 16);
}

#define NG 7
static const char *GNAME[NG] = {"mt19937","glibc_rand","xorshift32","lcg_nr",
                                "lcg_ansi","lcg_msvc","java_util"};
static void gseed(int g, uint32_t s){
    switch(g){case 0:mt_seed(s);break;case 1:srand((unsigned)s);break;
    case 2:xs_s=s?s:1u;break;case 3:nr_s=s;break;case 4:an_s=s;break;
    case 5:ms_s=s;break;case 6:java_s=(s^0x5DEECE66DULL)&0xFFFFFFFFFFFFULL;break;}
}
static uint32_t gnext(int g){
    switch(g){case 0:return mt_next();case 1:return (uint32_t)rand();
    case 2:return xs_next();case 3:return nr_next();case 4:return an_next();
    case 5:return ms_next();default:return (uint32_t)java_next();}
}

/* mappings from a 32-bit draw to an int16 sample */
#define NM 14
static const char *MNAME[NM] = {
 "lo16_s",       /* (int16)(v)              */
 "hi16_s",       /* (int16)(v>>16)          */
 "lo16_u-32768", /* (v&0xffff)-32768        */
 "hi16_u-32768", /* (v>>16)-32768           */
 "mod65536-32768",
 "sj_hi16",      /* java-style: v stays 31bit -> (int16)(v>>15) */
 "lo15-16384",
 "hi15-16384",
 "mod32768-16384",
 "lo8x256",      /* (int8)(v) * 256 ... not exact, skip */
 "bit0_1",       /* just bit value 0/1 -> not exact */
 "v_div_65536",  /* (int32)v / 65536 */
 "not_lo16",
 "not_hi16"
};

static int32_t map(int m, uint32_t v){
    switch(m){
    case 0: return (int16_t)(uint16_t)v;
    case 1: return (int16_t)(uint16_t)(v>>16);
    case 2: return (int32_t)(v & 0xffffu) - 32768;
    case 3: return (int32_t)(v >> 16) - 32768;
    case 4: return (int32_t)(v % 65536u) - 32768;
    case 5: return (int16_t)(uint16_t)((v >> 15) & 0xffffu);
    case 6: return (int32_t)(v & 0x7fffu) - 16384;
    case 7: return (int32_t)((v >> 15) & 0x7fffu) - 16384;
    case 8: return (int32_t)(v % 32768u) - 16384;
    case 9: return (int32_t)(int8_t)(uint8_t)v;
    case 10: return (int32_t)(v & 1u);
    case 11: return (int32_t)(v / 65536u) - 32768;
    case 12: return (int16_t)(uint16_t)(~v);
    case 13: return (int16_t)(uint16_t)(~(v>>16));
    }
    return 0;
}

int main(int argc, char **argv){
    const char *path = argc>1?argv[1]:"out2.wav";
    uint32_t seed = argc>2?(uint32_t)strtoul(argv[2],NULL,0):0x51A7C3D1u;
    FILE *f=fopen(path,"rb"); if(!f){perror("open");return 1;}
    fseek(f,0,SEEK_END); long fsz=ftell(f); fseek(f,0,SEEK_SET);
    unsigned char *raw=malloc(fsz); fread(raw,1,fsz,f); fclose(f);
    long dataoff=44;
    for(long p=12;p+8<fsz;){
        uint32_t csz=(uint32_t)raw[p+4]|((uint32_t)raw[p+5]<<8)|((uint32_t)raw[p+6]<<16)|((uint32_t)raw[p+7]<<24);
        if(!memcmp(raw+p,"data",4)){dataoff=p+8;break;}
        p+=8+csz+(csz&1);
    }
    long NS=(fsz-dataoff)/4;
    int16_t *L=malloc(2*NS),*R=malloc(2*NS),*S=malloc(2*NS),*D=malloc(2*NS);
    for(long i=0;i<NS;i++){
        L[i]=(int16_t)(raw[dataoff+i*4]|(raw[dataoff+i*4+1]<<8));
        R[i]=(int16_t)(raw[dataoff+i*4+2]|(raw[dataoff+i*4+3]<<8));
        S[i]=(int16_t)(((int)L[i]+(int)R[i])/2);
        D[i]=(int16_t)(((int)L[i]-(int)R[i])/2);
    }
    printf("file=%s frames=%ld seed=0x%08X\n",path,NS,seed);

    const char *VN[4]={"L","R","S","D"};
    int16_t *V[4]={L,R,S,D};
    long CHK = 300000; if(CHK>NS) CHK=NS;

    double best=0; char besttag[128]="";
    for(int g=0;g<NG;g++){
        for(int m=0;m<NM;m++){
            /* stream once, compare against all 4 views at offset 0 */
            gseed(g,seed);
            long match[4]={0,0,0,0};
            /* also count "match after skipping k draws" for k=0..3 quickly:
               we just stream and compare at 4 sub-offsets */
            long matchk[4][4]={{0}};
            for(long i=0;i<CHK+4;i++){
                uint32_t v=gnext(g);
                int32_t mv=map(m,v);
                for(int k=0;k<4;k++){
                    long j=i-k;
                    if(j<0||j>=CHK) continue;
                    for(int vi=0;vi<4;vi++)
                        if((int32_t)V[vi][j]==mv) matchk[vi][k]++;
                }
            }
            for(int vi=0;vi<4;vi++) for(int k=0;k<4;k++){
                double r=(double)matchk[vi][k]/(double)CHK;
                if(r>0.02){
                    printf("  %-11s %-16s view=%s skip=%d match=%.4f (n=%ld)\n",
                           GNAME[g],MNAME[m],VN[vi],k,r,matchk[vi][k]);
                }
                if(r>best){best=r;snprintf(besttag,sizeof besttag,"%s/%s/%s/skip%d",
                          GNAME[g],MNAME[m],VN[vi],k);}
            }
        }
    }
    printf("\nBEST exact-match rate = %.5f  (%s)\n",best,besttag);
    printf("baseline: random int16 equality ~ 3e-5 (1/32768)\n");
    return 0;
}

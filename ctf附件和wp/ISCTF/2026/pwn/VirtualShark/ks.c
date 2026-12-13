// Keystream sweep: apply PRNG streams seeded with 0x51A7C3D1 to every
// plausible byte/bit-lane view of the reconstructed WAV, then hunt for magics.
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <stdint.h>

#define SEED 0x51A7C3D1u

static uint8_t *wav; static long wavlen;
static uint8_t *data; static long datalen;   // PCM payload bytes
static long nsamp;                            // frames

/* ---------- MT19937 ---------- */
static uint32_t mt[624]; static int mti = 625;
static void mt_init(uint32_t s){
    mt[0] = s;
    for (mti = 1; mti < 624; mti++)
        mt[mti] = 1812433253u * (mt[mti-1] ^ (mt[mti-1] >> 30)) + (uint32_t)mti;
}
static uint32_t mt_next(void){
    uint32_t y;
    if (mti >= 624){
        int kk;
        for (kk = 0; kk < 624; kk++){
            y = (mt[kk] & 0x80000000u) | (mt[(kk+1)%624] & 0x7fffffffu);
            mt[kk] = mt[(kk+397)%624] ^ (y >> 1) ^ ((y & 1u) ? 0x9908b0dfu : 0u);
        }
        mti = 0;
    }
    y = mt[mti++];
    y ^= (y >> 11);
    y ^= (y << 7)  & 0x9d2c5680u;
    y ^= (y << 15) & 0xefc60000u;
    y ^= (y >> 18);
    return y;
}

/* ---------- generators: fill ks[] with n bytes ---------- */
typedef void (*gen_fn)(uint8_t *ks, long n, uint32_t seed);

static void g_glibc_rand_lo(uint8_t *ks, long n, uint32_t s){ srand(s); for(long i=0;i<n;i++) ks[i]=(uint8_t)(rand()&0xff); }
static void g_glibc_rand_hi(uint8_t *ks, long n, uint32_t s){ srand(s); for(long i=0;i<n;i++) ks[i]=(uint8_t)((rand()>>23)&0xff); }
static void g_glibc_rand16(uint8_t *ks, long n, uint32_t s){
    srand(s);
    for(long i=0;i+1<n;i+=2){ int r=rand(); ks[i]=(uint8_t)(r&0xff); ks[i+1]=(uint8_t)((r>>8)&0xff); }
    if(n&1) ks[n-1]=(uint8_t)(rand()&0xff);
}
static void g_glibc_rand32(uint8_t *ks, long n, uint32_t s){
    srand(s);
    for(long i=0;i+3<n;i+=4){ int r=rand(); ks[i]=(uint8_t)r; ks[i+1]=(uint8_t)(r>>8); ks[i+2]=(uint8_t)(r>>16); ks[i+3]=(uint8_t)(r>>23); }
    for(long i=(n/4)*4;i<n;i++) ks[i]=(uint8_t)(rand()&0xff);
}
static void g_rand_lo(uint8_t *ks, long n, uint32_t s){ srandom(s); for(long i=0;i<n;i++) ks[i]=(uint8_t)(random()&0xff); }
static void g_rand_hi(uint8_t *ks, long n, uint32_t s){ srandom(s); for(long i=0;i<n;i++) ks[i]=(uint8_t)((random()>>23)&0xff); }
static void g_mt_lo(uint8_t *ks, long n, uint32_t s){ mt_init(s); for(long i=0;i<n;i++) ks[i]=(uint8_t)(mt_next()&0xff); }
static void g_mt_hi(uint8_t *ks, long n, uint32_t s){ mt_init(s); for(long i=0;i<n;i++) ks[i]=(uint8_t)((mt_next()>>24)&0xff); }
static void g_mt_le32(uint8_t *ks, long n, uint32_t s){
    mt_init(s);
    for(long i=0;i+3<n;i+=4){ uint32_t v=mt_next(); ks[i]=(uint8_t)v; ks[i+1]=(uint8_t)(v>>8); ks[i+2]=(uint8_t)(v>>16); ks[i+3]=(uint8_t)(v>>24); }
    if(n%4){ uint32_t v=mt_next(); for(long i=(n/4)*4;i<n;i++) ks[i]=(uint8_t)(v>>(8*(i-(n/4)*4))); }
}
static void g_mt_be32(uint8_t *ks, long n, uint32_t s){
    mt_init(s);
    for(long i=0;i+3<n;i+=4){ uint32_t v=mt_next(); ks[i]=(uint8_t)(v>>24); ks[i+1]=(uint8_t)(v>>16); ks[i+2]=(uint8_t)(v>>8); ks[i+3]=(uint8_t)v; }
    if(n%4){ uint32_t v=mt_next(); for(long i=(n/4)*4;i<n;i++) ks[i]=(uint8_t)(v>>(8*(3-(i-(n/4)*4)))); }
}
static void g_xorshift32(uint8_t *ks, long n, uint32_t s){
    uint32_t x=s?s:1;
    for(long i=0;i<n;i++){ x^=x<<13; x^=x>>17; x^=x<<5; ks[i]=(uint8_t)(x&0xff); }
}
static void g_lcg_nr(uint8_t *ks, long n, uint32_t s){ uint32_t x=s; for(long i=0;i<n;i++){ x=x*1664525u+1013904223u; ks[i]=(uint8_t)(x>>24); } }
static void g_lcg_ansi(uint8_t *ks, long n, uint32_t s){ uint32_t x=s; for(long i=0;i<n;i++){ x=(x*1103515245u+12345u)&0x7fffffffu; ks[i]=(uint8_t)((x>>16)&0xff); } }
static void g_seed_rep(uint8_t *ks, long n, uint32_t s){
    uint8_t k[4]={(uint8_t)s,(uint8_t)(s>>8),(uint8_t)(s>>16),(uint8_t)(s>>24)};
    for(long i=0;i<n;i++) ks[i]=k[i&3];
}
static void g_seed_rep_bswap(uint8_t *ks, long n, uint32_t s){
    uint8_t k[4]={(uint8_t)(s>>24),(uint8_t)(s>>16),(uint8_t)(s>>8),(uint8_t)s};
    for(long i=0;i<n;i++) ks[i]=k[i&3];
}
/* 31-bit LCG used by MSVC/ANSI then take bits 30..23 */
static void g_lcg_msvc(uint8_t *ks, long n, uint32_t s){ uint32_t x=s; for(long i=0;i<n;i++){ x=x*214013u+2531011u; ks[i]=(uint8_t)((x>>16)&0xff); } }
/* Java Random */
static void g_java(uint8_t *ks, long n, uint32_t s){
    uint64_t x=(s^0x5DEECE66DULL)&((1ULL<<48)-1);
    for(long i=0;i<n;i++){ x=(x*0x5DEECE66DULL+0xB)&((1ULL<<48)-1); uint32_t v=(uint32_t)(x>>16); ks[i]=(uint8_t)(v&0xff); }
}

typedef struct { const char *name; gen_fn fn; } GEN;

/* ---------- magics ---------- */
typedef struct { const char *name; uint8_t m[12]; int n; } MAGIC;
static MAGIC magics[] = {
    {"ISCTF{",   {'I','S','C','T','F','{'}, 6},
    {"ISCTF",    {'I','S','C','T','F'}, 5},
    {"flag{",    {'f','l','a','g','{'}, 5},
    {"CTF{",     {'C','T','F','{'}, 4},
    {"PKzip",    {'P','K',3,4}, 4},
    {"PNG",      {0x89,'P','N','G',0x0d,0x0a,0x1a,0x0a}, 8},
    {"JPEG",     {0xff,0xd8,0xff}, 3},
    {"PDF",      {'%','P','D','F'}, 4},
    {"GIF89",    {'G','I','F','8','9'}, 5},
    {"GZIP",     {0x1f,0x8b,0x08}, 3},
    {"7z",       {'7','z',0xbc,0xaf,0x27,0x1c}, 6},
    {"ZIP",      {'P','K',3,4}, 4},
    {"RIFF",     {'R','I','F','F'}, 4},
    {"BZh",      {'B','Z','h'}, 3},
    {"Rar!",     {'R','a','r','!'}, 4},
};
#define NMAGIC ((int)(sizeof(magics)/sizeof(magics[0])))

static long sfind(const uint8_t *s, long n, const uint8_t *p, int pl){
    if (n < pl) return -1;
    const uint8_t *c = s, *end = s + n - pl + 1;
    while (c < end){
        c = (const uint8_t*)memchr(c, p[0], (size_t)(end - c));
        if (!c) return -1;
        if (memcmp(c, p, (size_t)pl) == 0) return (long)(c - s);
        c++;
    }
    return -1;
}

static double printable_ratio(const uint8_t *s, long n){
    long k = n < 512 ? n : 512, c = 0;
    for (long i = 0; i < k; i++) if (s[i] >= 32 && s[i] < 127) c++;
    return k ? (double)c / (double)k : 0.0;
}

/* ---------- targets ---------- */
typedef struct { char name[32]; uint8_t *buf; long len; } TGT;

static TGT *tgts; static int ntgts = 0, cap = 0;

static TGT *add_tgt(const char *name, long len){
    if (ntgts == cap){ cap = cap ? cap*2 : 64; tgts = realloc(tgts, sizeof(TGT)*cap); }
    TGT *t = &tgts[ntgts++];
    snprintf(t->name, sizeof(t->name), "%s", name);
    t->buf = malloc((size_t)len);
    t->len = len;
    return t;
}

int main(int argc, char **argv){
    const char *wavpath = argc > 1 ? argv[1] : "/home/zerotwo/isctf4/vs/out.wav";
    FILE *f = fopen(wavpath, "rb");
    if (!f){ perror("open"); return 1; }
    fseek(f, 0, SEEK_END); wavlen = ftell(f); fseek(f, 0, SEEK_SET);
    wav = malloc((size_t)wavlen);
    if (fread(wav, 1, (size_t)wavlen, f) != (size_t)wavlen){ fprintf(stderr,"short read\n"); return 1; }
    fclose(f);

    /* locate data chunk */
    long i = 12; data = NULL; datalen = 0;
    while (i + 8 <= wavlen){
        uint32_t sz = (uint32_t)wav[i+4] | ((uint32_t)wav[i+5]<<8) | ((uint32_t)wav[i+6]<<16) | ((uint32_t)wav[i+7]<<24);
        if (!memcmp(wav+i, "data", 4)){ data = wav+i+8; datalen = sz; break; }
        i += 8 + sz + (sz & 1);
    }
    if (!data){ fprintf(stderr, "no data chunk\n"); return 1; }
    nsamp = datalen / 4;
    printf("wav=%ld datalen=%ld frames=%ld\n", wavlen, datalen, nsamp);

    /* --- build targets --- */
    TGT *t;
    t = add_tgt("raw_data", datalen);            memcpy(t->buf, data, (size_t)datalen);
    for (int lane = 0; lane < 4; lane++){
        char nm[32]; snprintf(nm, sizeof nm, "lane%d", lane);
        t = add_tgt(nm, nsamp);
        for (long k = 0; k < nsamp; k++) t->buf[k] = data[k*4 + lane];
    }
    /* S and D 16-bit views as byte lanes */
    {
        long n = nsamp;
        int16_t *S = malloc((size_t)n*2), *D = malloc((size_t)n*2);
        for (long k = 0; k < n; k++){
            int32_t l = (int16_t)((uint16_t)(data[k*4] | (data[k*4+1]<<8)));
            int32_t r = (int16_t)((uint16_t)(data[k*4+2] | (data[k*4+3]<<8)));
            S[k] = (int16_t)((l + r) / 2);
            D[k] = (int16_t)((l - r) / 2);
        }
        uint8_t *Slo = malloc((size_t)n), *Shi = malloc((size_t)n);
        uint8_t *Dlo = malloc((size_t)n), *Dhi = malloc((size_t)n);
        for (long k = 0; k < n; k++){
            uint16_t us = (uint16_t)S[k], ud = (uint16_t)D[k];
            Slo[k] = (uint8_t)(us & 0xff); Shi[k] = (uint8_t)(us >> 8);
            Dlo[k] = (uint8_t)(ud & 0xff); Dhi[k] = (uint8_t)(ud >> 8);
        }
        t = add_tgt("Slo", n); memcpy(t->buf, Slo, (size_t)n);
        t = add_tgt("Shi", n); memcpy(t->buf, Shi, (size_t)n);
        t = add_tgt("Dlo", n); memcpy(t->buf, Dlo, (size_t)n);
        t = add_tgt("Dhi", n); memcpy(t->buf, Dhi, (size_t)n);
        free(Slo); free(Shi); free(Dlo); free(Dhi); free(S); free(D);
    }
    /* bit planes packed MSB-first for L,R,S,D,X = L^R, bits 0..7 */
    {
        const char *cn[5] = {"L","R","S","D","X"};
        long packlen = nsamp / 8;
        for (int c = 0; c < 5; c++){
            int16_t *ch = malloc((size_t)nsamp*2);
            for (long k = 0; k < nsamp; k++){
                int32_t l = (int16_t)((uint16_t)(data[k*4] | (data[k*4+1]<<8)));
                int32_t r = (int16_t)((uint16_t)(data[k*4+2] | (data[k*4+3]<<8)));
                int32_t v;
                if (c==0) v=l; else if (c==1) v=r; else if (c==2) v=(l+r)/2;
                else if (c==3) v=(l-r)/2; else v=(l^r);
                ch[k] = (int16_t)v;
            }
            for (int b = 0; b < 8; b++){
                char nm[32]; snprintf(nm, sizeof nm, "%s_b%d", cn[c], b);
                TGT *bt = add_tgt(nm, packlen);
                uint8_t *o = bt->buf;
                long si = 0;
                for (long k = 0; k + 8 <= nsamp; k += 8){
                    uint8_t v = 0;
                    v |= (uint8_t)((((uint16_t)ch[k+0]) >> b & 1) << 7);
                    v |= (uint8_t)((((uint16_t)ch[k+1]) >> b & 1) << 6);
                    v |= (uint8_t)((((uint16_t)ch[k+2]) >> b & 1) << 5);
                    v |= (uint8_t)((((uint16_t)ch[k+3]) >> b & 1) << 4);
                    v |= (uint8_t)((((uint16_t)ch[k+4]) >> b & 1) << 3);
                    v |= (uint8_t)((((uint16_t)ch[k+5]) >> b & 1) << 2);
                    v |= (uint8_t)((((uint16_t)ch[k+6]) >> b & 1) << 1);
                    v |= (uint8_t)((((uint16_t)ch[k+7]) >> b & 1) << 0);
                    o[si++] = v;
                }
            }
            free(ch);
        }
    }
    printf("targets=%d\n", ntgts);

    GEN gens[] = {
        {"glibc_rand_lo",  g_glibc_rand_lo},
        {"glibc_rand_hi",  g_glibc_rand_hi},
        {"glibc_rand16le", g_glibc_rand16},
        {"glibc_rand32l",  g_glibc_rand32},
        {"glibc_random_lo",g_rand_lo},
        {"glibc_random_hi",g_rand_hi},
        {"mt19937_lo",     g_mt_lo},
        {"mt19937_hi",     g_mt_hi},
        {"mt19937_le32",   g_mt_le32},
        {"mt19937_be32",   g_mt_be32},
        {"xorshift32",     g_xorshift32},
        {"lcg_numrec",     g_lcg_nr},
        {"lcg_ansi",       g_lcg_ansi},
        {"lcg_msvc",       g_lcg_msvc},
        {"java_random",    g_java},
        {"seed_rep_le",    g_seed_rep},
        {"seed_rep_be",    g_seed_rep_bswap},
    };
    int NG = (int)(sizeof(gens)/sizeof(gens[0]));

    long maxlen = 0;
    for (int q = 0; q < ntgts; q++) if (tgts[q].len > maxlen) maxlen = tgts[q].len;
    uint8_t *ks = malloc((size_t)maxlen);
    printf("maxlen=%ld\n", maxlen);

    long hits = 0;
    for (int g = 0; g < NG; g++){
        gens[g].fn(ks, maxlen, SEED);
        for (int q = 0; q < ntgts; q++){
            TGT *tt = &tgts[q];
            for (long k = 0; k < tt->len; k++) tt->buf[k] ^= ks[k];
            double pr = printable_ratio(tt->buf, tt->len);
            for (int m = 0; m < NMAGIC; m++){
                long p = sfind(tt->buf, tt->len, (const uint8_t*)magics[m].m, magics[m].n);
                if (p >= 0){
                    hits++;
                    printf("HIT gen=%s tgt=%s magic=%s off=%ld\n", gens[g].name, tt->name, magics[m].name, p);
                    long a = p>16?p-16:0, b = p+64 < tt->len ? p+64 : tt->len;
                    printf("   ctx: ");
                    for (long z=a; z<b; z++){ uint8_t u=tt->buf[z]; putchar((u>=32&&u<127)?u:'.'); }
                    printf("\n");
                }
            }
            if (pr > 0.60){
                hits++;
                printf("PRINT gen=%s tgt=%s ratio=%.2f\n   ", gens[g].name, tt->name, pr);
                for (long z = 0; z < 96 && z < tt->len; z++){ uint8_t u=tt->buf[z]; putchar((u>=32&&u<127)?u:'.'); }
                printf("\n");
            }
            for (long k = 0; k < tt->len; k++) tt->buf[k] ^= ks[k];  /* restore */
        }
        printf("done gen=%s  hits_so_far=%ld\n", gens[g].name, hits);
        fflush(stdout);
    }
    printf("TOTAL HITS = %ld\n", hits);
    return 0;
}

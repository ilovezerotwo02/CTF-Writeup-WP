/* bpidx.c -- the one carrier mapping nobody tried.
 *
 * Every scan so far used a FIXED bit plane (LSB, LSB+1, or one of 16 planes
 * scanned one at a time).  A payload embedded as
 *        for i in samples: plane_i = prng() % 16 ; write msg_bit into bit plane_i
 * leaves EVERY bit plane statistically uniform (p1 ~= 0.5, entropy 1.0), so all
 * our plane scans and all of lead's 16k-domain entropy tests would come up
 * empty even though the data is there.  That is exactly what we observe.
 *
 * Tested here: 5 views x 6 PRNGs x 6 mappings, plus the byte-level analogue.
 */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <stdint.h>

static const char *MAGICS[] = {
    "ISCTF", "flag{", "CTF{", "PK\x03\x04", "\x89PNG", "GIF89a", "%PDF",
    "\x1f\x8b\x08", "7z\xbc\xaf", "Rar!", "\x7f" "ELF", "BZh9", "RIFF", "{\"",
    "ID3", "http", NULL
};

/* ---------------- PRNGs ---------------- */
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
static uint64_t xs_state;
static uint32_t xs_next(void) {
    uint64_t x = xs_state;
    x ^= x << 13; x &= 0xffffffffULL; x ^= x >> 17; x ^= x << 5; x &= 0xffffffffULL;
    xs_state = x; return (uint32_t)x;
}
static uint32_t lcg_nr_s;
static uint32_t lcg_nr(void) { lcg_nr_s = lcg_nr_s * 1664525u + 1013904223u; return lcg_nr_s; }
static uint32_t lcg_an_s;
static uint32_t lcg_an(void) { lcg_an_s = (lcg_an_s * 1103515245u + 12345u) & 0x7fffffffu; return lcg_an_s; }
static uint32_t lcg_ms_s;
static uint32_t lcg_ms(void) { lcg_ms_s = lcg_ms_s * 214013u + 2531011u; return (lcg_ms_s >> 16) & 0x7fffu; }

/* ---------------- data ---------------- */
static int16_t *L = NULL, *R = NULL;
static int16_t *S = NULL, *Dv = NULL, *aL = NULL;
static long NS = 0;
static unsigned char *FB = NULL; static long FBn = 0;
#define NVIEW 5
static const char *VNAME[NVIEW] = {"L", "R", "S", "D", "absL"};
static int16_t *VIEWS[NVIEW];

#define NGEN 6
static const char *GNAME[NGEN] = {"mt19937", "glibc_rand", "xorshift32",
                                  "lcg_nr", "lcg_ansi", "lcg_msvc"};

static void seed_gen(int g, uint32_t seed) {
    switch (g) {
    case 0: mt_seed(seed); break;
    case 1: srand((unsigned)seed); break;
    case 2: xs_state = seed ? seed : 1u; break;
    case 3: lcg_nr_s = seed; break;
    case 4: lcg_an_s = seed; break;
    case 5: lcg_ms_s = seed; break;
    }
}
static uint32_t next_gen(int g) {
    switch (g) {
    case 0: return mt_next();
    case 1: return (uint32_t)rand();
    case 2: return xs_next();
    case 3: return lcg_nr();
    case 4: return lcg_an();
    default: return lcg_ms();
    }
}

/* ---------------- scan ---------------- */
static long hits = 0;
static void scan(const char *tag, unsigned char *b, long n) {
    for (int m = 0; MAGICS[m]; m++) {
        size_t ml = strlen(MAGICS[m]);
        if ((long)ml > n) continue;
        for (long i = 0; i + (long)ml <= n; i++) {
            if (!memcmp(b + i, MAGICS[m], ml)) {
                printf("  !! %-42s HIT %-10s at byte %ld\n", tag, MAGICS[m], i);
                printf("     ctx: ");
                for (long k = i > 8 ? i - 8 : 0; k < i + 40 && k < n; k++)
                    printf("%02x", b[k]);
                printf("\n     asc: ");
                for (long k = i > 8 ? i - 8 : 0; k < i + 40 && k < n; k++)
                    putchar((b[k] >= 32 && b[k] < 127) ? b[k] : '.');
                printf("\n");
                hits++;
            }
        }
    }
    long pr = 0;
    for (long i = 0; i < n; i++) if (b[i] >= 32 && b[i] < 127) pr++;
    double r = (double)pr / (double)n;
    if (r > 0.70) {
        printf("  ?? %-42s printable=%.3f head=", tag, r);
        for (long k = 0; k < 40 && k < n; k++)
            putchar((b[k] >= 32 && b[k] < 127) ? b[k] : '.');
        printf("\n");
        hits++;
    }
}

#define NBITS 160000
static unsigned char bits[NBITS];
static unsigned char out[NBITS / 8 + 8];

static void pack_and_scan(const char *tag, long nb) {
    long nby = nb / 8;
    memset(out, 0, sizeof(out));
    for (long i = 0; i < nb; i++)
        if (bits[i]) out[i >> 3] |= (unsigned char)(0x80 >> (i & 7));
    scan(tag, out, nby);
    /* invert polarity */
    for (long i = 0; i < nby; i++) out[i] = (unsigned char)~out[i];
    scan(tag, out, nby);
}

int main(int argc, char **argv) {
    const char *path = argc > 1 ? argv[1] : "out2.wav";
    uint32_t seed = argc > 2 ? (uint32_t)strtoul(argv[2], NULL, 0) : 0x51A7C3D1u;
    FILE *f = fopen(path, "rb");
    if (!f) { perror("open"); return 1; }
    fseek(f, 0, SEEK_END); long fsz = ftell(f); fseek(f, 0, SEEK_SET);
    unsigned char *raw = malloc(fsz);
    if (fread(raw, 1, fsz, f) != (size_t)fsz) { perror("read"); return 1; }
    fclose(f);
    FB = raw; FBn = fsz;

    long dataoff = 44;
    /* locate 'data' chunk properly */
    if (memcmp(raw, "RIFF", 4) || memcmp(raw + 8, "WAVE", 4)) {
        printf("not a wav, aborting\n"); return 1;
    }
    for (long p = 12; p + 8 < fsz; ) {
        uint32_t csz = (uint32_t)raw[p+4] | ((uint32_t)raw[p+5] << 8) |
                       ((uint32_t)raw[p+6] << 16) | ((uint32_t)raw[p+7] << 24);
        if (!memcmp(raw + p, "data", 4)) { dataoff = p + 8; break; }
        p += 8 + csz + (csz & 1);
    }
    NS = (fsz - dataoff) / 4;
    L = malloc(sizeof(int16_t) * NS); R = malloc(sizeof(int16_t) * NS);
    S = malloc(sizeof(int16_t) * NS); Dv = malloc(sizeof(int16_t) * NS);
    aL = malloc(sizeof(int16_t) * NS);
    for (long i = 0; i < NS; i++) {
        int16_t l = (int16_t)(raw[dataoff + i*4] | (raw[dataoff + i*4 + 1] << 8));
        int16_t r = (int16_t)(raw[dataoff + i*4 + 2] | (raw[dataoff + i*4 + 3] << 8));
        L[i] = l; R[i] = r;
        S[i] = (int16_t)(((int)l + (int)r) / 2);
        Dv[i] = (int16_t)(((int)l - (int)r) / 2);
        aL[i] = (int16_t)(l < 0 ? -(int)l : l);
    }
    VIEWS[0] = L; VIEWS[1] = R; VIEWS[2] = S; VIEWS[3] = Dv; VIEWS[4] = aL;
    printf("file=%s size=%ld dataoff=%ld frames=%ld seed=0x%08X\n",
           path, fsz, dataoff, NS, seed);

    long nbits = NBITS;
    if (nbits > NS) nbits = NS;

    /* mappings:
     * 0 plane=(v&15)      idx=sequential
     * 1 plane=((v>>16)&15) idx=sequential
     * 2 plane=(v&15)      idx=v2 % NS           (random access)
     * 3 plane=0           idx=v % NS
     * 4 plane=((v>>16)&15) idx=v2 % NS
     * 5 bytes: plane=(v&7)  idx=sequential
     */
    for (int g = 0; g < NGEN; g++) {
        for (int v = 0; v < NVIEW; v++) {
            for (int mo = 0; mo < 5; mo++) {
                seed_gen(g, seed);
                int16_t *X = VIEWS[v];
                for (long i = 0; i < nbits; i++) {
                    uint32_t a = next_gen(g), b = 0;
                    int plane; long idx;
                    switch (mo) {
                    case 0: plane = a & 15; idx = i; break;
                    case 1: plane = (a >> 16) & 15; idx = i; break;
                    case 2: b = next_gen(g); plane = a & 15; idx = (long)(b % (uint32_t)NS); break;
                    case 3: plane = 0; idx = (long)(a % (uint32_t)NS); break;
                    default: b = next_gen(g); plane = (a >> 16) & 15; idx = (long)(b % (uint32_t)NS); break;
                    }
                    bits[i] = (unsigned char)(((uint16_t)X[idx] >> plane) & 1u);
                }
                char tag[96];
                snprintf(tag, sizeof tag, "%s/%s/m%d", GNAME[g], VNAME[v], mo);
                pack_and_scan(tag, nbits);
            }
        }
    }
    /* byte-level: plane=(v&7) over the whole file */
    for (int g = 0; g < NGEN; g++) {
        seed_gen(g, seed);
        long nb = FBn < NBITS ? FBn : NBITS;
        for (long i = 0; i < nb; i++) {
            uint32_t a = next_gen(g);
            int plane = a & 7;
            bits[i] = (unsigned char)((FB[i] >> plane) & 1u);
        }
        char tag[96];
        snprintf(tag, sizeof tag, "%s/bytes/m5", GNAME[g]);
        pack_and_scan(tag, nb);
    }
    printf("\nTOTAL HITS = %ld\n", hits);
    return 0;
}

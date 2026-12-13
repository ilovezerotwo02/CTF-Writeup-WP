// despread.c -- spread-spectrum despreading detector + sample-decimation bitstream sweep
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <stdint.h>
#include <math.h>

#define MAXN 9400000

static int16_t *pcm;      // interleaved stereo
static long NF;           // frames
static int32_t *Lv, *Rv, *Sv, *Dv, *Xv, *Av;

static const char *MAGICS[] = {"ISCTF", "ISCTF{", "flag{", "CTF{", "PK\x03\x04",
                               "\x89PNG", "GIF89a", "%PDF", "\x1f\x8b\x08", "RIFF"};
static const int NMAG = 10;

static int found_count = 0;

static void scan_bytes(const char *tag, const unsigned char *buf, long n) {
    for (int m = 0; m < NMAG; m++) {
        int ml = (int)strlen(MAGICS[m]);
        if (ml > n) continue;
        for (long i = 0; i + ml <= n; i++) {
            if (!memcmp(buf + i, MAGICS[m], ml)) {
                printf("  HIT %s at %ld -> %s\n", tag, i, MAGICS[m]);
                found_count++;
                break;
            }
        }
    }
}

/* ---------- PRNGs ---------- */
static uint32_t mt_state[624]; static int mt_idx = 624;
static void mt_seed(uint32_t s) {
    mt_state[0] = s;
    for (int i = 1; i < 624; i++)
        mt_state[i] = 1812433253u * (mt_state[i-1] ^ (mt_state[i-1] >> 30)) + i;
    mt_idx = 624;
}
static uint32_t mt_next(void) {
    if (mt_idx >= 624) {
        for (int i = 0; i < 624; i++) {
            uint32_t y = (mt_state[i] & 0x80000000u) + (mt_state[(i+1)%624] & 0x7fffffffu);
            mt_state[i] = mt_state[(i+397)%624] ^ (y >> 1) ^ ((y & 1) ? 0x9908b0dfu : 0);
        }
        mt_idx = 0;
    }
    uint32_t y = mt_state[mt_idx++];
    y ^= y >> 11; y ^= (y << 7) & 0x9d2c5680u; y ^= (y << 15) & 0xefc60000u; y ^= y >> 18;
    return y;
}
/* glibc TYPE_3 random() */
static int32_t gl_r[344]; static int gl_idx = 344;
static void gl_seed(uint32_t s) {
    gl_r[0] = (int32_t)s;
    for (int i = 1; i < 31; i++) {
        long long v = (16807LL * gl_r[i-1]) % 2147483647LL;
        if (v < 0) v += 2147483647LL;
        gl_r[i] = (int32_t)v;
    }
    for (int i = 31; i < 34; i++) gl_r[i] = gl_r[i-31];
    for (int i = 34; i < 344; i++) gl_r[i] = (int32_t)((uint32_t)gl_r[i-31] + (uint32_t)gl_r[i-3]);
    gl_idx = 344;
}
static uint32_t gl_next(void) {
    gl_r[gl_idx] = (int32_t)((uint32_t)gl_r[gl_idx-31] + (uint32_t)gl_r[gl_idx-3]);
    uint32_t v = (uint32_t)gl_r[gl_idx];
    gl_idx++; if (gl_idx >= 344) gl_idx = 344 - 31;  /* keep 31 history via ring shift */
    return v >> 1;
}

/* simpler: xorshift / lcg */
static uint32_t xs_state;
static uint32_t xs_next(void){ uint32_t x=xs_state; x^=x<<13; x^=x>>17; x^=x<<5; return xs_state=x; }
static uint32_t lcg_state;
static uint32_t lcg_next(void){ lcg_state = lcg_state*1103515245u + 12345u; return lcg_state; }

typedef struct { const char *name; void (*seed)(uint32_t); uint32_t (*next)(void); } GEN;
static GEN GENS[] = {
    {"mt19937_init_genrand", mt_seed, mt_next},
    {"glibc_random",         gl_seed, gl_next},
    {"xorshift32",  NULL, xs_next},
    {"lcg_numerical_recipes", NULL, lcg_next},
};
#define NGEN 4

static void seed_gen(int g, uint32_t s) {
    if (g == 2) { xs_state = s ? s : 1; return; }
    if (g == 3) { lcg_state = s; return; }
    GENS[g].seed(s);
}

/* metric: rms(diff(y))/rms(y)  -- low for smooth signals */
static double smoothness(const int32_t *x, long n, double *rmsout) {
    double se = 0, sd = 0;
    for (long i = 1; i < n; i++) {
        double d = (double)x[i] - (double)x[i-1];
        sd += d*d;
        se += (double)x[i]*(double)x[i];
    }
    double rms = sqrt(se / (double)(n-1));
    double rd  = sqrt(sd / (double)(n-1));
    *rmsout = rms;
    return rd / (rms + 1e-12);
}

int main(int argc, char **argv) {
    const char *path = argc > 1 ? argv[1] : "/home/zerotwo/isctf4/vs/out2.wav";
    const char *outp = argc > 2 ? argv[2] : "/home/zerotwo/isctf4/vs/_despread.txt";
    uint32_t SEED = 0x51A7C3D1u;

    FILE *f = fopen(path, "rb");
    if (!f) { perror("wav"); return 1; }
    fseek(f, 0, SEEK_END); long sz = ftell(f); fseek(f, 44, SEEK_SET);
    NF = (sz - 44) / 4;
    printf("frames %ld\n", NF);
    pcm = malloc(NF * 4);
    if (fread(pcm, 4, NF, f) != (size_t)NF) { fprintf(stderr, "short read\n"); }
    fclose(f);

    Lv = malloc(NF*4); Rv = malloc(NF*4); Sv = malloc(NF*4);
    Dv = malloc(NF*4); Xv = malloc(NF*4); Av = malloc(NF*4);
    for (long i = 0; i < NF; i++) {
        Lv[i] = pcm[2*i];
        Rv[i] = pcm[2*i+1];
        Sv[i] = (int32_t)(((int64_t)Lv[i] + Rv[i]) / 2);
        Dv[i] = Lv[i] - Rv[i];
        Xv[i] = Lv[i] ^ Rv[i];
        Av[i] = abs(Dv[i]);
    }

    /* ---------- 1) baseline smoothness ---------- */
    printf("\n=== baseline smoothness rms(diff)/rms ===\n");
    const char *vn[6] = {"L","R","S","D","X","absD"};
    int32_t *vv[6] = {Lv,Rv,Sv,Dv,Xv,Av};
    for (int k = 0; k < 6; k++) {
        double rms; double sm = smoothness(vv[k], NF, &rms);
        printf("  %-5s rms %10.1f  smooth %.5f\n", vn[k], rms, sm);
    }

    /* ---------- 2) bit extraction sweep ---------- */
    printf("\n=== bit extraction sweep (step x bit-select x view) ===\n");
    unsigned char *buf = malloc(NF/1 + 16);
    int steps[] = {1,2,3,4,5,6,7,8,9,10,11,12,13,14,15,16,18,20,24,25,28,30,32,36,40,45,48,50,56,60,64,
                   72,80,96,100,120,128,144,160,192,200,240,256,288,320,384,400,480,512,576,640,
                   800,960,1024,1200,1600,1920,2400,4800,9600};
    int nstep = sizeof(steps)/sizeof(steps[0]);
    for (int v = 0; v < 6; v++) {
        for (int si = 0; si < nstep; si++) {
            int st = steps[si];
            for (int sel = 0; sel < 4; sel++) {
                long nb = 0;
                for (long i = 0; i + 8L*st <= NF; i += 8L*st) {
                    unsigned char byte = 0;
                    for (int b = 0; b < 8; b++) {
                        int32_t val = vv[v][i + b*st];
                        int bit;
                        switch (sel) {
                            case 0: bit = (val > 0); break;
                            case 1: bit = (val & 1); break;
                            case 2: bit = ((val >> 1) & 1); break;
                            default: bit = ((val & 1) ^ ((val >> 1) & 1)); break;
                        }
                        byte = (unsigned char)((byte << 1) | bit);
                    }
                    buf[nb++] = byte;
                }
                char tag[128];
                snprintf(tag, sizeof(tag), "%s step%d sel%d", vn[v], st, sel);
                scan_bytes(tag, buf, nb);
            }
        }
    }
    printf("  bit-sweep done, hits %d\n", found_count);

    /* ---------- 3) despreading detector ---------- */
    printf("\n=== despread detector: rms(diff(y*c))/rms(y*c) ===\n");
    printf("  (baseline smooth values above; a successful despread should be MUCH lower)\n");
    int holds[] = {1,2,3,4,6,8,12,16,24,32,48,64,96,128,192,256,384,512,768,1024};
    int nhold = sizeof(holds)/sizeof(holds[0]);
    int32_t *work = malloc(NF*4);
    for (int g = 0; g < NGEN; g++) {
        seed_gen(g, SEED);
        /* build chip stream of length NF for hold=1 */
        signed char *chips = malloc(NF);
        for (long i = 0; i < NF; i++) chips[i] = (GENS[g].next() & 1) ? 1 : -1;
        for (int hi = 0; hi < nhold; hi++) {
            int h = holds[hi];
            for (int v = 0; v < 6; v++) {
                for (long i = 0; i < NF; i++) {
                    int c = chips[i / h];
                    /* also try alternating polarity per chip-half to catch BPSK at 2x */
                    work[i] = vv[v][i] * c;
                }
                double rms; double sm = smoothness(work, NF, &rms);
                if (sm < 0.55)
                    printf("  LOW %-22s hold%-5d view %-5s smooth %.5f rms %.1f\n",
                           GENS[g].name, h, vn[v], sm, rms);
            }
        }
        free(chips);
    }
    printf("\nTOTAL HITS %d\n", found_count);
    free(buf); free(work);
    return 0;
}

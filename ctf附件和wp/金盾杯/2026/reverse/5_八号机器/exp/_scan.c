
#include <stdio.h>
#include <stdint.h>
#include <stdlib.h>
#include <string.h>
#include <pthread.h>

static uint64_t T1[2048], T2[2048];
static uint8_t MASK[30];
#define CH1 59082bbaULL
#define CH2 f1ae5008ULL
#define C1  0x9e3779b1ULL
#define C2  0x85ebca6bULL
#define C3  0xc2b2ae35ULL
#define C4  0x27d4eb2fULL

static inline uint64_t rr(uint64_t d, const uint64_t *T, uint64_t C) {
    uint64_t k = d ^ T[(d >> 5) & 0x7ff];
    return ((k << 13) | (k >> 51)) + C;
}
static inline int pr(uint8_t c) { return c >= 0x20 && c <= 0x7e; }

static volatile int found = 0;
static long long gstart, gend;
static int gthreads;
static uint64_t resX, resY;
static long long resN;

static void *worker(void *arg) {
    long id = (long)arg;
    long long lo = gstart + (gend - gstart) * id / gthreads;
    long long hi = gstart + (gend - gstart) * (id + 1) / gthreads;
    for (long long N = lo; N < hi && !found; N++) {
        uint64_t x = (uint64_t)N;
        for (int i = 0; i < 800; i++) x = rr(x, T1, C1);
        uint64_t r = (x << 26) | (x >> 38);
        int ok = 1;
        for (int i = 0; i < 8; i++) {
            if (!pr(MASK[i]      ^ (uint8_t)(x >> (8 * i)))) { ok = 0; break; }
            if (!pr(MASK[16 + i] ^ (uint8_t)(r >> (8 * i)))) { ok = 0; break; }
        }
        if (!ok) continue;
        uint64_t y = (uint64_t)N;
        for (int i = 0; i < 800; i++) y = rr(y, T2, C2);
        uint64_t a = x ^ y;
        for (int i = 0; i < 400; i++) a = rr(a, T2, C3);
        if ((a & 0xffffffffULL) != CH2) continue;
        uint64_t b = (((y << 32) | (y >> 32)) ^ x);
        for (int i = 0; i < 400; i++) b = rr(b, T2, C4);
        if ((b & 0xffffffffULL) != CH1) continue;
        if (!found) { found = 1; resX = x; resY = y; resN = N; }
        return NULL;
    }
    return NULL;
}

int main(int argc, char **argv) {
    const char *elf = argv[1];
    gstart = atoll(argv[2]);
    gend   = atoll(argv[3]);
    gthreads = atoi(argv[4]);
    FILE *f = fopen(elf, "rb");
    if (!f) { perror("elf"); return 1; }
    if (fseek(f, 0x16f9, SEEK_SET) || fread(T1, 8, 2048, f) != 2048) return 1;
    if (fseek(f, 0x96f9, SEEK_SET) || fread(T2, 8, 2048, f) != 2048) return 1;
    if (fseek(f, 0xb3,   SEEK_SET) || fread(MASK, 1, 30, f) != 30) return 1;
    fclose(f);
    pthread_t th[64];
    if (gthreads > 64) gthreads = 64;
    for (int i = 0; i < gthreads; i++) pthread_create(&th[i], NULL, worker, (void *)(long)i);
    for (int i = 0; i < gthreads; i++) pthread_join(th[i], NULL);
    if (!found) { printf("NOTFOUND\n"); return 2; }
    printf("%lld %llx %llx\n", resN, (unsigned long long)resX, (unsigned long long)resY);
    return 0;
}

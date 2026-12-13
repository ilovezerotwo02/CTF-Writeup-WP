// Real C++ PRNG/shuffle variants. Print first 12 of the permutation.
#include <algorithm>
#include <random>
#include <vector>
#include <cstdio>
#include <cstdlib>
#include <numeric>
#include <string>

static const int N = 700;
static const unsigned SEED = 0x51A7C3D1u;

static void dump(const char* name, const std::vector<int>& v) {
    printf("%-34s:", name);
    for (int i = 0; i < 12; i++) printf(" %d", v[i]);
    printf("\n");
}

static std::vector<int> iota700() {
    std::vector<int> v(N);
    for (int i = 0; i < N; i++) v[i] = i;
    return v;
}

int main() {
    // --- engines + std::shuffle ---
    { std::vector<int> v = iota700(); std::mt19937 g(SEED); std::shuffle(v.begin(), v.end(), g); dump("mt19937_shuffle", v); }
    { std::vector<int> v = iota700(); std::mt19937_64 g(SEED); std::shuffle(v.begin(), v.end(), g); dump("mt19937_64_shuffle", v); }
    { std::vector<int> v = iota700(); std::default_random_engine g(SEED); std::shuffle(v.begin(), v.end(), g); dump("default_random_engine_shuffle", v); }
    { std::vector<int> v = iota700(); std::minstd_rand g(SEED); std::shuffle(v.begin(), v.end(), g); dump("minstd_rand_shuffle", v); }
    { std::vector<int> v = iota700(); std::minstd_rand0 g(SEED); std::shuffle(v.begin(), v.end(), g); dump("minstd_rand0_shuffle", v); }
    { std::vector<int> v = iota700(); std::ranlux24_base g(SEED); std::shuffle(v.begin(), v.end(), g); dump("ranlux24_base_shuffle", v); }
    { std::vector<int> v = iota700(); std::ranlux48_base g(SEED); std::shuffle(v.begin(), v.end(), g); dump("ranlux48_base_shuffle", v); }
    { std::vector<int> v = iota700(); std::knuth_b g(SEED); std::shuffle(v.begin(), v.end(), g); dump("knuth_b_shuffle", v); }

    // --- C rand() based Fisher-Yates ---
    { std::vector<int> v = iota700(); srand(SEED);
      for (int i = N - 1; i > 0; i--) { int j = rand() % (i + 1); std::swap(v[i], v[j]); }
      dump("c_rand_fy_down", v); }
    { std::vector<int> v = iota700(); srand(SEED);
      for (int i = 0; i < N - 1; i++) { int j = i + rand() % (N - i); std::swap(v[i], v[j]); }
      dump("c_rand_fy_up", v); }
    { std::vector<int> v = iota700(); srand(SEED);
      for (int i = N - 1; i > 0; i--) { int j = rand() * (i + 1) / (RAND_MAX + 1.0); std::swap(v[i], v[j]); }
      dump("c_rand_fy_float", v); }
    { std::vector<int> v = iota700(); srandom(SEED);
      for (int i = N - 1; i > 0; i--) { int j = random() % (i + 1); std::swap(v[i], v[j]); }
      dump("c_random_fy_down", v); }
    { std::vector<int> v = iota700(); srandom(SEED);
      for (int i = N - 1; i > 0; i--) { int j = random() * (i + 1) / (RAND_MAX + 1.0); std::swap(v[i], v[j]); }
      dump("c_random_fy_float", v); }

    // --- glibc rand() using uniform_int_distribution over mt19937 ---
    { std::vector<int> v = iota700(); std::mt19937 g(SEED);
      for (int i = N - 1; i > 0; i--) { std::uniform_int_distribution<int> d(0, i); std::swap(v[i], v[d(g)]); }
      dump("mt19937_uid_fy_def", v); }

    // --- std::shuffle but only the first 12 wanted (already covered) ---

    // --- also dump raw mt19937 stream first 16 in hex for reference ---
    { std::mt19937 g(SEED); printf("mt19937_raw_stream   :");
      for (int i = 0; i < 8; i++) printf(" %08x", g()); printf("\n"); }
    { std::mt19937_64 g(SEED); printf("mt19937_64_raw_stream:");
      for (int i = 0; i < 8; i++) printf(" %016llx", (unsigned long long)g()); printf("\n"); }
    return 0;
}

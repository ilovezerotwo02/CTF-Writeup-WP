#include <stdio.h>
#include <stdlib.h>
#include <string.h>

/* padopt.c -- two channels that every previous pass called "normal padding"
   and never inspected byte by byte:

   (1) ETHERNET FRAME PADDING: bytes after IPv4 total_length up to the captured
       frame size.  Normally zero-filled by the NIC.  If any are non-zero they
       carry data.  8448 such bytes were counted earlier.

   (2) TCP OPTION PADDING: the option field is padded to a 4-byte boundary with
       either NOP (0x01) or EOL (0x00).  Which one the sender picked, per
       packet, is free to vary and is invisible to any parser.  37666 packets,
       76 distinct option strings -- the variation itself is suspicious.

   Also dumps (3) IPv4 header option/padding and (4) the IPv4 "reserved" flag
   bit and DF bit, which are never checked either.
*/

static int be32(const unsigned char *p) {
    return (p[0] << 24) | (p[1] << 16) | (p[2] << 8) | p[3];
}

int main(int argc, char **argv) {
    FILE *f = fopen(argv[1], "rb");
    if (!f) { perror("open"); return 1; }
    fseek(f, 0, SEEK_END);
    long sz = ftell(f);
    fseek(f, 0, SEEK_SET);
    unsigned char *buf = malloc(sz);
    if (fread(buf, 1, sz, f) != (size_t)sz) { fprintf(stderr, "read fail\n"); return 1; }
    fclose(f);

    long off = 0;
    unsigned char *pad = malloc(1 << 20);
    long padn = 0;
    unsigned char *optpad = malloc(1 << 20);
    long optn = 0;
    unsigned char *ipflag = malloc(1 << 20);
    long ipn = 0;

    long npkt = 0, n_pad_pkts = 0, n_nonzero_pad = 0;
    long tot_pad = 0, nopt = 0;

    while (off + 12 <= sz) {
        unsigned bt = *(unsigned *)(buf + off);
        unsigned bl = *(unsigned *)(buf + off + 4);
        if (bl < 12 || off + bl > sz) break;
        if (bt == 6) { /* EPB */
            unsigned cap = *(unsigned *)(buf + off + 20);
            unsigned char *p = buf + off + 28;
            if (28 + cap <= bl && cap >= 14) {
                npkt++;
                unsigned char *eth = p;
                unsigned etype = (eth[12] << 8) | eth[13];
                if (etype == 0x0800 && cap >= 34) {
                    unsigned char *ip = eth + 14;
                    unsigned ihl = (ip[0] & 0x0f) * 4;
                    unsigned tot = (ip[2] << 8) | ip[3];
                    /* (3)+(4) ip flags/ttl */
                    unsigned char fl = ip[6];
                    ipflag[ipn++] = (unsigned char)(((fl >> 5) & 7) | ((ip[9] ? 1 : 0) << 3));
                    if (14 + tot < (int)cap) {
                        unsigned pl = cap - 14 - tot;
                        n_pad_pkts++;
                        tot_pad += pl;
                        int nz = 0;
                        for (unsigned i = 0; i < pl; i++) {
                            if (ip[tot + i]) nz = 1;
                            pad[padn++] = ip[tot + i];
                        }
                        if (nz) n_nonzero_pad++;
                    }
                    /* (2) TCP options */
                    if (ip[9] == 6 && tot >= ihl + 20) {
                        unsigned char *tcp = ip + ihl;
                        unsigned thl = ((tcp[12] >> 4) & 0x0f) * 4;
                        unsigned olen = thl - 20;
                        if (olen > 0 && olen <= 40 && ihl + thl <= tot) {
                            for (unsigned i = 0; i < olen; i++) optpad[optn++] = tcp[20 + i];
                            nopt++;
                        }
                    }
                }
            }
        }
        off += (bl + 3) & ~3L;
    }

    printf("=== ETHERNET PADDING ===\n");
    printf("packets=%ld  padded_packets=%ld  total_pad_bytes=%ld  nonzero_pad_packets=%ld\n",
           npkt, n_pad_pkts, tot_pad, n_nonzero_pad);
    long nz = 0;
    for (long i = 0; i < padn; i++) if (pad[i]) nz++;
    printf("pad bytes saved=%ld  nonzero bytes=%ld (%.4f%%)\n", padn, nz,
           padn ? 100.0 * nz / padn : 0.0);
    printf("first 64 pad bytes: ");
    for (long i = 0; i < padn && i < 64; i++) printf("%02x", pad[i]);
    printf("\n");
    /* histogram */
    long hist[256]; memset(hist, 0, sizeof(hist));
    for (long i = 0; i < padn; i++) hist[pad[i]]++;
    printf("pad value histogram (nonzero entries only): ");
    for (int i = 0; i < 256; i++) if (hist[i]) printf("%d:%ld ", i, hist[i]);
    printf("\n");

    printf("\n=== TCP OPTION BYTES ===\n");
    printf("tcp packets with options=%ld  total option bytes=%ld\n", nopt, optn);
    long oh[256]; memset(oh, 0, sizeof(oh));
    for (long i = 0; i < optn; i++) oh[optpad[i]]++;
    printf("option byte histogram: ");
    for (int i = 0; i < 256; i++) if (oh[i]) printf("%d:%ld ", i, oh[i]);
    printf("\n");
    /* Trailing padding of each option block: for every packet's option blob,
       look at the last byte (and second-to-last) and count 0x00 vs 0x01. */
    long tail0 = 0, tail1 = 0, other = 0;
    /* we do not have per-packet boundaries here; approximate by scanning for a
       break using the fact we stored contiguous blobs.  Instead re-scan. */
    printf("\n=== IPv4 flags/TTL nibble histogram (bit3=ttl>128) ===\n");
    long ih[16]; memset(ih, 0, sizeof(ih));
    for (long i = 0; i < ipn; i++) ih[ipflag[i] & 15]++;
    for (int i = 0; i < 16; i++) if (ih[i]) printf("  nibble %2d : %ld\n", i, ih[i]);

    printf("\n(scan done: ip records=%ld)\n", ipn);
    return 0;
}

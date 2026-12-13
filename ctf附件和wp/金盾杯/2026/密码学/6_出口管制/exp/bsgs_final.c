// bsgs_final.c : BSGS for a 64-bit discrete log on a 1024-bit prime, with a
//                pre-filtered baby table and multi-round coverage.
//
//   x = i*M + j,  j in [0, 2^MB) baby,  i in [0, 2^GB) giant,  MB+GB >= 64.
//
// A baby entry j is stored only if (fp(g^j) >> SB) == ROUND, i.e. one ROUND
// band out of 2^FB.  The giant side applies the identical test, so a real
// collision is found in exactly the round that matches fp(g^j*).
// Running ROUND = 0..2^FB-1 therefore enumerates the whole space, and every
// candidate is re-verified with a full modexp before it is reported.
//
// Build: gcc -O3 -march=native -pthread -o bsgs_final.exe bsgs_final.c
// Usage: bsgs_final.exe p g h MB GB FB threads
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <stdint.h>
#include <pthread.h>
#include <time.h>

#define L 16
typedef struct { uint64_t w[L]; } bn;

static bn P, R2, ONE_MONT, G_MONT, H_MONT, G_NORM, H_NORM, GINV_M_MONT;

static uint64_t PINV;

static void bn_zero(bn *a){memset(a->w,0,sizeof a->w);}
static void bn_copy(bn *d,const bn *s){memcpy(d->w,s->w,sizeof d->w);}
static int bn_cmp(const bn *a,const bn *b){for(int i=L-1;i>=0;i--) if(a->w[i]!=b->w[i]) return a->w[i]<b->w[i]?-1:1; return 0;}
static void bn_sub(bn *a,const bn *b){unsigned __int128 br=0;for(int i=0;i<L;i++){unsigned __int128 c=(unsigned __int128)a->w[i]-b->w[i]-br;a->w[i]=(uint64_t)c;br=(c>>64)&1;}}

static inline void mont_mul(bn *r, const bn *a, const bn *b){
    uint64_t t[L+2]; memset(t,0,sizeof t);
    for(int i=0;i<L;i++){
        const uint64_t ai=a->w[i];
        unsigned __int128 carry=0;
        for(int j=0;j<L;j++){
            unsigned __int128 s=(unsigned __int128)ai*b->w[j]+t[j]+carry;
            t[j]=(uint64_t)s; carry=s>>64;
        }
        unsigned __int128 s2=(unsigned __int128)t[L]+carry;
        t[L]=(uint64_t)s2; t[L+1]=(uint64_t)(s2>>64);
        const uint64_t m=t[0]*PINV;
        carry=0;
        for(int j=0;j<L;j++){
            unsigned __int128 s=(unsigned __int128)m*P.w[j]+t[j]+carry;
            t[j]=(uint64_t)s; carry=s>>64;
        }
        s2=(unsigned __int128)t[L]+carry;
        t[L]=(uint64_t)s2; t[L+1]+=(uint64_t)(s2>>64);
        for(int j=0;j<L;j++) t[j]=t[j+1];
        t[L]=t[L+1];
    }
    bn res; memcpy(res.w,t,sizeof res.w);
    if(t[L]||bn_cmp(&res,&P)>=0) bn_sub(&res,&P);
    bn_copy(r,&res);
}

static inline void to_mont(bn *r,const bn *a){mont_mul(r,a,&R2);}
static inline void from_mont(bn *r,const bn *a){bn one;bn_zero(&one);one.w[0]=1;mont_mul(r,a,&one);}
static void mont_pow_u64(bn *r,const bn *a,uint64_t e){
    bn acc=ONE_MONT, base=*a;
    while(e){ if(e&1) mont_mul(&acc,&acc,&base); mont_mul(&base,&base,&base); e>>=1; }
    *r=acc;
}
static void bn_from_hex(bn *r,const char*s){
    bn_zero(r); size_t n=strlen(s); int limb=0,shift=0;
    for(size_t i=n;i-->0;){char c=s[i];int v;
        if(c>='0'&&c<='9')v=c-'0'; else if(c>='a'&&c<='f')v=c-'a'+10;
        else if(c>='A'&&c<='F')v=c-'A'+10; else continue;
        if(limb<L) r->w[limb]|=(uint64_t)v<<(shift&63);
        shift+=4; if(shift==64){shift=0;limb++;}}
}

static uint64_t *FP;
static uint32_t *IDX;
static uint64_t TABMASK, Msize;
static int MB, GB, FB, ROUND, SB;

static inline uint64_t fp_of(const bn *v){ return v->w[0] ? v->w[0] : 1; }

static volatile int found=0;
static volatile uint64_t answer=0;
typedef struct { uint64_t lo,hi; int id; } job_t;

static inline int passes(uint64_t fp){ return (int)((fp >> SB) & ((1ULL<<FB)-1)) == ROUND; }

static void *baby_worker(void *arg){
    job_t *jb=(job_t*)arg;
    bn cur;
    mont_pow_u64(&cur,&G_MONT,jb->lo);
    for(uint64_t j=jb->lo;j<jb->hi;j++){
        uint64_t fp=fp_of(&cur);
        if(passes(fp)){
            uint64_t slot=(fp*0x9E3779B97F4A7C15ULL>>16)&TABMASK;
            for(;;){
                uint64_t cf=__atomic_load_n(&FP[slot],__ATOMIC_ACQUIRE);
                if(cf==0){
                    IDX[slot]=(uint32_t)j;
                    __atomic_store_n(&FP[slot],fp,__ATOMIC_RELEASE);
                    break;
                }
                if(cf==fp) break;
                slot=(slot+1)&TABMASK;
            }
        }
        mont_mul(&cur,&cur,&G_MONT);
    }
    return NULL;
}

static void *giant_worker(void *arg){
    job_t *jb=(job_t*)arg;
    bn gamma,e,chk,norm;
    mont_pow_u64(&e,&GINV_M_MONT,jb->lo);
    mont_mul(&gamma,&H_MONT,&e);
    for(uint64_t k=0;k<jb->hi-jb->lo;k++){
        if(found) break;
        uint64_t fp=fp_of(&gamma);
        if(passes(fp)){
            uint64_t slot=(fp*0x9E3779B97F4A7C15ULL>>16)&TABMASK;
            for(;;){
                uint64_t cf=__atomic_load_n(&FP[slot],__ATOMIC_ACQUIRE);
                if(cf==0) break;
                if(cf==fp){
                    uint64_t cand=(jb->lo+k)*Msize+IDX[slot];
                    mont_pow_u64(&chk,&G_MONT,cand);
                    from_mont(&norm,&chk);
                    if(bn_cmp(&norm,&H_NORM)==0){
                        if(__sync_bool_compare_and_swap(&found,0,1)) answer=cand;
                        return NULL;
                    }
                }
                slot=(slot+1)&TABMASK;
            }
        }
        mont_mul(&gamma,&gamma,&GINV_M_MONT);
    }
    return NULL;
}

int main(int argc,char**argv){
    if(argc<8){fprintf(stderr,"usage: %s p g h MB GB FB threads\n",argv[0]);return 1;}
    bn_from_hex(&P,argv[1]);
    bn_from_hex(&G_NORM,argv[2]);
    bn_from_hex(&H_NORM,argv[3]);
    MB=atoi(argv[4]); GB=atoi(argv[5]); FB=atoi(argv[6]);
    int nt=atoi(argv[7]);
    /* coverage = 2^(MB+GB); caller ensures it covers the secret range */
    SB=FB;

    uint64_t inv=1; for(int i=0;i<6;i++) inv*=2-P.w[0]*inv;
    PINV=(uint64_t)(0-inv);
    bn acc; bn_zero(&acc); acc.w[0]=1;
    for(int i=0;i<2048;i++){
        uint64_t carry=0;
        for(int k=0;k<L;k++){uint64_t nw=(acc.w[k]<<1)|carry;carry=acc.w[k]>>63;acc.w[k]=nw;}
        if(carry||bn_cmp(&acc,&P)>=0) bn_sub(&acc,&P);
    }
    R2=acc;
    to_mont(&G_MONT,&G_NORM);
    to_mont(&H_MONT,&H_NORM);
    bn_zero(&ONE_MONT); ONE_MONT.w[0]=1; to_mont(&ONE_MONT,&ONE_MONT);

    {   /* sanity */
        bn a,b,t1,t2,g2,g5,g5n;
        mont_mul(&a,&G_MONT,&ONE_MONT); from_mont(&b,&a);
        if(bn_cmp(&b,&G_NORM)!=0){fprintf(stderr,"mont FAIL\n");return 1;}
        mont_pow_u64(&t1,&G_MONT,5); from_mont(&t2,&t1);
        mont_mul(&g2,&G_MONT,&G_MONT);
        mont_mul(&g5,&g2,&g2);
        mont_mul(&g5,&g5,&G_MONT);
        from_mont(&g5n,&g5);
        if(bn_cmp(&t2,&g5n)!=0){fprintf(stderr,"pow FAIL\n");return 1;}
    }

    Msize=(uint64_t)1<<MB;
    uint64_t est=Msize>>FB;
    if(est<4096) est=4096;
    uint64_t nslots=1; while(nslots<est*2) nslots<<=1;
    TABMASK=nslots-1;
    double gb=(double)nslots*12.0/(1024.0*1024*1024);
    fprintf(stderr,"[*] MB=%d GB=%d FB=%d threads=%d slots=%.1fM (%.2f GB)\n",
            MB,GB,FB,nt,nslots/1e6,gb);
    if(gb>30.0){fprintf(stderr,"table too large\n");return 1;}
    FP=(uint64_t*)calloc(nslots,sizeof(uint64_t));
    IDX=(uint32_t*)calloc(nslots,sizeof(uint32_t));
    if(!FP||!IDX){fprintf(stderr,"OOM\n");return 1;}

    /* (g^M)^-1 */
    {
        bn gM; mont_pow_u64(&gM,&G_MONT,Msize);
        bn e=P; e.w[0]-=2;
        bn bc=ONE_MONT, base=gM;
        for(int i=0;i<L*64;i++){
            if((e.w[i/64]>>(i%64))&1) mont_mul(&bc,&bc,&base);
            mont_mul(&base,&base,&base);
        }
        GINV_M_MONT=bc;
        bn chk,chkn,one;
        mont_mul(&chk,&gM,&GINV_M_MONT); from_mont(&chkn,&chk);
        bn_zero(&one); one.w[0]=1;
        if(bn_cmp(&chkn,&one)!=0){fprintf(stderr,"inverse FAIL\n");return 1;}
    }

    pthread_t th[256]; job_t jobs[256];
    uint64_t gtotal=(uint64_t)1<<GB;
    int rounds=1<<FB;

    for(ROUND=0; ROUND<rounds; ROUND++){
        time_t t0=time(NULL);
        memset(FP,0,nslots*sizeof(uint64_t));
        fprintf(stderr,"[*] round %d/%d\n",ROUND+1,rounds);

        uint64_t chunk=(Msize+nt-1)/nt;
        for(int i=0;i<nt;i++){
            jobs[i].lo=(uint64_t)i*chunk;
            jobs[i].hi=(jobs[i].lo+chunk<Msize)?jobs[i].lo+chunk:Msize;
            jobs[i].id=i;
            if(jobs[i].lo>Msize) jobs[i].lo=jobs[i].hi=Msize;
            pthread_create(&th[i],NULL,baby_worker,&jobs[i]);
        }
        for(int i=0;i<nt;i++) pthread_join(th[i],NULL);
        fprintf(stderr,"    baby done (%lds)\n",(long)(time(NULL)-t0));

        uint64_t gchunk=(gtotal+nt-1)/nt;
        for(int i=0;i<nt;i++){
            jobs[i].lo=(uint64_t)i*gchunk;
            jobs[i].hi=(jobs[i].lo+gchunk<gtotal)?jobs[i].lo+gchunk:gtotal;
            jobs[i].id=i;
            if(jobs[i].lo>gtotal) jobs[i].lo=jobs[i].hi=gtotal;
            pthread_create(&th[i],NULL,giant_worker,&jobs[i]);
        }
        for(int i=0;i<nt;i++) pthread_join(th[i],NULL);
        fprintf(stderr,"    giant done (%lds)\n",(long)(time(NULL)-t0));

        if(found){
            printf("X=%llu\nXHEX=%llx\n",(unsigned long long)answer,(unsigned long long)answer);
            return 0;
        }
    }
    printf("NOTFOUND\n");
    return 2;
}

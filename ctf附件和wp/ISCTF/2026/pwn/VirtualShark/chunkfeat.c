// chunkfeat.c -- per-chunk (700 chunks) feature extraction, then bit-stream assembly
// hypothesis: each network chunk carries 1..k bits in a per-chunk invariant feature
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <stdint.h>
#include <math.h>

#define NCH 700
#define BODY 52683
static const long LASTBODY = 52451;

static int16_t *pcm; static long NF;

static const char *MAG[] = {"ISCTF","ISCTF{","flag{","CTF{","PK\x03\x04","\x89PNG","GIF89a","%PDF","BZh","7z"};
#define NMAG 10
static int hits = 0;

static void scan(const char *tag, const unsigned char *b, long n) {
    for (int m = 0; m < NMAG; m++) {
        int ml = (int)strlen(MAG[m]);
        for (long i = 0; i + ml <= n; i++)
            if (!memcmp(b+i, MAG[m], ml)) {
                printf("  *** HIT %-44s off=%4ld %-8s ctx=", tag, i, MAG[m]);
                for (long k=(i>20?i-20:0); k<(i+70<n?i+70:n); k++)
                    putchar((b[k]>=32&&b[k]<127)?b[k]:'.');
                printf("\n"); hits++;
                break;
            }
    }
}
static void scan_ascii(const char *tag, const unsigned char *b, long n) {
    long best=0, bs=0, cur=0, cs=0;
    for (long i=0;i<n;i++){
        unsigned char c=b[i];
        if (c>=32&&c<127){ if(cur==0) cs=i; cur++; if(cur>best){best=cur;bs=cs;} }
        else cur=0;
    }
    if (best>=10) {
        printf("  ASCII %-42s len=%2ld @%4ld : ", tag, best, bs);
        for (long k=bs;k<bs+best&&k<n;k++) putchar(b[k]);
        printf("\n");
    }
}

/* ------- PRNGs ------- */
static uint32_t mt[624]; static int mti=624;
static void mt_s(uint32_t s){ mt[0]=s; for(int i=1;i<624;i++) mt[i]=1812433253u*(mt[i-1]^(mt[i-1]>>30))+i; mti=624; }
static uint32_t mt_n(void){ if(mti>=624){for(int i=0;i<624;i++){uint32_t y=(mt[i]&0x80000000u)+(mt[(i+1)%624]&0x7fffffffu);
  mt[i]=mt[(i+397)%624]^(y>>1)^((y&1)?0x9908b0dfu:0);}mti=0;}
  uint32_t y=mt[mti++]; y^=y>>11; y^=(y<<7)&0x9d2c5680u; y^=(y<<15)&0xefc60000u; y^=y>>18; return y; }
static uint32_t gs; static uint32_t xs_n(void){uint32_t x=gs;x^=x<<13;x^=x>>17;x^=x<<5;return gs=x;}
static uint32_t ls; static uint32_t lcg_n(void){ls=ls*1103515245u+12345u;return ls;}
static int32_t *gr; static int gn;
static void gl_s(uint32_t s){ gn=34; gr=malloc(sizeof(int32_t)*2000000); gr[0]=(int32_t)s;
  for(int i=1;i<31;i++){long long v=(16807LL*gr[i-1])%2147483647LL; if(v<0)v+=2147483647LL; gr[i]=(int32_t)v;}
  for(int i=31;i<34;i++) gr[i]=gr[i-31];
  for(int i=34;i<gn;i++) gr[i]=(int32_t)((uint32_t)gr[i-31]+(uint32_t)gr[i-3]); }
static uint32_t gl_n(void){ gr[gn]=(int32_t)((uint32_t)gr[gn-31]+(uint32_t)gr[gn-3]); return ((uint32_t)gr[gn++])>>1; }

int main(int argc,char**argv){
    const char *wav = argc>1?argv[1]:"/home/zerotwo/isctf4/vs/out2.wav";
    const char *ordf = argc>2?argv[2]:"/home/zerotwo/isctf4/vs/_order.txt";
    uint32_t SEED=0x51A7C3D1u;
    FILE*f=fopen(wav,"rb"); fseek(f,0,SEEK_END); long sz=ftell(f); fseek(f,44,SEEK_SET);
    NF=(sz-44)/4; pcm=malloc(NF*4); if(fread(pcm,4,NF,f)!=(size_t)NF){} fclose(f);
    printf("frames %ld\n",NF);

    /* order from file (700 ints) */
    int order[NCH]; int haveorder=0;
    FILE*fo=fopen(ordf,"r");
    if(fo){ int k=0,v; while(k<NCH && fscanf(fo,"%d",&v)==1) order[k++]=v; fclose(fo);
            if(k==NCH) haveorder=1; }
    printf("order loaded: %d\n", haveorder);

    /* geometry: body i starts at sample 4*i*BODY/2 ... body is bytes; frame = 2*int16 */
    /* body i occupies bytes [i*BODY, (i+1)*BODY), i.e. frames [i*BODY/4, ...) */
    double feat[NCH][10];
    for(int i=0;i<NCH;i++){
        long boff = (long)i*BODY;
        long f0 = boff/4;                 /* frame index */
        long nb = (i==NCH-1)? LASTBODY : BODY;
        long nfr = nb/4;
        double sL=0,sR=0,sS=0,sD=0,sDD=0; long cnt=0;
        double sL2=0; long zeros=0; long lsbL=0,lsbR=0;
        for(long k=0;k<nfr;k++){
            double L=pcm[2*(f0+k)], R=pcm[2*(f0+k)+1];
            sL+=L; sR+=R; sS+=(L+R)/2; double d=L-R; sD+=d; sDD+=d*d;
            sL2+=L*L; if(L==0&&R==0) zeros++;
            lsbL += ((long long)L)&1; lsbR += ((long long)R)&1;
            cnt++;
        }
        feat[i][0]=sL/cnt;                 /* mean L */
        feat[i][1]=sR/cnt;                 /* mean R */
        feat[i][2]=sS/cnt;                 /* mean S */
        feat[i][3]=sD/cnt;                 /* mean D */
        feat[i][4]=sqrt(sDD/cnt);          /* rms D */
        feat[i][5]=sqrt(sL2/cnt);          /* rms L */
        feat[i][6]=(double)zeros/cnt;
        feat[i][7]=(double)lsbL/cnt;
        feat[i][8]=(double)lsbR/cnt;
        feat[i][9]=(double)pcm[2*f0];      /* first L sample */
    }
    const char*FN[10]={"meanL","meanR","meanS","meanD","rmsD","rmsL","zerofrac","lsbL","lsbR","firstL"};
    printf("\n=== per-chunk feature summary (700 chunks) ===\n");
    for(int c=0;c<10;c++){
        double mn=1e18,mx=-1e18,su=0;
        for(int i=0;i<NCH;i++){ double v=feat[i][c]; if(v<mn)mn=v; if(v>mx)mx=v; su+=v; }
        double m=su/NCH, va=0; for(int i=0;i<NCH;i++){ double d=feat[i][c]-m; va+=d*d; }
        double sd=sqrt(va/NCH);
        /* bimodality: 2-means separation */
        double c1=mn,c2=mx;
        for(int it=0;it<80;it++){ double a1=0,n1=0,a2=0,n2=0;
            for(int i=0;i<NCH;i++){ double v=feat[i][c];
                if(fabs(v-c1)<fabs(v-c2)){a1+=v;n1++;} else {a2+=v;n2++;} }
            if(n1<3||n2<3) break; c1=a1/n1; c2=a2/n2; }
        double v1=0,v2=0; long k1=0,k2=0;
        for(int i=0;i<NCH;i++){ double v=feat[i][c];
            if(fabs(v-c1)<fabs(v-c2)){v1+=(v-c1)*(v-c1);k1++;} else {v2+=(v-c2)*(v-c2);k2++;} }
        double sep=fabs(c1-c2)/(sqrt((v1/(k1>1?k1-1:1)+v2/(k2>1?k2-1:1))/2)+1e-12);
        printf("  %-9s min %12.3f max %12.3f mean %12.3f sd %10.3f | 2means sep %6.3f (n1=%3ld n2=%3ld)\n",
               FN[c],mn,mx,m,sd,sep,k1,k2);
    }

    /* ---- bit assembly: threshold at median, order = index / order / inverse-order ---- */
    printf("\n=== bit assembly from per-chunk features ===\n");
    for(int c=0;c<10;c++){
        /* median */
        double tmp[NCH]; memcpy(tmp, &feat[0][c], sizeof(double)*NCH);
        for(int a=0;a<NCH;a++) for(int b=a+1;b<NCH;b++) if(tmp[b]<tmp[a]){double t=tmp[a];tmp[a]=tmp[b];tmp[b]=t;}
        double med=(tmp[349]+tmp[350])/2;
        for(int seqmode=0; seqmode<3; seqmode++){
            int seq[NCH];
            if(seqmode==0||!haveorder) for(int i=0;i<NCH;i++) seq[i]=i;
            else if(seqmode==1) for(int i=0;i<NCH;i++) seq[i]=order[i];
            else { for(int i=0;i<NCH;i++) seq[order[i]]=i; }
            for(int pol=0;pol<2;pol++){
                for(int border=0;border<2;border++){
                    unsigned char bytes[(NCH+7)/8]; memset(bytes,0,sizeof(bytes));
                    for(int i=0;i<NCH;i++){
                        int bit = (feat[seq[i]][c] > med) ? 1 : 0;
                        if(pol) bit^=1;
                        if(border==0) bytes[i/8] |= (unsigned char)(bit << (7-(i%8)));
                        else          bytes[i/8] |= (unsigned char)(bit << (i%8));
                    }
                    char tag[80];
                    snprintf(tag,sizeof(tag),"%s seq%d pol%d %s",FN[c],seqmode,pol,border?"lsb":"msb");
                    scan(tag, bytes, (NCH+7)/8);
                    scan_ascii(tag, bytes, (NCH+7)/8);
                }
            }
        }
    }

    /* ---- also: PRINT scan of raw feature arrays as bytes ---- */
    printf("\n=== raw feature-array byte views ===\n");
    unsigned char fb[NCH*8];
    for(int c=0;c<10;c++){
        for(int i=0;i<NCH;i++) memcpy(fb+i*8,&feat[i][c],8);
        char tag[64]; snprintf(tag,sizeof(tag),"f64 array %s",FN[c]); scan(tag,fb,NCH*8);
        /* int16 rounded */
        for(int i=0;i<NCH;i++){ int16_t v=(int16_t)llround(feat[i][c]); memcpy(fb+i*2,&v,2); }
        snprintf(tag,sizeof(tag),"i16 array %s",FN[c]); scan(tag,fb,NCH*2);
        snprintf(tag,sizeof(tag),"i16ascii %s",FN[c]); scan_ascii(tag,fb,NCH*2);
    }
    printf("\nTOTAL HITS %d\n",hits);
    return 0;
}

/* runs.c -- L==R / D==0 run-topography analysis (lead's assignment m01130).
 * Reads out2.wav (48k stereo s16le, 9219456 frames) and reports:
 *   (1) run-length histogram of L==R (buckets 1..20, >20) and run-start gap histogram
 *   (2) whether those lengths/gaps are quantised; if so, frame the signal and decode 1 bit/frame
 *   (3) same for |L-R|<1 (identical to D==0 for int16)
 *   (4) among D!=0 samples: fraction with D%2==0 ; and the D-value distribution of the
 *       sample immediately following a D==0 sample
 * Writes everything to stdout for verbatim quoting.
 */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <math.h>
#include <stdint.h>

#define NN 9219456
static int16_t pcm[NN*2];

static int magic(const unsigned char *b,int n){
  static const char *M[]={"ISCTF","flag{","CTF{","PK\x03\x04","\x89PNG","GIF89a","%PDF","\x7f""ELF",NULL};
  for(int i=0;M[i];i++){ int L=(int)strlen(M[i]); if(n>=L && !memcmp(b,M[i],L)) return 1; }
  return 0;
}

int main(void){
  FILE *f=fopen("/home/zerotwo/isctf4/vs/out2.wav","rb");
  if(!f){perror("open");return 1;}
  if(fseek(f,44,SEEK_SET)){perror("seek");return 1;}
  if(fread(pcm,sizeof(int16_t),NN*2,f)!=(size_t)(NN*2)){fprintf(stderr,"short read\n");return 1;}
  fclose(f);

  /* ---------- (1)+(3) run length + start gap, for two predicates ---------- */
  for(int pred=0;pred<2;pred++){
    printf("\n================ predicate %s ================\n", pred==0?"L==R":"D==0 (|L-R|<1)");
    long hist[22]; memset(hist,0,sizeof(hist));
    long gap[22];  memset(gap,0,sizeof(gap));
    long nruns=0, tot=0, maxlen=0;
    long prevstart=-1;
    long long gapsum=0; long ngap=0;
    long i=0;
    while(i<NN){
      int hit = pred==0 ? (pcm[2*i]==pcm[2*i+1]) : (pcm[2*i]==pcm[2*i+1]);
      if(!hit){ i++; continue; }
      long s=i;
      while(i<NN && (pcm[2*i]==pcm[2*i+1])) i++;
      long len=i-s;
      tot+=len; nruns++;
      if(len>maxlen) maxlen=len;
      if(len>=22) hist[21]++; else hist[len]++;
      if(prevstart>=0){ long g=s-prevstart; gapsum+=g; ngap++; if(g>=22) gap[21]++; else gap[g]++; }
      prevstart=s;
    }
    printf("runs=%ld  total samples=%ld (%.4f%% of %d)  maxlen=%ld\n",
           nruns,tot,100.0*tot/NN,NN,maxlen);
    printf("length hist  :");
    for(int k=1;k<=21;k++){ if(hist[k]) printf(" %d:%ld", k==21?999:k, hist[k]); }
    printf("\n");
    printf("start-gap hist:");
    for(int k=1;k<=21;k++){ if(gap[k]) printf(" %d:%ld", k==21?999:k, gap[k]); }
    printf("\n  gap mean=%.3f\n", ngap? (double)gapsum/ngap : 0.0);
    /* quantisation probes: how many lengths/gaps are multiples of a candidate period? */
    {
      long Lmul[10], Gmul[10];
      int per[10]={8,80,480,1024,2400,4800,8000,16000,24000,48000};
      /* recompute run list to test divisibility */
      for(int q=0;q<10;q++){ Lmul[q]=0; Gmul[q]=0; }
      i=0; prevstart=-1;
      while(i<NN){
        if(!(pcm[2*i]==pcm[2*i+1])){ i++; continue; }
        long s=i; while(i<NN && pcm[2*i]==pcm[2*i+1]) i++;
        long len=i-s;
        for(int q=0;q<10;q++) if(len>0 && len%per[q]==0) Lmul[q]++;
        if(prevstart>=0){ long g=s-prevstart; for(int q=0;q<10;q++) if(g%per[q]==0) Gmul[q]++; }
        prevstart=s;
      }
      printf("  len divisible by :");
      for(int q=0;q<10;q++) printf(" %d:%.3f",per[q],nruns?(double)Lmul[q]/nruns:0.0);
      printf("\n  gap divisible by :");
      for(int q=0;q<10;q++) printf(" %d:%.3f",per[q],ngap?(double)Gmul[q]/ngap:0.0);
      printf("\n  (expected if random: 1/period, so 8000 -> 0.000125)\n");
    }
  }

  /* ---------- (2) frame-decode on candidate frame lengths ---------- */
  printf("\n================ (2) frame decode: block has L!=R ? ================\n");
  int frames[]={8000,8003,48000,24000,16000,4800,2400,1152,1024,800,480,256,128};
  int nf=(int)(sizeof(frames)/sizeof(frames[0]));
  for(int fi=0;fi<nf;fi++){
    long B=frames[fi], M=NN/B;
    if(M<8) continue;
    unsigned char *bits=malloc(M);
    for(long b=0;b<M;b++){
      int any=0;
      for(long i=b*B;i<(b+1)*B;i++){ if(pcm[2*i]!=pcm[2*i+1]){ any=1; break; } }
      bits[b]=(unsigned char)any;
    }
    long ones=0; for(long b=0;b<M;b++) ones+=bits[b];
    /* pack 4 ways, scan magic + printable */
    int hb=0; int bestpr=0; char bestdesc[64]=""; int bestlen=0;
    unsigned char buf[4096];
    for(int bo=0;bo<2;bo++) for(int pol=0;pol<2;pol++){
      long nb=M/8;
      for(long g=0; g+8*400<=M; g+=8*400){
        memset(buf,0,sizeof(buf));
        int n=(int)((M-g)/8); if(n>400) n=400;
        for(int i=0;i<n*8;i++){
          int bit=bits[g+i]; if(pol) bit^=1;
          if(bo==0) buf[i/8]=(unsigned char)((buf[i/8]<<1)|bit);
          else      buf[i/8]=(unsigned char)(buf[i/8]|(bit<<(i%8)));
        }
        int pr=0; for(int i=0;i<n;i++) if(buf[i]>=32&&buf[i]<127) pr++;
        if(pr>bestpr){ bestpr=pr; bestlen=n; snprintf(bestdesc,sizeof(bestdesc),"bo=%d pol=%d off=%ld",bo,pol,g); }
        if(magic(buf,n)){ printf("  !!! MAGIC B=%ld bo=%d pol=%d off=%ld : ",B,bo,pol,g);
          for(int i=0;i<24&&i<n;i++) printf("%02x",buf[i]); printf("\n"); hb=1; }
      }
      (void)nb;
    }
    printf("B=%6ld M=%6ld ones=%6ld (%.3f)  magic=%d  best printable %d/%d [%s]\n",
           B,M,ones,M?(double)ones/M:0.0,hb,bestpr,bestlen,bestdesc);
    free(bits);
  }

  /* ---------- (4) parity and post-zero D values ---------- */
  printf("\n================ (4) D parity & post-zero D distribution ================\n");
  {
    long d_nonzero=0, d_even=0;
    long dzero=0;
    for(long i=0;i<NN;i++){ long d=(long)pcm[2*i]-(long)pcm[2*i+1];
      if(d!=0){ d_nonzero++; if((d&1)==0) d_even++; } else dzero++; }
    printf("D!=0 count=%ld  of which D%%2==0 : %ld  -> fraction %.5f (random would be 0.50000)\n",
           d_nonzero,d_even,d_nonzero?(double)d_even/d_nonzero:0.0);
    printf("D==0 count=%ld\n",dzero);

    /* D value of sample right after a D==0 */
    double s1=0,s2=0; long n1=0;
    long hist_bucket[21]; memset(hist_bucket,0,sizeof(hist_bucket));
    long big=0,small=0;
    for(long i=0;i+1<NN;i++){
      long d0=(long)pcm[2*i]-(long)pcm[2*i+1];
      if(d0!=0) continue;
      long d1=(long)pcm[2*(i+1)]-pcm[2*(i+1)+1];
      s1+=d1; s2+=(double)d1*d1; n1++;
      double a=fabs((double)d1);
      int b = a<1?0 : a<10?1 : a<100?2 : a<1000?3 : a<5000?4 : a<10000?5 : a<20000?6 : a<40000?7 : 8;
      hist_bucket[b]++;
      if(a>=1000) big++; else small++;
    }
    printf("post-zero samples n=%ld  meanD1=%.3f  rmsD1=%.3f\n",
           n1, n1?s1/n1:0.0, n1?sqrt(s2/n1):0.0);
    printf("post-zero |D| buckets: <1:%ld <10:%ld <100:%ld <1k:%ld <5k:%ld <10k:%ld <20k:%ld <40k:%ld >=40k:%ld\n",
           hist_bucket[0],hist_bucket[1],hist_bucket[2],hist_bucket[3],hist_bucket[4],
           hist_bucket[5],hist_bucket[6],hist_bucket[7],hist_bucket[8]);
    printf("post-zero |D|>=1000 fraction = %.4f\n", n1?(double)big/n1:0.0);

    /* baseline: |D| histogram over ALL samples, for comparison */
    long all_b[9]; memset(all_b,0,sizeof(all_b));
    for(long i=0;i<NN;i++){
      double a=fabs((double)((long)pcm[2*i]-(long)pcm[2*i+1]));
      int b = a<1?0 : a<10?1 : a<100?2 : a<1000?3 : a<5000?4 : a<10000?5 : a<20000?6 : a<40000?7 : 8;
      all_b[b]++;
    }
    printf("ALL-sample |D| buckets: <1:%ld <10:%ld <100:%ld <1k:%ld <5k:%ld <10k:%ld <20k:%ld <40k:%ld >=40k:%ld\n",
           all_b[0],all_b[1],all_b[2],all_b[3],all_b[4],all_b[5],all_b[6],all_b[7],all_b[8]);
    printf("ALL-sample |D|>=1000 fraction = %.4f\n",
           (double)(all_b[3]+all_b[4]+all_b[5]+all_b[6]+all_b[7]+all_b[8])/NN);
  }
  return 0;
}

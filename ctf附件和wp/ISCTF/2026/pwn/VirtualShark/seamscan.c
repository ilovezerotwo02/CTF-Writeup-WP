// seamscan.c -- find the block length of a block-scrambled audio signal.
// Metric: normalised |second difference| at block boundaries (seam cost).
// Band-limited audio is smooth => small |d2|; a scramble seam => large |d2|.
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <stdint.h>
#include <math.h>

static int32_t *X; static long N;
static double gmean;

static double seamcost(long L, int K){
    if(L<3) return 0;
    long nb=N/L; if(nb<8) return 0;
    int k=(K<(int)nb-1)?K:(int)nb-1;
    double s=0; int used=0;
    for(int i=1;i<=k;i++){
        long b=(long)i*L;
        if(b+2>=N) break;
        double d2=(double)X[b+1]-2.0*(double)X[b]+(double)X[b-1];
        s+=fabs(d2); used++;
    }
    if(!used) return 0;
    return (s/used)/gmean;
}

int main(int argc,char**argv){
    const char*path=argc>1?argv[1]:"/home/zerotwo/isctf4/vs/out2.wav";
    int useD = (argc>2 && strcmp(argv[2],"D")==0);
    int useS = (argc>2 && strcmp(argv[2],"S")==0);
    FILE*f=fopen(path,"rb"); if(!f){perror("open");return 1;}
    fseek(f,0,SEEK_END); long sz=ftell(f); fseek(f,44,SEEK_SET);
    N=(sz-44)/4;
    int16_t*pcm=malloc((size_t)N*4);
    if(fread(pcm,4,N,f)!=(size_t)N){fprintf(stderr,"short read\n");}
    fclose(f);
    X=malloc((size_t)N*sizeof(int32_t));
    for(long i=0;i<N;i++){
        int32_t l=pcm[i*2], r=pcm[i*2+1];
        if(useD) X[i]=l-r;
        else if(useS) X[i]=(l+r)/2;
        else X[i]=l;
    }
    double s=0; long c=0;
    for(long i=1;i<N-1;i++){ double d2=(double)X[i+1]-2.0*(double)X[i]+(double)X[i-1]; s+=fabs(d2); c++; }
    gmean=s/c;
    printf("path=%s mode=%s N=%ld global mean|d2|=%.4f\n",path,argc>2?argv[2]:"L",N,gmean);

    long LMAX=N/8;
    int K=600;
    double*best=malloc(sizeof(double)*(LMAX+2));
    for(long L=3;L<=LMAX;L++) best[L]=seamcost(L,K);

    printf("\n== explicit lengths ==\n");
    long chk[]={8000,8001,8002,8003,8004,8005,8010,8020,8040,8080,
                4000,4001,4002,16006,16000,24009,24000,5333,5334,5336,
                1152,2304,2667,2668,2669,5512,5513,11025,12000,48000,96000,192000,
                1000,1024,2048,4096,8192,16384,32768,65536,131072,262144,
                52683,52682,52684,26341,26342,9219456/1152,9219456/700,9219456/384,
                9219456/288,9219456/128,9219456/96,9219456/192,9219456/64,
                13171,13170,17890,20000,30000,60000,120000,150000,
                3072,6144,12288,24576,49152,98304};
    int nc=sizeof(chk)/sizeof(chk[0]);
    for(int i=0;i<nc;i++){ long L=chk[i]; if(L>=3&&L<LMAX) printf("  L=%7ld ratio %.4f\n",L,seamcost(L,K)); }

    printf("\n== top 30 by ratio over [3,%ld] ==\n",LMAX);
    for(int r=0;r<30;r++){
        long bi=-1; double bv=-1;
        for(long L=3;L<LMAX;L++) if(best[L]>bv){bv=best[L];bi=L;}
        printf("  #%2d L=%7ld ratio %.4f\n",r+1,bi,bv);
        best[bi]=-1;
    }

    // local maxima around the top-1 for sharpness
    return 0;
}

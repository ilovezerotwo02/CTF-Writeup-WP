// debug: compare wav-slice vs pkl-body for chunk 548/589
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <stdint.h>
static uint32_t t[256];
static void ci(void){for(uint32_t i=0;i<256;i++){uint32_t c=i;for(int k=0;k<8;k++)c=(c&1)?0xEDB88320u^(c>>1):c>>1;t[i]=c;}}
static uint32_t crc(const uint8_t*p,size_t n){uint32_t c=0xFFFFFFFFu;for(size_t i=0;i<n;i++)c=t[(c^p[i])&0xFF]^(c>>8);return c^0xFFFFFFFFu;}
int main(int argc,char**argv){
    ci();
    printf("selftest crc32(123456789)=%08x (expect cbf43926)\n",crc((const uint8_t*)"123456789",9));
    FILE*f=fopen("/home/zerotwo/isctf4/vs/out.wav","rb");
    fseek(f,0,SEEK_END); long fl=ftell(f); fseek(f,0,SEEK_SET);
    uint8_t*wav=malloc(fl); fread(wav,1,fl,f); fclose(f);
    printf("wav len %ld\n",fl);
    long i=12; uint8_t*data=NULL; size_t dlen=0;
    while(i+8<=fl){
        uint32_t sz=wav[i+4]|(wav[i+5]<<8)|((uint32_t)wav[i+6]<<16)|((uint32_t)wav[i+7]<<24);
        printf("chunk at %ld id=%.4s sz=%u\n",i,wav+i,sz);
        if(!memcmp(wav+i,"data",4)){data=wav+i+8;dlen=sz;break;}
        i+=8+sz+(sz&1);
    }
    printf("data off=%ld len=%zu\n",(long)(data-wav),dlen);
    long ids[2]={548,589};
    for(int c=0;c<2;c++){
        uint8_t*p=data+(size_t)ids[c]*52683;
        printf("chunk %ld: crc(wav-slice)=%08x first16=",ids[c],crc(p,52683));
        for(int k=0;k<16;k++)printf("%02x",p[k]);
        printf("\n");
        // also dump
        char nm[64]; sprintf(nm,"/home/zerotwo/isctf4/vs/wavslice_%ld.bin",ids[c]);
        FILE*g=fopen(nm,"wb"); fwrite(p,1,52683,g); fclose(g);
    }
    return 0;
}

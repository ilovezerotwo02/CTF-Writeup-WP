/* tradre：算两层密钥 */
#include <stdio.h>
#include <stdlib.h>
int main(void) {
    int i;
    srand(0x10000);
    for (i = 0; i < 0x10; i++) printf("%02x ", rand() & 0xff);   /* AES key */
    printf("\n");
    srand(rand());
    for (i = 0; i < 0x20; i++) printf("%02x ", rand() & 0xff);   /* 异或 key */
    printf("\n");
    return 0;
}

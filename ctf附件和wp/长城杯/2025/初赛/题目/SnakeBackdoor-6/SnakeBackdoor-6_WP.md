---
赛事: 第十九届全国大学生信息安全竞赛（创新实践能力赛）暨第三届“长城杯”网数智安全大赛（防护赛）
年份: 2025
阶段: 初赛（2025-12-28 线上）
题目: SnakeBackdoor-6
方向: 流量分析
来源: aristore.top https://aristore.top/posts/CISCN2025Quals/
抓取时间: 2026-12-13
完整度: 完整
---

# SnakeBackdoor-6 流量分析 Writeup

## 题面

> 请提交攻击者获取服务器中的flag。结果提交形式：flag{xxxx}

## 公开题解

### 来源：aristore.top

> 原文：https://aristore.top/posts/CISCN2025Quals/

## SnakeBackdoor-6

### Challenge

> 请提交攻击者获取服务器中的flag。结果提交形式：flag{xxxx}

### Solution

赛后看了好久 SM4 还是看不懂，不用理解加密算法解题的方法比较常见的应该就是动调和 hook 了，然而我也不会动调，还是在 AI 的帮助下学学怎么 hook 吧

因为前面拿到的很多数据都是十六进制字符串，所以先写一个辅助函数来把十六进制字符串转为二进制字节流

c

```
1// 将 Hex 字符串转为二进制字节流2void hex_to_bin(const char *hex, unsigned char *bin) {3    size_t len = strlen(hex);4    for (size_t i = 0; i < len; i += 2) {5        sscanf(hex + i, "%2hhx", &bin[i / 2]);6    }7}
```

继续分析程序主入口点的流程

![CISCN2025Quals-6](https://aristore.top/images/loading.svg)

先看前面就分析过的第 30-34 行，这里判断了如果 `connect < 0` （连接失败）就会直接退出，所以要拦截 `connect` 并让它不小于 0 达到绕过 C2 的效果

双击这里的 `connect` 去看它是怎么实现的

![CISCN2025Quals-10](https://aristore.top/images/loading.svg)

c

```
1int connect(int fd, const struct sockaddr *addr, socklen_t len)2{3  return connect(fd, addr, len);4}
```

让这里的返回值为 0 即可，得到代码：

c

```
1int connect(int fd, const struct sockaddr *addr, socklen_t len) {2    return 0;3}
```

![CISCN2025Quals-7](https://aristore.top/images/loading.svg)

再看前面分析过的第 41-43 行，这里调用 4 次 `rand()` 来填充数组 `v8`，这里不用管随机数是怎么生成的，直接接管 `rand()` 的返回值，让它返回上一问拿到的 `ac46fb610b313b4f32fc642d8834b456`

c

```
1int rand(void) {2    // 定义变量，确保在多次调用间保持状态3    static unsigned char key_bin[16];4    static int rand_call_count = 0;5    static int inited = 0;6 7    // 第一次调用把 KEY_HEX 转为二进制存入 key_bin8    if (!inited) {9        hex_to_bin(KEY_HEX, key_bin);10        inited = 1;11    }12 13    // 每次调用取出 4 字节作为一个整数返回给 v8[i]14    if (rand_call_count < 4) {15        unsigned int val = *(unsigned int *)&key_bin[rand_call_count * 4];16        rand_call_count++;17        return val;18    }19    return 0;20}
```

这样在程序执行 `v8[i] = rand()` 时填入的就是 `ac46fb610b313b4f32fc642d8834b456` 了

前面分析过 `sub_18ED` 是 `recv` 的简单封装

![CISCN2025Quals-11](https://aristore.top/images/loading.svg)

往下翻翻哪里调用了 `sub_18ED` 大概率就是接收 C2 数据的地方了

![CISCN2025Quals-12](https://aristore.top/images/loading.svg)

第 46 行调用了 `sub_18ED`，这里读取了一个 4 字节的数据，通过下面的分析可以知道这个是密文长度，把密文长度存入 `n4`

第 51 行再次调用了 `sub_18ED`，这里把读取到的长度为 `n4` 的密文存入了 `command`

然后后面就是加密的流程了，不需要理解它是怎么加密的，劫持 `sub_18ED` 之后把密文长度与密文注入即可，但是 `sub_18ED` 不方便劫持，所以劫持 `recv()`

先看看 `recv()` 是咋写的

![CISCN2025Quals-13](https://aristore.top/images/loading.svg)

`sub_18ED` 被多次调用，根据调用次数让 `recv()` 返回指定结果

c

```
1ssize_t recv(int sockfd, void *buf, size_t len, int flags) {2    static int recv_step = 0; // 记录调用次数3    static unsigned int current_len = 0;4 5    // 握手包6    if (recv_step == 0) {7        memset(buf, 0x41, 4); // 随便给4个字节就行8        recv_step++;9        return 4;10    }11 12    int idx = recv_step - 1;13 14    // 处理完就退出15    if (DATA[idx] == NULL) {16        exit(0);17    }18 19    // 长度20    if (recv_step % 2 != 0) {21        sscanf(DATA[idx], "%x", &current_len);22 23        // 创建4字节缓冲区存储长度值24        unsigned char len_buf[4];25        // 构造网络字节序 n4 = (n4 >> 8) & 0xFF00 | (n4 << 8) & 0xFF0000 | (n4 << 24) | HIBYTE(n4);26        len_buf[0] = (current_len >> 24) & 0xFF; // MSB27        len_buf[1] = (current_len >> 16) & 0xFF;28        len_buf[2] = (current_len >> 8) & 0xFF;29        len_buf[3] = current_len & 0xFF;         // LSB30 31        memcpy(buf, len_buf, 4);32        recv_step++; 33        return 4; 34    }35 36    // 密文37    if (recv_step % 2 == 0) {38        unsigned char *cipher_bin = (unsigned char *)malloc(current_len);39        hex_to_bin(DATA[idx], cipher_bin);40 41        // 将二进制密文数据复制到缓冲区42        memcpy(buf, cipher_bin, current_len);43 44        // 释放临时分配的内存45        free(cipher_bin);46 47        recv_step++;48        return current_len;49    }50 51    return 0;52}
```

`sub_1860` 是解密函数，程序将解密后的明文存放在 `command` 中，紧接着调用 `popen(command, "r")`，此时明文已经在 `command` 参数里了

![CISCN2025Quals-14](https://aristore.top/images/loading.svg)

直接拦截 `popen()`，劫持修改让它输出明文即可

c

```
1FILE *popen(const char *command, const char *type) {2    printf("%s\n", command);3    return fopen("/dev/null", "r");4}
```

为了能让程序稳定地循环解密，这里还需要额外处理 `pclose` 和 `send`

在 `popen` 中返回的是 `fopen("/dev/null")` 的普通文件流而非真正的进程管道，程序后续调用系统的 `pclose` 去关闭它时会报错退出；而程序执行完命令后会将结果通过 Socket 回传，但因为前面伪造了 `connect`，Socket 是无效的，调用 `send` 会导致 Broken pipe 错误

因此需要把这两个函数也 hook 掉假装一切正常：

c

```
1int pclose(FILE *stream) {2    if (stream) fclose(stream);3    return 0;4}5 6ssize_t send(int sockfd, const void *buf, size_t len, int flags) {7    return len;8}
```

在筛选 `(ip.src == 192.168.1.201 && tcp.port == 58782) && tcp.len == 4` 后对第一个结果（就是内容是种子的那条流量）追踪流（流 1827）得到密文长度和密文

![CISCN2025Quals-15](https://aristore.top/images/loading.svg)

text

```
134952046200000010349b351855f211b85bd012f80ce8ed5b340000001052cc5becb37ca595a89445461c6512efc6000000107b863696da0c6bb28da46e09069dd644f800000030987e8faa921f3e67c530f1b6740a9d439794e426716d49f5e949d5d56f81ed54a97f6cc6752fcf7aa408a94e6a59029e7100000001011b7c88bb0d92308a57f83d08a90ae024c12000009201391fc3c4dc278b1afc5636adeca578f3fe37c16fa66fae433d0d7eb331e7926025ad84833f28fc2641bf05e058be36ed06b3ba79fb66a1ae4192c51152e87a1c6abf66f0a1038689d2137f94d6a686b946120ea2d6fbe312786411b701a353ab035de9c7dc81abfa0dfef55c14cd1f99e07cc2bccec85db48d820038d8c1273024cd80f99e761e2dc2ca5f79f97eb5e01c74a7807ba9f29d99338ea1962daba592f2f212ca8686cf37880755f82949cce1e38a7cd2c8f4a79e5a5b640375a94faa0dd2df11225df777845781f0562aab86e09effa9d6254ac8db8853036f680c37d9a047eafd0b65d7b8715cdd7f9becf3046afd113dc0b8b714b002cafc2482c4f240dab7cfa61ea30b3d4595b67563fde635bbd243f3ea8cca3d6bad779161939dd3acd3de84e9f0345f8e4c7b1dd0909922334bbbc0ccd412b8d8216337b515ad84833f28fc2641bf05e058be36ed08c073a5d9d24304eaf50c29d1f3cde1893acc5e4ba171ed4d1474d3f0046208ba565589ace3ecd59e248c22663b789ff5ff9eb73ea4fff8399159d10f689487d553333ce4ec0c0c568a5f532a015a6f1801f0d820a0b8a744b915248b842a2448d9b6d2d0493c7e8a32b86c05a26127a02bbb99ba83f410b1c2b9bbc1b5e39a5558f467eebd32b38a3e208c2534f74b450e412c2ab730ec45b224a2ba5255e24fd831db1d900c8a57967b8ad6993fb3a9b2de1d2d6093eb14a02ddd4cb29275b4cd80f99e761e2dc2ca5f79f97eb5e01ae78b840270ec94dd8eaeb7d15b9b74406f4e96257e0eec382482d4dcfb64257b9e83711e847957323fedb65b189afe150ae2213b7c9d2788dce7ba88cf8774a9bbe15c3832f0c136b1397209a7d6a9f37d3bc0a242f029d6a4feb9b26a55d786120ea2d6fbe312786411b701a353ab0c81a54b98f519ef41ce3775f5b2c26c7ad644797d69604a9fd412ae25a28aec737d3bc0a242f029d6a4feb9b26a55d786120ea2d6fbe312786411b701a353ab0158df499dc5f4de223e3dca72bbf66f48ac1fc75b1be3cc2e4de7d370f88778a006daefea44d62d389eff227e4d031124cd80f99e761e2dc2ca5f79f97eb5e01507836a14c3f3e83d0a317cd2ab8048eba52c6ca5e547ff797fca0cd47c62f4b7356b3bc38bc81e646000cf069b2be56d9fe59bcf4063d0a0363b9209c4f3860c90967283e1b364810145ed6e7525074a1a2527c05163cd8d49595c493a9bc5e5d480f143d8f892dfd8f90b3e8d3ea20352c9d0ad901cc079bf2a592ae4c58be125fff2fb31ecdcd95dc2fcdefdf1c6101dabec17b13f2d04eb8851a3115be66d1778dfb4003a9f705ad133b196c32404734c892cda46767181cf7a0a38fb8ac6e0a04a6bff4b1e8a7bfdabe5ddabbf62f934f8f91898a41dd0a0fd7c83eb55d27fe795766e9fcf20b8b885081848690e58d3748a157c7801a3d5c42db28cebf582760ac945ac0fc2b72edfc43c01c919b5a749a422da155198cbe9e3a2806a32a4e4a8590bbcf0496b0e13a8be7fbb69d55fc3541905d448499cd88edf0c58f59205e9f89a115e0ca9b5c3ebd9415c631acc7f6b9de54a40a9fa7d606f95e4cd62cd0cb2eb4feb350d04c46ce6f8b8d0eaf46208b3b4d4508812cd908bce78846ad5c20a6dbb14f7373dfce61976b85e58d3748a157c7801a3d5c42db28cebf75ec1d1089052336e2c805f6e1d401dc35b7bb0bf188e8a9c2e8567a3ae0ec3bf6b9c05a0b6a9673c89693fbe7894b0135481fbddaf394773fad605eae99f4600e956dd8d489eb2ed159c598fabec5b17c8df9c4b414a371aa84b77eefea1bb42418ea7fd3709e2ef4850ddae503e92a0b4ff34aa7020c999bac051005b26fa5a0f828b51e588aeca3e690e9c84ff682164a86379ddda02b1d92f0dee9a1d0cb9cbdf5432cc4b943ba474c4f5467500b0b31d077cf5047aa9384cf4b6757ca370a5e0604fcd15bfedaefe87179f97cf0efe63431c3b3540eb2e459cb8250fc1993bea701c61b61b7ffc13777b2d9f9dc57d229f0489d6328140f8e8c73baeb70cada6aa30d3a91d0c8f4f2a26dd4e3e7ad0c99810245ae92a05893d4b74323a37247cc6c9c417f8082ccef101bd31acdc79c8a673396353a030358d2a3db37019672b8042929a68fea5ba9965e5145940355e00debe46e80b75dd31b646f39d4cb3e057bc64c8e3b39a7c6d3bfdd41a836ff87620ec931e8a490f0ad33048de50841a959f4baac6fb0e36b389f6f5ecb3925b04a5d37f37479c0ed02b23f38c64e44300433b5a0cbc4063760642bba08473e11ef2c7be2f6bc0ac99cca4792b17dfe4f3358455566bb4e3006a200a87466f4dafea0bfa7a420220ca5ec4f5e73d89784fce2cfc878df8f3609576975a58ce58d3748a157c7801a3d5c42db28cebf152ab441a154dfbd83e6e929e62be820e41688e06d47bde780960ef807b3fd78bdf05032d4aa84948b384d9afd9fc12c95169f9ee5c386f60e32374951be448e92d4853b4c8ae7fbc715f4562156ba86b5adc49e400e7c227c617a26bbd908a27896015cf6f8532e5c04b5030abe4f7f0f6c167ab0ea204e76fdfca5e6311fee6403bb60415e43af2a10de078a479a8c644709a3082176ffb04af8535796b3acf83bcd500f288a491101dcea576f1dd97ba6ce01d8f1de4e98135bf20f394129672538325aaded45fd604b388019b12df57ff11b010ba7c39dc7f04fd26b770806b46d91016bd16e126c8d3f6c874acfe42ee6bc7030e24c62e9901103458ebd44fced6e5064c2f19da84dfff4c62f6c1088c3bc411ab9ab0f7eb772b85958d94f1775cb597f36010c045326de15287a5ee634e93ce07e0ad0ea5c9cebc60308823d603ef85287de24fb532cbc577b8fd49553f3ca6067dd2b58467a749571247d6c20d005178494c3c9ec028297a8360248ecd4a8d4a9088a0b27faba386dca644709a3082176ffb04af8535796b3ac02f30c6c0d7cc594e2bcafb487e74f12157ce37c1553c6382b1689c659eaeb23672538325aaded45fd604b388019b12df57ff11b010ba7c39dc7f04fd26b770804245b989b54cced122e6e9e9551efd011a479cd8db04b5fdcdb0cb75ba0039c44fced6e5064c2f19da84dfff4c62f6c5f4161bc70501782795e73b2032071d9a205839af1b4b42d35f628f79847bf3cd80c3faa03cab06d8cbeae800ce724a7823d603ef85287de24fb532cbc577b8fa014e820aedef4bbd9685845951995982ccf1a4cef2497d36c1dd18bd968932e5e197f709a77d04aa112373cc4c1d0ab1500000030164331cfda21eeab8922fcc7acced16d1a17b02e8d2d9dfee48dc8f18e0dbbb2e4c4547e39d8c4aa2418d9fca52c9c47701700000030187f4b0ef4806983f164af6f46b71d3fce1e3c0bd00c4dd162b72c156f0f3aecd2afcabf551e08380db6fd20316f8a2729190000003020de7cc756e5c97fed18a72a95af102dac48dc0810752bd7755157e5909974cbe0ce87241e7f01e3169e7a763a220080292100000010227b82a7a9e2cacaa29b6e70cec2a3302a230000001024f958a8cea6721e88d1882e0f16e4da4b2500000010267b82a7a9e2cacaa29b6e70cec2a3302a
```

然后拼起来得到完整的 hook 代码：

c

```
1#include <stdio.h>2#include <stdlib.h>3#include <string.h>4#include <sys/socket.h>5 6const char *KEY_HEX = "ac46fb610b313b4f32fc642d8834b456";7 8// 流量包捕获的密文长度和密文9const char *DATA[] = {10    "00000010", 11    "49b351855f211b85bd012f80ce8ed5b3",12    "00000010", 13    "2cc5becb37ca595a89445461c6512efc",14    "00000010", 15    "b863696da0c6bb28da46e09069dd644f",16    "00000030", 17    "87e8faa921f3e67c530f1b6740a9d439794e426716d49f5e949d5d56f81ed54a97f6cc6752fcf7aa408a94e6a59029e7",18    "00000010", 19    "b7c88bb0d92308a57f83d08a90ae024c",20    "00000920", 21    "91fc3c4dc278b1afc5636adeca578f3fe37c16fa66fae433d0d7eb331e7926025ad84833f28fc2641bf05e058be36ed06b3ba79fb66a1ae4192c51152e87a1c6abf66f0a1038689d2137f94d6a686b946120ea2d6fbe312786411b701a353ab035de9c7dc81abfa0dfef55c14cd1f99e07cc2bccec85db48d820038d8c1273024cd80f99e761e2dc2ca5f79f97eb5e01c74a7807ba9f29d99338ea1962daba592f2f212ca8686cf37880755f82949cce1e38a7cd2c8f4a79e5a5b640375a94faa0dd2df11225df777845781f0562aab86e09effa9d6254ac8db8853036f680c37d9a047eafd0b65d7b8715cdd7f9becf3046afd113dc0b8b714b002cafc2482c4f240dab7cfa61ea30b3d4595b67563fde635bbd243f3ea8cca3d6bad779161939dd3acd3de84e9f0345f8e4c7b1dd0909922334bbbc0ccd412b8d8216337b515ad84833f28fc2641bf05e058be36ed08c073a5d9d24304eaf50c29d1f3cde1893acc5e4ba171ed4d1474d3f0046208ba565589ace3ecd59e248c22663b789ff5ff9eb73ea4fff8399159d10f689487d553333ce4ec0c0c568a5f532a015a6f1801f0d820a0b8a744b915248b842a2448d9b6d2d0493c7e8a32b86c05a26127a02bbb99ba83f410b1c2b9bbc1b5e39a5558f467eebd32b38a3e208c2534f74b450e412c2ab730ec45b224a2ba5255e24fd831db1d900c8a57967b8ad6993fb3a9b2de1d2d6093eb14a02ddd4cb29275b4cd80f99e761e2dc2ca5f79f97eb5e01ae78b840270ec94dd8eaeb7d15b9b74406f4e96257e0eec382482d4dcfb64257b9e83711e847957323fedb65b189afe150ae2213b7c9d2788dce7ba88cf8774a9bbe15c3832f0c136b1397209a7d6a9f37d3bc0a242f029d6a4feb9b26a55d786120ea2d6fbe312786411b701a353ab0c81a54b98f519ef41ce3775f5b2c26c7ad644797d69604a9fd412ae25a28aec737d3bc0a242f029d6a4feb9b26a55d786120ea2d6fbe312786411b701a353ab0158df499dc5f4de223e3dca72bbf66f48ac1fc75b1be3cc2e4de7d370f88778a006daefea44d62d389eff227e4d031124cd80f99e761e2dc2ca5f79f97eb5e01507836a14c3f3e83d0a317cd2ab8048eba52c6ca5e547ff797fca0cd47c62f4b7356b3bc38bc81e646000cf069b2be56d9fe59bcf4063d0a0363b9209c4f3860c90967283e1b364810145ed6e7525074a1a2527c05163cd8d49595c493a9bc5e5d480f143d8f892dfd8f90b3e8d3ea20352c9d0ad901cc079bf2a592ae4c58be125fff2fb31ecdcd95dc2fcdefdf1c6101dabec17b13f2d04eb8851a3115be66d1778dfb4003a9f705ad133b196c32404734c892cda46767181cf7a0a38fb8ac6e0a04a6bff4b1e8a7bfdabe5ddabbf62f934f8f91898a41dd0a0fd7c83eb55d27fe795766e9fcf20b8b885081848690e58d3748a157c7801a3d5c42db28cebf582760ac945ac0fc2b72edfc43c01c919b5a749a422da155198cbe9e3a2806a32a4e4a8590bbcf0496b0e13a8be7fbb69d55fc3541905d448499cd88edf0c58f59205e9f89a115e0ca9b5c3ebd9415c631acc7f6b9de54a40a9fa7d606f95e4cd62cd0cb2eb4feb350d04c46ce6f8b8d0eaf46208b3b4d4508812cd908bce78846ad5c20a6dbb14f7373dfce61976b85e58d3748a157c7801a3d5c42db28cebf75ec1d1089052336e2c805f6e1d401dc35b7bb0bf188e8a9c2e8567a3ae0ec3bf6b9c05a0b6a9673c89693fbe7894b0135481fbddaf394773fad605eae99f4600e956dd8d489eb2ed159c598fabec5b17c8df9c4b414a371aa84b77eefea1bb42418ea7fd3709e2ef4850ddae503e92a0b4ff34aa7020c999bac051005b26fa5a0f828b51e588aeca3e690e9c84ff682164a86379ddda02b1d92f0dee9a1d0cb9cbdf5432cc4b943ba474c4f5467500b0b31d077cf5047aa9384cf4b6757ca370a5e0604fcd15bfedaefe87179f97cf0efe63431c3b3540eb2e459cb8250fc1993bea701c61b61b7ffc13777b2d9f9dc57d229f0489d6328",22    "00000030", 23    "4331cfda21eeab8922fcc7acced16d1a17b02e8d2d9dfee48dc8f18e0dbbb2e4c4547e39d8c4aa2418d9fca52c9c4770",24    "00000030", 25    "7f4b0ef4806983f164af6f46b71d3fce1e3c0bd00c4dd162b72c156f0f3aecd2afcabf551e08380db6fd20316f8a2729",26    "00000030", 27    "de7cc756e5c97fed18a72a95af102dac48dc0810752bd7755157e5909974cbe0ce87241e7f01e3169e7a763a22008029",28    "00000010", 29    "7b82a7a9e2cacaa29b6e70cec2a3302a",30    "00000010", 31    "f958a8cea6721e88d1882e0f16e4da4b",32    "00000010", 33    "7b82a7a9e2cacaa29b6e70cec2a3302a",34    NULL // 结束35};36 37// 将 Hex 字符串转为二进制字节流38void hex_to_bin(const char *hex, unsigned char *bin) {39    size_t len = strlen(hex);40    for (size_t i = 0; i < len; i += 2) {41        sscanf(hex + i, "%2hhx", &bin[i / 2]);42    }43}44 45int connect(int fd, const struct sockaddr *addr, socklen_t len) {46    return 0;47}48 49int rand(void) {50    // 定义变量，确保在多次调用间保持状态51    static unsigned char key_bin[16];52    static int rand_call_count = 0;53    static int inited = 0;54 55    // 第一次调用把 KEY_HEX 转为二进制存入 key_bin56    if (!inited) {57        hex_to_bin(KEY_HEX, key_bin);58        inited = 1;59    }60 61    // 每次调用取出 4 字节作为一个整数返回给 v8[i]62    if (rand_call_count < 4) {63        unsigned int val = *(unsigned int *)&key_bin[rand_call_count * 4];64        rand_call_count++;65        return val;66    }67    return 0;68}69 70ssize_t recv(int sockfd, void *buf, size_t len, int flags) {71    static int recv_step = 0; // 记录调用次数72    static unsigned int current_len = 0;73 74    // 握手包75    if (recv_step == 0) {76        memset(buf, 0x41, 4); // 随便给4个字节就行77        recv_step++;78        return 4;79    }80 81    int idx = recv_step - 1;82 83    // 处理完就退出84    if (DATA[idx] == NULL) {85        exit(0);86    }87 88    // 长度89    if (recv_step % 2 != 0) {90        sscanf(DATA[idx], "%x", &current_len);91 92        // 创建4字节缓冲区存储长度值93        unsigned char len_buf[4];94        // 构造网络字节序 n4 = (n4 >> 8) & 0xFF00 | (n4 << 8) & 0xFF0000 | (n4 << 24) | HIBYTE(n4);95        len_buf[0] = (current_len >> 24) & 0xFF; // MSB96        len_buf[1] = (current_len >> 16) & 0xFF;97        len_buf[2] = (current_len >> 8) & 0xFF;98        len_buf[3] = current_len & 0xFF;         // LSB99 100        memcpy(buf, len_buf, 4);101        recv_step++; 102        return 4; 103    }104 105    // 密文106    if (recv_step % 2 == 0) {107        unsigned char *cipher_bin = (unsigned char *)malloc(current_len);108        hex_to_bin(DATA[idx], cipher_bin);109 110        // 将二进制密文数据复制到缓冲区111        memcpy(buf, cipher_bin, current_len);112 113        // 释放临时分配的内存114        free(cipher_bin);115 116        recv_step++;117        return current_len;118    }119 120    return 0;121}122 123FILE *popen(const char *command, const char *type) {124    printf("%s\n", command);125    return fopen("/dev/null", "r");126}127 128int pclose(FILE *stream) {129    if (stream) fclose(stream);130    return 0;131}132 133ssize_t send(int sockfd, const void *buf, size_t len, int flags) {134    return len;135}
```

bash

```
1gcc -fPIC -shared -o hook.so hook.c -ldl2LD_PRELOAD=./hook.so ./shell
```

![CISCN2025Quals-16](https://aristore.top/images/loading.svg)

不过这里要注意的是出题人互换了 `1` 和 `l`、`0` 和 `O`，需要手动改回来（好阴啊）

### FLAG

flag

```
🚩flag{6894c9ec-719b-4605-82bf-4fe1de27738f}
```


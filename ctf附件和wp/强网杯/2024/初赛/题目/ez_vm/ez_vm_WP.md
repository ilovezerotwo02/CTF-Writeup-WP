---
赛事: 强网杯（第八届）
年份: 2024
阶段: 初赛（线上赛，2024-11-02 起，赛程 32 小时）
题目: ez_vm
方向: Reverse
来源: https://github.com/CTF-Archives/2024-qwbs8, https://blog.xmcve.com/2024/11/04/强网杯2024-Writeup
抓取时间: 2026-12-13
完整度: 摘要
---

# ez_vm（Reverse · 强网杯 2024 初赛）

## 题面

> ez_vm

## 分析

`ez_vm` 给的是 `chal.exe`（0.31MB）。xmcve 的评语：

> 没啥好评价的，trace + 手撕，基于堆栈的虚拟机直接跟踪一下值的变化就把流程手撕出来了，纯堆工作量……但不得不说最后竟然还是要爆破，而且在爆破过程中发现他那个 table 存在多解的情况，导致第一次没爆出来，找了半天最后在下面加个 break 就行了。

即：程序是一个**基于栈的虚拟机**，指令表在二进制里，逐条跟踪栈上的值变化就能还原算法；最后一层是查表的逆运算，**table 存在多解**，爆破时要逐个试并在命中后 `break`，否则会拿到错误解。

## 爆破脚本（xmcve，节选可复用部分）

```
printf("start boom!\n");

unsigned char en1[] =
{
  0xC4, 0x0C, 0xC0, 0x20, 0xFC, 0x48, 0xF6, 0xD2, 0x6C, 0xD2,
  0xFC, 0x2B, 0x5C, 0xA7, 0x2E, 0x65, 
};
unsigned char testenc[] =
{
  0x41, 0xFE, 0x0E, 0x64,0x05, 0x6E, 0xD5, 0x9C, 0xCC, 0x41, 
  0x1D, 0x10, 0xBE, 0xA0,0xF5, 0x09
};

unsigned char enc2[] =
{
  0x95, 0x8C, 0x72, 0x8B, 0x22, 0x3E, 0x27, 0x6A, 0x6B, 0xD3,
  0xDE, 0x8C, 0xED, 0x58, 0xB5, 0x0C
};

unsigned char *reversetable1;
   
for (int i = 0; i < 16; i++) {
    reversetable1=0x9000+ ((unsigned char*)numbertable);
    reversetable1 += 0x100 * i;
    for (int j = 0; j < 256; j++) {
        if (reversetable1[j] == testenc[i]) {
            testenc[i] = j;
            break;
        }
    }
}

tempbuf[0] = testenc[0];
tempbuf[5] = testenc[1];
tempbuf[10] = testenc[2];
tempbuf[15] = testenc[3];
tempbuf[4] = testenc[4];
tempbuf[9] = testenc[5];
tempbuf[14] = testenc[6];
tempbuf[3] = testenc[7];
tempbuf[8] = testenc[8];
tempbuf[13] = testenc[9];
tempbuf[2] = testenc[10];
tempbuf[7] = testenc[11];
tempbuf[12] = testenc[12];
tempbuf[1] = testenc[13];
tempbuf[6] = testenc[14];
tempbuf[11] = testenc[15];

for (int i = 0; i < 16; i++) {
    testenc[i] = tempbuf[i];
}

cookindex = 331;
startindex = 187;

int find = 0;
for (int i = 0; i < 9; i++) {
    number = testenc[15] + (testenc[14] << 8) + (testenc[13] << 16) + (testenc[12] << 24);
    printf("recover target D: [%x]\n", number);
    for (int i1 = 0; i1 < 256; i1++) {
        for (int i2 = 0; i2 < 256; i2++) {
            for (int i3 = 0; i3 < 256; i3++) {
                for (int i4 = 0; i4 < 256; i4++) {
                    unsigned int guess1 = numbertable[cookindex][i4];
                    unsigned int guess2 = numbertable[cookindex-1][i3];
                    unsigned int guess3 = numbertable[cookindex-2][i2];
                    unsigned int guess4 = numbertable[cookindex-3][i1];
                    if ((guess1 ^ guess2 ^ guess3 ^ guess4) == number) {
                        testenc[12] = i1;
                        testenc[13] = i2;
                        testenc[14] = i3;
                        testenc[15] = i4;
                        find = 1;
                        break;
                    }
                }
                if (find) {
                    break;
                }
            }
            if (find) {
                break;
            }
        }
        if (find) {
            break;
        }
    }
    find = 0;

    number = testenc[15] + (testenc[14] << 8) + (testenc[13] << 16) + (testenc[12] << 24);
    for (int i1 = 0; i1 < 256; i1++) {
        for (int i2 = 0; i2 < 256; i2++) {
            for (int i3 = 0; i3 < 256; i3++) {
                for (int i4 = 0; i4 < 256; i4++) {
                    unsigned int guess1 = numbertable[startindex][i4];
                    unsigned int guess2 = numbertable[startindex - 1][i3];
                    unsigned int guess3 = numbertable[startindex - 2][i2];
                    unsigned int guess4 = numbertable[startindex - 3][i1];
                    if ((guess1 ^ guess2 ^ guess3 ^ guess4) == number) {
                        testenc[12] = i1;
                        testenc[13] = i2;
                        testenc[14] = i3;
                        testenc[15] = i4;
                        find = 1;
                        printf("recover D part [%x] [%x] [%x] [%x]\n", i1, i2, i3, i4);
                        break;
                    }
                }
                if (find) {
                    break;
                }
            }
            if (find) {
                break;
            }

        }
        if (find) {
            break;
        }
    }
    cookindex -= 4;
    startindex -= 4;
    find = 0;
    number = testenc[11] + (testenc[10] << 8) + (testenc[9] << 16) + (testenc[8] << 24);
    printf("recover target C: [%x]\n", number);
    for (int i1 = 0; i1 < 256; i1++) {
        for (int i2 = 0; i2 < 256; i2++) {
            for (int i3 = 0; i3 < 256; i3++) {
                for (int i4 = 0; i4 < 256; i4++) {
                    unsigned int guess1 = numbertable[cookindex][i4];
                    unsigned int guess2 = numbertable[cookindex - 1][i3];
                    unsigned int guess3 = numbertable[cookindex - 2][i2];
                    unsigned int guess4 = numbertable[cookindex - 3][i1];
                    if ((guess1 ^ guess2 ^ guess3 ^ guess4) == number) {
                        testenc[8] = i1;
                        testenc[9] = i2;
                        testenc[10] = i3;
                        testenc[11] = i4;
                        find = 1;
                        break;
                    }
                }
                if (find) {
                    break;
                }
            }
            if (find) {
                break;
            }
        }
        if (find) {
            break;
        }
    }

    find = 0;
    number = testenc[11] + (testenc[10] << 8) + (testenc[9] << 16) + (testenc[8] << 24);
    for (int i1 = 0; i1 < 256; i1++) {
        for (int i2 = 0; i2 < 256; i2++) {
            for (int i3 = 0; i3 < 256; i3++) {
                for (int i4 = 0; i4 < 256; i4++) {
                    unsigned int guess1 = numbertable[startindex][i4];
                    unsigned int guess2 = numbertable[startindex - 1][i3];
                    unsigned int guess3 = numbertable[startindex - 2][i2];
                    unsigned int guess4 = numbertable[startindex - 3][i1];
                    if ((guess1 ^ guess2 ^ guess3 ^ guess4) == number) {
                        testenc[8] = i1;
                        testenc[9] = i2;
                        testenc[10] = i3;
                        testenc[11] = i4;
                        find = 1;
                        printf("recover C part [%x] [%x] [%x] [%x]\n", i1, i2, i3, i4);
                        break;
                    }
                }
                if (find) {
                    break;
                }
            }
            if (find) {
                break;
            }
        }
        if (find) {
            break;
        }
    }

    cookindex -= 4;
    startindex -= 4;
    find = 0;
    number = testenc[7] + (testenc[6] << 8) + (testenc[5] << 16) + (testenc[4] << 24);
    printf("recover target B: [%x]\n", number);
    for (int i1 = 0; i1 < 256; i1++) {
        for (int i2 = 0; i2 < 256; i2++) {
            for (int i3 = 0; i3 < 256; i3++) {
                for (int i4 = 0; i4 < 256; i4++) {
                    unsigned int guess1 = numbertable[cookindex][i4];
                    unsigned int guess2 = numbertable[cookindex - 1][i3];
                    unsigned int guess3 = numbertable[cookindex - 2][i2];
                    unsigned int guess4 = numbertable[cookindex - 3][i1];
                    if ((guess1 ^ guess2 ^ guess3 ^ guess4) == number) {
                        testenc[4] = i1;
                        testenc[5] = i2;
                        testenc[6] = i3;
                        testenc[7] = i4;
                        find = 1;
                        break;
                    }
                }
                if (find) {
                    break;
                }
            }
            if (find) {
                break;
            }
        }
        if (find) {
            break;
        }
    }
    number = testenc[7] + (testenc[6] << 8) + (testenc[5] << 16) + (testenc[4] << 24);
    find = 0;
    for (int i1 = 0; i1 < 256; i1++) {
        for (int i2 = 0; i2 < 256; i2++) {
            for (int i3 = 0; i3 < 256; i3++) {
                for (int i4 = 0; i4 < 256; i4++) {
                    unsigned int guess1 = numbertable[startindex][i4];
                    unsigned int guess2 = numbertable[startindex - 1][i3];
                    unsigned int guess3 = numbertable[startindex - 2][i2];
                    unsigned int guess4 = numbertable[startindex - 3][i1];
                    if ((guess1 ^ guess2 ^ guess3 ^ guess4) == number) {
                        testenc[4] = i1;
                        testenc[5] = i2;
                        testenc[6] = i3;
                        testenc[7] = i4;
                        find = 1;
                        printf("recover B part [%x] [%x] [%x] [%x]\n", i1, i2, i3, i4);
                        break;
                    }
                }
                if (find) {
                    break;
                }
            }
            if (find) {
                break;
            }
        }
        if (find) {
            break;
        }
    }

    cookindex -= 4;
    startindex -= 4;
    find = 0;

    number = testenc[3] + (testenc[2] << 8) + (testenc[1] << 16) + (testenc[0] << 24);
    printf("recover target A: [%x]\n", number);
    for (int i1 = 0; i1 < 256; i1++) {
        for (int i2 = 0; i2 < 256; i2++) {
            for (int i3 = 0; i3 < 256; i3++) {
                for (int i4 = 0; i4 < 256; i4++) {
                    unsigned int guess1 = numbertable[cookindex][i4];
                    unsigned int guess2 = numbertable[cookindex - 1][i3];
                    unsigned int guess3 = numbertable[cookindex - 2][i2];
                    unsigned int guess4 = numbertable[cookindex - 3][i1];
                    if ((guess1 ^ guess2 ^ guess3 ^ guess4) == number) {
                        testenc[0] = i1;
                        testenc[1] = i2;
                        testenc[2] = i3;
                        testenc[3] = i4;
                        find = 1;
                        break;
                    }
                }
                if (find) {
                    break;
                }
            }
            if (find) {
                break;
            }
        }
        if (find) {
            break;
        }
    }
    number = testenc[3] + (testenc[2] << 8) + (testenc[1] << 16) + (testenc[0] << 24);
    find = 0;
    for (int i1 = 0; i1 < 256; i1++) {
        for (int i2 = 0; i2 < 256; i2++) {
            for (int i3 = 0; i3 < 256; i3++) {
                for (int i4 = 0; i4 < 256; i4++) {
                    unsigned int guess1 = numbertable[startindex][i4];
                    unsigned int guess2 = numbertable[startindex - 1][i3];
                    unsigned int guess3 = numbertable[startindex - 2][i2];
                    unsigned int guess4 = numbertable[startindex - 3][i1];
                    if ((guess1 ^ guess2 ^ guess3 ^ guess4) == number) {
                        testenc[0] = i1;
                        testenc[1] = i2;
                        testenc[2] = i3;
                        testenc[3] = i4;
                        find = 1;
                        printf("recover A part [%x] [%x] [%x] [%x]\n", i1, i2, i3, i4);
                        break;
                    }
                }
                if (find) {
                    break;
                }
            }
            if (find) {
                break;
            }
        }
        if (find) {
            break;
        }
    }
    cookindex -= 4;
    startindex -= 4;
    find = 0;

    tempbuf[0] = testenc[0];
    tempbuf[5] = testenc[1];
    tempbuf[10] = testenc[2];
    tempbuf[15] = testenc[3];
    tempbuf[4] = testenc[4];
    tempbuf[9] = testenc[5];
    tempbuf[14] = testenc[6];
    tempbuf[3] = testenc[7];
    tempbuf[8] = testenc[8];
    tempbuf[13] = testenc[9];
    tempbuf[2] = testenc[10];
    tempbuf[7] = testenc[11];
    tempbuf[12] = testenc[12];
    tempbuf[1] = testenc[13];
    tempbuf[6] = testenc[14];
    tempbuf[11] = testenc[15];
    for (int i = 0; i < 16; i++) {
        testenc[i] = tempbuf[i];
    }

    printf("recover ALL part:\n");
    for (int i = 0; i < 16; i++) {
        printf("[%x]", testenc[i]);
    }
    printf("\n\n");
}

for (int i = 0; i < 16; i++) {
    printf("%x", testenc[i]);
}
printf("\n");
printf("end\n");
```


## flag

公开题解中未见 flag 明文（作者未贴出）。

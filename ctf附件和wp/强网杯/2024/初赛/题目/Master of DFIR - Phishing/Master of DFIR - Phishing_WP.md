---
赛事: 强网杯（第八届）
年份: 2024
阶段: 初赛（线上赛，2024-11-02 起，赛程 32 小时）
题目: Master of DFIR - Phishing
方向: Misc
来源: https://github.com/CTF-Archives/2024-qwbs8, https://blog.xmcve.com/2024/11/04/强网杯2024-Writeup, https://cn-sec.com/archives/3364589.html, https://blog.s1um4i.com/2024-QWBCTF, https://cn-sec.com/archives/3363093.html, https://ihk-one.github.io/posts/2024-qiangwang-cup
抓取时间: 2026-12-13
完整度: 完整
---

# Master of DFIR - Phishing（Misc · 强网杯 2024 初赛）

## 题面

> 饥渴C猫是一个刚刚入职的员工，但是最近他发现自己的电脑变得越来越奇怪。可能由于是之前他接受的一封奇怪的邮件，于是饥渴C猫找到了你,他希望你作为取证-应急响应大师可以帮忙。你可以完成调查到底发生了什么并且填写相关的调查报告。

Hint: 第六问指得是解密完载荷后可以看到一个s******s的函数(*不代表正确长度) 然后你需要去提交该函数的参数,这个参数是需要解字符串混淆后的一段字符串 并且将这段字符放到cyberchef MD5一下

Hint: 第12问的最终载荷指得是RAT的载荷 java的马和本题目毫无关系

1. 攻击者的邮箱是什么? (注意:MD5(攻击者邮箱),以cyberchef的为准) 示例:9b04d152845ec0a378394003c96da594

```plaintext
a8cd5b4ba47e185d4a69a583fde84da5
```

2. 攻击者所投放的文件md5是什么? (注意:以md5sum的结果为准) 示例:33ec9f546665aec46947dca16646d48e

```plaintext
f436b02020fa59f3f71e0b6dcac6c7d3
```

2. 攻击者所投放文件的密码是什么? 示例:000nb

```plaintext
2024qwbs8
```

3. 攻击者所使用的攻击载荷后缀是什么？ 示例:lnk

```plaintext
msc
```

4. 攻击者所投放样本的初始执行语句在该攻击载荷文件的第几行? 示例:20

```plaintext
97
```

5. 经过初始执行后,攻击者所加载的第二部分载荷所使用的语言是什么? 示例:javascript

```plaintext
VBScript
```

6. 攻击者所进行的第二部分载荷其将白EXE存在了什么地方? (注意:需要提供完成的解混淆后的第二部分载荷s*******s函数的参数) 提交需要MD5(参数内容) 以Cyberchef结果为准 示例:9b04d152845ec0a378394003c96da594

```plaintext
69b23cfd967d07c39d1517e2a3c37e34
```

7. 攻击者使用的这个白EXE加载黑DLL的手法所对应的MITRE ATT&CK ID是什么? (注意:请注意示例的提示提交大类即可不需要细化到分项) 示例: T1000

```plaintext
T1574
```

8. 攻击者所使用的黑DLL劫持了原始DLL的哪个函数? 示例: main

```plaintext
curl_easy_init
```

9. 攻击者所使用的黑DLL解密下一阶段载荷所使用的算法是什么? 示例:chacha20

```plaintext
RC4
```

9. 攻击者所使用的黑DLL解密下一阶段载荷所使用的Key是什么? (注意:请提交一段小写的十六进制字符串) 示例:1122334455

```plaintext
f21a9d8b1e5d
```

10. 攻击者所使用的下一阶段载荷的回连C2是什么? (注意:需要提供ip地址:端口的形式) 示例:127.0.0.1:5100

```plaintext
192.168.57.119:6000
```

11. 攻击者所使用最终阶段载荷所使用的加密算法是什么? 示例:DES

```plaintext
AES
```

12. 攻击者所使用最终阶段载荷所使用的密钥的MD5是什么? (注意:MD5(密钥内容),以cyberchef的为准) 示例:9b04d152845ec0a378394003c96da594

```plaintext
a524c43df3063c33cfd72e2bf1fd32f6
```

13. 攻击者使用了什么家族的C2? 示例:PoshC2

```plaintext
OrcaC2
```

## 分析

附件 `关于组织参加第八届“强网杯”全国网络安全挑战赛的通知.eml` 是一个钓鱼邮件样本。整条链路：`.eml` → 邮件附件压缩包（密码 `2024qwbs8`）→ `.msc` 文件 → VBScript 载荷 → 白 EXE 加载黑 DLL（DLL 劫持 `curl_easy_init`）→ RC4 解密下一阶段 → C2 `192.168.57.119:6000` → 最终 AES 加密的 OrcaC2 载荷。

官方 README 直接给出了 13 问的标准答案，所以这题重在复现分析过程。

| # | 问题 | 答案 |
|---|---|---|

| 1 | 攻击者邮箱（MD5） | `a8cd5b4ba47e185d4a69a583fde84da5`（alice@flycode.cn） |

| 2 | 投放文件 MD5 | `f436b02020fa59f3f71e0b6dcac6c7d3` |

| 2b | 附件压缩密码 | `2024qwbs8` |

| 3 | 攻击载荷后缀 | `msc` |

| 4 | 初始执行语句所在行 | `97` |

| 5 | 第二部分载荷语言 | `VBScript` |

| 6 | 白 EXE 存放处（`s******s` 函数参数的 MD5） | `69b23cfd967d07c39d1517e2a3c37e34` |

| 7 | MITRE ATT&CK ID | `T1574` |

| 8 | 被劫持函数 | `curl_easy_init` |

| 9 | 下一阶段解密算法 / Key | `RC4`，key `f21a9d8b1e5d` |

| 10 | C2 | `192.168.57.119:6000` |

| 11 | 最终载荷加密算法 | `AES` |

| 12 | 最终载荷密钥 MD5 | `a524c43df3063c33cfd72e2bf1fd32f6` |

| 13 | C2 家族 | `OrcaC2` |


第 6 问定位路径：`.msc` 是 MMC 控制台文件，解密后的 VBScript 用 `selectNodes` 读 XML 节点，节点路径 `/MMC_ConsoleFile/BinaryStorage/Binary[@Name='CONSOLE_MENU']`，把该参数内容做 MD5 即答案。

第 12 问定位路径：最终载荷是 OrcaC2（`https://github.com/Ptkatz/OrcaC2`），其 `Orca_Master` 中的 AES 密钥明文为 `pJB`-v)t^ZAsP$|r`；另一种做法是载入 `1.bin` shellcode 单步跟到 `VirtualAlloc` 出来的内存里直接读 key。

## VBScript 解混淆

VBScript 载荷用 `Chr()` 拼接字符串隐藏节点路径，用正则提出 `Chr(...)` 逐个还原：

```
import re

with open("1.vbs", "r") as f:
    c = f.read()

matches = re.findall("Chr\((.*?)\)", c)
for i in matches:
    x = i.replace('"', '')
    x = x.replace('/', '//')
 try:
        x = eval(x)
        c = c.replace(f"Chr({i})", chr(x))
 except:
 pass

print(c)
```


## 白 EXE 加载黑 DLL 的验证代码

```
#include <windows.h>
#include <stdio.h>

typedef int (*curl_easy_init_func)();

int main() {
    HINSTANCE hinstLib;
    curl_easy_init_func curl_easy_init;
    BOOL fFreeResult;

 
    hinstLib = LoadLibrary(TEXT("CONSOLE_PANE.dll"));
 if (hinstLib != NULL) {
 
        curl_easy_init = (curl_easy_init_func)GetProcAddress(hinstLib, "curl_easy_init");

 
 if (NULL != curl_easy_init) {
 int result = curl_easy_init();
 printf("curl_easy_init returned: %d\n", result);
        } else {
 printf("Failed to find the function curl_easy_init.\n");
        }

 
        fFreeResult = FreeLibrary(hinstLib);
    } else {
 printf("Failed to load the DLL.\n");
    }

 return 0;
}
```


## 提交答案的交互实录（xmcve）

```
欢迎来到Master of DFIR - 🎣 ,我们需要帮助你调查以下任务.并且提交这些任务的正确答案,我们将会给你flag🤔
需要输入Team Token即可开始
Team token > icq9ea0882e808fb4a89bc7159d3901f
(1/13) 攻击者的邮箱是什么? (注意:MD5(攻击者邮箱),以cyberchef的为准) 示例:9b04d152845ec0a378394003c96da594
请输入你的答案 > a8cd5b4ba47e185d4a69a583fde84da5
正确✅!
(2/13) 攻击者所投放的文件md5是什么? (注意:以md5sum的结果为准) 示例:33ec9f546665aec46947dca16646d48e
请输入你的答案 > f436b02020fa59f3f71e0b6dcac6c7d3
正确✅!
(3/13) 攻击者所使用的攻击载荷后缀是什么？ 示例:lnk
请输入你的答案 > msc
正确✅!
(4/13) 攻击者所投放样本的初始执行语句在该攻击载荷文件的第几行? 示例:20
请输入你的答案 > 97
正确✅!
(5/13) 经过初始执行后,攻击者所加载的第二部分载荷所使用的语言是什么? 示例:javascript
请输入你的答案 > vbscript
正确✅!
(6/13) 攻击者所进行的第二部分载荷其将白EXE存在了什么地方? (注意:需要提供完成的解混淆后的第二部分载荷s*******s函数的参数) 提交需要MD5(参数内容) 以Cyberchef结果为准 示例:9b04d152845ec0a378394003c96da594
请输入你的答案 > 69b23cfd967d07c39d1517e2a3c37e34
正确✅!
(7/13) 攻击者使用的这个白EXE加载黑DLL的手法所对应的MITRE ATT&CK ID是什么? (注意:请注意示例的提示提交大类即可不需要细化到分项) 示例: T1000
请输入你的答案 > T1574
正确✅!
(8/13) 攻击者所使用的黑DLL劫持了原始DLL的哪个函数? 示例: main
请输入你的答案 > curl_easy_init
正确✅!
(9/13) 攻击者所使用的黑DLL解密下一阶段载荷所使用的算法是什么? 示例:chacha20
请输入你的答案 > rc4
正确✅!
(10/13) 攻击者所使用的下一阶段载荷的回连C2是什么? (注意:需要提供ip地址:端口的形式) 示例:127.0.0.1:5100
请输入你的答案 > 192.168.57.119:6000
正确✅!
(11/13) 攻击者所使用最终阶段载荷所使用的加密算法是什么? 示例:DES
请输入你的答案 > AES
正确✅!
(12/13) 攻击者所使用最终阶段载荷所使用的密钥的MD5是什么? (注意:MD5(密钥内容),以cyberchef的为准) 示例:9b04d152845ec0a378394003c96da594
请输入你的答案 > a524c43df3063c33cfd72e2bf1fd32f6
正确✅!
(13/13) 攻击者使用了什么家族的C2? 示例:PoshC2
请输入你的答案 > OrcaC2
正确✅!
恭喜你完成了所有任务,这是你的flag 🚩 -->  flag{a047d3d1864b70518f7666e5231859f5}
```


## flag

`flag{a01424afbd980ef65d4e0f1a7fe317bc}`（or4nge 提交实录中平台返回）。

---
赛事: 强网杯（第八届）
年份: 2024
阶段: 初赛（线上赛，2024-11-02 起，赛程 32 小时）
题目: Master of DFIR - Coffee
方向: Misc
来源: https://github.com/CTF-Archives/2024-qwbs8, https://cn-sec.com/archives/3363093.html, https://blog.wm-team.cn/index.php/archives/85, https://blog.s1um4i.com/2024-QWBCTF, https://blog.xmcve.com/2024/11/04/强网杯2024-Writeup, https://cn-sec.com/archives/3364589.html
抓取时间: 2026-12-13
完整度: 完整
---

# Master of DFIR - Coffee（Misc · 强网杯 2024 初赛）

## 题面

> 随着调查的深入你发现情况比你预想得要复杂很多,你逐步发现了更多入侵的痕迹
>
> "看起来不能这么早就休息了" 于是你继续投身于下一步的调查中
>
> 你需要继续完成题目帮助饥渴C猫发掘所有的真相

## 分析

本题目的是做流量分析（前一题 Phishing 是邮件侧，两题共用 `master_of_dfir.zip`）。附件里只有两样东西：一封钓鱼邮件 `.eml` 和 `challenge.pcapng`。

分析链：

1. 先由 Phishing 拿到的 AES-CBC 密钥解 C2 回显，得到 `"SystemId":"9e4a7e9ebdd51913b5d724be14868e85"`、`"ClientId":"a55330f4-83c2-4081"`、`"Hostname":"DESKTOP-28DGVAU/Bob"`。

2. 下载文件记录给出 `history`（分片上传，`Fid=962044b281aab4dd`，3 片，40960 字节/片）。

3. tomcat 侧：大量 401 扫描流量最后一条 200 成功，其 Cookie 即管理台会话；过滤条件 `http.request || http.response.code==200`，取 `GET /manager/html` 的 200 包 Cookie，得到 `tomcat:beautiful`。

4. 登录后传 `help.war`，落地 `/help/help.jsp`（冰蝎 webshell，AES+XOR+自定义密钥，密钥 `b42e327feb5d923b_82ca9b43c1b8ef8c`，按加密顺序拼接）。

5. 解冰蝎的 class 载荷后可见命令执行记录：`create` 执行 `powershell C:/Users/web/AppData/Local/Temp/e.ps1`，`update` 上传 e.ps1（内含 `$miner_url = http://192.168.100.131:8000/xmrig.exe`、`$miner_path = $env:TMP\sys_update.exe`）。

6. 云存储 zfile 后台口令 `hhcloud:vipvip123`（解密大返回包得到的 sqlite 里，密码 md5 查表）。

7. 挖矿程序落地 `sys_update.exe`（从 256 流解出的文件列表里挑出 exe）；矿池 `auto.skypool.xyz:4444`（257 流 url）。


### 问答对照表

| # | 问题 | 答案 |
|---|---|---|

| 1 | 受害者主机名 | `DESKTOP-28DGVAU` |

| 1' | 受害者操作系统（C2 回显） | `Microsoft Windows 10 教育版` |

| 2 | 受害者 systemId | `9e4a7e9ebdd51913b5d724be14868e85` |

| 3 | 下载文件的保存名 | `history` |

| 4 | tomcat 账号密码 | `tomcat:beautiful` |

| 5 | 攻击者上传的文件名 | `help.war` |

| 6 | webshell 路径 | `/help/help.jsp` |

| 7 | webshell 加密密钥 | `b42e327feb5d923b_82ca9b43c1b8ef8c` |

| 8 | 云存储管理员账号密码 | `hhcloud:vipvip123` |

| 9 | 计划任务名 | `Update service for Windows Service` |

| 10 | 挖矿落地文件 | `sys_update.exe` |

| 11 | 矿池域名 | `auto.skypool.xyz` |


> 注：不同队伍撞到的服务端题目清单略有差异（一版含 OS 版本 / ClientId，一版含 systemId / 上传文件名），下面把两版实录都保留。

## C2 回显的 AES-CBC 解密

```
from Crypto.Cipher import AES
from Crypto.Util.Padding import unpad
import base64

def aes_cbc_decrypt(encrypted_data_b64, key_b64):
    """
    Decrypts data using AES CBC with PKCS#7 padding.

    Args:
        encrypted_data_b64: Base64 encoded ciphertext.
        key_b64: Base64 encoded key.

    Returns:
        Decrypted data as a string, or None if an error occurs.
    """
    try:
        encrypted_data = base64.b64decode(encrypted_data_b64)
        key = base64.b64decode(key_b64)

        iv = encrypted_data[:AES.block_size]
        ciphertext = encrypted_data[AES.block_size:]

        cipher = AES.new(key, AES.MODE_CBC, iv)
        decrypted_data = unpad(cipher.decrypt(ciphertext), AES.block_size)

        return decrypted_data.decode('utf-8')  

    except (ValueError, KeyError) as e:  
        print(f"Decryption error: {e}")
        return None

encrypted_data_b64 = "your_base64_encoded_ciphertext_here"  
key_b64 = "pJB`-v)t^ZAsP$|r"  

decrypted_text = aes_cbc_decrypt(encrypted_data_b64, key_b64)

if decrypted_text:
    print("Decrypted text:", decrypted_text)
Decrypted text: {"SystemId":"9e4a7e9ebdd51913b5d724be14868e85","ClientId":"a55330f4-83c2-4081","Hostname":"DESKTOP-28DGVAU/Bob","Privilege":"admin","Ip":"192.168.100.143","ConnPort":"64251","Os":"Microsoft Windows 10 教育版","Version":"windows:0.10.9:386"}
Microsoft Windows 10 教育版
```


解出：

```
Decrypted text: {"Fid":"962044b281aab4dd","SaveFileName":"history","SliceNum":3,"SliceSize":40960,"RemainSize":40960,"Md5sum":"1d6e440705fc0e76a9d09b6f6a750a9d"}
history
```


## 冰蝎载荷解密（base64 → XOR → AES-ECB → zlib）

```
import base64
from Crypto.Cipher import AES
from Crypto.Util.Padding import unpad
import zlib

def decrypt_data(data):
    """Decrypts and decompresses data using a multi-step process."""
    try:
        
        decoded_data = base64.b64decode(data)

        
        xor_key = "82ca9b43c1b8ef8c".encode()
        xor_decrypted = bytearray()
        for i, byte in enumerate(decoded_data):
            xor_decrypted.append(byte ^ xor_key[(i + 1) % len(xor_key)])

        
        aes_key = "b42e327feb5d923b".encode("utf-8")
        cipher = AES.new(aes_key, AES.MODE_ECB)  
        aes_decrypted = unpad(cipher.decrypt(xor_decrypted), AES.block_size)

        
        decompressed_data = zlib.decompress(aes_decrypted)

        return decompressed_data

    except Exception as e:
        print(f"Decryption error: {e}")
        return None

encrypted_data_b64 = "QfRCJ0A4JIlk/nW13sR5UqBewyWOGm1wlpBFgmelNrecBJfszGCBwE+mjHMLy8f+jEUS/6l+jw2ySI2TKN6CTT5YuNFZdwATB0ncRj2TFUm5id5ePl/G4OXq7PNZebxH3QLA3T2IR0Mmmh2GJ2bZdbkgyaaX8X0J19Us90+s09bWz93ZOASu7qRq+fjuDvbXEZUbQ7K5b/aYsLutDBOtVnvHzv5iS0XDULkUYJo/Ix81vdqmPXew2KP1HUCwD227T0uXNnLU4ycFQ8+VF3U//KRIv3G5V5vmHPc0YhQaYQ9aEA7i65ghbF94iyxdYCyXCc9wTtUSyKC1ostGx0izzPP9ubt+7o43JJCYX3mZwRlPDbAKsvzgGorTu8GKm2p/"  

decrypted_data = decrypt_data(encrypted_data_b64)

if decrypted_data:
    print(f"Decrypted data: {decrypted_data.decode('utf-8')}")
```


对应 Java 版实现（S1uM4i）：

```
import javax.crypto.Cipher;
import javax.crypto.spec.SecretKeySpec;
import java.io.File;
import java.io.FileOutputStream;
import java.nio.charset.StandardCharsets;
import java.util.zip.Inflater;

public class Main {
    public static void main(String[] args) throws Exception {
        byte[] data = java.util.Base64.getDecoder().decode(args[0]);
 for (int i = 0; i < data.length; i++) {
            data[i] = (byte) (data[i] ^ "82ca9b43c1b8ef8c".getBytes()[(i + 1) & 15]);
        }
        byte[] raw = "b42e327feb5d923b".getBytes(StandardCharsets.UTF_8);
        SecretKeySpec skeySpec = new SecretKeySpec(raw, "AES");
        Cipher cipher = Cipher.getInstance("AES/ECB/PKCS5Padding");
        cipher.init(2, skeySpec);
        byte[] decrypted = cipher.doFinal(data);
        byte[] inflater_output = new byte[1];
        Inflater inflater = new Inflater();
        inflater.setInput(decrypted);
        File file = new File(args[1]);
        FileOutputStream fileOutputStream = new FileOutputStream(file);
 while (inflater.inflate(inflater_output) != 0){
             fileOutputStream.write(inflater_output[i]);
        }
        fileOutputStream.write(inflater_output[i]);
        fileOutputStream.close();
    }
}
```


## 批量解密 HTTP 回包

```
import base64
import subprocess
import json
import re

def decrypt2(_data, cnt):
 try:
        _ = subprocess.check_output(['java', 'Main', _data[:-1], f'{cnt}.class'])
 except:
        ...

def decrypt(_data, cnt):
    _ = subprocess.check_output(['java', 'Main', _data[:-1], f'{cnt}.dmp'])
    j = json.load(open(f'{cnt}.dmp', "r"))
    msg = base64.b64decode(j['msg']).decode('utf-8')
 try:
            msg = json.loads(msg)
 for i in msg:
 for k in i.keys():
                    i[k] = base64.b64decode(i[k]).decode('utf-8')
 return msg
 except:
 return msg

f = open("res.txt", "r").read()
a = re.findall(r"([0-9A-Za-z/+=]+?)HTTP/1.1 200 ", f)
x = open("back.txt", "w")
x.write('\n'.join(a))
x.close()

a = open("back.txt", "r").readlines()[1:]

c = 100
for x in range(len(a)):
    c += 1
 print(decrypt2(a[x], c))
```


## e.ps1 关键片段

```
$ne = $MyInvocation.MyCommand.Path
$miner_url = "http://192.168.100.131:8000/xmrig.exe"
$miner_url_backup = "http://192.168.100.131:8000/xmrig.exe"
$miner_size = 6412800 
$miner_name = "sys_update"
$miner_cfg_url = "http://192.168.100.131:8000/config.json"
$miner_cfg_url_backup = "http://192.168.100.131:8000/config.json"
$miner_cfg_size = 3714
$miner_cfg_name = "config.json"

$miner_path = "$env:TMP\sys_update.exe"
$miner_cfg_path = "$env:TMP\config.json"
$payload_path = "$env:TMP\update.ps1"
```


## 矿池配置（config.json 片段）

```
"algo": null,
 "coin": null,
 "url": "auto.skypool.xyz:4444",
 "user": "48edfHu7V9Z84YzzMa6fUueoELZ9ZRXq9VetWzYGzKt52XU5xvqgzYnDK9URnRoJMk1j8nLwEVsaSWJ4fhdUyZijBGUicoD",
 "pass": "x",
```


## 256 流解出的文件列表（节选）

```
b'.'
b'..'
b'.com_ibm_tools_attach'
b'.ses'
b'config.json'
b'cv_debug.log'
b'e.ps1'
b'edge_BITS_2604_1136515722'
b'edge_BITS_3284_1196656674'
b'edge_BITS_3284_337215403'
b'edge_BITS_3620_1149045325'
b'edge_BITS_368_90306922'
b'edge_BITS_4164_1864533882'
b'edge_BITS_4196_1668990188'
b'edge_BITS_4920_589744510'
b'edge_BITS_6232_2030857555'
b'edge_BITS_7652_1314319280'
b'edge_BITS_8144_1018489678'
b'edge_BITS_8144_120006752'
b'edge_BITS_8144_956156741'
b'edge_BITS_8328_1148727345'
b'edge_BITS_8460_1126298277'
b'edge_BITS_8460_1388783925'
b'edge_BITS_8460_1621258461'
b'edge_BITS_8460_1962247277'
b'edge_BITS_8460_6601089'
b'edge_BITS_9580_1421026687'
b'hsperfdata_web'
b'kccsdkbak'
b'sendMyDeviceReport'
b'sqlite-3.32.3.3-f90dc5a1-3ae2-4d5b-a8cb-eaf79c358348-sqlitejdbc.dll'
b'sqlite-3.41.2.2-83b399a0-bd68-4d1e-87f2-31d386fcc2cd-sqlitejdbc.dll'
b'sqlite-3.41.2.2-83b399a0-bd68-4d1e-87f2-31d386fcc2cd-sqlitejdbc.dll.lck'
b'sqlite-3.41.2.2-e8974c67-7a9c-4b5a-96fa-91b39d0f932a-sqlitejdbc.dll'
b'sqlite-3.41.2.2-e8974c67-7a9c-4b5a-96fa-91b39d0f932a-sqlitejdbc.dll.lck'
b'sys_update.exe'
b'tomcat-docbase.8080.1512511079812831623'
b'tomcat-docbase.8080.2272907564054824643'
b'tomcat.8080.1537643384302459463'
b'tomcat.8080.1621374646136287414'
b'tomcat.8080.2080744620786587989'
b'tomcat.8080.4582018531292635697'
b'tomcat.8080.4900681566228011329'
b'tomcat.8080.5815590060809683446'
b'tomcat.8080.7091869943617127699'
b'tomcat.8080.7757443727365353509'
b'tomcat.8080.7834407608489067612'
b'vmware-web'
b'wct2D9.tmp'
b'wct5633.tmp'
b'wct5634.tmp'
b'wct6648.tmp'
b'wct6818.tmp'
b'wct6819.tmp'
b'wct6A0B.tmp'
b'wct85DE.tmp'
b'wct86FD.tmp'
b'wct9328.tmp'
b'wctC1D0.tmp'
b'wctD6A.tmp'
b'wctDA54.tmp'
b'wctDA55.tmp'
b'wctE63D.tmp'
b'wctE891.tmp'
b'wctE8BF.tmp'
b'wctE98B.tmp'
b'wctF526.tmp'
b'wps'
```


## 提交实录（x_s1um4i，9 问版）

```
欢迎来到 Master of DFIR - ☕ , 我们需要帮助你调查以下任务. 并且提交这些任务的正确答案, 我们将会给你 flag🤔
需要输入 Team Token 即可开始 
Team token > icq
(1/9) 受害者主机名是什么? 示例:DESKTOP-J6QZVBD
 请输入你的答案 > DESKTOP-28DGVAU
正确✅!
(2/9) 控制端 ClientId 是多少? 示例:c723d01b-5dc1-2601
请输入你的答案 > a55330f4-83c2-4081
正确✅!
(3/9) 攻击者下载的文件的保存名是什么？ 示例:flag.txt
请输入你的答案 > history
正确✅!
(4/9) tomcat 的用户名和密码是多少? 示例:admin:admin
请输入你的答案 > tomcat:beautiful
正确✅!
(5/9) 攻击者上传的文件名? 示例:flag.txt
请输入你的答案 > help.war
正确✅!
(6/9) 黑客使用 webshell 管理工具是什么? (注意: 全小写) 示例:antsword
请输入你的答案 > behinder
正确✅!
(7/9) 攻击者通过 webshell 上传的恶意文件是什么? 示例:malware.exe
请输入你的答案 > e.ps1
正确✅!
(8/9) 恶意脚本设置的计划任务叫什么? 示例: Miner
请输入你的答案 > Update service for Windows Service
正确✅!
(9/9) 该挖矿程序回连的矿池域名是什么? 示例:www.baidu.com
请输入你的答案 > auto.skypool.xyz
正确✅!
恭喜你完成了所有任务, 这是你的 flag 🚩 -->
```


## 提交实录（or4nge，9 问版，含 flag）



## flag

`flag{28e501e554bf98c7b0bec521e67ad82a}`（or4nge 实录中平台返回）。

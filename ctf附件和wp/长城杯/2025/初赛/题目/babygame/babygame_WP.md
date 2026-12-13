---
赛事: 第十九届全国大学生信息安全竞赛（创新实践能力赛）暨第三届“长城杯”网数智安全大赛（防护赛）
年份: 2025
阶段: 初赛（2025-12-28 线上）
题目: babygame
方向: 逆向工程
来源: luoy.ing（落樱） https://luoy.ing/posts/ciscn-s19-quals-writeup/；cnblogs / Havoc https://www.cnblogs.com/Havoc/articles/19422254；蚁景网安实验室 https://www.yijinglab.com/specialized/20260116083502
抓取时间: 2026-12-13
完整度: 完整
---

# babygame 逆向工程 Writeup

## 题面

> 请找出隐藏的Flag。请注意只有收集了所有的金币，才能验证flag。

## 公开题解

### 来源：luoy.ing（落樱）

> 原文：https://luoy.ing/posts/ciscn-s19-quals-writeup/

## [逆向工程] babygame

看图标得知是 Godot 写的，先用 [GDRE Tools](https://github.com/GDRETools/gdsdecomp) 拆一下 Script：

![Screenshot-20251228165004](https://luoy.ing/assets/CvSBfa0j_1K46NX.webp)

除了这部分之外还有一个大坑：

![Screenshot-20251228165016](https://luoy.ing/assets/3Mb0KBKT_2ef7VT.webp)

然后可以解密出 Flag：

```
from Crypto.Cipher import AES

key = "FanAglFanAglOoO!".replace("A", "B")
ciphertext_hex = "d458af702a680ae4d089ce32fc39945d"
aes = AES.new(key.encode(), AES.MODE_ECB)
ciphertext = bytes.fromhex(ciphertext_hex)
plaintext = aes.decrypt(ciphertext)

print(plaintext)
# b'wOW~youAregrEaT!'
```

### 来源：cnblogs / Havoc

> 原文：https://www.cnblogs.com/Havoc/articles/19422254

## *baby-game*

> 请找出隐藏的Flag。请注意只有收集了所有的金币，才能验证flag。

由图标发现是个`godot`小游戏,用`gdre_tools`解包一下
定位到`flag.gdc`文件
![image](https://img2024.cnblogs.com/blog/3742966/202601/3742966-20260105193122831-2074060418.png)
又在`game_manager.gdc`找到关键逻辑
![image](https://img2024.cnblogs.com/blog/3742966/202601/3742966-20260105195635456-706026705.png)
就是将原始密钥中的`A`替换成`B`
密钥从原始密钥`FanAglFanAglOoO!` → 修改后`FanBglFanBglOoO!`
再对`d458af702a680ae4d089ce32fc39945d`进行一下`AES`解密即可

```
from Crypto.Cipher import AES

key = b"FanBglFanBglOoO!"
cipher_bytes = bytes.fromhex("d458af702a680ae4d089ce32fc39945d")
plain_text = AES.new(key,AES.MODE_ECB).decrypt(cipher_bytes).decode("utf-8")

print(f"flag{{{plain_text}}}")

#flag{wOW~youAregrEaT!}
```

也可以用**赛博厨子**进行`AES`解密
![image](https://img2024.cnblogs.com/blog/3742966/202601/3742966-20260105201731858-1074531911.png)

### 来源：蚁景网安实验室

> 原文：https://www.yijinglab.com/specialized/20260116083502

## 3.2 babygame

一道Godot逆向题，得有专门的工具

![image](https://www.yijinglab.com/guide-img/d9634e2f-3b66-42e7-8279-c0877cdd70e5/42440355-8f53-4c4a-b55f-f45beb2827f6.png)

```
extends CenterContainer​@onready var flagTextEdit: Node = $PanelContainer / VBoxContainer / FlagTextEdit@onready var label2: Node = $PanelContainer / VBoxContainer / Label2​static var key = "FanAglFanAglOoO!"var data = ""​func _on_ready() -> void :    Flag.hide()​func get_key() -> String:    return key​func submit() -> void :    data = flagTextEdit.text​    var aes = AESContext.new()    aes.start(AESContext.MODE_ECB_ENCRYPT, key.to_utf8_buffer())    var encrypted = aes.update(data.to_utf8_buffer())    aes.finish()​    if encrypted.hex_encode() == "d458af702a680ae4d089ce32fc39945d":        label2.show()    else:        label2.hide()​func back() -> void :    get_tree().change_scene_to_file("res://scenes/menu.tscn")
```

可以看到

- 初始key：FanAglFanAglOoO!
- 目标密文hex：d458af702a680ae4d089ce32fc39945d
- **算法** 是 AES ，代码中明确调用了 AESContext.new()
- **模式**是 ECB 代码中使用了 AESContext.MODE\_ECB\_ENCRYPT
- 密钥 FanAglFanAglOoO!

  - 该字符串长度为 16 个字符。
  - 在 UTF-8 编码下，16 个字符等于 16 字节（128位），因此，这是 **AES-128**

照理说直接写个脚本逆向就可以得到flag了，可是一直不对

然后看了题目内容

```
题目内容：请找出隐藏的Flag。请注意只有收集了所有的金币，才能验证flag。
```

意思就是金币，也就是分数得达到一个设定好的数才能验证flag，回去逆向看看那里关于分数的函数

![image](https://www.yijinglab.com/guide-img/d9634e2f-3b66-42e7-8279-c0877cdd70e5/d1d30c7f-1bb4-4505-898e-7b3ab3b85f85.png)

可以看到分数这里的代码是说当分数+1的时候，密钥中的A替换成B

所以正确的密钥应该是

```
FanBglFanBglOoO!
```

所以套上脚本就是

```
from Crypto.Cipher import AESkey = b"FanBglFanBglOoO!"ciphertext = bytes.fromhex("d458af702a680ae4d089ce32fc39945d")cipher = AES.new(key, AES.MODE_ECB)result = cipher.decrypt(ciphertext)print(result)
```

![image](https://www.yijinglab.com/guide-img/d9634e2f-3b66-42e7-8279-c0877cdd70e5/c7253845-9b9d-4df2-8134-5679ec822aae.png)

相关新闻

- [网络安全日报 2021年05月25日](https://www.yijinglab.com/html/news/news.html?newsId=NEWS-3c6-8b22-4776-975c-5f29854f2223 "网络安全日报 2021年05月25日")
- [第196期方班学术研讨厅成功举办](https://www.yijinglab.com/html/news/news.html?newsId=NEWS-c99-c4c6-45c8-b558-9957da4cdf78 "第196期方班学术研讨厅成功举办")
- [木鱼cms系统审计小结](https://www.yijinglab.com/html/news/news.html?newsId=NEWS-187-3b4b-48d5-bc36-a47fc044d3d5 "木鱼cms系统审计小结")
- [网络安全日报 2023年03月23日](https://www.yijinglab.com/html/news/news.html?newsId=NEWS-5c9-134f-44a0-97ec-e986c5ebd2b9 "网络安全日报 2023年03月23日
  ")

大家都在学

[![image](headImg.action?expLogo=4e0cb172-46e3-45ca-8adb-f835d4eb2f69.png)


PHP反序列化漏洞原理与实操](exp-detail.shtml?ec=fe07b530-61be-4ade-8909-72227a5f4c63 "查看课程详情")
[![image](headImg.action?expLogo=1677fde4-a187-48ab-a3ad-0bec5fbb5c56.png)


DoraBox之SSRF及XXE](exp-detail.shtml?ec=ECIDe165-a74c-455b-86af-0c78598efe71 "查看课程详情")
[![image](headImg.action?expLogo=a62fc235-a16f-45e8-8077-2f2ecff78fb6.png)


网安讲堂第三十五期 | 实战！深度解析“校园套贷款”网站](exp-detail.shtml?ec=ECIDc4c8-a945-4c49-a7e5-e0b8f14cdf8c "查看课程详情")

本课程最终解释权归蚁景网安学院

本页面信息仅供参考，请扫码咨询客服了解本课程最新内容和活动

🎈网安学院推荐课程：
[AI安全攻防实战课](https://www.yijinglab.com/activity/ai-security)
[红队攻防特训班](https://www.yijinglab.com/activity/red-team)
[Web安全工程师特训班](https://www.yijinglab.com/activity/web)
[应急响应安全工程师特训班](https://www.yijinglab.com/activity/ire)

 
[CTF-Reverse实战技能特训班](https://www.yijinglab.com/activity/ctf-reverse)
[CTF-WEB实战技能特训班](https://www.yijinglab.com/activity/ctf-web)
[CTF-PWN实战技能特训班](https://www.yijinglab.com/activity/ctf-pwn)
[CTF-MISC实战技能特训班](https://www.yijinglab.com/activity/ctf-misc)
 
[Python网络安全实战班](https://www.yijinglab.com/activity/python)
[SRC漏洞高阶实战课](https://www.yijinglab.com/activity/src)
[HVV大师课](https://www.yijinglab.com/activity/hvv)
[零基础CTF竞赛实战课](https://www.yijinglab.com/activity/ctf-combat)


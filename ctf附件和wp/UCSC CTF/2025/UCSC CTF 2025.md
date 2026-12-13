# UCSC CTF 2025

> 队伍：W\&nTzz\!
> 
> 【members】
> 
> 用户ab254e80\-5
> 
> 用户020260fa\-2
> 
> 用户e5749538\-a
> 
> 

## Reverse

### **easy\_re\-ucsc**

![image\.png](图片和附件/image%206.png)

![image\.png](图片和附件/image%2010.png)

![image\.png](图片和附件/image%204.png)

发现只是对str做变形str直接就给了直接动态调试在if那里下断点直接查看str1的值点a健可以转成字符串flag就出来了

### **EZ\_debug\-ucsc**

![image\.png](图片和附件/image%205.png)

进去定位到main函数提示的很明显rc4直接套脚本带走了

```python
def rc4_decrypt(key, data):
    S = list(range(256))
    j = 0
    for i in range(256):
        j = (j + S[i] + key[i % len(key)]) % 256
        S[i], S[j] = S[j], S[i]
    i = j = 0
    out = []
    for byte in data:
        i = (i + 1) % 256
        j = (j + S[i]) % 256
        S[i], S[j] = S[j], S[i]
        k = S[(S[i] + S[j]) % 256]
        out.append(byte ^ k)
    return bytes(out)
v5 = [
    0x89B83EC0E7A3CF8,
    0x3F0EA83858C85F6A,
    0xAB8A1E39811B5F22,
    0x649F307A6475E9B1
]
v6 = 0xAB7BBD90
encrypted = b''
for q in v5:
    encrypted += q.to_bytes(8, 'little')
encrypted += v6.to_bytes(4, 'little')

# 使用RC4解密
key = b'UCSC'
decrypted = rc4_decrypt(key, encrypted)
print(decrypted.decode('utf-8', errors='ignore'))
```

![image\.png](图片和附件/image%201.png)

套一个flag壳就好

### **simplere\-ucsc**

![image\.png](图片和附件/image%2012.png)

ida打开一眼upx壳手脱或者工具脱都可以但是是魔改的需要改一下特征值

![image\.png](图片和附件/image%202.png)

将CTF全部改为UPX

![image\.png](图片和附件/image%207.png)

![image\.png](图片和附件/image%2013.png)

![image\.png](图片和附件/image%209.png)

ida打开一个base58一个异或提取一下unk\_405080的值

```python
CUSTOM = "wmGbyFp7WeLh2XixZUYsS5cVv1ABRrujdzQ4Kfa6gP8HJN3nTCktqEDo9M"
target_full = bytes([
    0x72, 0x7A, 0x32, 0x48, 0x34, 0x4E, 0x3F, 0x3A, 0x42, 0x33,
    0x47, 0x69, 0x75, 0x63, 0x7C, 0x7D, 0x77, 0x62, 0x65, 0x64,
    0x7B, 0x6F, 0x62, 0x50, 0x73, 0x2B, 0x68, 0x6C, 0x67, 0x47,
    0x69, 0x15, 0x42, 0x75, 0x65, 0x40, 0x76, 0x61, 0x56, 0x41,
    0x11, 0x44, 0x7F, 0x19, 0x65, 0x4C, 0x40, 0x48, 0x65, 0x60,
    0x01, 0x40, 0x50, 0x01, 0x61, 0x6F, 0x69, 0x57
])


def reverse_transpose_xor(buf):
    *"""完整逆向转置异或操作"""*
*    *return bytes([buf[i] ^ (i + 1) for i in range(len(buf))][::-1])


def decode_base58_full(encoded_str):
    *"""完整Base58解码实现"""*
*    *char_map = {c: i for i, c in enumerate(CUSTOM)}
    leading_zeros = 0
    while leading_zeros < len(encoded_str) and encoded_str[leading_zeros] == CUSTOM[0]:
        leading_zeros += 1
    values = [char_map[c] for c in encoded_str[leading_zeros:]]
    max_len = int(len(encoded_str) * 100 / 138) + 1
    num = 0
    for val in values:
        num = num * 58 + val
    decoded = bytearray()
    while num > 0:
        decoded.append(num & 0xFF)
        num >>= 8
    decoded.reverse()
    return bytes([0] * leading_zeros) + decoded
if __name__ == "__main__":
    intermediate_full = reverse_transpose_xor(target_full).decode()
    print(f"[+] 完整中间字符串 ({len(intermediate_full)}字节): {intermediate_full}")
    try:
        flag_bytes = decode_base58_full(intermediate_full)
        print(f"\n=======================")
        print(f"原始字节长度: {len(flag_bytes)}")
        print(f"HEX格式: {flag_bytes.hex()}")
        try:
            print(f"ASCII解码: {flag_bytes.decode('utf-8')}")
        except UnicodeDecodeError:
            print("包含非UTF8字符，完整HEX输出如上")

        print("=======================\n")
    except Exception as e:
        print(f"解码失败: {str(e)}")
```

![image\.png](图片和附件/image%208.png)

得到flag

## Web

### **ezLaravel\-ucsc**

拿到网址后，尝试访问，但是没有权限

尝试访问/public/index\.php，就一个CTF

直接拿到dirsearch扫描

![image\.png](图片和附件/image%2015.png)

扫描之后存在一个flag\.php，直接访问拿到flag

![image\.png](图片和附件/image%203.png)

### header

注：环境下线所以没有截图

打开容器后，访问，然后查看响应头

会看到一个base64编码的flag

解码后即可获得flag

## Misc

### tree\-ucsc

#### part1

```PowerShell
java -jar BlindWatermark.jar decode -c  signwithflag.png output.png
```

得到`1：8f02d3e7`

#### part2

在赛博橱子里一直点魔法棒

![image\.png](图片和附件/image%2011.png)

改成小写得到`2:-ce89-4d6b-830e-`

#### part3

导出http对象，有几个php，其后中一个是密码，一个一个试试出来了

![76117dbbfafd1167894718899a5777a7\.png](图片和附件/76117dbbfafd1167894718899a5777a7.png)

![image\.png](图片和附件/image.png)

试到`thhinkbell`可以打开压缩包

得到`3：5d0cb5695077`

拼接后得到flag

```PowerShell
8f02d3e7-ce89-4d6b-830e-5d0cb5695077
```

### USB\-ucsc

键盘流量，用脚本

```python
#!/usr/bin/env python
# coding:utf-8
import argparse
import os
from tempfile import NamedTemporaryFile

BOOT_KEYBOARD_MAP = {
    0x00: (None, None),                         # Reserved (no event indicated)
    0x01: ('', ''),                             # ErrorRollOver
    0x02: ('', ''),                             # POSTFail
    0x03: ('', ''),                             # ErrorUndefined
    0x04: ('a', 'A'),                           # a
    0x05: ('b', 'B'),                           # b
    0x06: ('c', 'C'),                           # c
    0x07: ('d', 'D'),                           # d
    0x08: ('e', 'E'),                           # e
    0x09: ('f', 'F'),                           # f
    0x0a: ('g', 'G'),                           # g
    0x0b: ('h', 'H'),                           # h
    0x0c: ('i', 'I'),                           # i
    0x0d: ('j', 'J'),                           # j
    0x0e: ('k', 'K'),                           # k
    0x0f: ('l', 'L'),                           # l
    0x10: ('m', 'M'),                           # m
    0x11: ('n', 'N'),                           # n
    0x12: ('o', 'O'),                           # o
    0x13: ('p', 'P'),                           # p
    0x14: ('q', 'Q'),                           # q
    0x15: ('r', 'R'),                           # r
    0x16: ('s', 'S'),                           # s
    0x17: ('t', 'T'),                           # t
    0x18: ('u', 'U'),                           # u
    0x19: ('v', 'V'),                           # v
    0x1a: ('w', 'W'),                           # w
    0x1b: ('x', 'X'),                           # x
    0x1c: ('y', 'Y'),                           # y
    0x1d: ('z', 'Z'),                           # z
    0x1e: ('1', '!'),                           # 1
    0x1f: ('2', '@'),                           # 2
    0x20: ('3', '#'),                           # 3
    0x21: ('4', '$'),                           # 4
    0x22: ('5', '%'),                           # 5
    0x23: ('6', '^'),                           # 6
    0x24: ('7', '&'),                           # 7
    0x25: ('8', '*'),                           # 8
    0x26: ('9', '('),                           # 9
    0x27: ('0', ')'),                           # 0
    0x28: ('\n', '\n'),                         # Return (ENTER)
    0x29: ('[ESC]', '[ESC]'),                   # Escape
    0x2a: ('\b', '\b'),                         # Backspace
    0x2b: ('\t', '\t'),                         # Tab
    0x2c: (' ', ' '),                           # Spacebar
    0x2d: ('-', '_'),                           # -
    0x2e: ('=', '+'),                           # =
    0x2f: ('[', '{'),                           # [
    0x30: (']', '}'),                           # ]
    0x31: ('\\', '|'),                          # \
    0x32: ('', ''),                             # Non-US # and ~
    0x33: (';', ':'),                           # ;
    0x34: ('\'', '"'),                          # '
    0x35: ('`', '~'),                           # `
    0x36: (',', '<'),                           # ,
    0x37: ('.', '>'),                           # .
    0x38: ('/', '?'),                           # /
    0x39: ('[CAPSLOCK]', '[CAPSLOCK]'),         # Caps Lock
    0x3a: ('[F1]', '[F1]'),                     # F1
    0x3b: ('[F2]', '[F2]'),                     # F2
    0x3c: ('[F3]', '[F3]'),                     # F3
    0x3d: ('[F4]', '[F4]'),                     # F4
    0x3e: ('[F5]', '[F5]'),                     # F5
    0x3f: ('[F6]', '[F6]'),                     # F6
    0x40: ('[F7]', '[F7]'),                     # F7
    0x41: ('[F8]', '[F8]'),                     # F8
    0x42: ('[F9]', '[F9]'),                     # F9
    0x43: ('[F10]', '[F10]'),                   # F10
    0x44: ('[F11]', '[F11]'),                   # F11
    0x45: ('[F12]', '[F12]'),                   # F12
    0x46: ('[PRINTSCREEN]', '[PRINTSCREEN]'),   # Print Screen
    0x47: ('[SCROLLLOCK]', '[SCROLLLOCK]'),     # Scroll Lock
    0x48: ('[PAUSE]', '[PAUSE]'),               # Pause
    0x49: ('[INSERT]', '[INSERT]'),             # Insert
    0x4a: ('[HOME]', '[HOME]'),                 # Home
    0x4b: ('[PAGEUP]', '[PAGEUP]'),             # Page Up
    0x4c: ('[DELETE]', '[DELETE]'),             # Delete Forward
    0x4d: ('[END]', '[END]'),                   # End
    0x4e: ('[PAGEDOWN]', '[PAGEDOWN]'),         # Page Down
    0x4f: ('[RIGHTARROW]', '[RIGHTARROW]'),     # Right Arrow
    0x50: ('[LEFTARROW]', '[LEFTARROW]'),       # Left Arrow
    0x51: ('[DOWNARROW]', '[DOWNARROW]'),       # Down Arrow
    0x52: ('[UPARROW]', '[UPARROW]'),           # Up Arrow
    0x53: ('[NUMLOCK]', '[NUMLOCK]'),           # Num Lock
    0x54: ('[KEYPADSLASH]', '/'),               # Keypad /
    0x55: ('[KEYPADASTERISK]', '*'),            # Keypad *
    0x56: ('[KEYPADMINUS]', '-'),               # Keypad -
    0x57: ('[KEYPADPLUS]', '+'),                # Keypad +
    0x58: ('[KEYPADENTER]', '[KEYPADENTER]'),   # Keypad ENTER
    0x59: ('[KEYPAD1]', '1'),                   # Keypad 1 and End
    0x5a: ('[KEYPAD2]', '2'),                   # Keypad 2 and Down Arrow
    0x5b: ('[KEYPAD3]', '3'),                   # Keypad 3 and PageDn
    0x5c: ('[KEYPAD4]', '4'),                   # Keypad 4 and Left Arrow
    0x5d: ('[KEYPAD5]', '5'),                   # Keypad 5
    0x5e: ('[KEYPAD6]', '6'),                   # Keypad 6 and Right Arrow
    0x5f: ('[KEYPAD7]', '7'),                   # Keypad 7 and Home
    0x60: ('[KEYPAD8]', '8'),                   # Keypad 8 and Up Arrow
    0x61: ('[KEYPAD9]', '9'),                   # Keypad 9 and Page Up
    0x62: ('[KEYPAD0]', '0'),                   # Keypad 0 and Insert
    0x63: ('[KEYPADPERIOD]', '.'),              # Keypad . and Delete
    0x64: ('', ''),                             # Non-US \ and |
    0x65: ('', ''),                             # Application
    0x66: ('', ''),                             # Power
    0x67: ('[KEYPADEQUALS]', '='),              # Keypad =
    0x68: ('[F13]', '[F13]'),                   # F13
    0x69: ('[F14]', '[F14]'),                   # F14
    0x6a: ('[F15]', '[F15]'),                   # F15
    0x6b: ('[F16]', '[F16]'),                   # F16
    0x6c: ('[F17]', '[F17]'),                   # F17
    0x6d: ('[F18]', '[F18]'),                   # F18
    0x6e: ('[F19]', '[F19]'),                   # F19
    0x6f: ('[F20]', '[F20]'),                   # F20
    0x70: ('[F21]', '[F21]'),                   # F21
    0x71: ('[F22]', '[F22]'),                   # F22
    0x72: ('[F23]', '[F23]'),                   # F23
    0x73: ('[F24]', '[F24]'),                   # F24
}


def parse_boot_keyboard_report(data: bytearray):
    # 数据解析
    modifiers = data[0]  # 修改键字节
    keys = data[2:8]      # 键码字节

    # 将修改键字节中的位解码为按键修饰符
    ctrl = (modifiers & 0x11) != 0
    shift = (modifiers & 0x22) != 0
    alt = (modifiers & 0x44) != 0
    gui = (modifiers & 0x88) != 0

    # 解析键码字节并将其映射为字符
    characters = []
    for key in keys:
        if key != 0:
            # 键码不为0则查询映射表
            if key in BOOT_KEYBOARD_MAP:
                characters.append(BOOT_KEYBOARD_MAP[key][shift])
            else:
                characters.append(None)
    return (ctrl, shift, alt, gui, characters)


def help_formatter(prog):
    return argparse.HelpFormatter(prog, max_help_position=40)


def main():
    # 解析命令行参数
    parser = argparse.ArgumentParser(
        description='Parse keyboard report data and output as text', formatter_class=help_formatter)
    parser.add_argument('pcapng_file', help='path to the pcapng file')
    args = parser.parse_args()

    # 通过tshark解析pcapng文件，获取键盘数据包
    tmpfile = NamedTemporaryFile(delete=False)
    tmpfile.close()

    command = "tshark -r %s -T fields -e usbhid.data -e usb.capdata > %s" % (
        args.pcapng_file, tmpfile.name)
    os.system(command)

    with open(tmpfile.name, 'r') as f:
        lines = f.readlines()

    os.unlink(tmpfile.name)

    # 解析键盘数据包，获取输入字符
    text = ""
    for line in lines:
        capdata = line.strip().replace(':', '')
        if capdata:
            data = bytearray.fromhex(capdata)
            characters = parse_boot_keyboard_report(data)[-1]
            for character in characters:
                if character:
                    text += character
        else:
            pass

    raw_text = repr(text)
    print(f'Raw output:\n{raw_text}')
    print(f'Text output:\n{text}')


if __name__ == "__main__":
    main()

```

得到

![image\.png](图片和附件/image%2014.png)

将未对应的按键换成字符得到flag

```PowerShell
ebdfea9b-3469-41c7-9070-d7833ecc6102
```

本体完整脚本：

\#\!/usr/bin/env python
\# coding:utf\-8
import argparse
import os
from tempfile import NamedTemporaryFile

BOOT\_KEYBOARD\_MAP = \{
    0x00: \(None, None\),                         \# Reserved \(no event indicated\)
    0x01: \('', ''\),                             \# ErrorRollOver
    0x02: \('', ''\),                             \# POSTFail
    0x03: \('', ''\),                             \# ErrorUndefined
    0x04: \('a', 'A'\),                           \# a
    0x05: \('b', 'B'\),                           \# b
    0x06: \('c', 'C'\),                           \# c
    0x07: \('d', 'D'\),                           \# d
    0x08: \('e', 'E'\),                           \# e
    0x09: \('f', 'F'\),                           \# f
    0x0a: \('g', 'G'\),                           \# g
    0x0b: \('h', 'H'\),                           \# h
    0x0c: \('i', 'I'\),                           \# i
    0x0d: \('j', 'J'\),                           \# j
    0x0e: \('k', 'K'\),                           \# k
    0x0f: \('l', 'L'\),                           \# l
    0x10: \('m', 'M'\),                           \# m
    0x11: \('n', 'N'\),                           \# n
    0x12: \('o', 'O'\),                           \# o
    0x13: \('p', 'P'\),                           \# p
    0x14: \('q', 'Q'\),                           \# q
    0x15: \('r', 'R'\),                           \# r
    0x16: \('s', 'S'\),                           \# s
    0x17: \('t', 'T'\),                           \# t
    0x18: \('u', 'U'\),                           \# u
    0x19: \('v', 'V'\),                           \# v
    0x1a: \('w', 'W'\),                           \# w
    0x1b: \('x', 'X'\),                           \# x
    0x1c: \('y', 'Y'\),                           \# y
    0x1d: \('z', 'Z'\),                           \# z
    0x1e: \('1', '\!'\),                           \# 1
    0x1f: \('2', '@'\),                           \# 2
    0x20: \('3', '\#'\),                           \# 3
    0x21: \('4', '$'\),                           \# 4
    0x22: \('5', '%'\),                           \# 5
    0x23: \('6', '^'\),                           \# 6
    0x24: \('7', '\&'\),                           \# 7
    0x25: \('8', '\*'\),                           \# 8
    0x26: \('9', '\('\),                           \# 9
    0x27: \('0', '\)'\),                           \# 0
    0x28: \('\\n', '\\n'\),                         \# Return \(ENTER\)
    0x29: \('\[ESC\]', '\[ESC\]'\),                   \# Escape
    0x2a: \('\\b', '\\b'\),                         \# Backspace
    0x2b: \('\\t', '\\t'\),                         \# Tab
    0x2c: \(' ', ' '\),                           \# Spacebar
    0x2d: \('\-', '\_'\),                           \# \-
    0x2e: \('=', '\+'\),                           \# =
    0x2f: \('\[', '\{'\),                           \# \[
    0x30: \('\]', '\}'\),                           \# \]
    0x31: \('\\\\', '\|'\),                          \# \\
    0x32: \('', ''\),                             \# Non\-US \# and \~
    0x33: \(';', ':'\),                           \# ;
    0x34: \('\\'', '"'\),                          \# '
    0x35: \('\`', '\~'\),                           \# \`
    0x36: \(',', '\<'\),                           \# ,
    0x37: \('\.', '\>'\),                           \# \.
    0x38: \('/', '?'\),                           \# /
    0x39: \('\[CAPSLOCK\]', '\[CAPSLOCK\]'\),         \# Caps Lock
    0x3a: \('\[F1\]', '\[F1\]'\),                     \# F1
    0x3b: \('\[F2\]', '\[F2\]'\),                     \# F2
    0x3c: \('\[F3\]', '\[F3\]'\),                     \# F3
    0x3d: \('\[F4\]', '\[F4\]'\),                     \# F4
    0x3e: \('\[F5\]', '\[F5\]'\),                     \# F5
    0x3f: \('\[F6\]', '\[F6\]'\),                     \# F6
    0x40: \('\[F7\]', '\[F7\]'\),                     \# F7
    0x41: \('\[F8\]', '\[F8\]'\),                     \# F8
    0x42: \('\[F9\]', '\[F9\]'\),                     \# F9
    0x43: \('\[F10\]', '\[F10\]'\),                   \# F10
    0x44: \('\[F11\]', '\[F11\]'\),                   \# F11
    0x45: \('\[F12\]', '\[F12\]'\),                   \# F12
    0x46: \('\[PRINTSCREEN\]', '\[PRINTSCREEN\]'\),   \# Print Screen
    0x47: \('\[SCROLLLOCK\]', '\[SCROLLLOCK\]'\),     \# Scroll Lock
    0x48: \('\[PAUSE\]', '\[PAUSE\]'\),               \# Pause
    0x49: \('\[INSERT\]', '\[INSERT\]'\),             \# Insert
    0x4a: \('\[HOME\]', '\[HOME\]'\),                 \# Home
    0x4b: \('\[PAGEUP\]', '\[PAGEUP\]'\),             \# Page Up
    0x4c: \('\[DELETE\]', '\[DELETE\]'\),             \# Delete Forward
    0x4d: \('\[END\]', '\[END\]'\),                   \# End
    0x4e: \('\[PAGEDOWN\]', '\[PAGEDOWN\]'\),         \# Page Down
    0x4f: \('\[RIGHTARROW\]', '\[RIGHTARROW\]'\),     \# Right Arrow
    0x50: \('\[LEFTARROW\]', '\[LEFTARROW\]'\),       \# Left Arrow
    0x51: \('\[DOWNARROW\]', '\[DOWNARROW\]'\),       \# Down Arrow
    0x52: \('\[UPARROW\]', '\[UPARROW\]'\),           \# Up Arrow
    0x53: \('\[NUMLOCK\]', '\[NUMLOCK\]'\),           \# Num Lock
    0x54: \('\[KEYPADSLASH\]', '/'\),               \# Keypad /
    0x55: \('\[KEYPADASTERISK\]', '\*'\),            \# Keypad \*
    0x56: \('\[KEYPADMINUS\]', '\-'\),               \# Keypad \-
    0x57: \('\[KEYPADPLUS\]', '\+'\),                \# Keypad \+
    0x58: \('\[KEYPADENTER\]', '\[KEYPADENTER\]'\),   \# Keypad ENTER
    0x59: \('\[KEYPAD1\]', '1'\),                   \# Keypad 1 and End
    0x5a: \('\[KEYPAD2\]', '2'\),                   \# Keypad 2 and Down Arrow
    0x5b: \('\[KEYPAD3\]', '3'\),                   \# Keypad 3 and PageDn
    0x5c: \('\[KEYPAD4\]', '4'\),                   \# Keypad 4 and Left Arrow
    0x5d: \('\[KEYPAD5\]', '5'\),                   \# Keypad 5
    0x5e: \('\[KEYPAD6\]', '6'\),                   \# Keypad 6 and Right Arrow
    0x5f: \('\[KEYPAD7\]', '7'\),                   \# Keypad 7 and Home
    0x60: \('\[KEYPAD8\]', '8'\),                   \# Keypad 8 and Up Arrow
    0x61: \('\[KEYPAD9\]', '9'\),                   \# Keypad 9 and Page Up
    0x62: \('\[KEYPAD0\]', '0'\),                   \# Keypad 0 and Insert
    0x63: \('\[KEYPADPERIOD\]', '\.'\),              \# Keypad \. and Delete
    0x64: \('', ''\),                             \# Non\-US \\ and \|
    0x65: \('', ''\),                             \# Application
    0x66: \('', ''\),                             \# Power
    0x67: \('\[KEYPADEQUALS\]', '='\),              \# Keypad =
    0x68: \('\[F13\]', '\[F13\]'\),                   \# F13
    0x69: \('\[F14\]', '\[F14\]'\),                   \# F14
    0x6a: \('\[F15\]', '\[F15\]'\),                   \# F15
    0x6b: \('\[F16\]', '\[F16\]'\),                   \# F16
    0x6c: \('\[F17\]', '\[F17\]'\),                   \# F17
    0x6d: \('\[F18\]', '\[F18\]'\),                   \# F18
    0x6e: \('\[F19\]', '\[F19\]'\),                   \# F19
    0x6f: \('\[F20\]', '\[F20\]'\),                   \# F20
    0x70: \('\[F21\]', '\[F21\]'\),                   \# F21
    0x71: \('\[F22\]', '\[F22\]'\),                   \# F22
    0x72: \('\[F23\]', '\[F23\]'\),                   \# F23
    0x73: \('\[F24\]', '\[F24\]'\),                   \# F24
\}


def parse\_boot\_keyboard\_report\(data: bytearray\):
    \# 数据解析
    modifiers = data\[0\]  \# 修改键字节
    keys = data\[2:8\]      \# 键码字节

    \# 将修改键字节中的位解码为按键修饰符
    ctrl = \(modifiers \& 0x11\) \!= 0
    shift = \(modifiers \& 0x22\) \!= 0
    alt = \(modifiers \& 0x44\) \!= 0
    gui = \(modifiers \& 0x88\) \!= 0

    \# 解析键码字节并将其映射为字符
    characters = \[\]
    for key in keys:
        if key \!= 0:
            \# 键码不为0则查询映射表
            if key in BOOT\_KEYBOARD\_MAP:
                characters\.append\(BOOT\_KEYBOARD\_MAP\[key\]\[shift\]\)
            else:
                characters\.append\(None\)
    return \(ctrl, shift, alt, gui, characters\)


def help\_formatter\(prog\):
    return argparse\.HelpFormatter\(prog, max\_help\_position=40\)


def main\(\):
    \# 解析命令行参数
    parser = argparse\.ArgumentParser\(
        description='Parse keyboard report data and output as text', formatter\_class=help\_formatter\)
    parser\.add\_argument\('pcapng\_file', help='path to the pcapng file'\)
    args = parser\.parse\_args\(\)

    \# 通过tshark解析pcapng文件，获取键盘数据包
    tmpfile = NamedTemporaryFile\(delete=False\)
    tmpfile\.close\(\)

    command = "tshark \-r %s \-T fields \-e usbhid\.data \-e usb\.capdata \> %s" % \(
        args\.pcapng\_file, tmpfile\.name\)
    os\.system\(command\)

    with open\(tmpfile\.name, 'r'\) as f:
        lines = f\.readlines\(\)

    os\.unlink\(tmpfile\.name\)

    \# 解析键盘数据包，获取输入字符
    text = ""
    for line in lines:
        capdata = line\.strip\(\)\.replace\(':', ''\)
        if capdata:
            data = bytearray\.fromhex\(capdata\)
            characters = parse\_boot\_keyboard\_report\(data\)\[\-1\]
            for character in characters:
                if character:
                    text \+= character
        else:
            pass

    raw\_text = repr\(text\)
    print\(f'Raw output:\\n\{raw\_text\}'\)
    print\(f'Text output:\\n\{text\}'\)


if \_\_name\_\_ == "\_\_main\_\_":
    main\(\)



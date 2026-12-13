# Junior\.Crypt\.2025 CTF

## REVERSE

## Hybrid Encryption\|solved\|rise

![image\.png](图片和附件/image%201.png)

base64\+xor

![image\.png](图片和附件/image.png)

厨子一把梭了套个grodno\{\}

## Dynamic Key   动态密钥\|solved\|rise

```Python
import time

def dynamic_key():
    return ((int(time.time()) % 256) ^ 0xFF) & 0x7F

def encrypt(s, key):
    return bytes([(c + key) ^ (i * 2) for i, c in enumerate(s.encode())])

def check_flag(flag: str) -> bool:
    if not flag.startswith("grodno{") or not flag.endswith("}"):
        return False
    
    middle = flag[7:-1]
    
    key = dynamic_key()
    encrypted = encrypt(middle, key)
    expected = b'\x74\xab\x9a\x62\x95\x6b\x9f\x81\x6b\x87\xbd\x99\x81\xb9\x93\x98\xb5\x80\x8d\xa9\x5b\x4a\xb1\x8e\xac\xa7\x9c\xb9\xa9\xa4\xa8\xb1\x39\xdc\xd7\x26\xd5\xea\xee\xdb\xc8\xc7\xca\xf5\x39\xc8\xc0\xcb'
    
    return encrypted == expected

flag = input("Enter flag: ")
print("Correct!" if check_flag(flag) else "Wrong!")
原算法逆过来即可然后爆破一下密钥
```

```Python
import time

# 给定的加密结果
expected = b'\x74\xab\x9a\x62\x95\x6b\x9f\x81\x6b\x87\xbd\x99\x81\xb9\x93\x98\xb5\x80\x8d\xa9\x5b\x4a\xb1\x8e\xac\xa7\x9c\xb9\xa9\xa4\xa8\xb1\x39\xdc\xd7\x26\xd5\xea\xee\xdb\xc8\xc7\xca\xf5\x39\xc8\xc0\xcb'


def reverse_encryption(encrypted_data):
    results = []

    # 爆破所有可能的key值（0-127）
    for key in range(0, 128):
        decrypted_chars = []
        valid = True

        for i, enc_byte in enumerate(encrypted_data):
            # 反向加密操作: (c + key) ^ (i*2) = enc_byte
            # 所以 c = (enc_byte ^ (i*2)) - key

            # 计算结果
            dec_val = (enc_byte ^ (i * 2)) - key

            # 处理可能的负数结果
            if dec_val < 0:
                dec_val += 256  # 回绕到有效字节范围
                # 如果修正后仍然超出范围，标记为无效
                if dec_val < 0 or dec_val > 255:
                    valid = False
                    break

            # 检查是否在ASCII可打印字符范围
            if not (32 <= dec_val <= 126):
                valid = False
                break

            decrypted_chars.append(chr(dec_val))

        if valid:
            decrypted_str = ''.join(decrypted_chars)
            results.append((key, decrypted_str))

    return results


# 执行逆向操作
possible_flags = reverse_encryption(expected)

# 输出所有可能的候选结果
if possible_flags:
    print("找到可能的flag中间值:")
    for key, flag_part in possible_flags:
        full_flag = f"grodno{{{flag_part}}}"
        print(f"使用key={key}解密得到: {full_flag}")

        # 验证解密结果
        test_enc = bytes([(ord(c) + key) ^ (i * 2) for i, c in enumerate(flag_part)])
        if test_enc == expected:
            print(f"验证成功! flag: {full_flag}")
else:
    print("没有找到有效的解密结果")
```

## Reverse Puzzle \|solved\|rise

![image\.png](图片和附件/image%205.png)

就是把原字符串分成两个字符串序偶为奇数的为s1序偶为偶数的为s2再把s1和s2拼接起来重复上述操作5次

```Python
def reverse_puzzle(s: str, step: int) -> str:
    """逆向puzzle函数，将变换后的字符串还原"""
    current = s
    for _ in range(step):
        n = len(current)
        mid = (n + 1) // 2
        left = current[:mid]
        right = current[mid:]
        # 交叉合并左右两部分
        original = []
        max_len = max(len(left), len(right))
        for i in range(max_len):
            if i < len(left):
                original.append(left[i])
            if i < len(right):
                original.append(right[i])
        current = ''.join(original)
    return current

# 目标字符串
target = '789603251257384214725442633'
# 逆向5次变换
original = reverse_puzzle(target, 5)
# 构造完整flag
flag = f"grodno{{{original}}}"

print(f"找到flag: {flag}")    
```

## Little warm\-up  \|solved\|rise

![image\.png](图片和附件/image%202.png)

简单的c\+\+逆向就是一个数的sha256等于63f907ed0c04f2fe1936c0caca8cafd1105216d91aab062dc8b99539d17e8849

然后再md5一下

![image\.png](图片和附件/image%204.png)

![image\.png](图片和附件/image%203.png)

套个grodno\{cea48deb49d8e4dcaee47d1ee710c9ac\}

## Compiled Python\|solved\|rise

python解包得到源代码

```Python
from hashlib import sha256
password = 'th1s_1s_n0t_th3_p4ssw0rd_I_sw3ar'
enteredPassword = input('Enter password: ')
flag = 'grodno{' + sha256(enteredPassword.encode()).hexdigest()[:32] + '}'
if len(enteredPassword) == len(password) and enteredPassword == password:
    print('You are right!')
print(flag)
```

就是一个简单的sha256

```Python
from hashlib import sha256

password = 'th1s_1s_n0t_th3_p4ssw0rd_I_sw3ar'
hash_object = sha256(password.encode())
hex_dig = hash_object.hexdigest()
short_dig = hex_dig[:32]  # 取前32个字符
flag = 'grodno{' + short_dig + '}'
print(flag)
```

秒了

## Turing Award\|solved\|rise

![image\.png](图片和附件/image%206.png)

简而言之就是爆破我是一个一个试的

```Python
enc = [0x6e, 0x49, 0x60, 0x9, 0x78, 0x75, 0x1, 0x3f, 0x58, 0x68, 0x4f]
key = b"MYSECRETKEY"
for i in range(11):
    print(enc[i]^key[i],end = ' ')
s1 = 'Barbara'
s2 = 'Frances'
s3 = 'Shafi'
print(ord('B')^ord('a'))
print(ord('r')^ord('b'))
print(ord('A')^ord('r'))
print(ord('a')^ord('-'))
print(ord('S')^ord('h'))
print(ord('a')^ord('F'))
print(ord('i')^ord('-'))
print(ord('F')^ord('-'))
print(ord('r')^ord('a'))
print(ord('N')^ord('c'))
print(ord('E')^ord('S'))
```

BarbAra\-ShaFi\-\-FraNcES


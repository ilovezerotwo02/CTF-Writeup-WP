"""ISCTF 2026 Reverse - 深渊剑主
用法: python solve.py <ISCTF-Boss-win32-x64(1).zip>
从 Electron 的 app.asar 中取出 flag 密文与密钥，静态还原通关凭证。
"""
import sys, zipfile, struct, json, re, base64, os

src = sys.argv[1] if len(sys.argv) > 1 else "ISCTF-Boss-win32-x64(1).zip"
z = zipfile.ZipFile(src)
name = next(n for n in z.namelist() if n.endswith("resources/app.asar"))
asar = z.read(name)

# asar 格式: [uint32 4][uint32 pickle_size][uint32 json_len][json][padding]，随后是拼接的文件
pickle_size = struct.unpack_from("<I", asar, 4)[0]
json_len = struct.unpack_from("<I", asar, 8)[0]
raw = asar[16:16 + json_len]
header = json.loads(raw[:raw.rfind(b"}") + 1].decode("utf-8"))
base = 8 + pickle_size

def find(node, target):
    for k, v in node.get("files", {}).items():
        if k == target:
            return v
    raise KeyError(target)

ent = find(header, "index.html")
html = asar[base + int(ent["offset"]): base + int(ent["offset"]) + int(ent["size"])].decode("utf-8")
js = re.search(r"<script>(.*?)</script>", html, re.S).group(1)

# fe(e): atob(e) 每字节与 S 循环异或；de() 里 n.flagText.textContent = fe(y)
blob = re.search(r'\by="([A-Za-z0-9+/=]+)"', js).group(1)
key = re.search(r'\bS="([^"]+)"', js).group(1)
cipher = base64.b64decode(blob)
flag = bytes(c ^ ord(key[i % len(key)]) for i, c in enumerate(cipher)).decode()
assert flag.startswith("ISCTF{") and flag.endswith("}")
print("cipher =", blob)
print("key    =", key)
print("FLAG   =", flag)

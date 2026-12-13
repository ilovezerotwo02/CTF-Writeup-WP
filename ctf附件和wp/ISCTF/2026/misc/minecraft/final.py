import sys, base64, re, json
sys.stdout.reconfigure(encoding="utf-8", errors="replace")
B = r"D:\桌面\笔记\src\isctf\misc\minecraft"

# --- Part 1: 从 commands.json 精确取 tellraw 的 text 字段（避开 JSON 转义反斜杠）
cmds = json.load(open(B + r"\commands.json", encoding="utf-8"))
p1 = None
for c in cmds:
    if "ISCTF{" in c["cmd"] and "tellraw" in c["cmd"]:
        # 取 cmd 里 tellraw 之后第一个 text 值
        p1 = re.search(r'text:"([^"]*ISCTF\{[^"]*)"', c["cmd"]).group(1)
        print("[P1] source:", c["file"], c["chunk"])
print("[P1]", repr(p1), "len", len(p1))

# --- Part 2
b32 = "KBQXE5BAGI5CA33OGVPU63S7IMYG24DMMV2GS3TH"
p2raw = base64.b32decode(b32)
p2 = p2raw.decode().split(": ", 1)[1]
print("[P2]", b32, "->", p2raw, "->", repr(p2), "len", len(p2))
print("[P2] b32 roundtrip:", base64.b32encode(p2raw).decode() == b32)

# --- Part 3
s = open(B + r"\end_poem.txt", encoding="utf-8", errors="replace").read()
codes = "".join(m.group(1) for m in re.finditer("\u00a7(.)", s))
p3 = bytes.fromhex(codes).decode()
print("[P3]", codes, "->", repr(p3), "len", len(p3))

flag = p1 + p2 + "_" + p3
print("\n=== FLAG ===")
print(flag)
print("len =", len(flag))
print("inner =", repr(flag[6:-1]))

# 语义核对
print("\n--- 拼接点语义 ---")
print("P1 尾部 + P2 头部:", repr(p1[-3:]), "+", repr(p2[:3]), "->", p1[-3:] + p2[:3], "(Congratulations 的 leet 拼写，无缝)")
print("P2 尾部 + P3 头部:", repr(p2[-4:]), "+", repr(p3[:4]), "-> 是两个独立单词，需要分隔符 `_`")
open(B + r"\flag.txt", "w", encoding="utf-8").write(flag + "\n")
print("\nwritten:", B + r"\flag.txt")

import sys, base64, re
sys.stdout.reconfigure(encoding="utf-8", errors="replace")
OUT = open(r"D:\桌面\笔记\src\isctf\misc\minecraft\final2.txt", "w", encoding="utf-8")
def P(*a):
    s = " ".join(str(x) for x in a); print(s); OUT.write(s + "\n"); OUT.flush()

# ---- Part 1：命令方块原文（存档 region r.-1.-1.mca chunk[25,31]）----
p1_cmd = ('execute as @a[x=-109,dx=38,y=62,dy=15,z=-19,dz=38] at @s '
          'if block -8 61 -10 minecraft:gold_block if block ~ ~-1 ~ minecraft:emerald_block '
          'run tellraw @s [{text:"Part 1  ",color:"gray"},{text:"ISCTF{ConGratu1ati",color:"gold",bold:1b}]')
m = re.search(r'text:"(ISCTF\{[^"]*)"', p1_cmd)
P1 = m.group(1)
P("P1  =", repr(P1), "len", len(P1))

# ---- Part 2：dystopia.ogg 613.7Hz 摩斯 -> base32 ----
MORSE = "KBQXE5BAGI5CA33OGVPU63S7IMYG24DMMV2GS3TH"
raw2 = base64.b32decode(MORSE)
P("P2 base32 =", MORSE, "len", len(MORSE))
P("P2 bytes  =", raw2.hex())
P("P2 text   =", repr(raw2.decode()))
P2 = raw2.decode().split("Part 2: ", 1)[1]
P("P2 payload=", repr(P2), "len", len(P2))

# ---- Part 3：end.txt 的 18 个 § 颜色码 -> hex ----
codes = "5 9 6 f 7 5 7 2 5 f 4 f 7 7 6 e 7 d".split()
P3 = bytes.fromhex("".join(codes)).decode()
P("P3 codes  =", codes)
P("P3 hex    =", "".join(codes))
P("P3 text   =", repr(P3), "len", len(P3))

P("")
P("=== 候选 A：三段直接拼接（零添加字符） ===")
A = P1 + P2 + P3
P("A =", A, "len", len(A))
P("")
P("=== 候选 B：C0mpleting 与 Your 之间补一个 _ ===")
B = P1 + P2 + "_" + P3
P("B =", B, "len", len(B))
P("")
P("边界核对：P1 尾 3 字符 =", repr(P1[-3:]), " P2 头 3 字符 =", repr(P2[:3]),
  " -> 相连 =", repr(P1[-3:] + P2[:3]))
P("边界核对：P2 尾 8 字符 =", repr(P2[-8:]), " P3 头 8 字符 =", repr(P3[:8]),
  " -> 相连 =", repr(P2[-8:] + P3[:8]))
OUT.close()

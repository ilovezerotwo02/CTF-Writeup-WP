"""ISCTF 2026 Reverse - 小蓝鲨的通行证
用法: python solve.py <path-to-小蓝鲨的通行证.apk>
从 APK 中读取 x86_64/libticket.so，复现 2.4.1 的密钥流/VM，反解出通行证。
"""
import sys, io, zipfile, struct

apk = sys.argv[1] if len(sys.argv) > 1 else "小蓝鲨的通行证.zip"
if apk.lower().endswith(".zip"):          # 也接受题目分发的原始压缩包
    outer = zipfile.ZipFile(apk)
    inner = next(n for n in outer.namelist() if n.lower().endswith(".apk"))
    apk_bytes = outer.read(inner)
else:
    apk_bytes = open(apk, "rb").read()
so = zipfile.ZipFile(io.BytesIO(apk_bytes)).read("lib/x86_64/libticket.so")

# --- Java 层常量 (jadx: SeedSource / UiTheme / PaletteIndex / CompatShim / EchoSalt) ---
seed = struct.pack("<I", -12951775 & 0xffffffff) + struct.pack("<I", 186106078) + b"echo2.41"
salt = struct.pack("<II", 291273235, 961244674)

# --- 复现 0x2550 的密钥流 ---
KS = bytearray(0xba0)
k = 0x6b
for n in range(0x5d0):
    rax, ecx = 1 + 2 * n, 3 + 6 * n
    i = rax - 1
    KS[i] = (seed[(ecx - 3) & 14] + salt[(rax - 1) & 6] + k - 0x11) & 0xff
    if rax != 0xb9f:
        KS[i + 1] = (seed[ecx & 15] + salt[rax & 7] + k) & 0xff
    k = (k + 0x22) & 0xff

# --- 还原 VM 字节码 ---
enc = so[0x620:0x620 + 0xb80]
code = bytearray(0xba0)
for i in range(0xb80):
    code[i] = enc[i] ^ KS[i]
extra = struct.pack("<QQQ", 0x4ac59a51836f640e, 0x407b308504125cda,
                    0x5ad5de629063771e) + bytes([0xe1, 0x6c, 0x24, 0x15, 0x96, 0x40, 0x8b])
for j in range(31):
    code[0xb80 + j] = KS[0xb80 + j] ^ extra[j]

perm = list(so[0x5d0:0x5f0])
target = so[0x600:0x620]
const8 = so[0x5f0:0x5f8]


def rol32(v, n):
    n &= 31
    return ((v << n) | (v >> (32 - n))) & 0xffffffff if n else v


def ror32(v, n):
    n &= 31
    return ((v >> n) | (v << (32 - n))) & 0xffffffff if n else v


def run(x32):
    """x32 = 置换后的 32 字节 payload; 返回 VM 结束时的 RAM[0:32]"""
    ram = bytearray(128)
    ram[0:32] = x32
    ram[0x40:0x48] = const8
    ram[0x50:0x58] = salt
    reg = [0] * 8
    pc, steps = 0, 0
    while True:
        steps += 1
        if steps > 100000:
            raise RuntimeError("VM runaway")
        op, a, b = code[pc], code[pc + 1], code[pc + 2]
        imm = struct.unpack_from("<I", code, pc + 3)[0]
        nxt = pc + 7
        if op == 1:
            reg[a & 7] = imm
        elif op == 2:
            reg[a & 7] = struct.unpack_from("<I", ram, b & 0x7f)[0]
        elif op == 3:
            struct.pack_into("<I", ram, a & 0x7f, reg[b & 7] & 0xffffffff)
        elif op == 4:
            reg[a & 7] = reg[b & 7]
        elif op == 5:
            reg[a & 7] = (reg[a & 7] + reg[b & 7]) & 0xffffffff
        elif op == 6:
            reg[a & 7] ^= reg[b & 7]
        elif op == 7:
            reg[a & 7] = rol32(reg[a & 7], b)
        elif op == 8:
            reg[a & 7] = ror32(reg[a & 7], b)
        elif op == 9:
            nxt = imm
        elif op == 10:
            if reg[a & 7] != 0:
                nxt = imm
        elif op == 11:
            break
        elif op == 12:
            reg[a & 7] = rol32(reg[a & 7], b) ^ 0x5a5a5a5a
        else:
            raise RuntimeError("bad opcode %d at 0x%x" % (op, pc))
        pc = nxt
    return bytes(ram[0:32]), steps


to_bits = lambda b: int.from_bytes(b, "little")
from_bits = lambda v: v.to_bytes(32, "little")

c = to_bits(run(bytes(32))[0])
cols = []
for j in range(256):
    x = bytearray(32)
    x[j // 8] |= 1 << (j % 8)
    cols.append(to_bits(run(bytes(x))[0]) ^ c)

rhs = to_bits(target) ^ c
rows = []
for i in range(256):
    mask = 0
    for j in range(256):
        if (cols[j] >> i) & 1:
            mask |= 1 << j
    rows.append([mask, (rhs >> i) & 1])

pivots = {}
for r in range(256):
    m, bb = rows[r]
    for p, (pm, pb) in pivots.items():
        if (m >> p) & 1:
            m ^= pm
            bb ^= pb
    rows[r] = [m, bb]
    if m:
        p = (m & -m).bit_length() - 1
        pivots[p] = (m, bb)

x = 0
for p in sorted(pivots):
    m, bb = pivots[p]
    v = bb
    for q in range(p + 1, 256):
        if (m >> q) & 1 and (x >> q) & 1:
            v ^= 1
    if v:
        x |= 1 << p
sol = from_bits(x)

out, steps = run(sol)
assert out == target, "verification failed"
payload = bytearray(32)
for i, p in enumerate(perm):
    payload[p] = sol[i]
flag = b"ISCTF{" + payload + b"}"
print("seed    =", seed.hex())
print("salt    =", salt.hex())
print("VM steps=", steps, " final RAM =", out.hex())
print("FLAG    =", flag.decode())

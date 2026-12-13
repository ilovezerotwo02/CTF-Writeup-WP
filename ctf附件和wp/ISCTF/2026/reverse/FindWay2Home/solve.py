"""ISCTF 2026 Reverse - FindWay2Home
用法: python solve.py <FindWay2Home-attachment.zip>
流程: 解密 EXRGSS 容器 -> 解出 RGSS 脚本 -> 还原迷宫 -> 由路径解密 CIPHER 得到 flag。
"""
import sys, io, zipfile, struct, zlib, re, collections
from Crypto.Cipher import AES

src = sys.argv[1] if len(sys.argv) > 1 else "FindWay2Home-attachment.zip"
z = zipfile.ZipFile(src)
def get(name):
    for n in z.namelist():
        if n.replace("\\", "/").endswith(name):
            return z.read(n)
    raise KeyError(name)

dll = get("RGSS103J.dll")
arc = get("Game.exrgss")
exlayer = get("exlayer.dll")

# ---- 1. EXRGSS 容器: 32 字节头 + AES-256-CBC 密文 ----
key = dll[0xa080:0xa0a0]                  # BCryptGenerateSymmetricKey 使用的硬编码密钥
iv = arc[16:32]                           # 头部后 16 字节为 IV
plain_len, cipher_len = struct.unpack_from("<II", arc, 8)
ct = arc[32:32+cipher_len]
dec = AES.new(key, AES.MODE_CBC, iv).decrypt(ct)
assert dec[-1] == (cipher_len - plain_len)   # PKCS#7
plain = dec[:plain_len]

# 载荷格式: u32 条目数, 然后 (u16 名字长, 名字, u32 长度, 数据) * n
n = struct.unpack_from("<I", plain, 0)[0]
off, files = 4, {}
for _ in range(n):
    ln = struct.unpack_from("<H", plain, off)[0]; off += 2
    name = plain[off:off+ln].decode("latin1"); off += ln
    size = struct.unpack_from("<I", plain, off)[0]; off += 4
    files[name] = plain[off:off+size]; off += size
assert off == len(plain)
print("EXRGSS entries:", n, "(包括 Scripts.rxdata)")

# ---- 2. RPG Maker XP 的 Scripts.rxdata 里脚本源码是 zlib 流 ----
scripts = files["Data\\Scripts.rxdata"]
sources = b""
for m in re.finditer(rb"\x78[\x9c\xda\x01\x5e]", scripts):
    try:
        sources += zlib.decompressobj().decompress(scripts[m.start():]) + b"\n"
    except zlib.error:
        pass
lit = re.search(rb'CIPHER\s*=\s*"((?:\\x[0-9a-fA-F]{2})+)', sources).group(1)
CIPHER = bytes(int(x, 16) for x in re.findall(rb"\\x([0-9a-fA-F]{2})", lit))
print("CIPHER:", CIPHER.hex(), "len", len(CIPHER))

# ---- 3. 还原 exlayer.dll 的 20x15 迷宫 ----
# 300 个 case 函数由 .rdata:0x8060 的跳转表索引 (index = a + 20*b)，
# 每个用不透明谓词决定是「墙」(置 seal=1) 还是「通路」(置 result=0)。
# 下表是逐格模拟 300 个 case 得到的地图，'#' = 墙, '.' = 通路。
GRID = [
    ".........#.........#",
    ".#######.#.#######.#",
    ".......#.#...#.#.#.#",
    ".#####.#.###.#.#.#.#",
    ".#...#.....#.#.#...#",
    "##.#.#.#####.#.#####",
    "...#.#.#.....#.....#",
    ".#####.#.#####.#####",
    "...#.....#.....##..#",
    "##.#######.#####.#.#",
    ".#.......#.......#.#",
    ".#######.#.#.#####.#",
    ".......#.#.....#...#",
    ".#####.#.#######.#.#",
    ".................#.#",
]
W, H = 20, 15
START = 16 + 20*2        # a=16,b=2  <=> map (3,12)，System.rxdata 的初始位置
HOME  = 18 + 20*6        # a=18,b=6  <=> map (1,8)，HOME 格会把 success 置 1
SWITCH = {51: 1, 202: 2}      # 踩到这两个 case 会改写跳转表
DOOR   = {144: 1, 176: 2}     # 对应的两个门，未开时为墙

def passable(i, mask):
    need = DOOR.get(i, 0)
    if need:
        return bool(mask & need)
    return GRID[i // W][i % W] == "."

def neighbors(i):
    a, b = i % W, i // W
    for da, db in ((1,0),(-1,0),(0,1),(0,-1)):
        na, nb = a+da, b+db
        if 0 <= na < W and 0 <= nb < H:
            yield na + W*nb

# BFS: 状态 = (格子, 已开门口罩)
q = collections.deque([(START, 0)])
prev = {(START, 0): None}
end = None
while q:
    cur, mask = q.popleft()
    if cur == HOME:
        end = (cur, mask); break
    for nb in neighbors(cur):
        if not passable(nb, mask): continue
        nm = mask | SWITCH.get(nb, 0)
        if (nb, nm) not in prev:
            prev[(nb, nm)] = (cur, mask)
            q.append((nb, nm))
assert end, "没有通往 HOME 的路径"
cells, s = [], end
while s is not None:
    cells.append(s[0]); s = prev[s]
cells.reverse()
# 内部坐标 (a,b) = (19-map_x, 14-map_y)，还原成脚本记录的路径坐标
path = [(19 - (c % W), 14 - (c // W)) for c in cells]
print("迷宫路径长度:", len(path))

# ---- 4. 照抄 Scene_Maze / MazeBridge.decrypt ----
out = bytearray()
for i, c in enumerate(CIPHER):
    px, py = path[i % len(path)]
    k = (px*13 + py*17 + i*9 + 23) & 0xFF
    out.append(c ^ k)
flag = out.decode("latin1")
assert flag.startswith("ISCTF{") and flag.endswith("}") and len(flag) == 40
print("FLAG =", flag)

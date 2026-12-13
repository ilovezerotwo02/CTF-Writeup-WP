import sys, os
sys.stdout.reconfigure(encoding="utf-8", errors="replace")
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import nbt, scan_region

ROOT = os.path.dirname(os.path.abspath(__file__))
REG = os.path.join(ROOT, "saves", "ISCTF", "dimensions", "minecraft",
                   "overworld", "region", "r.-1.-1.mca")


def find(n, out):
    if isinstance(n, dict):
        if str(n.get("id", "")).endswith("command_block"):
            out.append(n)
        for v in n.values():
            find(v, out)
    elif isinstance(n, list):
        for v in n:
            find(v, out)


for cx, cz, raw in scan_region.chunks(REG):
    if (cx, cz) != (25, 31):
        continue
    d = scan_region.nbt_reader_from_raw(raw)
    boxes = []
    find(d, boxes)
    for b in boxes:
        cmd = b.get("Command", "")
        if "ISCTF" not in cmd:
            continue
        print("pos:", b.get("x"), b.get("y"), b.get("z"))
        print("Command len:", len(cmd))
        print("FULL:", repr(cmd))
        print("tail 20 chars:", repr(cmd[-20:]))
        print("starts ok:", cmd.startswith("execute as @a["))
        print("ends ok:", cmd.endswith('bold:1b}]'))
        # 逐字符确认 flag 段之后到结尾没有任何其他内容
        i = cmd.find("ISCTF{")
        j = cmd.find('"', i)
        print("flag span:", i, j, "->", repr(cmd[i:j]))
        print("after flag:", repr(cmd[j:]))

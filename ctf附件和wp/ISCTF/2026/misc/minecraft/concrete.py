import sys, os, json
sys.stdout.reconfigure(encoding="utf-8", errors="replace")
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import nbt, scan_region

ROOT = os.path.dirname(os.path.abspath(__file__))
REG = os.path.join(ROOT, "saves", "ISCTF", "dimensions", "minecraft", "overworld", "region")

WANT = {
    "minecraft:light_gray_concrete", "minecraft:gray_concrete",
    "minecraft:white_concrete", "minecraft:black_concrete",
    "minecraft:sea_lantern", "minecraft:end_stone_bricks",
    "minecraft:waxed_copper_block", "minecraft:raw_iron_block",
    "minecraft:redstone_block", "minecraft:gold_block",
    "minecraft:emerald_block", "minecraft:netherite_block",
    "minecraft:diamond_block", "minecraft:iron_block",
    "minecraft:coal_block", "minecraft:crying_obsidian",
}

found = {}
for f in sorted(os.listdir(REG)):
    if not f.endswith(".mca"):
        continue
    p = os.path.join(REG, f)
    for cx, cz, raw in scan_region.chunks(p):
        root = scan_region.nbt_reader_from_raw(raw)
        if not isinstance(root, dict):
            continue
        for sec in (root.get("sections") or []):
            if not isinstance(sec, dict):
                continue
            bs = sec.get("block_states")
            if not bs:
                continue
            pal = bs.get("palette") or []
            names = []
            for p2 in pal:
                if isinstance(p2, str):
                    names.append(p2)
                elif isinstance(p2, dict):
                    names.append(p2.get("id") or p2.get("") or "?")
                else:
                    names.append("?")
            idxs = [i for i, n in enumerate(names) if n in WANT]
            if not idxs:
                continue
            data = bs.get("data")
            if not data:
                # single-block palette
                y0 = sec.get("Y", 0)
                for i in idxs:
                    for y in range(16):
                        found.setdefault(names[i], []).append((cx * 16, y0 * 16 + y, cz * 16))
                continue
            bits = max(4, (len(names) - 1).bit_length())
            per = 64 // bits
            y0 = sec.get("Y", 0)
            for pos in range(4096):
                li = pos // per
                if li >= len(data):
                    break
                sh = (pos % per) * bits
                v = (data[li] >> sh) & ((1 << bits) - 1)
                if v >= len(names):
                    continue
                nm = names[v]
                if nm in WANT:
                    x = cx * 16 + (pos & 15)
                    z = cz * 16 + ((pos >> 4) & 15)
                    y = y0 * 16 + (pos >> 8)
                    found.setdefault(nm, []).append((x, y, z))

print("=== counts ===")
for k in sorted(found, key=lambda k: -len(found[k])):
    v = found[k]
    xs = [a for a, b, c in v]; ys = [b for a, b, c in v]; zs = [c for a, b, c in v]
    print("%-40s n=%5d  x[%d..%d] y[%d..%d] z[%d..%d]" % (k, len(v), min(xs), max(xs), min(ys), max(ys), min(zs), max(zs)))

with open(os.path.join(ROOT, "concrete_pos.txt"), "w", encoding="utf-8") as fh:
    for k in sorted(found):
        fh.write("=== %s  n=%d\n" % (k, len(found[k])))
        for p3 in sorted(found[k]):
            fh.write("  %s\n" % (p3,))
print("wrote concrete_pos.txt")

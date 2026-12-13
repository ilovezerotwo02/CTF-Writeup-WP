import sys, base64, binascii, re
sys.stdout.reconfigure(encoding="utf-8", errors="replace")

CORE = "KBQXE5BAGI5CA33OGVPU63S7IMYG24DMMV2GS3TH"

def trydec(s, name):
    s2 = s.upper()
    pad = (-len(s2)) % 8
    for p in ("", "=" * pad):
        try:
            b = base64.b32decode(s2 + p)
            print("  %-22s len=%2d pad=%d -> %r" % (name, len(s2), pad, b))
            return
        except Exception as e:
            pass
    print("  %-22s len=%2d FAIL" % (name, len(s2)))

print("=== 1. 摩斯原文的各种边界（首尾 E/H 伪影是否属于真实数据）===")
trydec(CORE, "core 40")
trydec("E" + CORE, "E+core")
trydec(CORE + "H", "core+H")
trydec("E" + CORE + "H", "E+core+H")
trydec("E" + CORE + "H" + "H", "E+core+HH")
trydec("E" + "E" + CORE + "H", "EE+core+H")
print()
print("=== 2. 若 42 字符成立，多出的字节是什么 ===")
for s in ("E" + CORE + "H", "EE" + CORE + "H", "E" + CORE + "HH"):
    s2 = s.upper(); pad = (-len(s2)) % 8
    try:
        b = base64.b32decode(s2 + "=" * pad)
        print("  %-45s -> %r" % (s, b))
    except Exception as e:
        print("  %-45s !! %s" % (s, e))
print()
print("=== 3. 若把 744 个 ham 音段当比特（严格交替则无信息，验证一下）===")
print("  ham 段序列已证 744 段中 0 处同音连续 => 比特流恒为 0101...，信息量 0")
print()
print("=== 4. 三段的所有合法拼接（含 P2 明文前缀计入 / 不计入）===")
P1 = "ISCTF{ConGratu1ati"
P2 = "on5_On_C0mpleting"
P3 = "Your_Own}"
print("  P1 =", P1, len(P1))
print("  P2 =", P2, len(P2))
print("  P3 =", P3, len(P3))
for sep in ("", "_"):
    for left in ("", "Part 2: "):
        cand = P1 + left + P2 + sep + P3
        print("  left=%-10r sep=%-3r -> %s  (len %d)" % (left, sep, cand, len(cand)))
print()
print("=== 5. 若 P2 明文整体（含 'Part 2: '）视为一段 ===")
full2 = "Part 2: on5_On_C0mpleting"
for sep in ("", "_", " "):
    print("   ", P1 + full2 + sep + P3)

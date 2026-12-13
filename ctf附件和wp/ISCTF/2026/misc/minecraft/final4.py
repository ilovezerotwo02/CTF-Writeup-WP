import sys
sys.stdout.reconfigure(encoding="utf-8", errors="replace")
P1 = "ISCTF{ConGratu1ati"
P2 = "on5_On_C0mpleting"
P3 = "Your_Own}"
A = P1 + P2 + P3
B = P1 + P2 + "_" + P3
print("P1      %r len=%d" % (P1, len(P1)))
print("P2      %r len=%d" % (P2, len(P2)))
print("P3      %r len=%d" % (P3, len(P3)))
print()
print("A (pure concat, 0 inserted chars) len=%d" % len(A))
print("   %s" % A)
print("B (one '_' inserted)              len=%d  <-- user rejected" % len(B))
print("   %s" % B)
print()
print("A char-by-char:")
for i, c in enumerate(A):
    print("   [%2d] U+%04X %s" % (i, ord(c), c))
print()
print("A brace balance: {=%d }=%d" % (A.count("{"), A.count("}")))
print("A ascii-only:", all(ord(c) < 128 for c in A))
print()
# de-leet reading
tbl = str.maketrans("105", "los")
print("A de-leet -> %s" % A.translate(tbl))
open(r"D:\桌面\笔记\src\isctf\misc\minecraft\flag.txt", "w", encoding="utf-8").write(A + "\n")
print("\nflag.txt written with A")

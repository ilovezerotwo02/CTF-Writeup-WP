import sys, itertools
sys.stdout.reconfigure(encoding="utf-8", errors="replace")

OUT = open(r"D:\桌面\笔记\src\isctf\misc\minecraft\variants.txt", "w", encoding="utf-8")
def P(*a):
    s = " ".join(str(x) for x in a); print(s); OUT.write(s + "\n")

P1 = "ISCTF{ConGratu1ati"          # 18, from command block (byte-verified)
P2 = "on5_On_C0mpleting"           # 17, from dystopia morse -> base32 (byte-verified)
P3 = "Your_Own}"                   # 9,  from end.txt section signs hex (byte-verified)
P2FULL = "Part 2: on5_On_C0mpleting"

P("VERIFIED SEGMENTS")
P("  P1 = %r  (len %d)" % (P1, len(P1)))
P("  P2 = %r  (len %d)" % (P2, len(P2)))
P("  P3 = %r  (len %d)" % (P3, len(P3)))
P("  P2 full base32 plaintext = %r  (len %d)" % (P2FULL, len(P2FULL)))
P("")
P("JOIN BOUNDARIES")
P("  P1[-3:] = %r  + P2[:3] = %r  -> %r  (== 'ations' leet -> Congratulations)" % (P1[-3:], P2[:3], P1[-3:]+P2[:3]))
P("  P2[-9:] = %r  + P3[:4] = %r  -> %r" % (P2[-9:], P3[:4], P2[-9:]+P3[:4]))
P("")

cands = []
def add(tag, s):
    cands.append((tag, s))

add("A  no separator at 2nd boundary", P1 + P2 + P3)
add("B  underscore at 2nd boundary (REJECTED by user)", P1 + P2 + "_" + P3)
add("C  On -> 0n", P1 + "on5_0n_C0mpleting" + "_" + P3)
add("D  Own -> 0wn", P1 + P2 + "_Your_0wn}")
add("E  C+D", P1 + "on5_0n_C0mpleting" + "_Your_0wn}")
add("F  C+D no 2nd underscore", P1 + "on5_0n_C0mpletingYour_0wn}")
add("G  de-leet 1->l 0->o 5->s (full english)", "ISCTF{Congratulations_On_Completing_Your_Own}")
add("H  lowercase", (P1 + P2 + "_" + P3).lower())
add("I  no ISCTF{} wrapper", P1[len("ISCTF{"):] + P2 + "_" + P3[:-1])
add("J  no wrapper, no underscore", P1[len("ISCTF{"):] + P2 + P3[:-1])
add("K  double underscore everywhere", P1 + P2 + "__" + P3)
add("L  underscore after ati too", P1 + "_" + P2 + "_" + P3)
add("M  no de-leet of 5 only", "ISCTF{ConGratu1ations_On_C0mpleting_Your_Own}")
add("N  Part2 kept raw with 'Part 2: ' stripped differently", P1 + "on5_On_C0mpleting_Your_Own}")
add("O  trailing nothing / no brace", P1 + P2 + "_Your_Own")
add("P  uppercase all", (P1 + P2 + "_" + P3).upper())
add("Q  Your -> Y0ur", P1 + P2 + "_Y0ur_Own}")
add("R  Completing -> C0mplet1ng", P1 + "on5_On_C0mplet1ng_Your_Own}")

P("CANDIDATES (%d)" % len(cands))
seen = set()
for tag, s in cands:
    dup = " <dup>" if s in seen else ""
    seen.add(s)
    P("  %-46s len=%-3d %s%s" % (tag, len(s), s, dup))

P("")
P("NOTE: verification of each candidate against any local answer file:")
import os, glob
base = r"D:\桌面\笔记\src\isctf"
hits = 0
for root, dirs, files in os.walk(base):
    for f in files:
        if f.lower().endswith((".txt", ".md", ".json", ".yaml", ".yml", ".cfg", ".ini")):
            p = os.path.join(root, f)
            try:
                t = open(p, encoding="utf-8", errors="ignore").read()
            except Exception:
                continue
            if "ConGratu" in t and "Your_Own" in t:
                P("  candidate-bearing file: %s" % p)
                hits += 1
P("  files mentioning both ConGratu and Your_Own: %d (these are my own notes/writeup)" % hits)

open(r"D:\桌面\笔记\src\isctf\misc\minecraft\variants_candidates.txt", "w", encoding="utf-8").write(
    "\n".join(s for _, s in cands) + "\n")
OUT.close()

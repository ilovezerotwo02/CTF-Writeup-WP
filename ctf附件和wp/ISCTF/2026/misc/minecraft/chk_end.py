import re,io,sys
sys.stdout.reconfigure(encoding="utf-8",errors="replace")
p=r"D:\桌面\笔记\src\isctf\misc\minecraft\end_poem.txt"
s=open(p,encoding="utf-8",errors="replace").read()
lines=s.split("\n")
codes=[]
for i,l in enumerate(lines,1):
    for ch in l:
        pass
    for m in re.finditer("\u00a7(.)",l):
        codes.append((i,m.group(1)))
print("total § codes:",len(codes))
print("all codes in order:", "".join(c for _,c in codes))
print("hex:", "".join(c for _,c in codes))
try:
    b=bytes.fromhex("".join(c for _,c in codes))
    print("decoded:",b)
except Exception as e:
    print("hex decode fail:",e)
print("--- last 20 lines raw ---")
for l in lines[-20:]:
    print(repr(l))

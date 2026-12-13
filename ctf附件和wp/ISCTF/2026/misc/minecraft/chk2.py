import sys,re
sys.stdout.reconfigure(encoding="utf-8",errors="replace")
p=r"D:\桌面\笔记\src\isctf\misc\minecraft\end_poem.txt"
s=open(p,encoding="utf-8",errors="replace").read()
print("len chars:",len(s))
print("has underscore:", s.count("_"))
for i,l in enumerate(s.split("\n"),1):
    if "_" in l or "Part" in l or "flag" in l.lower():
        print("LINE",i,repr(l))
print("---- all § with 2 chars ----")
for m in re.finditer("\u00a7(..)",s):
    print(repr(m.group(0)), ord(m.group(1)), ord(m.group(2)))

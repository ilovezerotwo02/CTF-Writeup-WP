import sys, base64
sys.stdout.reconfigure(encoding="utf-8",errors="replace")
b32="KBQXE5BAGI5CA33OGVPU63S7IMYG24DMMV2GS3TH"
print("len b32:", len(b32))
raw=base64.b32decode(b32)
print("decoded repr:", raw)
p1="ISCTF{ConGratu1ati"
p2=raw.decode().split(": ",1)[1]
p3="Your_Own}"
print("p1:",p1); print("p2:",p2); print("p3:",p3)
print("literal concat:", p1+p2+p3)
print("with underscore:", p1+p2+"_"+p3)
print("p1 ends with:", repr(p1[-3:]), " p2 starts:", repr(p2[:3]))
print("p2 ends:", repr(p2[-3:]), " p3 starts:", repr(p3[:4]))
# 用 41 字符试：加一个 H 是否合法
for extra in ["H",""]:
    s=b32+extra
    try:
        pad=s+"="*((8-len(s)%8)%8)
        print("try",repr(s),"len",len(s),"->",base64.b32decode(pad))
    except Exception as e:
        print("try",repr(s),"fail:",e)

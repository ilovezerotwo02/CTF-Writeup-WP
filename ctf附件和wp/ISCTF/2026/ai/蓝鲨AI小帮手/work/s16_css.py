import re
d=open("dl_style.css","rb").read().decode("utf-8","replace")
print("CSS len", len(d))
print(d[-1500:])
print("=== comments ===")
for m in re.findall(r"/\*.*?\*/", d, re.S):
    print(m[:200])

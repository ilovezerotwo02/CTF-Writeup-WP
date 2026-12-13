from race import raw_get, txt
import re
for p in ["/register","/login"]:
    st,hd,bd=raw_get(p)
    t=txt(bd)
    print("==",p,st,len(t))
    for m in re.findall(r'<input[^>]*>', t): print("  ",m)
    for m in re.findall(r'<form[^>]*>', t): print("  ",m)
    print("  hint:", [x for x in re.findall(r'[^<>]{0,60}(?:已存在|成功|失败)[^<>]{0,40}', t)][:5])

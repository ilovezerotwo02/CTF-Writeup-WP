from h import S, txt
s = S()
u,p = open("cred.txt").read().split()
s.post("/login", {"username": u, "password": p})
for path in ["/orders", "/export", "/sync", "/check", "/admin", "/profile"]:
    st, hd, bd = s.get(path)
    print("="*20, path, st, hd.get("Location"))
    print(txt(bd)[:1500])

from h import S, txt
s = S()
import random, string
u = "t" + "".join(random.choice(string.ascii_lowercase+string.digits) for _ in range(8))
p = "Passw0rd!"
st, hd, bd = s.post("/register", {"username": u, "password": p, "password2": p})
print("REG", st, hd.get("Location"), txt(bd)[:300])
st, hd, bd = s.post("/login", {"username": u, "password": p})
print("LOGIN", st, hd.get("Location"), txt(bd)[:300])
print("cookies", s.cookies)
open("cred.txt","w").write(u+"\n"+p+"\n")

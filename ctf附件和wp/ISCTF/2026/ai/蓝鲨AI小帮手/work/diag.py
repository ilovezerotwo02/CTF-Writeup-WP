import sys, time, json, base64
sys.path.insert(0, ".")
from client import Client
from chatlib import mk, chat

c = Client()
print("healthz:", c.get("/healthz")[:3])
c2 = mk()
print("mk ok", bool(c2))
st, r = chat(c2, "回执")
print("raw:", st, repr(r)[:500])

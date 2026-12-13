import sys, os, gzip
sys.stdout.reconfigure(encoding="utf-8", errors="replace")
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import nbt

ROOT = os.path.dirname(os.path.abspath(__file__))
P = os.path.join(ROOT, "saves", "ISCTF", "players", "data",
                 "a01e3843-e521-3998-958a-f459800e4d11.dat")

with open(P, "rb") as f:
    data = f.read()
raw = gzip.decompress(data)
print("raw len:", len(raw))

r = nbt.Reader(raw)
t = r.u8()
name = r.string()
print("root tag:", t, "name:", repr(name))
root = nbt.read_payload(r, t)


def walk(n, path=""):
    if isinstance(n, dict):
        for k, v in n.items():
            p = path + "/" + str(k)
            if isinstance(v, (dict, list)):
                walk(v, p)
            else:
                s = repr(v)
                if len(s) > 160:
                    s = s[:160] + "..."
                print("%-60s = %s" % (p, s))
    elif isinstance(n, list):
        for i, v in enumerate(n):
            if isinstance(v, (dict, list)):
                walk(v, path + "[%d]" % i)
            else:
                s = repr(v)
                if len(s) > 160:
                    s = s[:160] + "..."
                print("%-60s = %s" % (path + "[%d]" % i, s))


walk(root)

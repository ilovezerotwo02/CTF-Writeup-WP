#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""最小 Ruby Marshal 4.8 解析器 + 导出 RGSS Scripts.rxdata（zlib 压缩的脚本）"""
import os, struct, zlib, re, sys

HERE = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.join(HERE, "extracted", "Data", "Scripts.rxdata")
OUT = os.path.join(HERE, "scripts")
os.makedirs(OUT, exist_ok=True)

class Sym(str):
    pass

class Obj:
    def __init__(self, cls, ivars, wrapped=None):
        self.cls = cls; self.ivars = ivars; self.wrapped = wrapped
    def __repr__(self):
        return f"<Obj {self.cls} {self.ivars!r}>"

class IvarWrapper:
    def __init__(self, obj, ivars):
        self.obj = obj; self.ivars = ivars

class Marshal:
    def __init__(self, data):
        self.d = data; self.p = 0
        self.syms = []; self.objs = []
    def byte(self):
        b = self.d[self.p]; self.p += 1; return b
    def take(self, n):
        b = self.d[self.p:self.p+n]; self.p += n; return b
    def long(self):
        b = self.byte()
        if b == 0: return 0
        if 1 <= b <= 5:  return int.from_bytes(self.take(b), "little")
        if 251 <= b <= 255:
            n = 256 - b
            return int.from_bytes(self.take(n), "little") - (1 << (8*n))
        if 6 <= b <= 127: return b - 5
        return b - 251
    def reg(self, o):
        self.objs.append(o); return o
    def sym(self):
        n = self.long(); s = Sym(self.take(n).decode("latin1")); self.syms.append(s); return s
    def read(self):
        t = chr(self.byte())
        if t == "0": return None
        if t == "T": return True
        if t == "F": return False
        if t == "i": return self.long()
        if t == '"': return self.reg(self.take(self.long()))
        if t == ":": return self.sym()
        if t == ";": return self.syms[self.long()]
        if t == "@": return self.objs[self.long()]
        if t == "[":
            self.objs.append(None); n = self.long(); a = self.reg([])
            self.objs[-2] = a  # placeholder fix: append real later
            a.extend(self.read() for _ in range(n))
            return a
        if t == "{":
            self.objs.append(None); n = self.long(); h = {}
            self.objs[-1] = h
            for _ in range(n):
                k = self.read(); v = self.read(); h[k] = v
            return h
        if t == "I":
            o = self.read(); n = self.long(); ivars = {}
            for _ in range(n):
                k = self.read(); ivars[k] = self.read()
            return IvarWrapper(o, ivars)
        if t == "o":
            self.objs.append(None); cls = self.read(); n = self.long(); ivars = {}
            for _ in range(n):
                k = self.read(); ivars[k] = self.read()
            o = Obj(cls, ivars); self.objs[-1] = o; return o
        if t == "C":
            cls = self.read(); o = self.read(); return IvarWrapper(o, {"__userclass__": cls})
        if t == "u":
            cls = self.read(); n = self.long(); raw = self.take(n)
            return self.reg(("userdef", cls, raw))
        if t == "U":
            cls = self.read(); o = self.read(); return ("usermarshal", cls, o)
        if t == "f":
            n = self.long(); return float(self.take(n).decode("ascii"))
        if t == "b":
            sign = self.byte(); n = self.long(); v = int.from_bytes(self.take(n*2), "little")
            return -v if sign == 0 else v
        if t == "S":
            cls = self.read(); n = self.long(); ivars = {}
            for _ in range(n):
                k = self.read(); ivars[k] = self.read()
            return ("struct", cls, ivars)
        if t == "e":
            mod = self.read(); o = self.read(); return ("extended", mod, o)
        if t == "l":  # (rare) 
            return ("link", self.long())
        raise ValueError(f"unsupported marshal type {t!r} at 0x{self.p-1:x}")

def unwrap(o):
    while isinstance(o, IvarWrapper):
        o = o.obj
    return o

raw = open(SRC, "rb").read()
m = Marshal(raw)
ver = (m.byte(), m.byte())   # 4.8
print("marshal version =", ver)
top = m.read()
print("top type =", type(top), "consumed =", m.p, "/", len(raw))
top = unwrap(top)
print("scripts count =", len(top))

alltext = []
for i, ent in enumerate(top):
    ent = unwrap(ent)
    if not isinstance(ent, list) or len(ent) < 3:
        print(f"  [{i}] unexpected entry {ent!r}"); continue
    sid, name, code = ent[0], unwrap(ent[1]), unwrap(ent[2])
    name = name.decode("latin1") if isinstance(name, bytes) else str(name)
    if isinstance(code, bytes):
        try:
            src = zlib.decompress(code)
        except Exception:
            try:
                src = zlib.decompress(code, -15)
            except Exception as e:
                print(f"  [{i}] {name}: decompress failed {e}")
                src = code
    else:
        src = str(code).encode("latin1")
    fn = f"{i:03d}_" + re.sub(r"[^A-Za-z0-9_.-]", "_", name)[:60] + ".rb"
    open(os.path.join(OUT, fn), "wb").write(src)
    alltext.append((i, name, src))
    txt = src.decode("utf-8", "replace")
    if re.search(r"ISCTF|flag|exlayer|exfunc|FindWay|home|迷宫|maze|key", txt, re.I):
        print(f"  [{i}] {name!r} ({len(src)} bytes)  *** keyword hit ***")
    else:
        print(f"  [{i}] {name!r} ({len(src)} bytes)")

print("\nwritten ->", OUT)

# global keyword scan
print("\n===== keyword lines =====")
pat = re.compile(r"ISCTF\{[^}]*\}|ISCTF|flag|exlayer|exfunc|FindWay|password|passwd|answer", re.I)
for i, name, src in alltext:
    for ln, line in enumerate(src.decode("utf-8", "replace").splitlines(), 1):
        if pat.search(line):
            print(f"  [{i}] {name}:{ln}: {line.strip()[:200]}")

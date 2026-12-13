#!/usr/bin/env python3
# -*- coding: utf-8 -*-
# Correct-offset CRC cross-check: is header_crc of 548/589 equal to crc of ANY chunk body?
import pickle, binascii, struct
VS="/home/zerotwo/isctf4/vs"
out=[]
def P(*a):
    s=" ".join(str(x) for x in a); out.append(s); print(s)

st, ch = pickle.load(open(VS+"/_chunks.pkl","rb"))
tgt = {548:0x153f8128, 589:0x72d5275f}
P("=== crc32 of every chunk body ===")
crcs={}
for i in sorted(ch):
    b=ch[i][28:]
    crcs[i]=binascii.crc32(b)&0xFFFFFFFF
rev={}
for i,c in crcs.items(): rev.setdefault(c,[]).append(i)
for i,t in tgt.items():
    P("chunk %d header_crc=%08x -> bodies with that crc: %s" % (i,t,rev.get(t,"NONE")))
    P("   actual crc of its own body = %08x" % crcs[i])

P("=== pairwise: does body589 crc match 548 header? ===")
P("crc(body589)=%08x  crc(body548)=%08x" % (crcs[589], crcs[548]))

P("=== try all simple relations between the two suspicious bodies ===")
import itertools
b548=ch[548][28:]; b589=ch[589][28:]
P("len", len(b548), len(b589))
cands = {
 "b548": b548, "b589": b589,
 "548^589": bytes(x^y for x,y in zip(b548,b589)),
 "548+589 mod": bytes((x+y)&0xFF for x,y in zip(b548,b589)),
 "548-589 mod": bytes((x-y)&0xFF for x,y in zip(b548,b589)),
 "589-548 mod": bytes((y-x)&0xFF for x,y in zip(b548,b589)),
}
for k,v in cands.items():
    P("  %-12s crc=%08x" % (k, binascii.crc32(v)&0xFFFFFFFF))

P("=== bit-level transforms ===")
import array
def brv(v):
    r=0
    for _ in range(8): r=(r<<1)|(v&1); v>>=1
    return r
for nm, body in (("548",b548),("589",b589)):
    t=tgt[int(nm)]
    variants={
      "bitrev": bytes(brv(x) for x in body),
      "nibbleswap": bytes(((x&0xF)<<4)|((x>>4)&0xF) for x in body),
      "not": bytes((~x)&0xFF for x in body),
      "revorder": body[::-1],
    }
    for r in range(1,8):
        variants["rotl%d"%r]=bytes(((x<<r)|(x>>(8-r)))&0xFF for x in body)
        variants["rotr%d"%r]=bytes(((x>>r)|(x<<(8-r)))&0xFF for x in body)
    # 16-bit word order reversal and byte-pair reversal
    n2 = len(body) & ~1
    n4 = len(body) & ~3
    w=array.array('H'); w.frombytes(body[:n2])
    variants["wordreverse"]=w[::-1].tobytes()+body[n2:]
    variants["wordbyteswap"]=bytes(b for pair in zip(body[1::2],body[0::2]) for b in pair)+body[n2:]
    w4=array.array('I'); w4.frombytes(body[:n4])
    variants["dwordreverse"]=w4[::-1].tobytes()+body[n4:]
    variants["dwordbyteswap"]=bytes(b for q in zip(body[3::4],body[2::4],body[1::4],body[0::4]) for b in q)+body[n4:]
    for k,v in variants.items():
        if len(v)!=len(body): continue
        c=binascii.crc32(v)&0xFFFFFFFF
        if c==t: P("*** HIT", nm, k)
    P("  %s tested %d variants, none matched -> %s" % (nm, len(variants), "no hit"))

P("=== XOR with each other chunk body (correct offsets) ===")
allb={i:ch[i][28:] for i in sorted(ch)}
for nm,id_ in (("548",548),("589",589)):
    t=tgt[id_]; body=allb[id_]; found=[]
    for j in sorted(allb):
        if j==id_: continue
        o=allb[j]
        for opn,fn in (("xor",lambda a,b:a^b),("add",lambda a,b:(a+b)&0xFF),("sub",lambda a,b:(a-b)&0xFF)):
            v=bytes(fn(x,y) for x,y in zip(body,o))
            if binascii.crc32(v)&0xFFFFFFFF==t: found.append((j,opn))
    P("  chunk %s: matches=%s" % (nm, found if found else "NONE"))

open(VS+"/_crcx.txt","w").write("\n".join(out))

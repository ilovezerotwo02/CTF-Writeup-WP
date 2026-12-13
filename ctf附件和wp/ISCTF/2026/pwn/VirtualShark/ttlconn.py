#!/usr/bin/env python3
# ttlconn.py -- TTL is constant WITHIN a connection but differs BETWEEN connections
# (51 vs 52). That makes it 1 bit per connection. Decode every ordering/polarity.
import struct, sys
from collections import defaultdict, Counter

W='/home/zerotwo/isctf4/vs/'
data=open(W+'chal.pcapng','rb').read()
MAGIC=0x0A0D0D0A
off=0; pkts=[]
while off+8<=len(data):
    btype,blen=struct.unpack_from('<II',data,off)
    if blen<12 or off+blen>len(data): break
    body=data[off+8:off+blen-4]
    if btype==6 and len(body)>=20:
        iface,th,tl,cap,orig=struct.unpack_from('<IIIII',body,0)
        pkts.append(((th<<32)|tl, body[20:20+cap]))
    off+=blen
print("EPB",len(pkts))

def parse(pkt):
    if len(pkt)<34 or pkt[12:14]!=b'\x08\x00': return None
    ip=pkt[14:]
    if len(ip)<20 or (ip[0]>>4)!=4: return None
    ihl=(ip[0]&0xF)*4
    if ip[9]!=6: return None
    tot=struct.unpack_from('>H',ip,2)[0]
    ttl=ip[8]
    src=ip[12:16]; dst=ip[16:20]
    if len(ip)<ihl+20: return None
    tcp=ip[ihl:ihl+20]
    sport,dport=struct.unpack_from('>HH',tcp,0)
    seq,ack=struct.unpack_from('>II',tcp,4)
    doff=(tcp[12]>>4)*4
    tflags=tcp[13]
    payload=ip[ihl+doff:tot] if tot>ihl+doff else b''
    return dict(ttl=ttl,src=src,dst=dst,sport=sport,dport=dport,seq=seq,flags=tflags,
                payload=payload)

# --- assign each packet to a connection instance ---
conns=[]           # list of dicts
open_conn={}       # (cli,sport,srv,dport) -> conn index
cur=None
for ts,pkt in pkts:
    r=parse(pkt)
    if not r: continue
    r['ts']=ts
    if r['dport']==8000:
        key=(r['src'],r['sport'],r['dst'],r['dport'])
        if (r['flags']&0x02) and not (r['flags']&0x10):   # SYN
            conns.append(dict(key=key,start=ts,pkts=[],ttls=Counter(),
                              cport=r['sport']))
            open_conn[key]=len(conns)-1
            cur=len(conns)-1
        conns[open_conn.get(key,cur)]['pkts'].append(r)
    elif r['sport']==8000:
        key=(r['dst'],r['dport'],r['src'],r['sport'])
        i=open_conn.get(key)
        if i is None:
            # server packet before we saw SYN (reorder); attach to latest
            i=cur
        if i is not None:
            conns[i]['pkts'].append(r)
            conns[i]['ttls'][r['ttl']]+=1
    if r['flags']&0x01 or r['flags']&0x04:   # FIN or RST closes
        if r['dport']==8000: open_conn.pop((r['src'],r['sport'],r['dst'],r['dport']),None)
        elif r['sport']==8000: open_conn.pop((r['dst'],r['dport'],r['src'],r['sport']),None)

print("connections reconstructed",len(conns))
nwith=sum(1 for c in conns if c['ttls'])
print("connections with server packets",nwith)

# --- extract chunk id from the GET request inside each connection ---
import re
getre=re.compile(rb'GET /api/chunk/[^/\s]+/(\d+)')
for c in conns:
    c['chunk']=None
    for r in c['pkts']:
        if r['sport']==8000: continue
        m=getre.search(r['payload'])
        if m: c['chunk']=int(m.group(1)); break

have=[c for c in conns if c['ttls'] and c['chunk'] is not None]
print("connections with BOTH chunk id and server TTL:",len(have))
print("TTL histogram over those:",Counter(t for c in have for t in c['ttls']))
amt=Counter()
for c in have:
    amt[len(c['ttls'])]+=1
print("server-packet-count distribution (top):",amt.most_common(8))

# per-connection dominant TTL
for c in have:
    c['ttl']=c['ttls'].most_common(1)[0][0]
    c['mixed']=len(c['ttls'])>1
print("mixed-TTL connections:",sum(1 for c in have if c['mixed']))
print("per-conn TTL histogram:",Counter(c['ttl'] for c in have))

def decode(bits,label):
    n=len(bits)//8*8
    best=None
    for order in ('msb','lsb'):
        for pol in (0,1):
            bb=[b^pol for b in bits[:n]]
            by=bytearray()
            for i in range(0,n,8):
                ch=bb[i:i+8]
                if order=='lsb': ch=ch[::-1]
                v=0
                for b in ch: v=(v<<1)|b
                by.append(v)
            by=bytes(by)
            pr=sum(1 for x in by if 32<=x<127)/len(by) if by else 0
            hits=[m for m in (b'ISCTF',b'flag{',b'CTF{',b'PK\x03\x04',b'\x89PNG',b'7z',b'Rar!') if by.find(m)>=0]
            if hits or pr>0.72:
                print(f"  !! {label} {order} pol{pol} printable {pr:.3f} hits {hits}")
                print(f"     {by[:96]!r}")
            if best is None or pr>best[0]: best=(pr,order,pol,by[:64])
    print(f"  {label}: n={len(bits)} best printable {best[0]:.3f} ({best[1]},{best[2]}) {best[3][:48]!r}")

# ordering 1: by chunk id
by_chunk=sorted(have,key=lambda c:c['chunk'])
decode([0 if c['ttl']==52 else 1 for c in by_chunk],"order=chunkid (52->0,51->1)")
decode([1 if c['ttl']==52 else 0 for c in by_chunk],"order=chunkid (52->1,51->0)")
# ordering 2: capture time
by_time=sorted(have,key=lambda c:c['start'])
decode([0 if c['ttl']==52 else 1 for c in by_time],"order=captime (52->0,51->1)")
decode([1 if c['ttl']==52 else 0 for c in by_time],"order=captime (52->1,51->0)")
# ordering 3: by client port
by_port=sorted(have,key=lambda c:c['cport'])
decode([0 if c['ttl']==52 else 1 for c in by_port],"order=cport (52->0,51->1)")

# global bit stream for all connections (incl. those w/o chunk id) by capture order
allc=[c for c in conns if c['ttls']]
allc.sort(key=lambda c:c['start'])
decode([0 if c['ttls'].most_common(1)[0][0]==52 else 1 for c in allc],"ALL conns captime (52->0)")
decode([1 if c['ttls'].most_common(1)[0][0]==52 else 0 for c in allc],"ALL conns captime (52->1)")

# per-packet within-connection for the 14 mixed ones
print("\n--- mixed connections detail ---")
for c in have:
    if not c['mixed']: continue
    seq=[r['ttl'] for r in c['pkts'] if r['sport']==8000]
    print(f"  chunk {c['chunk']} port {c['cport']} n={len(seq)} first40={''.join('A' if t==51 else 'B' for t in seq[:40])}")
    decode([0 if t==52 else 1 for t in seq],f"  chunk{c['chunk']} perpkt")

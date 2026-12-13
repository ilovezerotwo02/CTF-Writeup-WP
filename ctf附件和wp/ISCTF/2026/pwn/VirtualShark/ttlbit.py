#!/usr/bin/env python3
# ttlbit.py -- the server emits packets with TTL 51 AND 52 (and client with 128).
# A single host normally has ONE observed TTL, so a 51/52 split is a candidate
# 1-bit-per-packet covert channel. Decode it every plausible way.
import struct, sys

W='/home/zerotwo/isctf4/vs/'
data=open(W+'chal.pcapng','rb').read()
print("pcapng",len(data))

MAGIC=0x0A0D0D0A
off=0; pkts=[]
while off+8<=len(data):
    btype,blen=struct.unpack_from('<II',data,off)
    if blen<12 or off+blen>len(data): break
    body=data[off+8:off+blen-4]
    if btype==6:   # EPB
        if len(body)>=20:
            iface,th,tl,cap,orig=struct.unpack_from('<IIIII',body,0)
            pkt=body[20:20+cap]
            pkts.append((th,tl,pkt))
    off+=blen
print("EPB count",len(pkts))

def parse(pkt):
    if len(pkt)<34: return None
    eth=pkt[12:14]
    if eth!=b'\x08\x00': return None
    ip=pkt[14:]
    if len(ip)<20: return None
    vihl=ip[0]; ihl=(vihl&0xF)*4
    if (vihl>>4)!=4: return None
    ttl=ip[8]; proto=ip[9]
    src=ip[12:16]; dst=ip[16:20]
    tot=struct.unpack_from('>H',ip,2)[0]
    ipid=struct.unpack_from('>H',ip,4)[0]
    frag=struct.unpack_from('>H',ip,6)[0]
    flags=frag>>13; fragoff=frag&0x1FFF
    if proto!=6: return None
    if len(ip)<ihl+20: return None
    tcp=ip[ihl:ihl+20]
    sport,dport=struct.unpack_from('>HH',tcp,0)
    seq,ack=struct.unpack_from('>II',tcp,4)
    doff=(tcp[12]>>4)*4
    tflags=tcp[13]
    win=struct.unpack_from('>H',tcp,14)[0]
    csum=struct.unpack_from('>H',tcp,16)[0]
    urg=struct.unpack_from('>H',tcp,18)[0]
    opts=tcp[20:doff] if doff>20 else b''
    payload=ip[ihl+doff:tot] if tot>ihl+doff else b''
    return dict(ttl=ttl,src=src,dst=dst,sport=sport,dport=dport,seq=seq,ack=ack,
                flags=tflags,win=win,csum=csum,urg=urg,opts=opts,payload=payload,
                ipid=ipid,ipflags=flags,fragoff=fragoff,tot=tot,ihl=ihl,doff=doff)

recs=[]
for th,tl,pkt in pkts:
    r=parse(pkt)
    if r: r['ts']=(th<<32)|tl; r['tl']=tl; recs.append(r)
print("TCP/IPv4 records",len(recs))

from collections import Counter
print("\nTTL histogram:",Counter(r['ttl'] for r in recs))
print("TTL by direction:")
srv=Counter(); cli=Counter()
for r in recs:
    if r['dport']==8000: cli[r['ttl']]+=1
    elif r['sport']==8000: srv[r['ttl']]+=1
print("  client->server (dport 8000):",dict(cli))
print("  server->client (sport 8000):",dict(srv))

# --- the 51/52 split among server packets: is it random or structured? ---
srvp=[r for r in recs if r['sport']==8000]
print(f"\nserver packets {len(srvp)}")
bits=[r['ttl']&1 for r in srvp]   # 52->0, 51->1
print("bit ones frac",sum(bits)/len(bits), "n",len(bits))
# quick byte decode, several orders/polarities
def trydecode(bits,name):
    out=[]
    n=len(bits)//8*8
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
            pr=sum(1 for c in by[:4096] if 32<=c<127)/min(4096,len(by))
            hits=[m for m in (b'ISCTF',b'flag{',b'CTF{',b'PK\x03\x04',b'\x89PNG') if by.find(m)>=0]
            if pr>0.60 or hits:
                print(f"  !! {name} {order} pol{pol} printable {pr:.3f} hits {hits}")
            out.append((order,pol,pr,by[:64]))
    best=max(out,key=lambda t:t[2])
    print(f"  {name}: best printable {best[2]:.3f} ({best[0]},{best[1]}) sample {best[3][:48]!r}")
trydecode(bits,"srv-ttl-parity")

# run-length structure test: is the TTL split clustered in time or random?
runs=[]; cur=bits[0]; c=0
for b in bits:
    if b==cur: c+=1
    else: runs.append((cur,c)); cur=b; c=1
runs.append((cur,c))
import statistics
lens=[c for _,c in runs]
print(f"\nrun count {len(runs)}  mean {statistics.mean(lens):.2f}  median {statistics.median(lens)}  max {max(lens)}")
print("  (iid random bits with p=%.3f would give mean run ~%.2f)"%(sum(bits)/len(bits), 1/(2*sum(bits)/len(bits)*(1-sum(bits)/len(bits)))))
print("  first 20 runs:",runs[:20])

# per-connection: is TTL constant within a connection?
from collections import defaultdict
byconn=defaultdict(list)
for r in srvp:
    if r['dport']!=8000: continue
    # need the client port: find via ack matching is messy; use dst port of reverse flow
    pass
# instead: group by (sport,dport,seq proximity) not needed -- group by client port from client packets
clports={}
for r in recs:
    if r['dport']==8000: clports.setdefault(r['sport'],[]).append(r)
print(f"\nclient ports {len(clports)}")
# map server->client packets to connections using dst port
per=defaultdict(list)
for r in srvp:
    per[r['dport']].append(r)
var=0; const=0; ex=[]
for p,lst in per.items():
    s=set(x['ttl'] for x in lst)
    if len(s)>1:
        var+=1
        if len(ex)<5: ex.append((p,len(lst),sorted(s), [x['ttl'] for x in lst[:16]]))
    else: const+=1
print(f"connections with varying server TTL: {var}   constant: {const}")
for e in ex: print("  varying conn:",e)

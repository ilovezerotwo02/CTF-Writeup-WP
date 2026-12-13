import struct, re, collections
import numpy as np

data=open('/home/zerotwo/isctf4/vs/chal.pcapng','rb').read()
off=0; recs=[]
while off+8<=len(data):
    bt,bl=struct.unpack_from('<II',data,off)
    if bl<12 or off+bl>len(data): break
    body=data[off+8:off+bl-4]
    if bt==6:
        iid,tsh,tsl,cap,orig=struct.unpack_from('<IIIII',body,0)
        recs.append(((tsh<<32)|tsl, body[20:20+cap]))
    off+=bl

# ---------- 1) timing of chunk requests ----------
events=[]   # (ts, cport, id)
for ts,pl in recs:
    ip=pl[14:]; ihl=(ip[0]&0xf)*4
    proto=ip[9]
    if proto!=6: continue
    tot=struct.unpack_from('>H',ip,2)[0]
    tcp=ip[ihl:tot]
    sp=struct.unpack_from('>H',tcp,0)[0]; dp=struct.unpack_from('>H',tcp,2)[0]
    doff=(tcp[12]>>4)*4
    pay=tcp[doff:]
    if not pay: continue
    if dp==8000:
        m=re.search(rb'GET /api/chunk/[^/\r\n]+/(\d+)', pay)
        if m: events.append((ts, sp, int(m.group(1))))

print("chunk request events:", len(events))
events.sort()
ids=[e[2] for e in events]
print("ids match order from /api/start?", ids[:15])
print("all 700 unique?", len(set(ids)))

t=np.array([e[0] for e in events], dtype=np.int64)
# pcapng ts resolution: default 1e-6 (microseconds). Determine by checking SHB if_tsresol... assume us
tsec = t/1e6
gaps = np.diff(tsec)
print("\n=== inter-request gap stats (seconds) ===")
print("min %.6f  max %.6f  mean %.6f  median %.6f  std %.6f"%(gaps.min(),gaps.max(),gaps.mean(),np.median(gaps),gaps.std()))
h,e=np.histogram(gaps, bins=40)
for i in range(40):
    print("  %.4f-%.4f : %d"%(e[i],e[i+1],h[i]))
print("\nfirst 40 gaps:", np.round(gaps[:40],4))
print("\nunique gap values (rounded to 1ms):")
u,c=collections.Counter(np.round(gaps,3).tolist())
for k,v in sorted(u.items())[:40]: print("   %.3f : %d"%(k,v))

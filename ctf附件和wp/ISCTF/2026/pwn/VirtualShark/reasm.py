import struct, collections, pickle, sys, os

P='/home/zerotwo/isctf4/vs/chal.pcapng'
OUT='/home/zerotwo/isctf4/vs/streams'
os.makedirs(OUT, exist_ok=True)
data=open(P,'rb').read()
off=0; recs=[]
while off+8<=len(data):
    btype,blen=struct.unpack_from('<II',data,off)
    if blen<12 or off+blen>len(data): break
    body=data[off+8:off+blen-4]
    if btype==6:
        iid,tsh,tsl,cap,orig=struct.unpack_from('<IIIII',body,0)
        recs.append((tsh*1000000+tsl, body[20:20+cap]))
    off+=blen
recs.sort(key=lambda x:x[0])
print("recs",len(recs)); sys.stdout.flush()

# connection tracking: on SYN(!ACK) new conn
conns=[]           # list of dict(key=..., dirs={0:[],1:[]}, born, closed)
cur={}             # 4-tuple key -> conn index
def pkt_iter():
    for ts,pl in recs:
        if len(pl)<14: continue
        ip=pl[14:]
        ihl=(ip[0]&0xf)*4
        if len(ip)<ihl+20: continue
        tot=struct.unpack_from('>H',ip,2)[0]
        if tot<ihl+20: continue
        src=bytes(ip[12:16]); dst=bytes(ip[16:20])
        tcp=ip[ihl:tot]
        sp,dp=struct.unpack_from('>HH',tcp,0)
        seq=struct.unpack_from('>I',tcp,4)[0]
        flags=tcp[13]
        doff=(tcp[12]>>4)*4
        if doff<20 or doff>len(tcp): continue
        pay=bytes(tcp[doff:])
        yield ts,src,sp,dst,dp,seq,flags,pay

for ts,src,sp,dst,dp,seq,flags,pay in pkt_iter():
    a=(src,sp); b=(dst,dp)
    key=(a,b) if a<b else (b,a)
    c2s = (a==key[0])
    if (flags & 0x02) and not (flags & 0x10):
        c=dict(key=key, dirs={True:[],False:[]}, isn={}, syn=ts, fin=None)
        conns.append(c); cur[key]=len(conns)-1
        c['isn'][c2s]=seq
    ci=cur.get(key)
    if ci is None:
        c=dict(key=key, dirs={True:[],False:[]}, isn={}, syn=None, fin=None)
        conns.append(c); cur[key]=ci=len(conns)-1
    c=conns[ci]
    if (flags & 0x01) or (flags & 0x04):
        c['fin']=ts
    if pay:
        c['dirs'][c2s].append((ts,seq,pay))
    if (flags & 0x01) or (flags & 0x04):
        cur.pop(key,None)

print("conns",len(conns)); sys.stdout.flush()

def rebuild(segs, isn):
    if not segs: return b''
    segs=sorted(segs)
    base = isn if isn is not None else segs[0][1]
    buf=bytearray(); hi=0
    for ts,seq,pay in segs:
        d=((seq-base+0x80000000)&0xFFFFFFFF)-0x80000000
        if d<0:
            # retransmit before isn? treat as base reset
            continue
        if d>32<<20: continue
        end=d+len(pay)
        if end>len(buf): buf.extend(b'\x00'*(end-len(buf)))
        buf[d:end]=pay
        hi=max(hi,end)
    return bytes(buf[:hi])

out=[]
i=0
kept=[]
for c in conns:
    isn_c=min(c['isn'].get(True, 1<<31), c['isn'].get(False, 1<<31))
    cbuf=rebuild(c['dirs'][True], c['isn'].get(True))
    sbuf=rebuild(c['dirs'][False], c['isn'].get(False))
    if not cbuf and not sbuf: continue
    name='c%03d_%s_%d__%s_%d' % (i,'.'.join(map(str,c['key'][0][0])),c['key'][0][1],'.'.join(map(str,c['key'][1][0])),c['key'][1][1])
    open(os.path.join(OUT,name+'_c2s.bin'),'wb').write(cbuf)
    open(os.path.join(OUT,name+'_s2c.bin'),'wb').write(sbuf)
    out.append("%s c2s=%d s2c=%d nseg=%d/%d head_c2s=%s head_s2c=%s" % (name,len(cbuf),len(sbuf),len(c['dirs'][True]),len(c['dirs'][False]),cbuf[:60].hex(),sbuf[:60].hex()))
    kept.append((c['key'],cbuf,sbuf))
    i+=1
open('/home/zerotwo/isctf4/vs/_conns.txt','w').write('\n'.join(out))
pickle.dump(kept,open('/home/zerotwo/isctf4/vs/_conns.pkl','wb'))
print("DONE conns kept",len(kept))

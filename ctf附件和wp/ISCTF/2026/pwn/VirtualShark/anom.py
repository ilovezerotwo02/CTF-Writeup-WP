import struct, collections, numpy as np

data=open('/home/zerotwo/isctf4/vs/chal.pcapng','rb').read()
off=0; recs=[]
while off+8<=len(data):
    btype,blen=struct.unpack_from('<II',data,off)
    if blen<12 or off+blen>len(data): break
    body=data[off+8:off+blen-4]
    if btype==6:
        iid,tsh,tsl,cap,orig=struct.unpack_from('<IIIII',body,0)
        recs.append((tsh*1000000+tsl, body[20:20+cap], orig))
    off+=blen
print("pkts", len(recs))
tot_pay=0
ttl=collections.Counter(); ipid=[]; tcpopts=collections.Counter(); win=collections.Counter()
flags=collections.Counter(); ipid_seq=[]
pad_bytes=0
for ts,pl,orig in recs:
    ip=pl[14:]
    ihl=(ip[0]&0xf)*4
    ttl[ip[8]]+=1
    ipid.append(struct.unpack_from('>H',ip,4)[0])
    tot=struct.unpack_from('>H',ip,2)[0]
    tcp=ip[ihl:tot]
    if len(tcp)<20: continue
    doff=(tcp[12]>>4)*4
    flags[tcp[13]]+=1
    win[struct.unpack_from('>H',tcp,14)[0]]+=1
    opt=tcp[20:doff]
    if opt: tcpopts[bytes(opt)]+=1
    pay=len(tcp)-doff
    tot_pay+=pay
    # trailing bytes beyond IP total length?
    if len(ip)>tot: pad_bytes+=len(ip)-tot
print("total TCP payload bytes", tot_pay)
print("trailing bytes beyond IP total len", pad_bytes)
print("TTL dist", ttl.most_common(10))
print("TCP flags dist", {hex(k):v for k,v in flags.most_common(12)})
print("TCP options variants", len(tcpopts), "top:", [(k.hex(),v) for k,v in tcpopts.most_common(5)])
print("window dist", win.most_common(8))
ipid=np.array(ipid)
print("IPID unique", len(set(ipid.tolist())), "min",ipid.min(),"max",ipid.max())
# check sequential
d=np.diff(ipid.astype(np.int32))
print("IPID diff==1 count", int((d==1).sum()), "of", len(d))
print("IPID diff common", collections.Counter(d.tolist()[1:]).most_common(8))
print("orig len vs cap len equal?", all(o==len(p) for _,p,o in recs))

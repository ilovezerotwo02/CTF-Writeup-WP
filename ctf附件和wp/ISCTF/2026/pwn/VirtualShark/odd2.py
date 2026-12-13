import struct, re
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

targets={60843,55137}
print("=== packets for cports 60843 / 55137 ===")
for ts,pl in recs:
    ip=pl[14:]; ihl=(ip[0]&0xf)*4
    if ip[9]!=6: continue
    tot=struct.unpack_from('>H',ip,2)[0]
    tcp=ip[ihl:tot]
    sp=struct.unpack_from('>H',tcp,0)[0]; dp=struct.unpack_from('>H',tcp,2)[0]
    if sp not in targets and dp not in targets: continue
    seq=struct.unpack_from('>I',tcp,4)[0]
    ack=struct.unpack_from('>I',tcp,8)[0]
    doff=(tcp[12]>>4)*4
    fl=tcp[13]
    pay=tcp[doff:]
    print("ts=%d %5d->%5d flags=%02x seq=%08x ack=%08x len=%d %r"%(ts,sp,dp,fl,seq,ack,len(pay),pay[:60]))

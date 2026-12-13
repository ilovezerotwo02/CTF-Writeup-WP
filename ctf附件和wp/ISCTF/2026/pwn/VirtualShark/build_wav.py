import pickle, struct, collections, json, os

start,chunks=pickle.load(open('/home/zerotwo/isctf4/vs/_chunks.pkl','rb'))
j=json.loads(start)
HDR=28
payload={}
for cid,b in chunks.items():
    idx,total=struct.unpack_from('>II',b,14)
    assert idx==cid, (idx,cid)
    assert total==700
    payload[cid]=b[HDR:]
data=b''.join(payload[i] for i in range(700))
open('/home/zerotwo/isctf4/vs/out.wav','wb').write(data)
print("wav len", len(data))
print("hdr", data[:44].hex())
riff,rsz=struct.unpack_from('<4sI',data,0)
print("RIFF",riff,"size",rsz,"actual+8",len(data)-8)
# find fmt/data
pos=12
while pos+8<=len(data):
    cid=data[pos:pos+4]; sz=struct.unpack_from('<I',data,pos+4)[0]
    print("chunk",cid,"size",sz,"at",pos)
    if cid==b'fmt ':
        fmt,ch,sr,br,ba,bits=struct.unpack_from('<HHIIHH',data,pos+8)
        print("  fmt=%d ch=%d rate=%d byterate=%d align=%d bits=%d"%(fmt,ch,sr,br,ba,bits))
    pos+=8+sz+(sz&1)
print("order equals id seq? verify delivery order shuffle only")
print("order[:10]",j['order'][:10])

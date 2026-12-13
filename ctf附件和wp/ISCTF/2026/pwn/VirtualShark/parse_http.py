import pickle, re, os, collections, json

kept=pickle.load(open('/home/zerotwo/isctf4/vs/_conns.pkl','rb'))
out=[]
chunks={}
start_json=None
for key,cbuf,sbuf in kept:
    m=re.match(rb'^\x00?(GET|POST) (/[^ ]*) HTTP/1\.1', cbuf)
    if not m:
        out.append("NOMATCH %r %r"%(key, cbuf[:80]))
        continue
    path=m.group(2).decode()
    # response
    e=sbuf.find(b'\r\n\r\n')
    if e<0:
        out.append("NO HDR for %s %r"%(path, sbuf[:80])); continue
    head=sbuf[:e].decode('latin1')
    hd={}
    for L in head.split('\r\n')[1:]:
        if ':' in L:
            k,v=L.split(':',1); hd[k.strip().lower()]=v.strip()
    body=sbuf[e+4:]
    if hd.get('transfer-encoding','').lower()=='chunked':
        p=0; b=bytearray()
        while True:
            le=body.find(b'\r\n',p)
            if le<0: break
            try: sz=int(body[p:le].split(b';')[0],16)
            except: break
            p=le+2
            if sz==0: break
            b+=body[p:p+sz]; p+=sz+2
        body=bytes(b)
    clen=hd.get('content-length')
    if clen is not None:
        body=body[:int(clen)]
    out.append("PATH %s  -> %s len=%d hdr=%s"%(path, head.split('\r\n')[0], len(body), {k:v for k,v in hd.items() if k in ('content-type','content-length','transfer-encoding','x-chunk-index','etag')}))
    if path=='/api/start':
        start_json=body
    mm=re.match(r'/api/chunk/([^/]+)/(\d+)', path)
    if mm:
        chunks[int(mm.group(2))]=body

out.append("")
out.append("=== /api/start ===")
if start_json:
    try:
        j=json.loads(start_json)
        out.append(json.dumps(j, indent=1)[:4000])
    except Exception as ex:
        out.append("not json: %r"%start_json[:2000])
out.append("")
out.append("chunks: %d, ids %s"%(len(chunks), sorted(chunks)[:30]))
out.append("chunk lens: %r"%collections.Counter(len(v) for v in chunks.values()).most_common(10))
ks=sorted(chunks)
if ks:
    out.append("first chunk head: %s"%chunks[ks[0]][:200].hex())
    out.append("first chunk asc: %r"%chunks[ks[0]][:300])
pickle.dump((start_json,chunks),open('/home/zerotwo/isctf4/vs/_chunks.pkl','wb'))
open('/home/zerotwo/isctf4/vs/_http2.txt','w').write('\n'.join(out))
print("DONE chunks",len(chunks))

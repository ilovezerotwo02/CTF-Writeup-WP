import pickle, re, os, collections

st=pickle.load(open('/home/zerotwo/isctf4/vs/_streams.pkl','rb'))
out=[]
paths=[]
for key,buf in st:
    # split into HTTP messages
    # find all request lines
    txt=buf
    idxs=[m.start() for m in re.finditer(rb'(GET|POST|PUT|HEAD|HTTP/1\.[01] )', txt)][:4000]
    # simpler: parse sequential HTTP
    pos=0; n=0
    while pos < len(txt) and n<60:
        # request
        e=txt.find(b'\r\n\r\n', pos)
        if e<0: break
        head=txt[pos:e]
        if not head.startswith((b'GET',b'POST',b'HEAD',b'PUT')):
            # try find next request
            m=re.search(rb'\r\n(GET|POST|HEAD|PUT) ', txt[pos:])
            if not m: break
            pos=pos+m.start()+2; continue
        lines=head.split(b'\r\n')
        reqline=lines[0]
        hdrs={}
        for L in lines[1:]:
            if b':' in L:
                k,v=L.split(b':',1); hdrs[k.strip().lower()]=v.strip()
        clen=int(hdrs.get(b'content-length',b'0'))
        bodystart=e+4
        body=txt[bodystart:bodystart+clen]
        out.append("REQ "+reqline.decode('latin1'))
        for k,v in hdrs.items(): out.append("   %s: %s"%(k.decode(),v.decode('latin1')[:120]))
        pos=bodystart+clen
        # response
        e2=txt.find(b'\r\n\r\n', pos)
        if e2<0: break
        rhead=txt[pos:e2]
        if not rhead.startswith(b'HTTP/'):
            out.append("  [no response at %d]: %r"%(pos,rhead[:80]))
            break
        rl=rhead.split(b'\r\n')
        out.append("RESP "+rl[0].decode('latin1'))
        rh={}
        for L in rl[1:]:
            if b':' in L:
                k,v=L.split(b':',1); rh[k.strip().lower()]=v.strip()
        for k,v in rh.items(): out.append("   %s: %s"%(k.decode(),v.decode('latin1')[:140]))
        bs=e2+4
        if b'chunked' in rh.get(b'transfer-encoding',b''):
            # dechunk
            p=bs; body=bytearray()
            while True:
                le=txt.find(b'\r\n',p)
                if le<0: break
                try: sz=int(txt[p:le].split(b';')[0],16)
                except: break
                p=le+2
                if sz==0: break
                body+=txt[p:p+sz]; p+=sz+2
            body=bytes(body)
            out.append("   [chunked body %d bytes] head=%s"%(len(body), body[:120].hex()))
            pos=p
        else:
            clen=int(rh.get(b'content-length',b'0'))
            body=txt[bs:bs+clen]
            out.append("   [body %d bytes] head=%s"%(len(body), body[:160].hex()))
            pos=bs+clen
        m=re.match(rb'/api/chunk/([^/]+)/(\d+)', reqline)
        if m: paths.append((m.group(1).decode(), int(m.group(2)), len(body)))
        n+=1
        if pos>=len(txt): break

out.append("")
out.append("=== paths summary ===")
toks=collections.Counter(p[0] for p in paths)
out.append("tokens: %r"%dict(toks))
ids=[p[1] for p in paths]
out.append("num chunk reqs %d, id range %s..%s"%(len(ids), min(ids) if ids else -1, max(ids) if ids else -1))
out.append("ids: %r"%(sorted(set(ids))[:200]))
open('/home/zerotwo/isctf4/vs/_http.txt','w').write('\n'.join(out))
print("wrote", len(out))

#!/usr/bin/env python3
# acct.py -- strict byte accounting: does every captured TCP payload byte belong to
# the HTTP stream we parsed? Any surplus is an unexplained channel.
import pickle, re, sys
W='/home/zerotwo/isctf4/vs/'
conns=pickle.load(open(W+'_conns.pkl','rb'))
print("connections:",len(conns))

tot_c=0; tot_s=0
rows=[]
for rec in conns:
    key,c2s,s2c=rec
    tot_c+=len(c2s); tot_s+=len(s2c)
    rows.append((key,c2s,s2c))
print(f"sum c2s {tot_c}  sum s2c {tot_s}  TOTAL {tot_c+tot_s}")

# --- classify each connection ---
req_re=re.compile(rb'(GET|POST) (\S+) HTTP/1\.[01]')
http_bytes_c=0; http_bytes_s=0
nonhttp=[]
for key,c2s,s2c in rows:
    m=req_re.search(c2s)
    if not m:
        if len(c2s)+len(s2c)>0:
            nonhttp.append((key,len(c2s),len(s2c),c2s[:120],s2c[:120]))
        continue
    # server side: header + body
    hp=s2c.find(b'\r\n\r\n')
    if hp<0:
        nonhttp.append((key,len(c2s),len(s2c),c2s[:120],s2c[:120]))
        continue
    hdr_end=hp+4
    mlen=re.search(rb'Content-Length:\s*(\d+)', s2c[:hdr_end])
    blen=int(mlen.group(1)) if mlen else len(s2c)-hdr_end
    http_bytes_c+=len(c2s)
    http_bytes_s+=hdr_end+blen
    extra_s=len(s2c)-(hdr_end+blen)
    if extra_s>0:
        print(f"  [surplus s2c] {key} extra {extra_s} bytes: {s2c[hdr_end+blen:][:80]!r}")

print(f"\nHTTP-attributed: c2s {http_bytes_c}  s2c {http_bytes_s}  TOTAL {http_bytes_c+http_bytes_s}")
print(f"UNATTRIBUTED: c2s {tot_c-http_bytes_c}  s2c {tot_s-http_bytes_s}  "
      f"TOTAL {(tot_c-http_bytes_c)+(tot_s-http_bytes_s)}")
print(f"\nconnections with no HTTP request found: {len(nonhttp)}")
for k,a,b,c,s in nonhttp[:20]:
    print(f"  key={k} c2s={a} s2c={b}\n    c2s={c!r}\n    s2c={s!r}")

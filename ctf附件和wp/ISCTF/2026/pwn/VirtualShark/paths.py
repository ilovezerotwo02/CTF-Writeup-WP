import pickle, re, collections
start,chunks=pickle.load(open('/home/zerotwo/isctf4/vs/_chunks.pkl','rb'))
kept=pickle.load(open('/home/zerotwo/isctf4/vs/_conns.pkl','rb'))
paths=collections.Counter()
for key,cbuf,sbuf in kept:
    m=re.match(rb'^\x00?(GET|POST|PUT|HEAD) ([^ ]*) HTTP', cbuf)
    if m: paths[(m.group(1).decode(), m.group(2).decode())]+=1
    else: paths[('?', cbuf[:40].hex())]+=1
for k,v in paths.most_common(40):
    # normalize chunk ids
    kk=(k[0], re.sub(r'/\d+$','/<id>',k[1]))
    print(kk, v if kk==k else '')
print("=== unique normalized ===")
n=collections.Counter()
for k,v in paths.items():
    n[(k[0], re.sub(r'/\d+$','/<id>',k[1]))]+=v
for k,v in n.most_common(30): print(k,v)

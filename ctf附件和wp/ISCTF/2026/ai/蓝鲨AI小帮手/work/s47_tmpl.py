import json,collections,io
reps=collections.Counter()
n=0
for line in io.open("log.jsonl",encoding="utf-8",errors="replace"):
    line=line.strip()
    if not line: continue
    try: o=json.loads(line)
    except: continue
    n+=1
    r=o.get("r") or o.get("resp") or o
    if isinstance(r,dict):
        rep=r.get("reply")
        if isinstance(rep,str): reps[rep]+=1
print("lines",n,"unique replies",len(reps))
for k,v in reps.most_common(100): print("%4d | %s"%(v,k))

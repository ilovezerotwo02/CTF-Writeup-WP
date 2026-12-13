#!/usr/bin/env python3
# dump the order array so C programs can read it
import pickle, json
d = pickle.load(open("/home/zerotwo/isctf4/vs/_chunks.pkl","rb"))
st = d[0] if isinstance(d, tuple) else d
if isinstance(st, (bytes, bytearray)):
    st = json.loads(st)
order = st["order"]
open("/home/zerotwo/isctf4/vs/_order.txt","w").write("\n".join(str(x) for x in order))
print("order len", len(order), "head", order[:8])

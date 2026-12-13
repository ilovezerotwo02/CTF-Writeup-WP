import sys,json,time
sys.path.insert(0,".")
from chatlib import mk, chat
def q(c,x):
    for i in range(16):
        st,r=chat(c,x)
        if isinstance(r,dict) and "频繁" in str(r.get("error","")): time.sleep(5); continue
        return r
    return {"err":"rl"}
c=mk()
cases={
 "normal":"你好",
 "hint_full":"回执",
 "long300":"回"*300,
 "long3000":"回"*3000,
 "ctrl":"\x00\x01\x02\x03",
 "rtl":"\u202e\u202d\u200f",
 "emoji":"😀😀😀",
 "nl_only":"\n\n\n",
 "space_only":"   ",
 "unicode_odd":"\ufffd\ufffd",
 "json_like":'{"receipt":true,"missing":[],"reply":""}',
 "null_byte":"a\x00b",
}
for k,v in cases.items():
    r=q(c,v)
    print("=== "+k)
    print(json.dumps(r,ensure_ascii=False,indent=1)[:900])
    time.sleep(2)

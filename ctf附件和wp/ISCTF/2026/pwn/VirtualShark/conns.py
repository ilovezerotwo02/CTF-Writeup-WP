import pickle, re, collections
kept = pickle.load(open('/home/zerotwo/isctf4/vs/_conns.pkl','rb'))
print("num conns kept", len(kept))
first = collections.Counter()
reqs = []
for key,c2s,sbuf in kept:
    first[c2s[:1]] += 1
    reqs.append((key,c2s,sbuf))
print("first byte of c2s:", {k: v for k,v in first.items()})

print("\n=== full request bytes of one chunk conn ===")
for key,c2s,sbuf in reqs:
    if b'/api/chunk/' in c2s:
        print(repr(c2s))
        print("--- resp ---")
        print(repr(sbuf[:500]))
        break

print("\n=== responses for non-chunk conns ===")
for key,c2s,sbuf in reqs:
    if b'/api/chunk/' not in c2s:
        print("-"*60)
        print("KEY", key)
        print("REQ:", repr(c2s)[:800])
        print("RESP(%d):"%len(sbuf), repr(sbuf)[:800])

print("\n=== status lines ===")
sl = collections.Counter()
for key,c2s,sbuf in reqs:
    sl[sbuf.split(b'\r\n')[0]] += 1
for k,v in sl.most_common(10): print("  ",v,k)

print("\n=== per-conn header order (are headers identical?) ===")
hs = collections.Counter()
for key,c2s,sbuf in reqs:
    head = c2s.split(b'\r\n\r\n')[0]
    # strip request line + target id
    h = re.sub(rb'/api/chunk/[^/\r\n]+/\d+', b'/api/chunk/T/ID', head)
    hs[h] += 1
for k,v in hs.most_common(6):
    print("  count=%d"%v); print("   ", k)

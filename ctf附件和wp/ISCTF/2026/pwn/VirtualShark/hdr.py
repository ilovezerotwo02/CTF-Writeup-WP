import pickle, struct, collections, json

start,chunks=pickle.load(open('/home/zerotwo/isctf4/vs/_chunks.pkl','rb'))
j=json.loads(start)
order=j['order']
print("chunk_size",j['chunk_size'],"delay",j['delay_ms'],"order len",len(order),"uniq",len(set(order)))
print("chunk ids",len(chunks),"lens",collections.Counter(len(v) for v in chunks.values()))
lines=[]
for cid in sorted(chunks):
    b=chunks[cid]
    h=b[:28]
    lines.append("%3d len=%d hdr=%s | u8a=%d u8b=%d f8=%s u32_14=%d u32_18=%d tail6=%s" % (
        cid,len(b),h.hex(),b[4],b[5],b[6:14].hex(), struct.unpack_from('<I',b,14)[0],
        struct.unpack_from('<I',b,18)[0], b[22:28].hex()))
print("\n".join(lines[:10]))
print("...")
print("\n".join(lines[-5:]))
# check field consistency
print("field18 values:", collections.Counter(struct.unpack_from('<I',chunks[c],18)[0] for c in chunks).most_common(5))
print("field14 values:", collections.Counter(struct.unpack_from('<I',chunks[c],14)[0] for c in chunks).most_common(5))
print("bytes22-28 first 20:", [chunks[c][22:28].hex() for c in sorted(chunks)[:20]])
print("bytes6-14 first 20:", [chunks[c][6:14].hex() for c in sorted(chunks)[:20]])
print("byte4/5:", collections.Counter((chunks[c][4],chunks[c][5]) for c in chunks).most_common(5))
print("order[:30]",order[:30])
print("order_is_perm", sorted(order)==list(range(700)))

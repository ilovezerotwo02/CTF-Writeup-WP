"""Extract JSteg-style LSB data from taffy.jpg (baseline JPEG DCT decoder)."""
import struct, re, sys

d = open('taffy.jpg', 'rb').read()

# --- parse markers ---
i = 2
huff = {}      # (table_class, table_id) -> {(len,code):symbol}
comps = []
quant = {}
sos = None
while i < len(d) - 1:
    assert d[i] == 0xff, (hex(i), d[i:i+8].hex())
    m = d[i+1]
    if m == 0xd9:
        break
    ln = struct.unpack_from('>H', d, i+2)[0]
    payload = d[i+4:i+2+ln]
    if m == 0xdb:  # DQT
        j = 0
        while j < len(payload):
            pq_tq = payload[j]; j += 1
            tbl = list(payload[j:j+64]); j += 64
            quant[pq_tq & 15] = tbl
    elif m == 0xc0:  # SOF0
        bits, h, w, n = struct.unpack_from('>BHHB', payload, 0)
        for c in range(n):
            cid, hv, tq = struct.unpack_from('>BBB', payload, 6+3*c)
            comps.append((cid, hv >> 4, hv & 15, tq))
    elif m == 0xc4:  # DHT
        j = 0
        while j < len(payload):
            tc_th = payload[j]; j += 1
            counts = list(payload[j:j+16]); j += 16
            syms = list(payload[j:j+sum(counts)]); j += sum(counts)
            table = {}
            code = 0; k = 0
            for length, cnt in enumerate(counts, 1):
                for _ in range(cnt):
                    table[(length, code)] = syms[k]; k += 1
                    code += 1
                code <<= 1
            huff[(tc_th >> 4, tc_th & 15)] = table
    elif m == 0xda:  # SOS
        ns = payload[0]
        scan = []
        for c in range(ns):
            cid, td_ta = struct.unpack_from('>BB', payload, 1+2*c)
            scan.append((cid, td_ta >> 4, td_ta & 15))
        sos = (i+2+ln, scan)
        break
    i += 2 + ln

print('components', comps, 'huff tables', sorted(huff.keys()), 'SOS off', hex(sos[0]))

# --- entropy stream with byte unstuffing ---
raw = d[sos[0]:]
eoi = raw.rfind(b'\xff\xd9')
raw = raw[:eoi]
stream = bytearray()
j = 0
while j < len(raw):
    b = raw[j]
    if b == 0xff:
        nxt = raw[j+1] if j+1 < len(raw) else 0
        if nxt == 0x00:
            stream.append(0xff); j += 2; continue
        elif 0xd0 <= nxt <= 0xd7:   # restart marker
            j += 2; continue
        else:
            break
    stream.append(b); j += 1
print('entropy bytes', len(stream))

class BitReader:
    def __init__(self, data): self.data = data; self.pos = 0; self.bit = 0
    def get(self):
        if self.pos >= len(self.data): return 0
        v = (self.data[self.pos] >> (7 - self.bit)) & 1
        self.bit += 1
        if self.bit == 8: self.bit = 0; self.pos += 1
        return v
    def bits(self, n):
        v = 0
        for _ in range(n): v = (v << 1) | self.get()
        return v

def extend(v, s):
    if s == 0: return 0
    return v if v >= (1 << (s-1)) else v - (1 << s) + 1

def decode_symbol(br, table):
    code = 0
    for length in range(1, 17):
        code = (code << 1) | br.get()
        if (length, code) in table:
            return table[(length, code)]
    raise ValueError('bad huffman code')

br = BitReader(stream)
maxh = max(c[1] for c in comps); maxv = max(c[2] for c in comps)
mcus_x = (w + maxh*8 - 1)//(maxh*8)
mcus_y = (h + maxv*8 - 1)//(maxv*8)
coeffs = []          # all quantized coefficients in decode order
pred = {c[0]: 0 for c in comps}
for my in range(mcus_y):
    for mx in range(mcus_x):
        for cid, hh, vv, tq in comps:
            for _ in range(hh*vv):
                block = [0]*64
                # DC
                s = decode_symbol(br, huff[(0, scan[[x[0] for x in scan].index(cid)][1])])
                diff = extend(br.bits(s), s)
                pred[cid] += diff
                block[0] = pred[cid]
                # AC
                ac = huff[(1, scan[[x[0] for x in scan].index(cid)][2])]
                k = 1
                while k < 64:
                    rs = decode_symbol(br, ac)
                    r, sz = rs >> 4, rs & 15
                    if sz == 0:
                        if r == 15: k += 16; continue
                        break
                    k += r
                    if k < 64:
                        block[k] = extend(br.bits(sz), sz)
                        k += 1
                coeffs.append(block)
print('decoded blocks', len(coeffs), 'total coeffs', len(coeffs)*64)

def try_extract(name, take):
    bits = [c & 1 for c in take]
    out = bytearray()
    for i in range(0, len(bits)//8*8, 8):
        v = 0
        for b in bits[i:i+8]: v = (v << 1) | b
        out.append(v)
    print('---', name, 'bytes', len(out), 'head', out[:48].hex(' '))
    txt = ''.join(chr(c) if 32 <= c < 127 else '.' for c in out[:256])
    print('   ascii:', txt)
    for pat in [b'ISCTF', b'flag', b'taffy', b'CTF{']:
        p = out.find(pat)
        if p >= 0: print('   HIT', pat, 'at', p, out[p:p+80])
    return out

allc = [c for blk in coeffs for c in blk]
try_extract('all', allc)
try_extract('skipDC', [c for blk in coeffs for c in blk[1:]])
try_extract('skipDC_nonzero', [c for blk in coeffs for c in blk[1:] if c != 0])
try_extract('skipDC_not0not1', [c for blk in coeffs for c in blk[1:] if c not in (0, 1)])
open('jsteg_all.bin','wb').write(bits_to_bytes([c & 1 for c in allc])) if False else None

import os, re, struct, sys, zlib, glob

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import nbt

BASE = r"D:\桌面\笔记\src\isctf\misc\minecraft\saves\ISCTF"

def chunks(path):
    d = open(path, 'rb').read()
    for i in range(1024):
        off = struct.unpack_from('>I', d, i * 4)[0]
        if off == 0:
            continue
        start = (off >> 8) * 4096
        if start + 5 > len(d):
            continue
        length = struct.unpack_from('>I', d, start)[0]
        ctype = d[start + 4]
        payload = d[start + 5:start + 4 + length]
        if ctype & 0x80:
            continue  # external
        try:
            if ctype == 1:
                import gzip
                raw = gzip.decompress(payload)
            elif ctype == 2:
                raw = zlib.decompress(payload)
            elif ctype == 3:
                raw = payload
            else:
                continue
        except Exception as e:
            continue
        yield (i % 32, i // 32, raw)

def nbt_reader_from_raw(raw):
    r = nbt.Reader(raw)
    t = r.u8()
    r.string()
    return nbt.read_payload(r, t)


def strings(raw, minlen=4):
    return re.findall(rb'[\x20-\x7e]{%d,}' % minlen, raw)

pat = re.compile(rb'(flag|ISCTF|isctf|ctf\{|\{.{0,80}\})', re.I)

if __name__ == '__main__':
    for f in sorted(glob.glob(os.path.join(BASE, 'dimensions', 'minecraft', 'overworld', '**', '*.mca'), recursive=True)):
        hits = 0
        for cx, cz, raw in chunks(f):
            ss = strings(raw)
            found = [s for s in ss if pat.search(s)]
            if found:
                hits += 1
                print('==', os.path.basename(f), 'chunk', cx, cz)
                for s in found[:30]:
                    print('   ', s[:300])
        print('--', os.path.basename(f), 'chunks with hits:', hits)

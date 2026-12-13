import os, sys, re, json, glob, gzip, zipfile

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import scan_region as S
import nbt

BASE = r"D:\桌面\笔记\src\isctf\misc\minecraft"
SAVE = os.path.join(BASE, 'saves', 'ISCTF')
JAR = os.path.join(BASE, 'versions', 'ISCTF', 'ISCTF.jar')

NEEDLES = [b'ISCTF{', b'ctf{', b'Part 2', b'Part 3', b'Part2', b'Part3', 'flag'.encode()]

def report(where, hits):
    for h in hits:
        try:
            t = h.decode('utf-8')
        except Exception:
            t = h.decode('utf-8', 'replace')
        print(where, '::', t[:400].replace('\n', ' '))


def scan_bytes(tag, data):
    out = []
    for n in NEEDLES:
        for m in re.finditer(re.escape(n), data, re.I):
            s = max(0, m.start() - 120)
            e = min(len(data), m.end() + 200)
            out.append(data[s:e])
    if out:
        report(tag, out)


def main():
    try:
        sys.stdout.reconfigure(encoding='utf-8', errors='replace')
    except Exception:
        pass
    print('=== region chunks ===')
    for f in sorted(glob.glob(os.path.join(SAVE, 'dimensions', '**', '*.mca'), recursive=True)):
        for cx, cz, raw in S.chunks(f):
            scan_bytes(os.path.basename(f) + f'[{cx},{cz}]', raw)
    print('=== .dat files ===')
    for f in sorted(glob.glob(os.path.join(SAVE, '**', '*.dat'), recursive=True)):
        data = open(f, 'rb').read()
        if data[:2] == b'\x1f\x8b':
            data = gzip.decompress(data)
        scan_bytes(os.path.relpath(f, SAVE), data)
    print('=== json / text files ===')
    for f in sorted(glob.glob(os.path.join(SAVE, '**', '*.json'), recursive=True)):
        data = open(f, 'rb').read()
        scan_bytes(os.path.relpath(f, SAVE), data)
    print('=== jar entries (datapack/functions) ===')
    z = zipfile.ZipFile(JAR)
    for e in z.namelist():
        if e.endswith('/'):
            continue
        try:
            data = z.read(e)
        except Exception:
            continue
        scan_bytes('JAR:' + e, data)
    z.close()

main()

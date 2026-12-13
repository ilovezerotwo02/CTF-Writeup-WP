# -*- coding: utf-8 -*-
"""用已保存的 CDN 直链 + curl 分块 Range 修补两个坏 entry"""
import os, struct, subprocess, zipfile

BASE = r'D:\桌面\wp\长城杯\2025\_repos'
SRC = os.path.join(BASE, 'att_fixed.zip')
OUT = os.path.join(BASE, 'att_patched.zip')
URLF = os.path.join(BASE, 'cdn_url.txt')
UA = 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/122.0 Safari/537.36'
CHUNK = 512 * 1024


def get_range(url, a, b, out):
    for k in range(8):
        p = subprocess.run(['curl.exe', '-s', '-f', '-A', UA, '--max-time', '90',
                            '-H', 'Range: bytes=%d-%d' % (a, b), '-o', out, url])
        if p.returncode == 0 and os.path.exists(out) and os.path.getsize(out) == b - a + 1:
            return True
        print('    retry %d %d-%d rc=%s' % (k + 1, a, b, p.returncode), flush=True)
    return False


def main():
    url = open(URLF).read().strip()
    z = zipfile.ZipFile(SRC)
    targets = ['PWN-ram_snoop.zip', '逆向工程-babygame.zip']
    raw = bytearray(open(SRC, 'rb').read())
    tmp = os.path.join(BASE, '_chunk.bin')
    for info in z.infolist():
        if info.filename not in targets:
            continue
        off = info.header_offset
        sig, ver, flag, method, t, d, crc, csize, usize, fnl, exl = struct.unpack('<4sHHHHHIIIHH', raw[off:off + 30])
        assert sig == b'PK\x03\x04'
        doff = off + 30 + fnl + exl
        print('%s dataoff=%d csize=%d' % (info.filename, doff, csize), flush=True)
        pos, end = doff, doff + csize
        ok = True
        while pos < end:
            stop = min(pos + CHUNK - 1, end - 1)
            if not get_range(url, pos, stop, tmp):
                ok = False
                break
            raw[pos:stop + 1] = open(tmp, 'rb').read()
            pos = stop + 1
            if (pos - doff) % (8 << 20) < CHUNK:
                print('   %d / %d' % (pos - doff, csize), flush=True)
        print('  %s %s' % ('done' if ok else 'FAILED', info.filename), flush=True)
        if not ok:
            return
    if os.path.exists(tmp):
        os.remove(tmp)
    open(OUT, 'wb').write(bytes(raw))
    print('written', OUT, len(raw), flush=True)
    print('testzip ->', zipfile.ZipFile(OUT).testzip(), flush=True)


if __name__ == '__main__':
    main()

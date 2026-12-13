# -*- coding: utf-8 -*-
"""用 curl 分块 Range 下载修补 att_fixed.zip 里两个坏 entry（PWN-ram_snoop.zip / 逆向工程-babygame.zip）"""
import os, re, struct, subprocess, sys, zipfile

BASE = r'D:\桌面\wp\长城杯\2025\_repos'
SRC = os.path.join(BASE, 'att_fixed.zip')
OUT = os.path.join(BASE, 'att_patched.zip')
UA = 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/122.0 Safari/537.36'
RELE = 'https://github.com/CTF-Archives/2025-CCB-CISCN-Quals/releases/download/attachments/attachments.zip'
CHUNK = 1 << 20


def resolve():
    p = subprocess.run(['curl.exe', '-sIL', '-A', UA, RELE], capture_output=True)
    txt = p.stdout.decode('utf-8', 'replace')
    for line in txt.splitlines():
        if line.lower().startswith('location: '):
            return line[10:].strip()
    raise SystemExit('no location header')


def get_range(url, a, b, out):
    """下载 [a,b] 闭区间到 out，失败重试 5 次"""
    for k in range(6):
        p = subprocess.run(['curl.exe', '-s', '-f', '-A', UA, '--max-time', '120',
                            '-H', 'Range: bytes=%d-%d' % (a, b), '-o', out, url])
        if p.returncode == 0 and os.path.exists(out) and os.path.getsize(out) == b - a + 1:
            return True
        print('    retry %d for %d-%d (rc=%s size=%s)' % (
            k + 1, a, b, p.returncode,
            os.path.getsize(out) if os.path.exists(out) else 'NA'))
    return False


def main():
    url = resolve()
    print('cdn ok, len', len(url))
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
        print('%s dataoff=%d csize=%d' % (info.filename, doff, csize))
        pos = doff
        end = doff + csize
        ok = True
        while pos < end:
            stop = min(pos + CHUNK - 1, end - 1)
            if not get_range(url, pos, stop, tmp):
                ok = False
                break
            data = open(tmp, 'rb').read()
            raw[pos:stop + 1] = data
            pos = stop + 1
            print('   %d / %d' % (pos - doff, csize))
        if not ok:
            print('  FAILED', info.filename)
            continue
        print('  done', info.filename)
    if os.path.exists(tmp):
        os.remove(tmp)
    open(OUT, 'wb').write(bytes(raw))
    print('written', OUT, len(raw))
    z2 = zipfile.ZipFile(OUT)
    print('testzip ->', z2.testzip())


if __name__ == '__main__':
    main()

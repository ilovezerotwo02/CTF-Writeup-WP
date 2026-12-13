#!/usr/bin/env python3
# -*- coding: utf-8 -*-
# Full-resolution spectrogram renders for visual inspection.
import numpy as np, struct, zlib, sys

VS = "/home/zerotwo/isctf4/vs"

def write_png(path, arr):
    """arr: uint8 2D (H,W) grayscale."""
    H, W = arr.shape
    raw = bytearray()
    for y in range(H):
        raw.append(0)
        raw.extend(arr[y].tobytes())
    def chunk(tag, data):
        c = struct.pack(">I", len(data)) + tag + data
        c += struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF)
        return c
    out = b"\x89PNG\r\n\x1a\n"
    out += chunk(b"IHDR", struct.pack(">IIBBBBB", W, H, 8, 0, 0, 0, 0))
    out += chunk(b"IDAT", zlib.compress(bytes(raw), 6))
    out += chunk(b"IEND", b"")
    open(path, "wb").write(out)

def load():
    d = open(VS + "/out.wav", "rb").read()
    i = 12
    while i + 8 <= len(d):
        sz = struct.unpack("<I", d[i+4:i+8])[0]
        if d[i:i+4] == b"data":
            return np.frombuffer(d[i+8:i+8+sz], dtype="<i2")
        i += 8 + sz + (sz & 1)
    raise SystemExit("no data")

def render(sig, fname, nfft, hop, fmax, drange, maxh, maxw):
    """sig float64 mono. Renders 0..fmax Hz spectrogram."""
    fs = 48000
    win = np.hanning(nfft).astype(np.float64)
    nb = nfft // 2 + 1
    hi = min(nb, int(round(fmax / (fs / nfft))) + 1)
    ncol = (len(sig) - nfft) // hop + 1
    # pool columns to maxw
    pool = max(1, ncol // maxw)
    cols = []
    for c in range(0, ncol, pool):
        s = c * hop
        seg = sig[s:s+nfft]
        if len(seg) < nfft:
            break
        X = np.fft.rfft(seg * win)
        cols.append(np.abs(X[:hi]))
    M = np.array(cols).T            # (hi, ncols)
    M = 20 * np.log10(M + 1e-12)
    M -= M.max()
    M = np.clip((M + drange) / drange, 0, 1)
    img = (M * 255).astype(np.uint8)
    # freq pooling to maxh
    h = img.shape[0]
    if h > maxh:
        p = int(np.ceil(h / maxh))
        img = img[: (h // p) * p].reshape(-1, p, img.shape[1]).max(axis=1)
    img = img[::-1]                  # low freq at bottom
    write_png(fname, np.ascontiguousarray(img))
    print(fname, "shape", img.shape, "ncol", ncol, "pool", pool, "hi_bin", hi)

def main():
    x = load().astype(np.float64)
    L = x[0::2]; R = x[1::2]
    S = (L + R) / 2.0
    D = (L - R) / 2.0
    print("frames", len(L))

    # 1) full band 0-24k, whole 192 s
    render(S, VS + "/IMG_S_full24k.png", 2048, 3072, 24000, 70, 1100, 3200)
    # 2) 0-8k whole duration, fine time
    render(S, VS + "/IMG_S_8k.png", 4096, 1024, 8000, 75, 700, 3200)
    # 3) D channel 0-8k whole duration
    render(D, VS + "/IMG_D_8k.png", 4096, 1024, 8000, 75, 700, 3200)
    # 4) high band only 8-24k (does any HF energy exist?)
    render(S, VS + "/IMG_S_hi8_24k.png", 4096, 2048, 24000, 70, 700, 3200)
    # 5) D 0-3k, very fine
    render(D, VS + "/IMG_D_3k.png", 8192, 2048, 3000, 80, 900, 3200)

main()

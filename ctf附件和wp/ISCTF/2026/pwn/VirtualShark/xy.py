#!/usr/bin/env python3
"""xy.py -- reinterpret the stereo PCM as a 2D trajectory instead of audio.

Hypothesis: 9219456 stereo frames = 9219456 (x, y) points.  In a VR system the
"memory fragments" could be hand-controller poses, i.e. the flag written by a
pen trajectory.  L and R are highly correlated (0.889) yet not identical, which
is exactly what a smooth 2D curve looks like when its two coordinates are read
as two audio channels.

Renders density plots of (L,R), (L,D), (S,D) and a raw polyline of the first N
points, all as PNG written by hand (no pillow in this environment).
"""
import struct, zlib, math
import numpy as np

SR = 48000
WAV = "/home/zerotwo/isctf4/vs/out2.wav"


def write_png(path, gray, W, H):
    """gray: 2D uint8 array (H rows, W cols)."""
    raw = bytearray()
    for y in range(H):
        raw.append(0)
        raw += gray[y].tobytes()
    def chunk(tag, data):
        return (struct.pack(">I", len(data)) + tag + data
                + struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF))
    png = (b"\x89PNG\r\n\x1a\n"
           + chunk(b"IHDR", struct.pack(">IIBBBBB", W, H, 8, 0, 0, 0, 0))
           + chunk(b"IDAT", zlib.compress(bytes(raw), 6))
           + chunk(b"IEND", b""))
    open(path, "wb").write(png)
    print("wrote %s  %dx%d" % (path, W, H))


def density(xs, ys, W, H, xr, yr, logscale=True):
    acc = np.zeros((H, W), dtype=np.float64)
    xi = ((xs - xr[0]) / (xr[1] - xr[0]) * (W - 1)).astype(np.int64)
    yi = ((ys - yr[0]) / (yr[1] - yr[0]) * (H - 1)).astype(np.int64)
    ok = (xi >= 0) & (xi < W) & (yi >= 0) & (yi < H)
    np.add.at(acc, (yi[ok], xi[ok]), 1.0)
    if logscale:
        acc = np.log1p(acc)
    m = acc.max()
    if m <= 0:
        m = 1.0
    img = (acc / m * 255.0).astype(np.uint8)
    return img[::-1]          # flip so +y is up


def main():
    with open(WAV, "rb") as f:
        f.seek(44)
        pcm = np.frombuffer(f.read(), dtype="<i2")
    frames = pcm.reshape(-1, 2)
    L = frames[:, 0].astype(np.float64)
    R = frames[:, 1].astype(np.float64)
    N = len(L)
    print("frames=%d  L range %d..%d  R range %d..%d" %
          (N, L.min(), L.max(), R.min(), R.max()))

    S = (L + R) * 0.5
    D = (L - R) * 0.5

    # ---- 1. density of (L,R) at 1/16 decimation ----
    for dec, tag in ((16, "d16"), (64, "d64")):
        xs = L[::dec]
        ys = R[::dec]
        img = density(xs, ys, 1200, 1200, (-33000, 33000), (-33000, 33000))
        write_png("/home/zerotwo/isctf4/vs/XY_LR_%s.png" % tag, img, 1200, 1200)

    # ---- 2. density of (L,D) and (S,D) ----
    dec = 16
    img = density(L[::dec], D[::dec], 1200, 1200, (-33000, 33000), (-30000, 30000))
    write_png("/home/zerotwo/isctf4/vs/XY_LD_d16.png", img, 1200, 1200)
    img = density(S[::dec], D[::dec], 1200, 1200, (-33000, 33000), (-30000, 30000))
    write_png("/home/zerotwo/isctf4/vs/XY_SD_d16.png", img, 1200, 1200)

    # ---- 3. raw polyline of first 20000 frames (very zoomed) ----
    def polyline(xs, ys, W, H, xr, yr):
        acc = np.zeros((H, W), dtype=np.uint8)
        xi = ((xs - xr[0]) / (xr[1] - xr[0]) * (W - 1))
        yi = ((ys - yr[0]) / (yr[1] - yr[0]) * (H - 1))
        for a in range(len(xi) - 1):
            x0, y0, x1, y1 = xi[a], yi[a], xi[a + 1], yi[a + 1]
            steps = int(max(abs(x1 - x0), abs(y1 - y0))) + 1
            if steps > 4000:
                steps = 4000
            for t in range(steps + 1):
                px = int(x0 + (x1 - x0) * t / steps)
                py = int(y0 + (y1 - y0) * t / steps)
                if 0 <= px < W and 0 <= py < H:
                    acc[H - 1 - py, px] = 255
        return acc

    n = 20000
    xr = (L[:n].min(), L[:n].max())
    yr = (R[:n].min(), R[:n].max())
    img = polyline(L[:n], R[:n], 1000, 1000, xr, yr)
    write_png("/home/zerotwo/isctf4/vs/XY_LR_poly20k.png", img, 1000, 1000)

    # ---- 4. statistics that separate "trajectory" from "audio" ----
    print("\n--- trajectory diagnostics ---")
    # a pen trajectory has bounded velocity and low acceleration; audio is oscillatory
    for name, v in (("L", L), ("R", R), ("S", S), ("D", D)):
        d1 = np.diff(v[:200000])
        d2 = np.diff(d1)
        print("%s: rms %.1f  mean|d1| %.1f  mean|d2| %.1f  d2/d1 %.3f  #sign-changes(d1) %d/%d"
              % (name, np.sqrt((v[:200000] ** 2).mean()), np.abs(d1).mean(),
                 np.abs(d2).mean(), np.abs(d2).mean() / max(np.abs(d1).mean(), 1e-9),
                 int((np.diff(np.sign(d1)) != 0).sum()), len(d1)))

    # ---- 5. decimate to a pen-trace sample rate and look for letters ----
    # if it is a pen plot, consecutive points should be close; check step size dist
    for dec in (16, 48, 480, 4800):
        xs = L[::dec]
        ys = R[::dec]
        st = np.hypot(np.diff(xs), np.diff(ys))
        print("dec %5d  n=%7d  step mean %9.1f  median %9.1f  p99 %9.1f  max %9.1f"
              % (dec, len(xs), st.mean(), np.median(st), np.percentile(st, 99), st.max()))


if __name__ == "__main__":
    main()

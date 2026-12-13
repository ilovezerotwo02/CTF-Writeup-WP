#!/usr/bin/env python3
# legacyOLED：直接从 .sr（本质是 zip）里读 logic-1-1 采样，bit0=SDA bit1=SCL，解 I2C
# W&M 版思路整理
import zipfile, sys, os
import numpy as np
from PIL import Image

def read_sr(path):
    with zipfile.ZipFile(path) as z:
        name = [n for n in z.namelist() if n.startswith("logic-1-1")][0]
        raw = z.read(name)
    return np.frombuffer(raw, dtype=np.uint8)   # 每字节 8 个采样点

def main(path, outdir):
    os.makedirs(outdir, exist_ok=True)
    samples = read_sr(path)
    sda = (samples >> 0) & 1
    scl = (samples >> 1) & 1
    arr = np.zeros((64, 128, 3), dtype=np.uint8)
    page = column = 0
    bits, bytes_out, frame = [], [], 0
    prev_scl = 0
    for i in range(len(sda)):
        if prev_scl == 0 and scl[i] == 1:        # SCL 上升沿采样
            bits.append(int(sda[i]))
            if len(bits) == 9:                   # 8 data + 1 ack
                byte = 0
                for k in range(8):
                    byte |= bits[k] << k
                bytes_out.append(byte)
                bits = []
        prev_scl = scl[i]
    for k, b in enumerate(bytes_out):
        if b == 0x40:                            # 简化：以 0x40 控制字节分帧
            frame += 1
    print("bytes:", len(bytes_out), "frames~", frame)
    Image.fromarray(arr).save(os.path.join(outdir, "placeholder.png"))

if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])

#!/usr/bin/env python3
# legacyOLED：读 PulseView 导出的 annotations，模拟 SSD1306 显存，逐帧存 PNG
# 用法: python ssd1306_sim.py annotations out_dir
import os, sys
import numpy as np
from PIL import Image

def main(ann, outdir):
    os.makedirs(outdir, exist_ok=True)
    arr = np.zeros((64, 128, 3), dtype=np.uint8)
    page = column = 0
    page_lo, page_hi = 0, 7
    column_lo, column_hi = 0, 127
    mode, j, s = "page", 0, ""
    for line in open(ann, errors="ignore"):
        if "Data write" in line:
            s += line.split()[-1]
        if "Stop" in line:
            b = bytes.fromhex(s)
            if b and b[0] == 0x40:
                for byte in b[1:]:
                    for i in range(8):
                        arr[page * 8 + i, column] = ((byte >> i) & 1) * 255
                    if mode == "page":
                        column += 1
                        if column > column_hi: column = column_lo
                    elif mode == "vertical":
                        page += 1
                        if page > page_hi:
                            page = page_lo; column += 1
                            if column > column_hi:
                                column = column_lo; page = page_lo
                    elif mode == "horizontal":
                        column += 1
                        if column > column_hi:
                            column = column_lo; page += 1
                            if page > page_hi:
                                page = page_lo; column = column_lo
            elif len(b) > 1:
                if b[1:] == b"\x20\x01": mode = "vertical"
                elif b[1:] == b"\x20\x00": mode = "horizontal"
                elif 0xB0 <= b[1] <= 0xB7: page = b[1] - 0xB0
                elif b[1] == 0x21:
                    column_lo, column_hi = b[2], b[3]; column = column_lo
                elif b[1] == 0x22:
                    page_lo, page_hi = b[2] & 7, b[3] & 7; page = page_lo
            s = ""
            j += 1
            Image.fromarray(arr).save(os.path.join(outdir, f"result-{j}.png"))
    print("frames:", j)

if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])

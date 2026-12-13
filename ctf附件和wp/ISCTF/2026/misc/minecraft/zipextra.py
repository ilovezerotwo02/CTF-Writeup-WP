import sys, zipfile
sys.stdout.reconfigure(encoding="utf-8", errors="replace")
z = zipfile.ZipFile(r"E:\BaiduNetdiskDownload\ISCTF.zip")
for info in z.infolist():
    if info.extra and info.extra[:2] == b"\x0a\x00":
        print("==", info.filename, "size", info.file_size)
        print("   extra hex:", info.extra.hex())
        print("   extra repr:", info.extra)
        print("   ascii:", "".join(chr(b) if 32 <= b < 127 else "." for b in info.extra))
        print("   comment:", info.comment)
        print("   date:", info.date_time, "flag_bits:", hex(info.flag_bits), "create_system:", info.create_system)
        print("   external_attr:", hex(info.external_attr))

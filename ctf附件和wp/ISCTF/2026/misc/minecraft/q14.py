import sys, os, zipfile
sys.stdout.reconfigure(encoding="utf-8", errors="replace")
z = zipfile.ZipFile(r"E:\BaiduNetdiskDownload\ISCTF.zip")
for i in z.infolist():
    print(f"{i.file_size:>12,}  {i.filename}")

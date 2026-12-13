import zipfile,sys
sys.stdout.reconfigure(encoding="utf-8",errors="replace")
z=zipfile.ZipFile(r"E:\BaiduNetdiskDownload\ISCTF.zip")
for i in z.infolist():
    n=i.filename
    if "datapack" in n.lower() or n.lower().endswith(".zip"):
        print(i.file_size, n)
print("---- saves entries ----")
for i in z.infolist():
    if i.filename.startswith(".minecraft/saves/"):
        print(i.file_size, i.filename)

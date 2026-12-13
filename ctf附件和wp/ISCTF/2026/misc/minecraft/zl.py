import zipfile,sys
sys.stdout.reconfigure(encoding="utf-8",errors="replace")
z=zipfile.ZipFile(r"E:\BaiduNetdiskDownload\ISCTF.zip")
names=z.namelist()
print("total entries:",len(names))
for n in names:
    ln=n.lower()
    if "datapack" in ln or ln.endswith("data.zip") or "saves/" in ln and ("region" in ln or "data" in ln) is False:
        pass
# print all entries
for n in names:
    print(n)

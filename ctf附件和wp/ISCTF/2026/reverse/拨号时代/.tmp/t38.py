import zipfile

z = zipfile.ZipFile('../题目附件.zip')
print(len(z.infolist()))
for i in z.infolist():
    print(repr(i.filename), i.file_size, i.compress_size)

import re
p = r'D:\桌面\笔记\src\isctf\misc\minecraft\end_poem.txt'
txt = open(p, encoding='utf-8').read()
codes = re.findall(r'§(.)', txt)
print('codes:', codes)
hexs = ''.join(codes)
print('hex:', hexs)
b = bytes.fromhex(hexs)
print('bytes:', b)
print('ascii:', b.decode('latin-1'))

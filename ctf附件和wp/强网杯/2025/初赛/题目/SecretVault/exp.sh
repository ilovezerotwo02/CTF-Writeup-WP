#!/bin/sh
# SecretVault：Connection 头里列出 X-User，让代理把它当 hop-by-hop 删掉
TARGET="http://39.106.47.249:33002"
TOKEN="<your JWT>"

curl -sv "$TARGET/dashboard" \
  -H "Cookie: token=$TOKEN" \
  -H "Connection: close, X-User"

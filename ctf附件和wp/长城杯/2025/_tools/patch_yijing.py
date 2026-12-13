# -*- coding: utf-8 -*-
"""把蚁景网安实验室的 WP（yijing.md）并入 build_quals.py 的 Q 表"""
import io, os

p = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'build_quals.py')
t = io.open(p, encoding='utf-8').read()

# 1) 注册来源
a = "    'wx_halfinal.md':  ('微信公众号 NKPlayers/N0wayBack', 'https://mp.weixin.qq.com/s/0e8avtn3o_jZJbh3UDUdzw'),"
b = a + "\n    'yijing.md':       ('蚁景网安实验室', 'https://www.yijinglab.com/specialized/20260116083502'),"
assert a in t
t = t.replace(a, b)

rep = [
 ("('moling.md',126,None),('sunny.md',411,None),('aristore.md',368,None)]",
  "('moling.md',126,None),('sunny.md',411,None),('aristore.md',368,None),('yijing.md',53,113)]"),
 ("('sunny.md',15,62),('havoc.md',10,164)]",
  "('sunny.md',15,62),('havoc.md',10,164),('yijing.md',116,143)]"),
 ("('moyuin.md',576,652),('havoc.md',165,237)]",
  "('moyuin.md',576,652),('havoc.md',165,237),('yijing.md',144,239)]"),
 ("('moyuin.md',653,903),('sunny.md',63,242)]",
  "('moyuin.md',653,903),('sunny.md',63,242),('yijing.md',240,263)]"),
 ("('moyuin.md',144,444),('havoc.md',268,343)]",
  "('moyuin.md',144,444),('havoc.md',268,343),('yijing.md',266,349)]"),
 ("('luoying.md',78,102),('havoc.md',240,267)]",
  "('luoying.md',78,102),('havoc.md',240,267),('yijing.md',350,None)]"),
]
for x, y in rep:
    assert x in t, x[:50]
    t = t.replace(x, y)

io.open(p, 'w', encoding='utf-8').write(t)
print('patched build_quals.py')

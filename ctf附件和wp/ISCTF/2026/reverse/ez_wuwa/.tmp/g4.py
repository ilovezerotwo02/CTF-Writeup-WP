import sys, re
sys.path.insert(0, '.')
from g import G

g = G()
print('## start'); print(g.send('1'))
print('## route'); print(g.send('1'))
print('## seahorse'); print(g.send('1'))
print('## now attack 1'); print(g.send('1'))
print('## next'); print(g.send('1'))
g.close()

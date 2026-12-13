import sys

sys.stdout.reconfigure(encoding='utf-8')
p = r'.tmp\dexdump\sources\cn\blueshark\dial\MainActivity.java'
t = open(p, encoding='utf-8').read()
i = t.find('patch.lua"')
print(t[i - 400:])

import re
d = open('page_index.html', encoding='utf-8').read()
print("LEN", len(d))
print("=== data- attrs ===")
for m in sorted(set(re.findall(r'data-[a-z-]+="[^"]*"', d))):
    print(m)
print("=== 系统状态 block ===")
i = d.find('系统状态')
print(d[i-200:i+700] if i >= 0 else "not found")

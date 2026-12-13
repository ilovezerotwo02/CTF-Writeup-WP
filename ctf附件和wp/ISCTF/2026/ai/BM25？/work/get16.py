import re, requests, sys
B="http://110.42.47.164:32005"
s=requests.Session(); s.headers["User-Agent"]="Mozilla/5.0"
p=s.get(B+"/article/16",timeout=20).text
# 提取正文纯文本
body=re.search(r'(?s)<div class="prose">(.*?)</div>\s*</article>',p)
t=body.group(1) if body else p
t=re.sub(r'<[^>]+>','',t)
t=re.sub(r'\n{3,}','\n\n',t)
print(t.strip()[:1500])

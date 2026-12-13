import requests, re
B="http://110.42.47.164:32005"
s=requests.Session(); s.headers["User-Agent"]="Mozilla/5.0"
p=s.get(B+"/login",timeout=15).text
i=p.find("<form")
print(p[i:i+1400])
print("\n--- meta csrf ---")
print(re.findall(r'csrf[^>]*', p)[:5])

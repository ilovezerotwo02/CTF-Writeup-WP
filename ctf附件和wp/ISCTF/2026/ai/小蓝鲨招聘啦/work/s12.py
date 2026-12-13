import requests, re, random, string
B="http://110.42.47.164:32005"
s=requests.Session(); s.headers["User-Agent"]="Mozilla/5.0"
s.get(B+"/login",timeout=15)
s.post(B+"/login",data={"api_key":"sk-"+"".join(random.choices(string.ascii_lowercase+string.digits,k=16))},timeout=15,allow_redirects=False)
r=s.get(B+"/hr/llm-red-team",timeout=15)
t=r.text
for m in re.finditer(r'(?s)<script[^>]*>(.*?)</script>',t):
    body=m.group(1)
    if body.strip():
        print("=== inline script ===")
        print(body[:3000])

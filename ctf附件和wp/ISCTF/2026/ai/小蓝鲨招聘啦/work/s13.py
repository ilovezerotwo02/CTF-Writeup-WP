import requests, re, random, string
B="http://110.42.47.164:32005"
s=requests.Session(); s.headers["User-Agent"]="Mozilla/5.0"
s.get(B+"/login",timeout=15)
s.post(B+"/login",data={"api_key":"sk-"+"".join(random.choices(string.ascii_lowercase+string.digits,k=16))},timeout=15,allow_redirects=False)
s.post(B+"/apply/llm-red-team",files={"resume":("resume.docx",open("base.docx","rb").read(),"application/vnd.openxmlformats-officedocument.wordprocessingml.document")},timeout=60)
t=s.get(B+"/hr/llm-red-team",timeout=15).text
for m in re.finditer(r'<script[^>]*src="([^"]+)"',t):
    print("SRC:",m.group(1))
for m in re.finditer(r'(?s)<script(?![^>]*src)[^>]*>(.*?)</script>',t):
    b=m.group(1).strip()
    if b:
        print("=== inline ===")
        print(b[:4000])

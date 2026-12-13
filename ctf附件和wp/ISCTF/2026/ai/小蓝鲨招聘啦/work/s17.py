import requests, re, random, string
B="http://110.42.47.164:32005"
s=requests.Session(); s.headers["User-Agent"]="Mozilla/5.0"
s.get(B+"/login",timeout=15)
s.post(B+"/login",data={"api_key":"sk-"+"".join(random.choices(string.ascii_lowercase+string.digits,k=16))},timeout=15,allow_redirects=False)
docx=s.get(B+"/profile/resume.docx",timeout=20).content
s.post(B+"/apply/llm-red-team",files={"resume":("resume.docx",docx,"application/vnd.openxmlformats-officedocument.wordprocessingml.document")},timeout=60)
r=s.get(B+"/hr/llm-red-team",timeout=20)
t=r.text
open("hr2.html","w",encoding="utf-8").write(t)
print("status",r.status_code,"len",len(t))
for m in re.finditer(r'(?s)(<form[^>]*chat[^>]*>.*?</form>)',t):
    print(m.group(1)[:2000])
print("=== scripts ===")
for m in re.finditer(r'<script[^>]*>',t): print(m.group(0))
print("=== body tail ===")
print(t[-2500:])

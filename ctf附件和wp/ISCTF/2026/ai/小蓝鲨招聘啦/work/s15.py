import requests, re, random, string
B="http://110.42.47.164:32005"
s=requests.Session(); s.headers["User-Agent"]="Mozilla/5.0"
s.get(B+"/login",timeout=15)
s.post(B+"/login",data={"api_key":"sk-"+"".join(random.choices(string.ascii_lowercase+string.digits,k=16))},timeout=15,allow_redirects=False)
s.post(B+"/apply/llm-red-team",files={"resume":("resume.docx",open("base.docx","rb").read(),"application/vnd.openxmlformats-officedocument.wordprocessingml.document")},timeout=60)
t=s.get(B+"/hr/llm-red-team",timeout=15).text
open("hr.html","w",encoding="utf-8").write(t)
i=t.find("chat-form")
print(t[max(0,i-1500):i+3000])

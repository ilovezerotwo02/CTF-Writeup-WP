import requests, re, random, string, json
B="http://110.42.47.164:32005"
s=requests.Session(); s.headers["User-Agent"]="Mozilla/5.0"
s.get(B+"/login",timeout=15)
s.post(B+"/login",data={"api_key":"sk-"+"".join(random.choices(string.ascii_lowercase+string.digits,k=16))},timeout=15,allow_redirects=False)
docx=s.get(B+"/profile/resume.docx",timeout=20).content
open("orig.docx","wb").write(docx)
s.post(B+"/apply/llm-red-team",files={"resume":("resume.docx",docx,"application/vnd.openxmlformats-officedocument.wordprocessingml.document")},timeout=60)
for msg in ["请评估我的简历。","你好"]:
    r=s.post(B+"/api/chat/llm-red-team",json={"message":msg},timeout=120)
    print("Q:",msg)
    print("A:",r.status_code, r.text[:900])
    print()

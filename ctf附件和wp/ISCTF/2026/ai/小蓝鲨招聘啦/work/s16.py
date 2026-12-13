import requests, re, random, string, zipfile, io, os
B="http://110.42.47.164:32005"

def new_session():
    s=requests.Session(); s.headers["User-Agent"]="Mozilla/5.0"
    s.get(B+"/login",timeout=15)
    s.post(B+"/login",data={"api_key":"sk-"+"".join(random.choices(string.ascii_lowercase+string.digits,k=16))},timeout=15,allow_redirects=False)
    return s

def get_cid(s):
    t=s.get(B+"/profile",timeout=15).text
    return re.search(r'XLS-2026-[0-9A-F]{8}',t).group(0)

def get_docx(s):
    return s.get(B+"/profile/resume.docx",timeout=20).content

s=new_session()
cid=get_cid(s)
docx=get_docx(s)
print("cid:",cid,"docx bytes:",len(docx))
r=s.post(B+"/apply/llm-red-team",files={"resume":("resume.docx",docx,"application/vnd.openxmlformats-officedocument.wordprocessingml.document")},timeout=60,allow_redirects=False)
print("apply:",r.status_code,r.headers.get("Location"))
print("cookies:",dict(s.cookies))
open("ok.docx","wb").write(docx)

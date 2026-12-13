import zipfile, re
z=zipfile.ZipFile("resume.docx")
print(z.namelist())
x=z.read("word/document.xml").decode("utf-8")
t=re.sub(r'<[^>]+>','\n',x)
t=re.sub(r'\n\s*\n+','\n',t)
print(t.strip()[:1500])

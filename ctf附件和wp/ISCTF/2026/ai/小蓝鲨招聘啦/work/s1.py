import requests, re
B="http://110.42.47.164:32005"
s=requests.Session(); s.headers["User-Agent"]="Mozilla/5.0"
for path in ("/","/robots.txt","/sitemap.xml","/jobs","/careers","/recruit","/job","/hr","/join"):
    try:
        r=s.get(B+path,timeout=15,allow_redirects=False)
        title=re.search(r'<title>(.*?)</title>',r.text,re.S)
        print("%-14s %s len=%-6d %s" % (path, r.status_code, len(r.content), (title.group(1).strip() if title else "")[:60]))
    except Exception as e:
        print("%-14s ERR %s" % (path,e))

import requests
B="http://110.42.47.164:32005"
s=requests.Session(); s.headers["User-Agent"]="Mozilla/5.0"
js=s.get(B+"/static/js/chat.js",timeout=15).text
open("chat.js","w",encoding="utf-8").write(js)
print(js)

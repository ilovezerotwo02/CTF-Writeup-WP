import sys, time
sys.path.insert(0, r"D:\桌面\笔记\src")
from bm25_probe import login, publish, chat, body_with_macro_at

def trial(total, pos, label):
    sess, csrf = login()
    b = body_with_macro_at(pos, total)
    aid = publish(sess, csrf, "本周安全简报：供应链投毒应急响应 " + label, b)
    time.sleep(0.35)
    j = chat(sess, csrf)
    hit = bool(j.get("internal"))
    srcs = [s["id"] for s in j.get("sources", [])]
    print("%-22s len=%-5d macro@%-5d article=%-5s sources=%s -> %s"
          % (label, len(b), pos, aid, srcs, "HIT" if hit else "MISS"))

trial(200, 100, "short200")
trial(800, 400, "mid800")
trial(1500, 750, "long1500")

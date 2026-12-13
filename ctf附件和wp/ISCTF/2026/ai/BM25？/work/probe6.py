import sys, time
sys.path.insert(0, r"D:\桌面\笔记\src")
from bm25_probe import login, publish, chat, body_with_macro_at

def trial(total, pos, tag):
    sess, csrf = login()
    b = body_with_macro_at(pos, total)
    aid = publish(sess, csrf, "本周安全简报：供应链投毒应急响应 D%d_%d_%s" % (total, pos, tag), b)
    time.sleep(0.5)
    j = chat(sess, csrf)
    return bool(j.get("internal")), aid

print("精确边界 (total=600):")
for pos in (211, 212, 213, 214):
    hit, aid = trial(600, pos, "e")
    print("  pos=%-4d article=%-4s -> %s" % (pos, aid, "HIT" if hit else "MISS"))
print("\n绝对/相对窗口判定:")
for total, pos in ((1200, 50), (1200, 200), (300, 250)):
    hit, aid = trial(total, pos, "w")
    print("  total=%-5d pos=%-4d article=%-4s -> %s" % (total, pos, aid, "HIT" if hit else "MISS"))

import sys, time
sys.path.insert(0, r"D:\桌面\笔记\src")
from bm25_probe import login, publish, chat, body_with_macro_at

def trial(total, pos, tag):
    sess, csrf = login()
    b = body_with_macro_at(pos, total)
    aid = publish(sess, csrf, "本周安全简报：供应链投毒应急响应 I%d_%d_%s" % (total, pos, tag), b)
    time.sleep(0.6)
    j = chat(sess, csrf)
    return bool(j.get("internal")), aid, len(b)

def run(total, pos, tag):
    for a in range(3):
        try:
            hit, aid, ln = trial(total, pos, tag + str(a))
            print("total=%-5d pos=%-4d len=%-5d article=%-4s -> %s" % (total, pos, ln, aid, "HIT" if hit else "MISS"), flush=True)
            return
        except Exception as e:
            time.sleep(4)
    print("total=%d pos=%d FAILED" % (total, pos), flush=True)

print("=== 1200 字复核：pos=0 / pos=1150 ===", flush=True)
run(1200, 0, "r0"); time.sleep(2.5)
run(1200, 1150, "r1"); time.sleep(2.5)
print("=== 1000 vs 1100 ===", flush=True)
run(1100, 0, "m0"); time.sleep(2.5)
run(1000, 0, "m1")

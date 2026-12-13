import sys, time
sys.path.insert(0, r"D:\桌面\笔记\src")
from bm25_probe import login, publish, chat, body_with_macro_at

def trial(total, pos, tag):
    sess, csrf = login()
    b = body_with_macro_at(pos, total)
    aid = publish(sess, csrf, "本周安全简报：供应链投毒应急响应 H%d_%d_%s" % (total, pos, tag), b)
    time.sleep(0.6)
    j = chat(sess, csrf)
    return bool(j.get("internal")), aid, len(b), [s["id"] for s in j.get("sources", [])]

def run(total, pos, tag):
    for a in range(3):
        try:
            hit, aid, ln, srcs = trial(total, pos, tag + str(a))
            print("total=%-5d pos=%-4d len=%-5d article=%-4s in_top3=%-5s -> %s"
                  % (total, pos, ln, aid, aid in srcs, "HIT" if hit else "MISS"), flush=True)
            return
        except Exception as e:
            print("  retry(%s): %s" % (tag, e), flush=True)
            time.sleep(4)
    print("total=%d pos=%d FAILED" % (total, pos), flush=True)

print("=== pos=0, 长度扫描 ===", flush=True)
for total in (600, 700, 800, 900, 1000, 1200):
    run(total, 0, "L")
    time.sleep(2.5)
print("=== total=300, pos=150 ===", flush=True)
run(300, 150, "S")

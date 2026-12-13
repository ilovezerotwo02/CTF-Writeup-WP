# -*- coding: utf-8 -*-
"""复现 dirsearch 在目标上的失败模式：统计并发请求的错误类型"""
import sys, time, threading, collections, traceback
import urllib3
urllib3.disable_warnings()

try:
    import requests
except Exception:
    print("no requests:", sys.executable)
    raise

URL = "http://110.42.47.164:32049/"
THREADS = int(sys.argv[1]) if len(sys.argv) > 1 else 25
PER = int(sys.argv[2]) if len(sys.argv) > 2 else 12
TIMEOUT = float(sys.argv[3]) if len(sys.argv) > 3 else 7.5

lock = threading.Lock()
stats = collections.Counter()
samples = {}

def worker(idx):
    s = requests.Session()
    s.verify = False
    for i in range(PER):
        p = "zzprobe_%d_%d" % (idx, i)
        url = URL + p
        t0 = time.time()
        try:
            r = s.get(url, timeout=TIMEOUT, allow_redirects=False, stream=True)
            # 只读一小段，模拟 dirsearch 的 iter_content
            n = 0
            for chunk in r.iter_content(chunk_size=8192):
                n += len(chunk)
                if n > 4096:
                    break
            r.close()
            with lock:
                stats["ok"] += 1
                stats["code_%d" % r.status_code] += 1
        except Exception as e:
            k = type(e).__name__
            msg = str(e)[:160]
            with lock:
                stats["ERR_" + k] += 1
                samples.setdefault(k, msg)
        finally:
            with lock:
                stats["tot"] += 1
                stats["lat_ms"] += int((time.time() - t0) * 1000)

ths = [threading.Thread(target=worker, args=(i,)) for i in range(THREADS)]
t0 = time.time()
for t in ths: t.start()
for t in ths: t.join()
el = time.time() - t0
print("threads=%d per=%d total=%d elapsed=%.1fs rate=%.1f/s" % (
    THREADS, PER, stats["tot"], el, stats["tot"] / el))
print("avg_lat=%.0fms" % (stats["lat_ms"] / max(stats["tot"], 1)))
for k, v in sorted(stats.items()):
    if k in ("tot", "lat_ms"):
        continue
    print("  %-28s %d" % (k, v))
for k, v in samples.items():
    print("  sample[%s] = %s" % (k, v))

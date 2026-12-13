# -*- coding: utf-8 -*-
"""验证假设：RemoteDisconnected 是否来自 keep-alive 套接字复用"""
import sys, time, requests, urllib3
urllib3.disable_warnings()

URL = "http://110.42.47.164:32049/"
N = 15

def trial(label, mk_session, header=None):
    ok = err = 0
    errs = {}
    for i in range(N):
        s = mk_session()
        h = {"Connection": "close"} if header else {}
        try:
            r = s.get(URL + "zz_%s_%d" % (label, i), headers=h, timeout=8, stream=True)
            for _ in r.iter_content(4096):
                break
            r.close()
            ok += 1
        except Exception as e:
            err += 1
            errs[type(e).__name__] = errs.get(type(e).__name__, 0) + 1
        finally:
            try: s.close()
            except Exception: pass
    print("%-26s ok=%2d err=%2d %s" % (label, ok, err, errs))

# A: 每次新建 Session，无 Connection:close
trial("fresh-session", lambda: requests.Session())

# B: 每次新建 Session + Connection: close
trial("fresh-session+close", lambda: requests.Session(), header=True)

# C: 同一 Session 复用（模拟 dirsearch 行为）
shared = requests.Session()
trial("shared-session", lambda: shared)

# D: 同一 Session + Connection: close
shared2 = requests.Session()
trial("shared-session+close", lambda: shared2, header=True)

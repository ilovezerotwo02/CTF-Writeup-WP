#!/usr/bin/env python3
# Forge / RW：拉取侧信道样本
import json
import sys
import urllib.request

URL = sys.argv[1] if len(sys.argv) > 1 else "http://10.10.10.233:5000"

MSG = b"Not your keys, not your coins!"


def post(path, obj):
    req = urllib.request.Request(
        URL + path,
        data=json.dumps(obj).encode(),
        headers={"Content-Type": "application/json"},
    )
    with urllib.request.urlopen(req) as r:
        return json.loads(r.read().decode())


def get(path):
    with urllib.request.urlopen(URL + path) as r:
        return json.loads(r.read().decode())


def main():
    pk = get("/api/pubkey")
    print("[*] pubkey:", pk)

    print("[*] set_param")
    print(post("/api/set_param", {"kbits": 240, "train": 100, "ncount": 400}))

    print("[*] train ...")
    data = post("/api/train", {})
    items = data["results"] if isinstance(data, dict) and "results" in data else data
    print(f"[*] got {len(items)} samples")

    # 按耗时升序，取最快的前 60 个（k 偏小）
    items.sort(key=lambda x: x["cost"])
    picked = items[:60]

    with open("sigs.json", "w") as f:
        json.dump({"msg": MSG.decode(), "pubkey": pk, "sigs": picked}, f, indent=2)
    print("[+] wrote sigs.json")
    print("[*] next: sage solve.sage")


if __name__ == "__main__":
    main()

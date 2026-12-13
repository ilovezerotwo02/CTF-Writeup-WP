import random
import time

flag = open("flag.txt", "rb").read().strip()

random.seed(int(time.time()))
key = bytes(random.getrandbits(8) for _ in range(len(flag)))
ct = bytes(a ^ b for a, b in zip(flag, key))
print(ct.hex())

"""用 NIST AES-256-GCM 官方测试向量验证 aesgcm.py 是否真的正确。
若这里失败，之前 400 万组 hits=0 全部作废。
"""
import sys

sys.path.insert(0, '.tmp')
sys.stdout.reconfigure(encoding='utf-8')

import aesgcm

print('aesgcm file:', aesgcm.__file__)
print('exports:', [n for n in dir(aesgcm) if not n.startswith('_')])

H = bytes.fromhex

# --- 用例 1：GCM 规范 Test Case 13 (AES-256, 空明文) ---
# K = 0^256, IV = 0^96, P = "", A = ""  ->  T = 530f8afbc74536b9a963b4f1c4cb738b
k = bytes(32)
iv = bytes(12)
ct, tag = aesgcm.gcm_encrypt(k, iv, b'', b'')
print('case13 enc: ct=%s tag=%s' % (ct.hex(), tag.hex()))
print('  expect tag=530f8afbc74536b9a963b4f1c4cb738b ->',
      'OK' if tag.hex() == '530f8afbc74536b9a963b4f1c4cb738b' else 'FAIL')

# --- 用例 2：Test Case 14 (AES-256, 16 字节全零明文) ---
# 同上 K/IV，P = 0^128 -> C = cea7403d4d606b6e074ec5d3baf39d18, T = d0d1c8a799996bf0265b98b5d48ab919
ct, tag = aesgcm.gcm_encrypt(k, iv, bytes(16), b'')
print('case14 enc: ct=%s tag=%s' % (ct.hex(), tag.hex()))
print('  expect ct =cea7403d4d606b6e074ec5d3baf39d18 ->',
      'OK' if ct.hex() == 'cea7403d4d606b6e074ec5d3baf39d18' else 'FAIL')
print('  expect tag=d0d1c8a799996bf0265b98b5d48ab919 ->',
      'OK' if tag.hex() == 'd0d1c8a799996bf0265b98b5d48ab919' else 'FAIL')

# --- 用例 3：Test Case 15 (AES-256, 64 字节全零明文) ---
expected_ct = ('522dc1f099567d07f47f37a32a84427d643a8cdcbfe5c0c97598a2bd2555d1aa'
               '8cb08e48590dbb3da7b08b1056828838c5f61e6393ba7a0abcc9f662898015ad')
expected_tag = 'b094dac5d93471bdec1a502270e3cc6c'
ct, tag = aesgcm.gcm_encrypt(k, iv, bytes(64), b'')
print('case15 enc: ct ok =', ct.hex() == expected_ct, ' tag ok =', tag.hex() == expected_tag)
if ct.hex() != expected_ct:
    print('  got ct =', ct.hex())
if tag.hex() != expected_tag:
    print('  got tag=', tag.hex())

# --- 往返 + 负面 ---
for n in (0, 1, 15, 16, 17, 37, 64, 100):
    m = bytes(range(n))
    c, t = aesgcm.gcm_encrypt(k, iv, m, b'aad')
    r = aesgcm.gcm_decrypt(k, iv, c, t, b'aad')
    assert r == m, 'roundtrip fail n=%d' % n
print('roundtrip 8 sizes: OK')

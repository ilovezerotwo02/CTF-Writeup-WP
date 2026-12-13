import base64
import hashlib
import json
import struct

CT = ("RDZPMQABsE3XPHkeb3MvYNj5br766Qfe1eYPnlFgJrM4dKZZAptIZUy8xtwxBbeyzmfnq2XXGRD3+Hm2qFPr0zF7"
      "+A5yP1zX72mNS65vwE38HH+pWFUAmpH/3hl6ubs4acjnEO0NLbtnoIhCqf6u+qfSJVdHihFJye+6nb/sXQuWg8vHXu"
      "DCA+STukrLpLaKPx3DxFHwDYB36KiAHsLWJKYf0RdkDINX38ynH36TWO0FRTrwUSTjgtgtdMpfJ2t92zWVNrYvc1UUc"
      "Q+d75NFmlHphK1ObW4IpC34FH79/vG68AqGdotK+qI6/1synTzkKjSq1+29ty/Wv4dGy4boGPfc8HqNMIIKnQLRy93N"
      "zbS8gDUAtQpYZv1MIsqnqtShJBi1l+BsuBQDpa1/Pe6mTW/7V4nJ4+qQkW2/giUIZO8YQI42NCHAWjo=")
data = base64.b64decode(CT)
print('len', len(data))
print('head', data[:32].hex())
assert data[:4] == b'D6O1'
rsalen = struct.unpack('<H', data[4:6])[0]
print('rsalen', rsalen)
rsa_ct = data[6:6 + rsalen]
off = 6 + rsalen
nonce = data[off:off + 12]
off += 12
i = struct.unpack('<H', data[off:off + 2])[0]
off += 2
rest = data[off:]
print('nonce', nonce.hex())
print('i', i, 'remaining', len(rest))
print('rest', rest.hex())
open('d6o1.bin', 'wb').write(data)
open('rsa_ct.bin', 'wb').write(rsa_ct)

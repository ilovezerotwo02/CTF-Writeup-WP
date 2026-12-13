import hashlib
KEY = bytes.fromhex('67e6096a85ae67bb72f36e3c3af54fa57f520e518c68059babd9831f19cde05b')
target = bytes.fromhex('a2eed8873a159a9c1a39b0503668a59093934838aa04adc50d513e82322dae7a')
print('sha256(zero) =', hashlib.sha256(bytes(32)).hexdigest())
print('sha256(target) =', hashlib.sha256(target).hexdigest())

import pickle
obj = pickle.load(open('/home/zerotwo/isctf4/vs/_chunks.pkl','rb'))
print(type(obj))
if isinstance(obj, tuple):
    print("tuple len", len(obj))
    for i,o in enumerate(obj):
        print(i, type(o), (len(o) if hasattr(o,'__len__') else ''))
        if hasattr(o,'keys'):
            print("  keys", list(o.keys())[:10])
        else:
            print("  repr", repr(o)[:300])

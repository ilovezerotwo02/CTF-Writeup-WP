import importlib.util
print({m:bool(importlib.util.find_spec(m)) for m in ['angr','z3','unicorn']})

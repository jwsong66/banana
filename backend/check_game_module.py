import importlib
m = importlib.import_module('app.api.game')
print('Shop symbols:', [n for n in dir(m) if 'Shop' in n or 'shop' in n])
print('api obj:', getattr(m, 'api', None))
print('routes summary:')
try:
    for rule in getattr(m, 'api').resources:
        print(rule)
except Exception:
    print('could not list resources')

import json, pprint, geom
from colors import COL
blobs = json.load(open('blobs.json'))
params = {k: v for k, v in geom.P.items()}
t = open('macro_template.py').read()
t = t.replace('__PARAMS__', pprint.pformat(params, width=100))
t = t.replace('__COLORS__', pprint.pformat({k: tuple(round(c, 3) for c in v) for k, v in COL.items()}, width=100))
t = t.replace('__GROUPS__', pprint.pformat(geom.GROUPS, width=100))
t = t.replace('__BLOBS__', '{\n' + ''.join('    %r: %r,\n' % (k, v) for k, v in blobs.items()) + '}')
open('Bede_wheel_pants.FCMacro', 'w').write(t)
print(len(t)//1024, 'KB')

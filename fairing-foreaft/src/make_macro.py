"""Write Fairing_foreaft.FCMacro: the FreeCAD macro with both libraries and the precomputed ear outlines inside.
Also checks that the build works without shapely (as in FreeCAD) and gives the same parts."""
import sys, os, json, builtins
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import foreaft_lib as FL
PL = FL.PL
VERSION = sys.argv[1] if len(sys.argv) > 1 else 'fa-v02'
m = FL.FAModel()
parts = m.build()
prof = {k: [list(map(list, v[0])), list(map(list, v[1])), v[2]] for k, v in m.ear_profiles.items()}
vols = {n: m.K.volume(s) for n, s in parts.items()}
# rebuild with shapely blocked and the outlines injected
real_import = builtins.__import__
def no_shapely(name, *a, **k):
    if name.startswith('shapely'):
        raise ImportError('blocked for the test')
    return real_import(name, *a, **k)
builtins.__import__ = no_shapely
try:
    m2 = FL.FAModel()
    m2.ear_profiles = {k: (v[0], v[1], v[2]) for k, v in prof.items()}
    p2 = m2.build()
finally:
    builtins.__import__ = real_import
worst = max(abs(m.K.volume(p2[n]) - vols[n]) for n in vols)
print('parts %d, largest volume difference without shapely %.2e in3' % (len(vols), worst))
pl_src = open(PL.__file__).read()
fa_src = open(FL.__file__).read()
head = open(os.path.join(HERE, 'macro_head_foreaft.py')).read()
out = (head.replace('__VERSION__', VERSION).replace('__PL_SOURCE__', repr(pl_src)).replace('__FA_SOURCE__', repr(fa_src))
       .replace('__EAR_JSON__', repr(json.dumps(prof))).replace('__EAR_PARAMS_JSON__', repr(json.dumps(FL.FA_DEFAULTS))))
dst = os.path.join(HERE, 'Fairing_foreaft.FCMacro')
open(dst, 'w', encoding='utf-8').write(out)
compile(out, dst, 'exec')
print('wrote', dst, len(out))

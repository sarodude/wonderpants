import math, zlib, base64, tempfile, os
import cadquery as cq
from cadquery import Vector as V
from OCP.BRepTools import BRepTools
from OCP.BRep import BRep_Builder
from OCP.TopoDS import TopoDS_Shape
import geom
from export import to_mm_mirror      # same transform used for the stored parts
ns = {}
exec(open('Bede_wheel_pants.FCMacro').read(), ns)
assert not ns['_HAVE_FC']
def load(name):
    d = zlib.decompress(base64.b64decode(ns['BLOBS'][name]))
    fn = tempfile.mktemp(suffix='.brep'); open(fn, 'wb').write(d)
    s = TopoDS_Shape(); BRepTools.Read_s(s, fn, BRep_Builder()); os.remove(fn)
    return cq.Shape.cast(s)
stored = {n: load(n) for n in ns['BLOBS']}
parts = geom.build()
worst = 0
for beta in [0, 11, 22, 33, 44]:
    m, links = ns['motions'](beta)
    ref = geom.posed(parts, beta)
    for n, s in stored.items():
        g = ns['GROUPS'].get(n)
        if g:
            k = m[g]
            if k[0] == 'rot':
                _, ax, ang, c = k
                s = s.rotate(V(*c), V(*c) + V(*ax), ang)      # FreeCAD Placement(base 0, Rotation(ax,ang), centre c)
            else:
                s = s.translate(V(*k[1]))
        r = to_mm_mirror(ref[n])
        sym = s.cut(r).Volume() + r.cut(s).Volume()
        rel = sym / r.Volume()
        worst = max(worst, rel)
        if rel > 1e-6: print('MISMATCH', beta, n, rel)
    (AR, BR), (AL, BL) = geom.link_points(beta)
    fy = lambda q: (q[0], -q[1], q[2])
    for nm, (A, B) in (('Link37', (AR, BR)), ('Link36', (AL, BL)), ('Link37_Aft', (fy(AR), fy(BR))), ('Link36_Aft', (fy(AL), fy(BL)))):
        a, b = links[nm]
        ea = math.dist(a, (-A[0]*25.4, A[1]*25.4, A[2]*25.4)); eb = math.dist(b, (-B[0]*25.4, B[1]*25.4, B[2]*25.4))
        worst = max(worst, ea, eb)
    print('beta', beta, 'ok', flush=True)
print('worst relative mismatch', worst)

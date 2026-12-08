import geom, zlib, base64, json, io, os, tempfile
import cadquery as cq
from cadquery import Vector as V
from OCP.BRepTools import BRepTools
from OCP.gp import gp_Trsf, gp_Pnt, gp_Ax2, gp_Dir
from OCP.BRepBuilderAPI import BRepBuilderAPI_Transform
from OCP.TopTools import TopTools_FormatVersion
IN = 25.4
parts = geom.build()

def to_mm_mirror(s):
    t = gp_Trsf(); t.SetMirror(gp_Ax2(gp_Pnt(0,0,0), gp_Dir(1,0,0)))   # mirror x
    s = cq.Shape.cast(BRepBuilderAPI_Transform(s.wrapped, t, True).Shape())
    return s.scale(IN)

mm = {n: to_mm_mirror(s) for n, s in parts.items()}
blobs = {}
for n, s in mm.items():
    fn = tempfile.mktemp(suffix='.brep')
    BRepTools.Write_s(s.wrapped, fn, False, False, TopTools_FormatVersion.TopTools_FormatVersion_VERSION_1)
    blobs[n] = base64.b64encode(zlib.compress(open(fn, 'rb').read(), 9)).decode()
    os.remove(fn)
print('payload KB', sum(len(b) for b in blobs.values()) // 1024)
json.dump(blobs, open('blobs.json', 'w'))

# STEP of the closed assembly with names and colours
from colors import COL
asm = cq.Assembly(name='Bede_US3750986_wheel_pants')
for n, s in mm.items():
    asm.add(s, name=n, color=cq.Color(*COL[n.replace('_Aft', '')]))
(AR, BR), (AL, BL) = geom.link_points(0)
fy = lambda q: (q[0], -q[1], q[2])
for n, (A, B) in (('Link37', (AR, BR)), ('Link36', (AL, BL)), ('Link37_Aft', (fy(AR), fy(BR))), ('Link36_Aft', (fy(AL), fy(BL)))):
    asm.add(to_mm_mirror(geom.link_shape(A, B)), name=n, color=cq.Color(*COL[n.replace('_Aft', '')]))
asm.save('Bede_wheel_pants_closed.step')
print('step KB', os.path.getsize('Bede_wheel_pants_closed.step') // 1024)

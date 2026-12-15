"""STEP files of the fore/aft concept, closed and open, in FreeCAD's frame (mm, nose toward -Y, as the macros)."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import foreaft_lib as FL
import cadquery as cq
m = FL.FAModel(); m.build()
for lab, t in (('closed', m.t_closed()), ('open', m.t_open())):
    asm = cq.Assembly(name='foreaft_' + lab)
    for n, s in sorted(m.posed(t).items()):
        asm.add(cq.Workplane().add(m.K.to_world(s)), name=n)
    asm.save('foreaft_%s.step' % lab)
    print(lab, os.path.getsize('foreaft_%s.step' % lab))

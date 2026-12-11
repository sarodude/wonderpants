import sys; import os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import demo_lib as D
m=D.DemoModel(); parts=m.build()
worst=0
for b in [185+i*1.5 for i in range(17)]+[m.D]:
    cp=m.coupler_points(b)
    ps={n:m.pose_one(n,parts[n],b) for n in ('LinkIR_F','LinkTR_F','ShellRight')}
    cR=m.coupler_shape(*cp['CouplerR'],'CouplerR')
    for a,c in (('LinkIR_F','LinkTR_F'),):
        v=ps[a].intersect(ps[c]).Volume()
        if v>2e-5: print(b,a,c,'%.2e'%v,flush=True)
    i=ps['ShellRight'].intersect(cR); v=i.Volume()
    if v>2e-5:
        bb=i.BoundingBox(); print(b,'coupler-shell %.2e'%v,[round(x,2) for x in (bb.xmin,bb.xmax,bb.ymin,bb.ymax,bb.zmin,bb.zmax)],flush=True)
print('done')

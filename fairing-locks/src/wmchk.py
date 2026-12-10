import sys; sys.path.insert(0,'/home/claude/fd')
import parallel_lock_lib as L, cadquery as cq
m=L.Model({},L.CQK()); parts=m.build(); K=m.K
def apply(s,mo):
    if mo is None: return s
    if mo[0]=='move': return s.translate(cq.Vector(*mo[1]))
    _,ax,deg,c=mo; c=cq.Vector(*c); return s.rotate(c,c+cq.Vector(*ax),deg)
worst=0
for b in [0,7,60,150,209.5]:
    for n,s in parts.items():
        if n.startswith('Coupler'): continue
        a=K.to_world(m.pose_one(n,s,b)); w=apply(K.to_world(s),m.world_motion(n,b))
        d=max(abs(x-y) for x,y in zip(a.Center().toTuple(),w.Center().toTuple()))
        bb1,bb2=a.BoundingBox(),w.BoundingBox()
        d=max(d,abs(bb1.xmin-bb2.xmin),abs(bb1.zmax-bb2.zmax),abs(bb1.ymin-bb2.ymin))
        worst=max(worst,d)
print('world motion mismatch (mm) %.2e'%worst)
W={n:K.to_world(s).Center() for n,s in parts.items() if n in('ShellRight','ShellLeft','Strut13','Wheel15','FixedShell','Bulkhead17','Bulkhead18')}
for n,c in W.items(): print(n,'x %.0f y %.0f z %.0f'%(c.x,c.y,c.z))

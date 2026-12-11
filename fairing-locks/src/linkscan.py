import sys; sys.path.insert(0,'/home/claude/fd')
import parallel_lock_lib as L
m=L.Model({},L.CQK()); parts=m.build(); f=parts['FixedShell']; worst=0
for b in [180+i for i in range(0,30)]+[m.D]:
    for n in [k for k in parts if k.startswith('Link')]:
        v=m.pose_one(n,parts[n],b).intersect(f).Volume(); worst=max(worst,v)
        if v>2e-6: print(b,n,'%.2e'%v,flush=True)
print('worst %.2e'%worst)

import sys; sys.path.insert(0,'/home/claude/fd')
import parallel_lock_lib as L, math
m=L.Model({},L.CQK()); parts=m.build()
f=parts['FixedShell']; worst=0
# transmission angle
mn=180
for i in range(0,221):
    d=min(i,m.D); P=m.crank_pin(d,1); A=m.rocker_tip(m.swing(d),1); T=m.T
    v1=(P[0]-A[0],P[1]-A[1]); v2=(T[0]-A[0],T[1]-A[1])
    ang=math.degrees(math.acos((v1[0]*v2[0]+v1[1]*v2[1])/math.hypot(*v1)/math.hypot(*v2)))
    if 10<d<m.D-10: mn=min(mn,ang,180-ang)
print('min transmission angle (mid-travel) %.1f'%mn, flush=True)
import numpy as np
for b in sorted(set([x*4.0 for x in range(0,55)]+list(np.arange(60,140,1.0))+[m.D])):
    for n in ('ShellRight','ShellLeft'):
        a=m.pose_one(n,parts[n],b)
        v=a.intersect(f).Volume(); worst=max(worst,v)
        if v>2e-5: print(b,n,'%.2e'%v,flush=True)
    if n=='ShellLeft':
        v=m.pose_one('ShellRight',parts['ShellRight'],b).intersect(m.pose_one('ShellLeft',parts['ShellLeft'],b)).Volume()
        if v>2e-5: print(b,'R-L shells %.2e'%v,flush=True)
print('worst %.2e'%worst)

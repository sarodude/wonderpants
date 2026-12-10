import sys; sys.path.insert(0,'/home/claude/fd')
import parallel_lock_lib as L, math
def tmin(ov):
    try: m=L.Model(ov,L.CQK())
    except Exception as e: return None
    mn=180; at=None
    for i in range(0,int(m.D)+1,2):
        d=i; P=m.crank_pin(d,1); A=m.rocker_tip(m.swing(d),1); T=m.T
        v1=(P[0]-A[0],P[1]-A[1]); v2=(T[0]-A[0],T[1]-A[1])
        ang=math.degrees(math.acos((v1[0]*v2[0]+v1[1]*v2[1])/math.hypot(*v1)/math.hypot(*v2)))
        if 12<d<m.D-12 and min(ang,180-ang)<mn: mn=min(ang,180-ang); at=d
    return mn,at,m.crank_r,m.coupler
print('base',tmin({}))
for rd in (250,254,258,262,266):
  for cx in (1.3,1.5,1.7):
    for cz in (-0.6,-0.45,-0.3):
        r=tmin({'rocker_arm_deg':rd,'crank_x':cx,'crank_dz':cz})
        if r and r[0]>36: print(rd,cx,cz,'%.1f at %d  crank %.2f coupler %.2f'%r)

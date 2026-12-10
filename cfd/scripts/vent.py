import numpy as np
d=np.load('caseB/surf_344.npz'); C,S,Cp=d['Cf'],d['Sf'],d['Cp']
IN=0.0254; zs=0.25*IN
X=C[:,0]; xs=np.linspace(X.min(),X.max(),120); dx=xs[1]-xs[0]
def line(mask):
    out=[]
    for x in xs:
        m=mask&(np.abs(X-x)<dx)
        out.append(Cp[m].mean() if m.any() else np.nan)
    return np.array(out)
split=line(np.abs(C[:,2]-zs)<0.004)          # right side split line (mirror is the same)
keel=line((C[:,1]<0.004)&(C[:,2]<0))
ok=~np.isnan(split)&~np.isnan(keel)
xs,split,keel=xs[ok],split[ok],keel[ok]
dl=np.gradient(xs)/IN  # inches of seam per station (approx, along x)
# seam lengths: account for curvature roughly by 1.1
def cp_int(gs,gk,Av,cpv=-0.42, Cd=0.62):
    els=[(2*gs*dl*1.1,split),(gk*dl*1.1,keel),(np.array([Av]),np.array([cpv]))]
    A=np.concatenate([e[0] for e in els]); P=np.concatenate([e[1] for e in els])
    lo,hi=P.min(),P.max()
    for _ in range(80):
        c=(lo+hi)/2; f=(A*np.sign(P-c)*np.sqrt(np.abs(P-c))).sum()
        if f>0: lo=c
        else: hi=c
    return c
print('split-line Cp max %.2f, keel Cp max %.2f; seam lengths ~ %.0f in each'%(np.nanmax(split),np.nanmax(keel),dl.sum()*1.1))
# shell load coefficients (right shell) from case B
sh=C[:,2]<zs; ext=(Cp[sh,None]*S[sh]).sum(0); In=(-S[sh]).sum(0)
q=10127.0  # 250 KIAS
def load(c): F=(ext+c*In)*q/4.448; return F[1],F[2]
print('vent area per pant (in2) | unsealed (split .012, keel .040) | split .012, keel sealed | seals leaking .003 both')
for Av in (0,0.5,1,2,3,4,6,8):
    r=[]
    for gs,gk in ((0.012,0.04),(0.012,0.0),(0.003,0.003)):
        c=cp_int(gs,gk,Av); o,v=load(c); r.append('Cp_i %+.2f out %+4.0f down %+4.0f'%(c,o,-v))
    print('%4.1f | '%Av+' | '.join(r))

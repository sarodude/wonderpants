import sys, math, json; sys.path.insert(0,'/home/claude/fd')
import parallel_lock_lib as L
import numpy as np
m=L.Model({},L.CQK()); P=m.P; Lk=P['link_L']; rp=P['pinion_r']
c=json.load(open('/tmp/shell_c.json'))
UF=1.5
STATION_SHARE=0.60    # any one link station designed for 60% of the shell's in-plane load
DRIVE_SHARE=0.75      # either drive designed for 75% of the total drive torque
W=2.1                 # lb, shell mass (PETG prototype estimate; glass shell similar)
q250=10127/4.448*0.0254**2*144   # not used
def motion_dir(th):  # unit vector of shell motion (out, up) per rad of swing
    f=math.radians(th-P['link_preset_deg']); return np.array([math.cos(f), math.sin(f)])
def link_dir(th):
    f=math.radians(th-P['link_preset_deg']); return np.array([math.sin(f), -math.cos(f)])
def dth_dd(d,h=0.05):
    a,b=max(0,d-h),min(m.D,d+h); return (m.swing(b)-m.swing(a))/(b-a)
def arm(pt,a,b):
    a=np.array(a);b=np.array(b);pt=np.array(pt); u=(b-a)/np.linalg.norm(b-a); r=pt-a
    return abs(r[0]*u[1]-r[1]*u[0])
def station(F_xz, th, Mfrac=STATION_SHARE):
    """in-plane load F (out, up) applied at shell centroid, link station share; returns link axial T,I and perp force"""
    F=np.array(F_xz)*Mfrac
    e=link_dir(th); n=motion_dir(th)
    th0=th; f=math.radians(th-P['link_preset_deg'])
    AT=np.array(m.T)+Lk*e; AI=np.array(m.I)+Lk*e
    rc=np.array([c['cx'],c['cz']])+np.array(m.shell_move(th))
    # unknowns fT, fI (tension +, force on shell = -f*e... take along e), Q along n at AT
    A=np.array([[e[0],e[1],0],[e[0],e[1],0],[n[0],n[1],0]]).T
    def cross(r,v): return r[0]*v[1]-r[1]*v[0]
    M=np.array([[e[0],e[0],n[0]],[e[1],e[1],n[1]],[cross(AT-AT,e),cross(AI-AT,e),cross(AT-AT,n)]])
    rhs=-np.array([F[0],F[1],cross(rc-AT,F)])
    fT,fI,Q=np.linalg.solve(M,rhs)
    return fT,fI,Q
cases={}
def lc(name,th,F,aft=0.0,note=''):
    cases[name]=dict(th=th,F=F,aft=aft,note=note)
# closed (swing 0); F = (outboard, up) lbf limit per shell
lc('C1 closed 250 KIAS vented',0.0,(-90,55),0,'closing: into keel strip / split joint')
lc('C2 closed 250 KIAS vent blocked, nose leak (Cp_i=+1)',0.0,(401,-262),0,'opening: on the lock')
SW=m.swing_max()
for sl in (1,-1):
  for sv in (1,-1):
    lc('O1 open 120 KIAS flat plate lat %+d vert %+d'%(sl,sv),SW,(sl*144,sv*64),42,'flat-plate worst case')
lc('O2 open landing 15 g down',SW,(10.5,-15*W),10.5,'inertia')
lc('O3 open landing 15 g up',SW,(10.5,15*W),10.5,'inertia')
print('%-52s %7s %7s %7s %8s'%('case (limit, per shell)','link T','link I','perp','aft'))
res={}
for k,v in cases.items():
    fT,fI,Q=station(v['F'],v['th'])
    res[k]=(fT,fI,Q)
    print('%-52s %7.0f %7.0f %7.0f %8.0f'%(k,fT,fI,Q,v['aft']*STATION_SHARE))
# drive: link torque per shell = Q_total * L  (Q is per station share; use full)
print()
def lock_forces(d, th, F):
    """coupler force and stop force with crank at d, for full-shell load F, using DRIVE_SHARE"""
    n=motion_dir(th); tau=float(np.dot(F,n))*Lk*DRIVE_SHARE   # torque on outer link about T (lb.in)
    A=m.rocker_tip(th,1); Pn=m.crank_pin(d,1)
    fc=tau/arm(m.T,Pn,A)                                      # coupler force
    tc=fc*arm(m.C,Pn,A)                                       # crank torque (to stop / pinion)
    rstop=0.75*m.crank_r
    return tau,fc,tc,tc/rstop
for k in ('C2 closed 250 KIAS vent blocked, nose leak (Cp_i=+1)','C1 closed 250 KIAS vented'):
    tau,fc,tc,fs=lock_forces(0.0,0.0,np.array(cases[k]['F']))
    print('%-50s link torque %5.0f lb.in coupler %5.0f lbf crank torque %5.0f lb.in stop %5.0f lbf'%(k[:50],tau,fc,tc,fs))
for k in [k for k in cases if k.startswith('O')]:
    tau,fc,tc,fs=lock_forces(m.D,SW,np.array(cases[k]['F']))
    print('%-50s link torque %5.0f lb.in coupler %5.0f lbf crank torque %5.0f lb.in stop %5.0f lbf'%(k[:50],tau,fc,tc,fs))
# actuation over travel: realistic (sideslip 10 deg, 120 KIAS: 12 lbf lateral, weight, + vertical 10) and worst flat plate
print()
def rack_force(Fvec_fn, label):
    worst=0; at=0
    for i in range(1,int(m.D)):
        d=float(i); th=m.swing(d); n=motion_dir(th)
        Ffull=Fvec_fn(th)
        gen=abs(np.dot(Ffull,n))*Lk*dth_dd(d)   # crank torque per shell (lb.in), virtual work
        crank_t=gen*DRIVE_SHARE
        rack=2*crank_t/rp   # two cranks (both shells) per drive
        if rack>worst: worst,at=rack,d
    print('%-60s max rack force per drive %5.0f lbf (crank %3.0f deg); both drives together %5.0f lbf'%(label,worst,at,worst/DRIVE_SHARE))
    return worst
def worst_dir(th):  # resisting component maximised by choosing sign
    n=motion_dir(th); return np.array([144*np.sign(n[0]),64*np.sign(n[1])])
def realistic(th):
    n=motion_dir(th); return np.array([12*np.sign(n[0]), (W+10)*np.sign(n[1])])
rack_force(realistic,'realistic: 120 KIAS, 10 deg sideslip, weight + 10 lbf vertical')
rack_force(worst_dir,'worst: flat-plate 144 lbf side + 64 lbf vertical mid-travel')
print('ultimate factor', UF, 'rack travel %.2f in'%(rp*math.radians(m.D)))

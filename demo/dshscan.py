import sys; import os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import demo_lib as D
m=D.DemoModel(); parts=m.build(); f=parts['FixedShell']; worst=0
for b in [x*4.0 for x in range(0,53)]+[m.D]:
    R=m.pose_one('ShellRight',parts['ShellRight'],b); Lf=m.pose_one('ShellLeft',parts['ShellLeft'],b)
    for n,s in (('R',R),('L',Lf)):
        v=s.intersect(f).Volume(); worst=max(worst,v)
        if v>2e-5: print(b,n,'%.2e'%v,flush=True)
    v=R.intersect(Lf).Volume()
    if v>2e-5: print(b,'R-L %.2e'%v,flush=True)
print('worst %.2e'%worst)

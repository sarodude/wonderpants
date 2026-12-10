import sys; sys.path.insert(0,'/home/claude/fd')
import parallel_lock_lib as L
ov=eval(sys.argv[1]) if len(sys.argv)>1 else {}
m=L.Model(ov,L.CQK()); parts=m.build()
f=parts['FixedShell']; worst=0
for b in range(60,150,4):
    a=m.pose_one('ShellRight',parts['ShellRight'],b)
    v=a.intersect(f).Volume(); worst=max(worst,v)
    if v>2e-5: print(b,'swing %.1f'%m.swing(b),'%.2e'%v,flush=True)
print(ov,'worst %.2e'%worst)

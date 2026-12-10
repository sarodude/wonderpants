import sys,time; sys.path.insert(0,'/home/claude/fd')
import parallel_lock_lib as L
m=L.Model({},L.CQK()); parts=m.build()
for b in [float(a) for a in sys.argv[1:]]:
    t=time.time(); print(b,'swing %.1f'%m.swing(b), m.clashes(parts,b,quick=True) or 'clear','%.0fs'%(time.time()-t),flush=True)

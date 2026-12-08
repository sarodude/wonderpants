import sys, time; sys.path.insert(0,'/home/claude/fd')
import clamshell_lib as L
m=L.Model({},L.CQK()); parts=m.build()
for b in [float(a) for a in sys.argv[1:]]:
    t0=time.time(); print(b, m.clashes(parts,b,quick=(b>0)) or 'clear', '%.0fs'%(time.time()-t0), flush=True)

import sys, time; sys.path.insert(0,'/home/claude/fd')
import parallel_clamshell_lib as L
m=L.Model({},L.CQK()); parts=m.build()
quick = sys.argv[1]=='q'
for b in [float(a) for a in sys.argv[2:]]:
    t0=time.time(); print(b, m.clashes(parts,b,quick=quick) or 'clear', '%.0fs'%(time.time()-t0), flush=True)

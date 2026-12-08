import sys, time; sys.path.insert(0,'/home/claude/fd')
import clamshell_lib as L
m=L.Model({},L.CQK()); parts=m.build(); b=float(sys.argv[1]); t0=time.time()
print(b, m.clashes(parts,b) or 'clear', '%.0fs'%(time.time()-t0), flush=True)

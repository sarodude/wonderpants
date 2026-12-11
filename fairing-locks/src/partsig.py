import sys, json; sys.path.insert(0,'/home/claude/fd')
import parallel_lock_lib as L
m=L.Model({},L.CQK()); parts=m.build()
sig={n:[round(s.Volume(),7)]+[round(v,6) for v in s.Center().toTuple()] for n,s in parts.items()}
json.dump(sig,open(sys.argv[1],'w'),indent=0,sort_keys=True); print(len(sig))

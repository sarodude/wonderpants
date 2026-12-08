import sys, time, json; sys.path.insert(0,'/home/claude/fd')
import clamshell_lib as L
seam=float(sys.argv[1])
m=L.Model({'hinge_h':seam},L.CQK()); parts=m.build()
t0=time.time()
mx,h=m.find_max_opening(parts, step=4.0, resolution=0.5, progress=lambda a: print('  testing %.1f'%a, flush=True))
r=m.report(mx)
print(json.dumps(dict(hinge_h=seam, max_open=mx, first_clash=[(a,b,round(v,4)) for a,b,v in h[:3]], need_for_1in=m.open_for_ground(1.0),
      **{k:round(v,2) for k,v in r.items()}, minutes=round((time.time()-t0)/60,1))), flush=True)

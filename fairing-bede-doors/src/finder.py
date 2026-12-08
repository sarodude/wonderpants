import sys, time, json; sys.path.insert(0,'/home/claude/fd')
import fairing_doors_lib as L
seam=float(sys.argv[1])
m=L.Model({'seam_deg':seam},L.CQK()); parts=m.build()
t0=time.time()
mx,h=m.find_max_opening(parts, step=4.0, resolution=0.5, progress=lambda a: print('  testing %.1f'%a, flush=True))
r=m.report(mx)
print(json.dumps(dict(seam=seam, max_open=mx, first_clash=[(a,b,round(v,4)) for a,b,v in h[:3]], seam_point=m.seam_point(0.0),
      **{k:round(v,2) for k,v in r.items()}, minutes=round((time.time()-t0)/60,1))), flush=True)

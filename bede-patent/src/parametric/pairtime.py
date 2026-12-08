import sys, time, signal; sys.path.insert(0,'/home/claude/bede/param')
import bede_pants_lib as L
m=L.Model({},L.CQK()); parts=m.build(); ps=m.posed(parts,44)
class TO(Exception): pass
def h(*a): raise TO()
signal.signal(signal.SIGALRM,h)
names=sorted(ps)
for i,a in enumerate(names):
    for b in names[i+1:]:
        if not (L.GROUPS.get(a) or L.GROUPS.get(b)): continue
        if frozenset((a,b)) in L.EXPECTED: continue
        if a==b or not m._overlap(ps[a],ps[b]): continue
        t0=time.time(); signal.alarm(20)
        try:
            v=ps[a].intersect(ps[b]).Volume(); r='%.5f'%v
        except TO: r='TIMEOUT'
        signal.alarm(0)
        dt=time.time()-t0
        if dt>2 or r=='TIMEOUT': print(a,b,r,'%.1fs'%dt,flush=True)
print('done')

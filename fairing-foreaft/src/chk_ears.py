import sys; sys.path.insert(0, '.')
import foreaft_lib as F
m = F.FAModel(); m.build()
names = [n for n in m.parts if 'Ear' in n] + ['TailLand', 'NoseLand', 'CentreLand', 'Nose', 'Tail']
for t in (-8.0, 0.0, 8.0, 16.0):
    P = m.posed(t)
    sub = {n: P[n] for n in names}
    for n in [k for k in P if 'Link' in k]:
        sub[n] = P[n]
    print('t', t, F.clashes(m.K, sub, soft=F.SOFT) or 'clear', flush=True)

import sys, time; sys.path.insert(0, '.')
import foreaft_lib as F
m = F.FAModel()
t = time.time(); parts = m.build(); print('build %.1fs' % (time.time() - t), len(parts))
for n, s in sorted(parts.items()):
    print('%-16s vol %8.3f valid %s' % (n, m.K.volume(s), m.K.is_valid(s)))
ts = [float(a) for a in sys.argv[1:]] or [m.t_closed(), 30, 60, 90, 120, 150, m.t_open()]
for tt in ts:
    t = time.time()
    c = F.clashes(m.K, m.posed(tt), soft=F.SOFT)
    print('t %6.1f  %s  (%.0fs)' % (tt, c or 'clear', time.time() - t), flush=True)
    #' % (tt, c or 'clear', time.time() - t))

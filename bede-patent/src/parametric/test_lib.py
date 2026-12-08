import sys, time; sys.path.insert(0, '/home/claude/bede/param'); sys.path.insert(0, '/home/claude/bede')
import bede_pants_lib as L, geom
t0 = time.time()
m = L.Model({}, L.CQK()); parts = m.build()
print('built %d parts in %.0fs' % (len(parts), time.time() - t0))
ref = geom.build()
ren = {'Door20': 'Door20_Right', 'Door21': 'Door21_Left'}
worst = 0
for n, s in parts.items():
    r = ref[ren.get(n, n)]
    d = s.cut(r).Volume() + r.cut(s).Volume()
    rel = d / r.Volume(); worst = max(worst, rel)
    if rel > 1e-5 or not s.isValid(): print('DIFF', n, rel, s.isValid())
print('worst part mismatch vs checked model:', worst)
for b in (0, 22, 44):
    pl = m.posed(parts, b); pr = geom.posed(ref, b)
    w = max((pl[n].cut(pr[ren.get(n, n)]).Volume() + pr[ren.get(n, n)].cut(pl[n]).Volume()) / max(pr[ren.get(n, n)].Volume(), 1e-9) for n in pl)
    print('pose', b, 'worst mismatch', w)
t0 = time.time()
for b in (0, 44):
    print('clashes at', b, m.clashes(parts, b) or 'none', '(%.0fs)' % (time.time() - t0), flush=True)
t0 = time.time()
mx, h = m.find_max_opening(parts)
print('max opening %.2f deg, next clash %s (%.0fs)' % (mx, h[:2], time.time() - t0))
print('report', {k: round(v, 2) for k, v in m.report(44).items()})

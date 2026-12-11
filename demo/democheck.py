import sys, time; import os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import demo_lib as D
m = D.DemoModel(); parts = m.build()
for b in [float(a) for a in sys.argv[1:]]:
    t = time.time(); print(b, 'swing %.1f' % m.swing(b), m.clashes(parts, b, quick=True) or 'clear', '%.0fs' % (time.time() - t), flush=True)

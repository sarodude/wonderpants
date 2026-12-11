"""Animated GIF of the printed demo (uses the real model's render script with the demo model swapped in)."""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import demo_lib as D
L = D.L
src_dir = os.path.dirname(os.path.abspath(L.__file__))
code = open(os.path.join(src_dir, 'render_lk.py')).read()
code = code.replace("m = L.Model({}, L.CQK())", "import demo_lib as D; m = D.DemoModel()")
code = code.replace("PL['crank'][1] + 0.05", "PL['peg'][0]")
code = code.replace("Front drive (bearing and support plates hidden), looking aft", "Front drive (cover hidden), looking aft")
code = code.replace("'clamshell_locks.gif'", "'demo_clamshell.gif'")
code = code.replace("'Drive crank %.0f deg", "'DEMO 1:4 (full-size inches shown)  |  Drive crank %.0f deg")
sys.argv = [sys.argv[0]] + sys.argv[1:]
exec(compile(code, 'render_lk.py(demo)', 'exec'))

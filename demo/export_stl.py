"""Export the printed demo: one STL per printed piece, in mm at 1:4, with screw holes, plus a hardware list.
usage: python3 export_stl.py OUTDIR"""
import math, os, sys, json, collections
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import demo_lib as D
import cadquery as cq

out = sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, 'stl')
os.makedirs(out, exist_ok=True)
m = D.DemoModel()
parts = m.build()
K = m.K
P = m.P
pl = m.planes(m.y17f, 1.0)

# couplers at the closed pose
for n, (A, B) in m.coupler_points(0.0).items():
    parts[n] = m.coupler_shape(A, B, n)

# screw holes: every logged pin / axle becomes a clearance hole through whatever it passed through
holes = []
for kind, x, z, y0, y1 in m.pin_log:
    r = (P['pin_d'] if kind == 'M2' else P['shaft_d']) / 2 + D.HOLE_CLEAR / 2
    holes.append(K.cyl(r, (x, y0 - 0.06, z), (x, y1 + 0.06, z)))
hole_all = holes[0]
for h in holes[1:]:
    hole_all = K.fuse(hole_all, h)

NOT_PRINTED = ('BracketA',)        # axle bracket: too thin to print at 1:4; glue the strut where it enters the shell
pieces = collections.OrderedDict()


def add(name, shape):
    shape = K.cut(shape, hole_all)
    sols = shape.Solids() if hasattr(shape, 'Solids') else [shape]
    sols = [s for s in sols if s.Volume() > 1e-4]
    if len(sols) == 1:
        pieces[name] = sols[0]
    else:
        for i, s in enumerate(sorted(sols, key=lambda s: s.Center().y), 1):
            pieces['%s_%d' % (name, i)] = s


def ycut(shape, y0, y1):
    return K.common(shape, K.box(-40, 40, y0, y1, -40, 40))


# fairing pieces split at the axle station (y = 0) so each fits a 220 mm bed
for n in ('FixedShell', 'ShellRight', 'ShellLeft', 'Seal73'):
    add(n + '_front', ycut(parts[n], 0.0, 40))
    add(n + '_rear', ycut(parts[n], -40, 0.0))
# front bracket: back plate (with pad), ears, standoff post, and the cover with its stop bosses
b = parts['Bracket_F']
x0_, x1_, z0_, z1_ = m.post_box
post = K.box(x0_ - 0.01, x1_ + 0.01, pl['bracket'][1], pl['support'][0], z0_ - 0.01, z1_ + 0.01)
add('Bracket_F_plate', ycut(b, pl['bracket'][0] - 0.01, pl['bracket'][1]))
add('Bracket_F_ear', K.cut(ycut(b, pl['rib'][0] - 0.01, pl['rib'][1] + 0.01), post))
add('Bracket_F_post', K.common(b, post))
add('Bracket_F_cover', ycut(b, pl['support'][0], pl['support'][1] + 0.05) if False else
    K.cut(ycut(b, pl['peg'][0] - 0.01, pl['support'][1] + 0.05), post))
for st in ('R', 'T'):
    add('Bracket_' + st, parts['Bracket_' + st])
# idler: gear + shaft, knob separate (it goes on after the shaft is through the nose)
iy = m.knob_y
add('Idler', ycut(parts['Idler'], -40, iy))
add('Knob', ycut(parts['Idler'], iy, 40))
for n in sorted(parts):
    if n in pieces or n in NOT_PRINTED or n.startswith(('FixedShell', 'ShellRight', 'ShellLeft', 'Seal73', 'Bracket_', 'Idler')):
        continue
    add(n, parts[n])

report = []
for name, s in pieces.items():
    s = s.scale(D.MM)
    bb = s.BoundingBox()
    if name.startswith('Wheel'):            # wheel: axle vertical
        s = s.rotate(cq.Vector(0, 0, 0), cq.Vector(0, 1, 0), 90)
    elif not name.startswith(('FixedShell', 'ShellRight', 'ShellLeft', 'Seal73', 'Strut', 'Axle')):
        # flat parts and gears: fore-aft axis vertical. Most go back face down (gear shafts and pegs point up);
        # the cover goes front face down so its stop bosses point up
        s = s.rotate(cq.Vector(0, 0, 0), cq.Vector(1, 0, 0), -90 if name.startswith('Bracket_F_cover') else 90)
    bb = s.BoundingBox()
    s = s.translate(cq.Vector(-bb.xmin, -bb.ymin, -bb.zmin))
    cq.exporters.export(s, os.path.join(out, name + '.stl'), tolerance=0.02, angularTolerance=0.1)
    dims = sorted((bb.xlen, bb.ylen, bb.zlen))
    report.append((name, round(bb.xlen, 1), round(bb.ylen, 1), round(bb.zlen, 1), 'OK' if dims[-1] <= 215 else 'TOO BIG'))

# hardware: one screw per pin line (collinear pins that overlap or touch are one screw)
merged = collections.defaultdict(list)
for kind, x, z, y0, y1 in m.pin_log:
    if (y1 - y0) * D.MM < 1.0:
        continue
    merged[(kind, round(x, 3), round(z, 3))].append([y0, y1])
pin_lines = []
for (kind, x, z), spans in merged.items():
    spans.sort()
    cur = spans[0]
    for s0, s1 in spans[1:]:
        if s0 <= cur[1] + 0.01:
            cur[1] = max(cur[1], s1)
        else:
            pin_lines.append((kind, x, z, cur[0], cur[1])); cur = [s0, s1]
    pin_lines.append((kind, x, z, cur[0], cur[1]))
# hardware: screw lengths from the logged grips
STD = {'M2': (6, 8, 10, 12, 16, 20, 25), 'M3': (8, 10, 12, 16, 20, 25, 30)}
hw = collections.Counter()
for kind, x, z, y0, y1 in pin_lines:
    grip = (y1 - y0) * D.MM
    need = grip + (2.0 if kind == 'M2' else 2.6)          # plus a nylon-insert nut
    L = next((l for l in STD[kind] if l >= need), None)
    if L is None:
        print('LONG PIN', kind, round(x, 2), round(z, 2), round(grip, 1)); L = int(math.ceil(need))
    hw[(kind, L)] += 1
json.dump(dict(pieces=report, hardware=[[k[0], k[1], v] for k, v in sorted(hw.items())]),
          open(os.path.join(out, 'manifest.json'), 'w'), indent=1)
for r in report:
    print(*r)
for (k, L), v in sorted(hw.items()):
    print('%s x %d mm: %d' % (k, L, v))

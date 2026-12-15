"""Fast point-based checks for the fore/aft concept: tire clearance along the path, tray-to-centre gap,
open ground clearance for several ground lines, travel and rough open loads."""
import sys, math, numpy as np
sys.path.insert(0, '.')
import foreaft_lib as FL
from kin import S, T_SH, tire_inside, skin_points2, in_wall, OFFS

m = FL.FAModel()
F = m.F
yc, zc, g = F['y_c'], F['z_cut'], F['seam_gap']
P = m.P
R, RIM = P['tire_R'], P['rim_R']

def body(n):
    if n == 'N':
        return np.vstack([skin_points2(yc + g / 2, S.y_max - 0.03, ny=70), skin_points2(F['tray_gap'] / 2, yc + g / 2, zmax=zc - g / 2, ny=30)])
    return np.vstack([skin_points2(S.y_min + 0.03, -yc - g / 2, ny=110), skin_points2(-yc - g / 2, -F['tray_gap'] / 2, zmax=zc - g / 2, ny=30)])
def centre_edges():
    pts = []
    for ye in (yc - g / 2, -yc + g / 2):
        pts += [tuple(p) for p in skin_points2(ye, ye, zmin=zc + g / 2, ny=1)]
    for y in np.linspace(-yc + g / 2, yc - g / 2, 60):
        for off in OFFS:
            for sx in (1, -1):
                h = S.hit(y, 0, zc + g / 2, sx, 0, off)
                if h: pts.append((h[0], y, zc + g / 2))
    return np.array(pts)

def tire_gap(Q):
    lo, hi = 0.0, 3.0
    if tire_inside(Q, 0.0).any(): return -1.0
    for _ in range(14):
        mid = 0.5 * (lo + hi)
        if tire_inside(Q, mid).any(): hi = mid
        else: lo = mid
    return lo

def wall_gap(Q, sel):
    q = Q[sel]
    if not len(q): return 9.0
    lo, hi = 0.0, 0.6
    if in_wall(q, 0.0).any(): return -1.0
    for _ in range(9):
        mid = 0.5 * (lo + hi)
        if in_wall(q, mid).any(): hi = mid
        else: lo = mid
    return lo

CE = centre_edges()
trayN, trayT = [], []
rise = []
lines = []
def out(s=''):
    print(s); lines.append(s)

out(m.report())
ts = list(np.arange(m.t_closed(), m.t_open() + 0.01, 2.0))
for n, nm in (('N', 'Nose'), ('T', 'Tail')):
    BP = body(n)
    sg = 1 if n == 'N' else -1
    worst_t, worst_w = (9, None), (9, None)
    prev_dz = None
    rows = []
    for t in ts:
        dy, dz = m.move(n, t)
        Q = BP + np.array([0, dy, dz])
        tg = tire_gap(Q)
        sel = (np.abs(Q[:, 1]) < yc - g / 2) & (Q[:, 2] > zc)
        wg1 = wall_gap(Q, sel)
        Cq = CE - np.array([0, dy, dz])
        sel2 = (sg * Cq[:, 1] > yc + g / 2) | ((sg * Cq[:, 1] > F['tray_gap'] / 2) & (Cq[:, 2] < zc - g / 2))
        wg2 = wall_gap(Cq, sel2)
        wg = min(wg1, wg2)
        if prev_dz is not None and prev_dz < 0 <= dz:
            rise.append((nm, t, abs(dy) - (yc - g / 2) + F['tray_gap'] / 2))
        prev_dz = dz
        if n == 'N':
            trayN.append((t, dy))
        else:
            trayT.append((t, dy))
        rows.append((t, dy, dz, tg, wg))
        if tg < worst_t[0]: worst_t = (tg, t)
        if wg < worst_w[0]: worst_w = (wg, t)
    out('\n%s path (crank t, move dy dz, tire gap, gap to centre edge):' % nm)
    for r in rows[::10] + [rows[-1]]:
        out('  t %6.1f  dy %6.2f dz %5.2f  tire %5.2f  centre %s' % (r[0], r[1], r[2], r[3], '%.2f' % r[4] if r[4] < 9 else '-'))
    out('  min tire gap %.2f at t %.0f; ' % (worst_t[0], worst_t[1]) + ('min gap to centre %.2f at t %.0f' % worst_w if worst_w[1] is not None else 'never passes over or under the centre wall (gap check: no overlap)'))

for nm, rows_ in (('Nose', trayN), ('Tail', trayT)):
    pass
for (nm, t, mg) in rise:
    out('%s starts to rise at crank %.0f deg; by then the rear edge of its tray is %.2f in clear of the end of the centre' % (nm, t, mg))
tg = min(F['tray_gap'] + dn - dt for (t, dn), (_, dt) in zip(trayN, trayT))
out('\nTray-to-tray seam under the tire: nominal %.2f in, smallest during travel %.3f in' % (F['tray_gap'], tg))
fr = min(F['seam_gap'] + dn for (t, dn) in trayN); ft = min(F['seam_gap'] - dt for (t, dt) in trayT)
out('Nose/centre seam: nominal %.3f, smallest %.3f; tail/centre seam smallest %.3f' % (F['seam_gap'], fr, ft))
# open ground clearance
out('\nOpen ground clearance (lowest moving point above the ground line; contact under the axle):')
to = m.t_open()
pts = {}
for n in 'NT':
    dy, dz = m.move(n, to)
    pts[n] = body(n) + np.array([0, dy, dz])
    for k in ('B1', 'B2'):
        y, z = m.world_pts(n, to)[k]
        pts[n] = np.vstack([pts[n], [[3.5, y, z - 0.45]]])
# Rutan-style canard (tricycle, parks kneeling on the nose). Builders' rules of thumb (one 2020 canard-aviators
# thread, Long-EZ): 1.5-2 in under the front of the pant when parked nose-down; pant off the ground with a flat.
# Long-EZ manual: no more than 12 deg nose-up rotation on rollout. Kneeling angle not known: 10 deg ASSUMED.
KNEEL = 10.0
cases = [('inflated, level', -R, 0.0),
         ('flat tire (ground ASSUMED at rim + 0.5 = %.2f), level' % -(RIM + 0.5), -(RIM + 0.5), 0.0),
         ('parked kneeling, nose down %.0f deg (want 1.5-2 in)' % KNEEL, -R, KNEEL),
         ('flat tire and kneeling %.0f deg' % KNEEL, -(RIM + 0.5), KNEEL),
         ('rollout, nose up 12 deg (Long-EZ limit)', -R, -12.0),
         ('flat tire and nose up 12 deg', -(RIM + 0.5), -12.0)]
fixed_low = zc
for (lab, zg, pitch) in cases:
    worst = []
    for n, nm in (('N', 'nose'), ('T', 'tail')):
        Q = pts[n]
        zl = zg + Q[:, 1] * math.tan(math.radians(pitch))
        c = Q[:, 2] - zl
        i = int(np.argmin(c))
        worst.append('%s %.2f in (at y %.1f)' % (nm, c[i], Q[i, 1]))
    # fixed parts: centre bottom edge and side plates
    cf = min(zc - (zg + y * math.tan(math.radians(pitch))) for y in (-yc, yc))
    out('  %-55s %s; centre edge %.2f in' % (lab, ', '.join(worst), cf))

# closed: how far below the tire bottom does the pant sit
out('\nClosed: pant bottom %.2f in below the tire bottom (fully enclosed); centre bottom edge %.2f in above the axle-to-ground line with a flat (%.2f)'
    % (-(S.bottom_z(0.0) + R), zc + RIM + 0.5, -(RIM + 0.5)))

# rough open loads at 120 KIAS
q = 0.5 * 0.002377 * (120 * 1.6878) ** 2 / 144.0     # psi
from shapely.geometry import Polygon
for n, nm, y in (('N', 'nose', yc), ('T', 'tail', -yc)):
    A = Polygon(S.poly(y)).area
    for cd in (1.2, 2.0):
        Fd = cd * q * A
        out('  %s: frontal %.0f in2; Cd %.1f at 120 KIAS -> %.0f lbf aft' % (nm, A, cd, Fd))
open('fa_checks.txt', 'w').write('\n'.join(lines) + '\n')

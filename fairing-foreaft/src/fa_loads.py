"""Rough statics of the fore/aft drive: link, coupler and crank loads for an aero force on the nose/tail.
Planar (y-z), both sides share the load equally. Force applied at the part's area centroid (ASSUMED
centre of pressure). These are sizing estimates, not a structural analysis."""
import sys, math, numpy as np
sys.path.insert(0, '.')
import foreaft_lib as FL
from kin import S, skin_points2
m = FL.FAModel(); F = m.F
yc, zc, g = F['y_c'], F['z_cut'], F['seam_gap']
q120 = 0.5 * 0.002377 * (120 * 1.6878) ** 2 / 144.0
from shapely.geometry import Polygon
def cross(a, b): return a[0] * b[1] - a[1] * b[0]
def sub(a, b): return (a[0] - b[0], a[1] - b[1])
def solve(n, t, Fv, C0):
    w = m.world_pts(n, t)
    a = w['a']
    uu = (math.sin(a), -math.cos(a)) if n == 'N' else (-math.sin(a), -math.cos(a))   # A -> B
    dy, dz = m.move(n, t)
    C = (C0[0] + dy, C0[1] + dz)
    B1, B2, A1, Q = w['B1'], w['B2'], w['A1'], w['Q']
    # body: F + f2*(-uu) [link2 pushes body along -uu when in compression f2>0] + R1 = 0 ; moments about B1
    # (B2-B1) x (-f2 uu) + (C-B1) x F = 0
    f2 = cross(sub(C, B1), Fv) / cross(sub(B2, B1), uu)
    R1 = (-Fv[0] + f2 * uu[0], -Fv[1] + f2 * uu[1])          # force of link 1 on body at B1
    pins = m.crank_pins(t); P = pins[n]
    ec = sub(Q, P); Lc = math.hypot(*ec); ec = (ec[0] / Lc, ec[1] / Lc)
    # link 1: -R1 at B1, fc*ec at Q (coupler pulls Q toward... sign by solution), ground at A1; moments about A1
    fc = -cross(sub(B1, A1), (-R1[0], -R1[1])) / cross(sub(Q, A1), ec)
    # force on crank pin from coupler = -fc*ec
    Tcr = cross(sub(P, m.O), (-fc * ec[0], -fc * ec[1]))
    RA1 = (R1[0] - fc * ec[0], R1[1] - fc * ec[1])            # ground reaction on link 1 at A1 (= -(sum of others))
    return dict(f2=f2, R1=math.hypot(*R1), fc=fc, T=Tcr, RA1=math.hypot(*RA1), a=math.degrees(a))
lines = []
def out(s=''): print(s); lines.append(s)
out('q at 120 KIAS = %.3f psi (%.1f psf)' % (q120, q120 * 144))
for n, nm, y in (('N', 'Nose', yc), ('T', 'Tail', -yc)):
    pts = skin_points2(yc + g, S.y_max - 0.1, ny=40) if n == 'N' else skin_points2(S.y_min + 0.1, -yc - g, ny=60)
    C0 = (float(np.mean(pts[:, 1])), float(np.mean(pts[:, 2])))
    A = Polygon(S.poly(y)).area
    Fd = 2.0 * q120 * A
    out('\n%s: frontal %.0f in2, flat-plate drag (Cd 2.0) %.0f lbf; load point (closed) y %.1f z %.1f' % (nm, A, Fd, *C0))
    out('  case                         crank  link    link2 axial  link1 pin B  coupler  crank torque  (per side)')
    worst = {}
    for lab, Fv in (('drag aft', (-Fd, 0.0)), ('drag aft + up 0.5', (-Fd, 0.5 * Fd)), ('drag aft + down 0.5', (-Fd, -0.5 * Fd))):
        for t in [m.t_closed() + 0.5] + list(range(20, 181, 20)) + [m.t_open() - 0.5]:
            r = solve(n, t, (Fv[0] / 2, Fv[1] / 2), C0)
            for k in ('f2', 'R1', 'fc', 'T'):
                if abs(r[k]) > abs(worst.get(k, (0,))[0]):
                    worst[k] = (r[k], lab, t)
            if t in (m.t_closed() + 0.5, 100, m.t_open() - 0.5):
                out('  %-26s %6.0f %6.1f  %9.0f   %9.0f  %8.0f   %9.0f in-lbf' % (lab, t, r['a'], r['f2'], r['R1'], r['fc'], r['T']))
    for k, lab in (('f2', 'link 2 axial'), ('R1', 'link 1 pin load'), ('fc', 'coupler'), ('T', 'crank torque')):
        v, l, t = worst[k]
        out('  worst %-16s %7.0f %s  (%s, crank %.0f)' % (lab, abs(v), 'in-lbf' if k == 'T' else 'lbf', l, t))
open('fa_loads.txt', 'w').write('\n'.join(lines) + '\n')

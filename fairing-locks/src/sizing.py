"""Stress check of the mechanism at ultimate (1.5 x limit) for the fail-open design.
Cases: O1 open and locked, 120 KIAS flat plate; G gust held mid-travel (shells pushed toward closed, drive holds);
A realistic actuation (120 KIAS, 10 deg sideslip). C2 (vents blocked plus nose leak) is designed out, not sized.
Run from the fd folder."""
import sys, math, json
sys.path.insert(0, '/home/claude/fd')
import numpy as np
import parallel_lock_lib as L

m = L.Model({}, L.CQK()); P = m.P
c = json.load(open('/tmp/shell_c.json'))
UF, ST, DR = 1.5, 0.60, 0.75          # ultimate factor, link-station share, drive share
Lk, rp, pd = P['link_L'], P['pinion_r'], P['pin_d']
t, tm, th = P['plate_t'], P['mid_t'], P['heavy_t']
W = 2.1


def n_dir(sw):
    f = math.radians(sw - P['link_preset_deg']); return np.array([math.cos(f), math.sin(f)])


def e_dir(sw):
    f = math.radians(sw - P['link_preset_deg']); return np.array([math.sin(f), -math.cos(f)])


def ratio(d, h=0.05):
    a, b = max(0, d - h), min(m.D, d + h); return (m.swing(b) - m.swing(a)) / (b - a)


def arm_dist(pt, a, b):
    a, b, pt = map(np.array, (a, b, pt)); u = (b - a) / np.linalg.norm(b - a); r = pt - a
    return abs(r[0] * u[1] - r[1] * u[0])


def drive_state(d, F):
    """for crank position d and full-shell in-plane load F (out, up): link torque, coupler force, crank torque"""
    sw = m.swing(d); tau = abs(float(np.dot(F, n_dir(sw)))) * Lk * DR
    A, Pn = m.rocker_tip(sw, 1), m.crank_pin(d, 1)
    fc = tau / arm_dist(m.T, Pn, A)
    tc = fc * arm_dist(m.C, Pn, A)
    return tau, fc, tc


res = {}
# O1 locked open (crank on its stop): worst sign combination
O1 = [np.array([sl * 144, sv * 64]) for sl in (1, -1) for sv in (1, -1)]
o1 = max((drive_state(m.D, F) for F in O1), key=lambda r: r[1])
# link axial at a station, O1
lk_ax = max(abs(float(np.dot(F, e_dir(m.swing_max())))) * ST for F in O1) + 42 * 0  # fore-aft handled separately
# G: gust held mid-travel, worst over the travel and sign
g = (0, 0, 0, 0)
for i in range(5, int(m.D) - 4):
    for F in O1:
        r = drive_state(float(i), F)
        if r[2] > g[2]:
            g = r + (i,)
# A: realistic actuation
a = (0, 0, 0)
for i in range(5, int(m.D) - 4):
    sw = m.swing(i); n = n_dir(sw)
    F = np.array([12 * np.sign(n[0]), (W + 10) * np.sign(n[1])])
    r = drive_state(float(i), F)
    if r[2] > a[2]:
        a = r

rows = []
def row(part, case, load, stress, allow, note=''):
    rows.append((part, case, load, stress, allow, note))

for nm, (tau, fc, tc) in (('O1 locked open', o1), ('G gust held mid-travel', g[:3])):
    tau, fc, tc = tau * UF, fc * UF, tc * UF
    w = P['coupler_w']
    row('Coupler 1/8 x %.2f G-10' % w, nm, '%.0f lbf' % fc, '%.1f ksi net, %.1f ksi bearing' % (fc / ((w - pd) * t) / 1e3, fc / (pd * t) / 1e3), '35-50 ksi tensile (listed); bearing unverified')
    row('Pin 5/16 shoulder screw', nm, '%.0f lbf' % fc, '%.1f ksi single shear' % (fc / (math.pi / 4 * pd ** 2) / 1e3), '140 ksi tensile screw')
    wa = P['arm_w']
    row('Rocker arm 1/4 x %.3f G-10' % wa, nm, '%.0f lb.in' % tau, '%.1f ksi bending at root' % (6 * tau / (th * wa ** 2) / 1e3), 'flexural unverified (G-10 typically well above 30 ksi)')
    wo = P['outer_link_w']
    row('Outer link pair 2 x 1/8 x %.3f' % wo, nm, '%.0f lb.in' % tau, '%.1f ksi bending at root' % (6 * tau / (2 * t * wo ** 2) / 1e3), 'flexural unverified')
    row('Crank 1/4 x %.3f G-10' % wa, nm, '%.0f lb.in' % tc, '%.1f ksi bending at root' % (6 * tc / (th * wa ** 2) / 1e3), 'flexural unverified')
    pl = m.planes(m.y17f, 1.0)
    over = (sum(pl['bearing']) - sum(pl['coupler'])) / 2
    M = fc * over; ds = P['shaft_d']
    sb = 32 * M / (math.pi * ds ** 3); tsh = 16 * tc / (math.pi * ds ** 3)
    row('Crank shaft 1/2 in (C25)', nm, '%.0f lbf at %.2f in, %.0f lb.in' % (fc, over, tc), '%.1f ksi von Mises' % (math.hypot(sb, math.sqrt(3) * tsh) / 1e3), 'yield not verified (C25 steel)')
    if nm.startswith('O1'):
        rs = max(0.85 * m.crank_r, rp + 0.22)
        row('Crank stop screw 1/4-20', nm, '%.0f lbf' % (tc / rs), '', 'crank on its stop: bands and cable unloaded')
    else:
        bt = tc / rp
        row('Band / drum (per drum), if the cable holds', nm, '%.0f lbf' % bt, '', 'see belt / cable rating')
        row('Open cable (both drums of one drive), if it holds', nm, '%.0f lbf' % (2 * bt), '', 'see cable rating')
        row('Anti-close pawl at the drum (0.7 in radius), if a pawl holds', nm, '%.0f lbf' % (tc / 0.7), '', 'bands and cable unloaded')

tau, fc, tc = a
row('Drive cable, realistic actuation', 'A (limit, no factor)', '%.0f lbf per drive' % (2 * tc / rp), '', 'actuation force at the cockpit end')
# links: axial, double shear and bearing per plate
lax = lk_ax * UF
row('Link pair, axial (O1)', 'O1 locked open', '%.0f lbf' % lax, '%.1f ksi bearing per plate' % (lax / 2 / (pd * t) / 1e3), 'bearing unverified')
# fore-aft on a link pair: (open drag 42 + 5 g fore-aft 10.5) x station share, as a sway frame of 2 links
fa = (42 + 10.5) * ST * UF / 2
I_pair = 2 * (P['link_w'] * t ** 3 / 12 + P['link_w'] * t * ((sum(m.planes(m.y17f, 1)['linkB']) - sum(m.planes(m.y17f, 1)['linkA'])) / 4) ** 2)
c_ = (m.planes(m.y17f, 1)['linkB'][1] - m.planes(m.y17f, 1)['linkA'][0]) / 2
row('Link pair, fore-aft sway (open drag + 5 g)', 'O1 + O2', '%.0f lbf per link' % fa, '%.1f ksi bending' % (fa * Lk / 2 * c_ / I_pair / 1e3), 'pair acts as a box section')

print('ultimate = 1.5 x limit; worst gust crank position %d deg' % g[3])
for r in rows:
    print(' | '.join(str(x) for x in r))
json.dump(rows, open('/home/claude/fd/sizing_rows.json', 'w'))

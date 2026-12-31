"""Hand-held printed DEMO of the wheel-pant clamshell, built from the real design.

The real design (fairing-locks/src/parallel_lock_lib.py) is the single source of truth: this module imports
it and changes only what the demo needs. Changes flow one way, real -> demo.

What the demo changes (all in DEMO_PARAMS and DemoModel below):
  - Built at full size in inches like the real model, then exported at 1:4 (DEMO_SCALE) as STLs in mm, so
    every part fits a 220 mm bed (the shells and the upper half are split once, at the axle station).
  - Minimum printable sizes: 3 mm plates, 1.6 mm shell wall, 0.4 mm gaps between layers, round-ended
    plates wide enough round their holes.
  - Pins are bought steel: a 2 mm dowel pin at every pivot, sitting inside the plate stack (the layers are only
    0.4 mm apart, so there is no room for screw heads or nuts). Link pins are pressed into both plates of the
    link, so each link is a clevis that traps the bracket ear or shell rib between its plates. The rocker pin is
    pressed into the arm; the crank pin is pressed into the coupler and runs in the crank, so each coupler is
    held between the arm at one end and the crank at the other. Screws only as the crank axles: an M3 x 12
    from the front through the cover into each crank hub, head on the cover. No nuts.
  - Hole sizes by job (HOLE_D, applied in export_stl.py): press fit, running fit, or tapping size.
  - GEARS instead of the band drive: the two cranks carry equal printed gears (17 teeth) meshing with each
    other, so the shells stay in step; a third, equal idler gear meshes with the right gear and carries a
    shaft out through the nose to a KNOB. Turning the knob about 210 degrees opens or closes the shells.
  - Over-centre stops are a peg on each gear hitting a boss on the front cover plate.
  - Left out: bearing plate, slider, return pulley, cables, rear drive (the rear and tail links follow
    through the shell), vents.
  - The inner pivot sits a little further from the outer one (pivI_dx) so the wider printed links clear
    each other. Link length and lean, and the crank geometry, are the real ones, so the motion is the same.
"""
import math, os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
for cand in (os.path.join(HERE, '..', 'fairing-locks', 'src'), '/home/claude/fd'):
    if os.path.exists(os.path.join(cand, 'parallel_lock_lib.py')):
        sys.path.insert(0, os.path.abspath(cand))
        break
import parallel_lock_lib as L

DEMO_SCALE = 0.25                     # 1:4
MM = 25.4 * DEMO_SCALE                # full-size inches -> demo millimetres


def full(mm):
    """demo millimetres -> full-size inches"""
    return mm / MM


DEMO_PARAMS = dict(
    plate_t=full(3.0), mid_t=full(3.0), heavy_t=full(3.0), layer_gap=full(0.4),
    pin_d=full(2.0),                  # M2 screws
    shaft_d=full(3.0),                # M3 screws as crank axles
    link_w=full(5.2), outer_link_w=full(5.2), arm_w=full(5.2), coupler_w=full(4.6),
    shell_t=full(1.6), keel_gap=full(0.4), split_gap=full(0.4),
    pivI_dx=-1.375,                   # wider printed links need a little more spacing between the two links
    rear_drive=0.0, vent_area=0.0,
    tail_station_y=-10.3,             # thicker printed plates: tail station closer in, where the shell is wider
)
HOLE_CLEAR = full(0.2)                # diametral clearance on the idler shaft hole
# drawn hole diameters (mm) by job, for the 2 mm pins / M2 screws and the M3 axle screws
HOLE_D = {'press': {'M2': 2.0},                     # dowel into a link plate: prints a little under, press in
          'slip': {'M2': 2.2, 'M3': 3.2},           # running fit: drill 2.0 / 3.0 mm, then work the pin in
          'tap': {'M2': 1.7, 'M3': 2.6}}            # screw cuts its own thread in the crank
RIDGE_H = full(0.8)                   # bulkhead stop ridges inside the upper shell: height off the skin
RIDGE_W = full(1.2)                   # and width along the pant
AXLE_BOSS_R = full(2.5)               # bearing boss round each crank axle on the cover, in the peg layer
GEAR_N = 17
GEAR_BACKLASH = full(0.15)
PEG_R, BOSS_R = full(1.2), full(1.6)


def gear_points(cx, cz, N, rp, phase_deg, backlash, pa_deg=20.0, steps=8):
    """involute spur gear outline in the xz plane, one tooth centred at phase_deg"""
    m = 2 * rp / N
    rb, ra, rf = rp * math.cos(math.radians(pa_deg)), rp + m, max(rp - 1.25 * m, 0.1 * rp)
    inv = lambda a: math.tan(a) - a
    psi = math.pi / (2 * N) - backlash / (2 * rp)          # half tooth angle at the pitch circle
    ap = math.radians(pa_deg)
    def flank_angle(r):
        if r <= rb:
            return psi + inv(ap)
        return psi + inv(ap) - inv(math.acos(rb / r))
    rs = [max(rf, rb) + (ra - max(rf, rb)) * i / steps for i in range(steps + 1)]
    pts = []
    for k in range(N):
        c = math.radians(phase_deg) + 2 * math.pi * k / N
        right = [(r, c - flank_angle(r)) for r in rs]
        left = [(r, c + flank_angle(r)) for r in reversed(rs)]
        if rf < rb:
            right = [(rf, c - flank_angle(rb))] + right
            left = left + [(rf, c + flank_angle(rb))]
        pts += right + left
    return [(cx + r * math.cos(a), cz + r * math.sin(a)) for r, a in pts]


class DemoModel(L.Model):
    def __init__(self, ov=None, kernel=None):
        prm = dict(DEMO_PARAMS)
        prm.update(ov or {})
        self.pin_log = []
        super().__init__(prm, kernel or L.CQK())
        rp = self.C[0]                                      # gears mesh at the centre line: pitch radius = crank_x
        self.gear_rp = rp
        a = math.radians(60.0)                              # idler up and outboard of the right gear
        self.idler_c = (self.C[0] + 2 * rp * math.cos(a), self.C[1] + 2 * rp * math.sin(a))

    # record every pin and axle so the export can turn them into screw holes
    def cyl(self, r, p0, p1):
        if abs(p0[0] - p1[0]) < 1e-9 and abs(p0[2] - p1[2]) < 1e-9:
            for kind, rr in (('M2', self.P['pin_d'] / 2), ('M3', self.P['shaft_d'] / 2)):
                if abs(r - rr) < 1e-9:
                    self.pin_log.append((kind, p0[0], p0[2], min(p0[1], p1[1]), max(p0[1], p1[1])))
        return super().cyl(r, p0, p1)

    def planes(self, face, d, tail=False):
        if tail:
            return super().planes(face, d, tail=True)
        p = self.P
        def rng(a, b):
            return (face + d * a, face + d * b) if d > 0 else (face + d * b, face + d * a)
        t, g = p['plate_t'], p['layer_gap']
        out, z = {}, 0.0
        for nm in ('bracket', 'linkA', 'rib', 'linkB', 'arm', 'coupler', 'crank', 'gear', 'peg', 'support'):
            th = t
            out[nm] = rng(z, z + th)
            z += th + g
        out['links'] = (min(out['linkA'][0], out['linkB'][0]), max(out['linkA'][1], out['linkB'][1]))
        return out

    def motion_model(self, name, d_deg):
        if name == 'Idler':
            dpsi = self.sdir * max(0.0, min(self.D, d_deg))
            return ('rot', (0, 1, 0), dpsi, (self.idler_c[0], 0.0, self.idler_c[1]))
        return super().motion_model(name, d_deg)

    def peg_angle(self, d, sx):
        """the stop peg sits opposite the crank pin on each gear"""
        a = self.crank_angle(d) + math.pi
        return a if sx > 0 else math.pi - a

    def build_drive(self, name, sfx, pl, d, inner, bracket, parts, holes):
        p, K = self.P, self.K
        pr = p['pin_d'] / 2
        Cx, Cz = self.C
        rp = self.gear_rp
        hub = full(6.0) / 2
        for nm, sx in (('CrankR', 1), ('CrankL', -1)):
            cc = (sx * Cx, Cz)
            P0 = self.crank_pin(0.0, sx)
            gear = self.extrude_xz(gear_points(cc[0], cc[1], GEAR_N, rp, 0.0, GEAR_BACKLASH),
                                   *pl['gear'])
            a = self.peg_angle(0.0, sx)
            rpeg = rp - 1.25 * 2 * rp / GEAR_N - PEG_R - full(1.0)
            peg = self.cyl(PEG_R, (cc[0] + rpeg * math.cos(a), pl['gear'][1] - 0.01, cc[1] + rpeg * math.sin(a)),
                           (cc[0] + rpeg * math.cos(a), pl['peg'][1] - full(0.2), cc[1] + rpeg * math.sin(a)))
            parts[nm] = self.U(self.bar_xz(cc, P0, p['arm_w'], *pl['crank']),
                               self.cyl(pr, (P0[0], pl['coupler'][0] - 0.03, P0[1]), (P0[0], pl['crank'][1], P0[1])),
                               self.cyl(hub, (cc[0], pl['crank'][0], cc[1]), (cc[0], pl['gear'][1], cc[1])),
                               gear, peg,
                               self.cyl(p['shaft_d'] / 2, (cc[0], pl['crank'][0] - 0.02, cc[1]), (cc[0], pl['support'][1] + 0.02, cc[1])))
            # bosses on the cover: the peg runs onto one at closed (d = 0) and the other at open (d = D)
            chord = PEG_R + BOSS_R + full(0.1)
            off = 2 * math.asin(chord / (2 * rpeg))
            for dd, sgn in ((0.0, -1), (self.D, 1)):
                ang = self.peg_angle(dd, sx) + sgn * off * (self.sdir if sx > 0 else -self.sdir)
                bx, bz = cc[0] + rpeg * math.cos(ang), cc[1] + rpeg * math.sin(ang)
                bracket = self.U(bracket, self.cyl(BOSS_R, (bx, pl['peg'][0], bz), (bx, pl['support'][1], bz)))
            # bearing boss round the axle: doubles the axle's bearing length in the cover and limits the
            # crank's end play (the gear hub runs 0.4 mm from it); stays inside the stop peg's path
            bracket = self.U(bracket, K.cyl(AXLE_BOSS_R, (cc[0], pl['peg'][0], cc[1]), (cc[0], pl['support'][0] + 0.01, cc[1])))
        # idler gear on a shaft out through the nose to a knob
        ix, iz = self.idler_c
        ph = self._idler_phase()
        shaft_r = full(5.0) / 2
        nose_y = self.sec.y_max + 0.4
        idler = self.U(self.extrude_xz(gear_points(ix, iz, GEAR_N, rp, ph, GEAR_BACKLASH), *pl['gear']),
                       self.cyl(shaft_r, (ix, pl['gear'][0], iz), (ix, nose_y, iz)),
                       self.cyl(full(8.0), (ix, nose_y, iz), (ix, nose_y + full(6.0), iz)))
        parts['Idler'] = idler
        self.knob_y = nose_y
        # front cover plate: crank axles, idler shaft, bosses; one standoff back to the bracket
        # below the split line the cover stays well inside the moving shells; above it, it widens for the idler
        xl, x1, zs = Cx + rp + full(2.0), ix + rp + full(4.0), self.zs
        cover = K.common(self.extrude_xz([(-xl, Cz - rp + full(1.0)), (xl, Cz - rp + full(1.0)), (xl, zs + 0.1),
                                          (x1, zs + 0.1), (x1, iz + rp + full(3.0)), (-xl, iz + rp + full(3.0))],
                                         *pl['support']), inner)
        cover = K.cut(cover, self.cyl(shaft_r + HOLE_CLEAR, (ix, pl['support'][0] - 0.1, iz), (ix, pl['support'][1] + 0.1, iz)))
        # standoff post from the back plate to the cover (printed separately and glued), with a pad on the
        # back plate for it to sit on
        self.post_box = (-full(3.0), full(3.0), Cz + full(18.0), Cz + full(24.0))
        x0_, x1_, z0_, z1_ = self.post_box
        standoff = self.box(x0_, x1_, pl['bracket'][0], pl['support'][1], z0_, z1_)
        pad = self.box(x0_ - full(3.0), x1_ + full(3.0), pl['bracket'][0], pl['bracket'][1], z0_ - full(3.0), z1_ + full(3.0))
        return self.U(bracket, cover, standoff, pad)

    def _idler_phase(self):
        """phase of the idler's teeth so it meshes with the right gear (teeth at 0 deg + k pitch)"""
        pitch = 360.0 / GEAR_N
        ix, iz = self.idler_c
        alpha = math.degrees(math.atan2(iz - self.C[1], ix - self.C[0]))
        k = round(alpha / pitch)
        delta = k * pitch - alpha                 # right gear's nearest tooth, relative to the centre line
        gap = alpha + 180.0 - delta               # idler must have a gap here
        return gap + pitch / 2

    def build(self):
        parts = super().build()
        K = self.K
        Tx, Tz = self.T
        pl = self.planes(self.y17f, 1.0)
        # outer link plate B and its rocker arm print as one piece: a hub joins them round the pivot
        for nm, sx in (('LinkTR_F', 1), ('LinkTL_F', -1)):
            parts[nm] = self.U(parts[nm], self.cyl(full(2.8), (sx * Tx, pl['linkB'][0], Tz), (sx * Tx, pl['arm'][1], Tz)))
        # the printed shell's rib frame is deeper (thicker wall), so trim the bracket ears' outboard corners
        for st in ('F', 'R'):
            face, d = [(f, dd) for (n, f, dd) in self.st if n == st][0]
            plr = self.planes(face, d)
            for sx in (1, -1):
                xs = (Tx + full(2.0), 30) if sx > 0 else (-30, -Tx - full(2.0))
                parts['Bracket_' + st] = K.cut(parts['Bracket_' + st],
                                               self.box(xs[0], xs[1], plr['rib'][0] - 0.01, plr['rib'][1] + 0.01, -40, self.zs))
        # tail station: printable spacer sleeves between the link plates (the lib's are too thin to print)
        face, d = [(f, dd) for (n, f, dd) in self.st if n == 'T'][0]
        plt = super().planes(face, d, tail=True)
        Ix, Iz = self.I
        bt = K.cut(parts['Bracket_T'], self.box(-40, 40, plt['mid'][0], plt['mid'][1], -40, 40))
        for sx in (1, -1):
            for (px, pz) in ((Tx, Tz), (Ix, Iz)):
                bt = self.U(bt, self.cyl(full(2.8), (sx * px, plt['mid'][0], pz), (sx * px, plt['mid'][1], pz)))
        parts['Bracket_T'] = bt
        ix, iz = self.idler_c
        parts['FixedShell'] = K.cut(parts['FixedShell'], self.cyl(full(2.5) + HOLE_CLEAR, (ix, pl['gear'][0], iz), (ix, self.knob_y, iz)))
        # bulkhead stops: a ridge round the inside of the upper shell's skin at each bulkhead, on the side away
        # from that station's back plate, so each bulkhead is pushed against its ridge and glued there
        p = self.P
        inner_st = self.stations[1:-1]
        band = K.cut(self.loft(p['shell_t'], inner_st), self.loft(p['shell_t'] + RIDGE_H, inner_st))
        for y0, y1 in ((p['bh17_y'] - RIDGE_W, p['bh17_y']),                                   # behind the front bulkhead
                       (p['bh18_y'] + p['bh_t'], p['bh18_y'] + p['bh_t'] + RIDGE_W),            # in front of the rear one
                       (p['tail_station_y'] + p['bh_t'], p['tail_station_y'] + p['bh_t'] + RIDGE_W)):   # in front of the tail one
            ridge = K.common(band, self.box(-30, 30, y0, y1, self.zs + 0.001, 40))
            parts['FixedShell'] = self.U(parts['FixedShell'], ridge)
        return parts


# clash-check bookkeeping for the demo parts
L.EXPECTED |= set(frozenset(x) for x in [('CrankR', 'CrankL'), ('CrankR', 'Idler'), ('Idler', 'Bracket_F'),
                                         ('Idler', 'FixedShell')])

"""Bede wheel pants, US 3,750,986 -- geometry and kinematics.
Units: inches. Axes: origin at axle centre, +x outboard/right (Fig. 2 view),
+y forward (nose), +z up.
All sizes not given in the patent are ASSUMPTIONS scaled from the drawings.
"""
import math
import cadquery as cq
from cadquery import Vector as V

# ---------------- parameters (assumed unless noted) ----------------
P = dict(
    tire_R=7.0,        # tire radius (5.00-5 class tire ~14 in OD) - assumed
    tire_W=5.0,        # tire section width - assumed
    rim_R=2.5,         # 5 in rim
    nose_y=14.0, tail_y=-23.0, max_y=1.0,   # fairing stations
    half_w=4.75,       # max half width
    top_z=8.2, bot_z=-7.9,   # max section top / bottom (bottom below ground line, as Fig 1/2)
    t=0.060,           # shell thickness  (patent: ~0.060 in)
    bh_t=0.5,          # bulkhead thickness (patent: ~0.5 in)
    zc=-4.6,           # (legacy) original horizontal edge height, kept for reference only
    seam_deg=50.0,     # door seam: plane through the hinge line, this many deg from straight down
    open_y_aft=-9.5, open_y_fwd=9.5,   # opening now runs past BOTH bulkheads
    bh17_y=7.6, bh18_y=-8.1,      # aft face of front bulkhead / aft face of rear bulkhead
    piv_z=-0.5,        # pivot bolt 26 height
    shaft_y=10.65, shaft_z=1.6,   # cross shaft 33
    Ls=1.5,            # shaft levers 34/35 length
    arm_x=1.45, arm_dz=-0.3,      # door-lever arm tips 42/48 (rel. pivot)
    link_y=9.15,
    act_L=1.5,         # actuator lever 56 length
    beta_max=44.0,     # door opening angle, deg (max clear with 50 deg seam is ~44.6)
    shank_tilt_x=1.3,
    seal_lip=0.2,      # seal 74 overlap past the juncture  # lateral lean of lever shank at its foot
    leg_taper_deg=16.0, leg_end_deg=10.0,  # leg 28/30: thick part / thin tip stop this far short of the seam
)
G = P  # alias

def fairing_section(y):
    """returns (half_width, centre_z, half_height) of outer skin at station y"""
    p = P
    if y >= p['max_y']:
        f = math.sqrt(max(0.0, 1 - ((y - p['max_y']) / (p['nose_y'] - p['max_y'])) ** 2))
        c = (p['top_z'] + p['bot_z']) / 2
        b = (p['top_z'] - p['bot_z']) / 2 * f
        return p['half_w'] * f, c, b
    u = (p['max_y'] - y) / (p['max_y'] - p['tail_y'])
    top = p['top_z'] - 0.8 * u
    bot = p['bot_z'] + 11.0 * u ** 1.5
    a = p['half_w'] * (1 - 0.85 * u ** 1.3)
    return a, (top + bot) / 2, (top - bot) / 2

STATIONS = [13.95, 13.6, 12.8, 11.5, 9.5, 7.0, 4.0, 1.0,
            -2.0, -5.0, -8.0, -11.0, -14.0, -17.0, -20.0, -23.0]

def _ellipse(y, a, c, b):
    # ellipse in plane normal to y; x radius a, z radius b
    if a >= b:
        return cq.Wire.makeEllipse(a, b, V(0, y, c), V(0, 1, 0), V(1, 0, 0))
    return cq.Wire.makeEllipse(b, a, V(0, y, c), V(0, 1, 0), V(0, 0, 1))

def loft(offset, stations):
    ws = []
    for y in stations:
        a, c, b = fairing_section(y)
        ws.append(_ellipse(y, max(a - offset, 0.02), c, max(b - offset, 0.02)))
    return cq.Solid.makeLoft(ws, ruled=False)

def wedge(phi_deg, y0, y1, R=30.0):
    """region within phi of straight-down, seen from the hinge line (x=0, z=piv_z)"""
    f = math.radians(phi_deg); pz = P['piv_z']
    pts = [(0.0, pz), (R * math.sin(f), pz - R * math.cos(f)), (R * math.sin(f), pz - 2 * R),
           (-R * math.sin(f), pz - 2 * R), (-R * math.sin(f), pz - R * math.cos(f))]
    return extrude_xz(pts, y0, y1)

def seam_point(y, phi_deg=None):
    """(x, z) where the seam meets the outer skin at station y"""
    phi = math.radians(P['seam_deg'] if phi_deg is None else phi_deg)
    a, c, b = fairing_section(y)
    lo, hi = 0.0, 30.0
    for _ in range(60):
        r = (lo + hi) / 2
        x, z = r * math.sin(phi), P['piv_z'] - r * math.cos(phi)
        if (x / a) ** 2 + ((z - c) / b) ** 2 < 1: lo = r
        else: hi = r
    return r * math.sin(phi), P['piv_z'] - r * math.cos(phi)

def box(x0, x1, y0, y1, z0, z1):
    return cq.Solid.makeBox(x1 - x0, y1 - y0, z1 - z0, V(x0, y0, z0))

def cyl(r, p0, p1):
    p0, p1 = V(*p0), V(*p1)
    d = p1 - p0
    return cq.Solid.makeCylinder(r, d.Length, p0, d.normalized())

def extrude_xz(pts, y0, y1):
    """polygon in x-z plane, extruded along +y from y0 to y1"""
    w = cq.Wire.makePolygon([V(x, y0, z) for x, z in pts], close=True)
    f = cq.Face.makeFromWires(w)
    return cq.Solid.extrudeLinear(f, V(0, y1 - y0, 0))

def extrude_yz(pts, x0, x1):
    w = cq.Wire.makePolygon([V(x0, y, z) for y, z in pts], close=True)
    f = cq.Face.makeFromWires(w)
    return cq.Solid.extrudeLinear(f, V(x1 - x0, 0, 0))

def U(*shapes):
    s = shapes[0]
    for o in shapes[1:]:
        s = s.fuse(o)
    c = s.clean()
    return c if c.isValid() else s

def bar_xz(p0, p1, w, y0, y1):
    """flat bar of width w between two x-z points"""
    (x0, z0), (x1, z1) = p0, p1
    dx, dz = x1 - x0, z1 - z0
    L = math.hypot(dx, dz)
    nx, nz = -dz / L * w / 2, dx / L * w / 2
    pts = [(x0 + nx, z0 + nz), (x1 + nx, z1 + nz), (x1 - nx, z1 - nz), (x0 - nx, z0 - nz)]
    s = extrude_xz(pts, y0, y1)
    for (x, z) in (p0, p1):
        s = s.fuse(cyl(w / 2, (x, y0, z), (x, y1, z)))
    return s

def bar_yz(p0, p1, w, x0, x1):
    (y0, z0), (y1, z1) = p0, p1
    dy, dz = y1 - y0, z1 - z0
    L = math.hypot(dy, dz)
    ny, nz = -dz / L * w / 2, dy / L * w / 2
    pts = [(y0 + ny, z0 + nz), (y1 + ny, z1 + nz), (y1 - ny, z1 - nz), (y0 - ny, z0 - nz)]
    s = extrude_yz(pts, x0, x1)
    for (y, z) in (p0, p1):
        s = s.fuse(cyl(w / 2, (x0, y, z), (x1, y, z)))
    return s

# ---------------- kinematics (pure python; same code goes in the macro) ----------------
def rot_y_about(pt, cx, cz, ang):
    """rotate point about axis parallel to y through (cx, *, cz); ang radians, right-hand about +y"""
    x, y, z = pt
    dx, dz = x - cx, z - cz
    c, s = math.cos(ang), math.sin(ang)
    return (cx + dx * c + dz * s, y, cz - dx * s + dz * c)

def rot_x_about(pt, cy, cz, ang):
    """rotate about axis parallel to x through (*, cy, cz), right-hand about +x"""
    x, y, z = pt
    dy, dz = y - cy, z - cz
    c, s = math.cos(ang), math.sin(ang)
    return (x, cy + dy * c - dz * s, cz + dy * s + dz * c)

def key_points():
    p = P
    a30 = math.radians(30)
    A0 = (p['arm_x'], p['shaft_y'] - p['Ls'] * math.cos(a30), p['shaft_z'] - p['Ls'] * math.sin(a30))
    B0 = (p['arm_x'], p['link_y'], p['piv_z'] + p['arm_dz'])
    return A0, B0

def solve(beta_deg):
    """door angle -> (gamma_right, gamma_left, shaft_theta) in radians"""
    p = P
    b = math.radians(beta_deg)
    A0, B0 = key_points()
    L = math.dist(A0, B0)
    B = rot_y_about(B0, 0.0, p['piv_z'], -b)       # right door group rotates -beta about +y
    f = lambda th: math.dist(rot_x_about(A0, p['shaft_y'], p['shaft_z'], th), B) - L
    lo, hi = math.radians(-120), 0.0                 # tip rises for negative theta
    flo, fhi = f(lo), f(hi)
    if beta_deg <= 1e-9:
        return -b, b, 0.0
    if flo * fhi > 0:
        raise ValueError('linkage cannot reach beta=%g' % beta_deg)
    for _ in range(80):
        m = (lo + hi) / 2
        if f(lo) * f(m) <= 0:
            hi = m
        else:
            lo = m
    return -b, b, (lo + hi) / 2

# ---------------- parts ----------------
def build():
    p = P
    t = p['t']
    zc = p['zc']
    outer = loft(0.0, STATIONS)
    inner_st = STATIONS[1:-1] + [-22.94]
    inner = loft(t, inner_st)
    inner2 = loft(2 * t, inner_st[1:-1] + [-22.88])
    skin = outer.cut(inner)

    phi = p['seam_deg']
    opening = wedge(phi, p['open_y_aft'], p['open_y_fwd'])
    doors = skin.intersect(opening)
    door_R = doors.intersect(box(0, 10, -30, 30, -20, 20))    # door 20 (right)
    door_L = doors.intersect(box(-10, 0, -30, 30, -20, 20))   # door 21 (left)

    # strut 13: leaves axle inboard end, runs up/inboard
    s0 = (-3.3, 0.0, 0.0)
    sd = (-0.6, 0.0, 0.8)
    s1 = (s0[0] + 14 * sd[0], 0.0, s0[2] + 14 * sd[2])
    strut = cyl(0.6, s0, s1)
    fixed = skin.cut(opening).cut(cyl(0.68, s0, s1))

    def bulkhead(y0):
        # bulkhead stops at the seam (V-shaped lower edge) but keeps a boss round the hinge bolt
        slab = inner.intersect(box(-10, 10, y0, y0 + p['bh_t'], -20, 20))
        notch = wedge(phi, y0 - 1, y0 + p['bh_t'] + 1).cut(cyl(1.0, (0, y0 - 2, p['piv_z']), (0, y0 + 2, p['piv_z'])))
        return slab.cut(notch)
    bh17 = bulkhead(p['bh17_y'])
    bh18 = bulkhead(p['bh18_y'])
    bh17 = bh17.cut(cyl(0.68, s0, s1))

    # seal strips 74 on fixed wall (Fig 5), spanning juncture with doors
    layer = inner.cut(inner2)
    e = P['seal_lip']
    de = math.degrees(e / 4.8)            # lip width expressed as an angle at the seam
    ring = wedge(phi + de, p['open_y_aft'] - e, p['open_y_fwd'] + e).cut(
        wedge(phi - de, p['open_y_aft'] + e, p['open_y_fwd'] - e))
    seal74 = layer.intersect(ring).cut(bh17).cut(bh18)
    # seal strip 73 carried by door 21 inner surface, spanning the seam
    seal73 = layer.intersect(box(-0.6, 0.3, p['open_y_aft'] + e + 0.05, p['open_y_fwd'] - e - 0.05, -20, 20)).intersect(
        wedge(phi - 2 * de, -30, 30))

    # wheel 15 / axle 16
    R, W = p['tire_R'], p['tire_W']
    tr = (R - p['rim_R']) / 2
    prof = cq.Wire.makeEllipse(W / 2, tr, V(0, 0, p['rim_R'] + tr), V(0, 1, 0), V(1, 0, 0))
    tire = cq.Solid.revolve(cq.Face.makeFromWires(prof), 360, V(0, 0, 0), V(1, 0, 0))
    rim = cyl(p['rim_R'] + 0.25, (-2.0, 0, 0), (2.0, 0, 0)).cut(cyl(1.0, (-3, 0, 0), (3, 0, 0)))
    hub = cyl(1.2, (-2.3, 0, 0), (2.3, 0, 0))
    wheel = U(tire, rim, hub)
    axle = U(cyl(0.375, (-3.3, 0, 0), (2.8, 0, 0)), cyl(1.0, (-3.3, 0, 0), (-2.8, 0, 0)))
    bracketA = box(-4.62, -3.3, -0.1, 0.1, -0.9, 0.9)

    # ---- door levers 24 (right door) / 25 (left door) on pivot bolt 26 ----
    pz = p['piv_z']
    y17f = p['bh17_y'] + p['bh_t']          # forward face of bulkhead 17 (8.1)
    bolt26 = U(cyl(0.125, (0, p['bh17_y'] - 0.1, pz), (0, 9.4, pz)),
               cyl(0.25, (0, 9.25, pz), (0, 9.4, pz)))
    sleeve27 = U(cyl(0.22, (0, y17f, pz), (0, 8.25, pz)), cyl(0.22, (0, 8.44, pz), (0, 8.75, pz)))

    def door_lever(sign, y0, y1, legx0, fwd=1):
        # shank inclines away from its own door, foot crosses the seam, leg 28/30 follows door contour
        a, c, b = fairing_section((y0 + y1) / 2)
        def zin(x):   # door inner-skin height at lateral position x (closed)
            return c - (b - t) * math.sqrt(max(0.0, 1 - (x / (a - t)) ** 2))
        hubp = (0.0, pz)
        fx0 = P['shank_tilt_x']
        foot = (-sign * fx0, zin(fx0) + 0.38)   # shank leans AWAY from its own door
        shank = bar_xz(hubp, foot, 0.5, y0, y1)
        fx = legx0 + 0.25
        footbar = bar_xz(foot, (sign * fx, zin(fx) + 0.15 + 0.05), 0.3, y0, y1)
        lo_x, hi_x = sorted((sign * legx0, sign * 6))
        # leg tapers toward its outer end (patent col.4) and stops short of edge 19
        leg = inner.cut(loft(t + 0.19, inner_st[1:-1] + [-22.7])).intersect(
            box(lo_x, hi_x, y0, y1, -20, 20)).intersect(wedge(phi - P['leg_taper_deg'], -30, 30))
        leg = leg.fuse(inner.cut(loft(t + 0.07, inner_st[1:-1] + [-22.7])).intersect(
            box(lo_x, hi_x, y0, y1, -20, 20)).intersect(wedge(phi - P['leg_end_deg'], -30, 30)))
        arm = bar_xz(hubp, (sign * p['arm_x'], pz + p['arm_dz']), 0.45, y0, y1)
        hub = cyl(0.42, (0, y0, pz), (0, y1, pz))
        lever = U(shank, footbar, leg, arm, hub).cut(cyl(0.13, (0, -20, pz), (0, 20, pz)))
        # arm-tip bolt (48 / 42) reaching out to the link plane (away from the bulkhead), with sleeve
        bt = (sign * p['arm_x'], pz + p['arm_dz'])
        yback, yface = (y0 - 0.05, y1) if fwd > 0 else (y1 + 0.05, y0)
        bolt = U(cyl(0.125, (bt[0], yback, bt[1]), (bt[0], fwd * (p['link_y'] + 0.2), bt[1])),
                 cyl(0.2, (bt[0], yface, bt[1]), (bt[0], fwd * (p['link_y'] - 0.1), bt[1])))
        return lever, bolt

    lever24, bolt48 = door_lever(+1, 8.25, 8.44, 0.40)
    lever25, bolt42 = door_lever(-1, 8.75, 8.94, 0.70)
    # rear (bulkhead 18) set: same hinge line, levers built against the tail's own door contour
    lever24a, bolt48a = door_lever(+1, -8.44, -8.25, 0.40, fwd=-1)
    lever25a, bolt42a = door_lever(-1, -8.94, -8.75, 0.70, fwd=-1)

    # ---- cross shaft 33, shaft levers 34/35, brackets 50/51, actuator lever 56, stud 60 ----
    sy, sz = p['shaft_y'], p['shaft_z']
    shaft = cyl(0.25, (-2.6, sy, sz), (2.3, sy, sz))
    A0, B0 = key_points()
    lev35 = bar_yz((sy, sz), (A0[1], A0[2]), 0.45, 1.58, 1.77)
    lev34 = bar_yz((sy, sz), (A0[1], A0[2]), 0.45, -1.77, -1.58)
    pin38 = cyl(0.12, (-1.77, A0[1], A0[2]), (-1.2, A0[1], A0[2]))
    pin44 = cyl(0.12, (1.2, A0[1], A0[2]), (1.77, A0[1], A0[2]))
    a60 = math.radians(-60)
    st = (sy + p['act_L'] * math.cos(a60), sz + p['act_L'] * math.sin(a60))
    lev56 = bar_yz((sy, sz), st, 0.5, -2.52, -2.33)
    stud60 = cyl(0.12, (-2.75, st[0], st[1]), (-2.33, st[0], st[1]))
    shaft_grp = U(shaft, lev34, lev35, pin38, pin44, lev56, stud60)

    def bracket(sign):
        xa0, xa1 = sorted((sign * 2.0, sign * 2.12))
        fa = extrude_yz([(y17f, 0.9), (sy + 0.55, sz - 0.55), (sy + 0.55, sz + 0.55), (y17f, 2.6)], xa0, xa1)
        fa = fa.cut(cyl(0.26, (-3, sy, sz), (3, sy, sz)))
        xb0, xb1 = sorted((sign * 1.5, sign * 2.12))
        fb = box(xb0, xb1, y17f, y17f + 0.12, 0.6, 2.9)
        bolts = U(cyl(0.12, (sign * 1.75, p['bh17_y'] - 0.1, 1.0), (sign * 1.75, y17f + 0.25, 1.0)),
                  cyl(0.12, (sign * 1.75, p['bh17_y'] - 0.1, 2.5), (sign * 1.75, y17f + 0.25, 2.5)))
        sleeve54 = cyl(0.34, (min(xa0, xa1) - 0.0 if sign < 0 else xa0 - 0.1, sy, sz),
                       (xa1 + 0.1 if sign > 0 else xa1, sy, sz)).cut(cyl(0.26, (-3, sy, sz), (3, sy, sz)))
        return U(fa, fb, bolts, sleeve54)
    brackets = U(bracket(+1), bracket(-1))

    # links 36 / 37 are generated per pose (see link_shape)
    # cable 63/64: inner wire runs aft from stud 60 to bulkhead 17; casing 65 behind bulkhead
    cx, cz = -2.6, st[1]
    casing = U(cyl(0.16, (cx, y17f + 0.4, cz), (cx, p['bh17_y'] - 0.6, cz)),
               cyl(0.16, (cx, p['bh17_y'] - 0.6, cz), (-3.0, 2.5, 7.4)),
               cyl(0.16, (-3.0, 2.5, 7.4), (-5.6, 0.0, 10.5)))
    wire = cyl(0.05, (cx, st[0], cz), (cx, y17f + 0.2, cz))

    my = lambda sh: sh.mirror('XZ')       # front -> rear (bulkhead 17 -> bulkhead 18 is an exact y-mirror)
    casing_a = U(cyl(0.16, (cx, -(y17f + 0.4), cz), (cx, -(p['bh17_y'] - 0.6), cz)),
                 cyl(0.16, (cx, -(p['bh17_y'] - 0.6), cz), (-3.0, -2.5, 7.4)),
                 cyl(0.16, (-3.0, -2.5, 7.4), (-5.6, 0.0, 10.5)))
    parts = dict(
        FixedShell=fixed, Door20_Right=door_R, Door21_Left=door_L,
        Bulkhead17=bh17, Bulkhead18=bh18, Seal74=seal74, Seal73=seal73,
        Wheel15=wheel, Axle16=axle, Strut13=strut, BracketA=bracketA,
        Bolt26=U(bolt26, sleeve27), Lever24=lever24, Bolt48=bolt48, Lever25=lever25, Bolt42=bolt42,
        ShaftAssy=shaft_grp, Brackets50_51=brackets, CableCasing65=casing, CableWire63=wire,
        Bolt26_Aft=my(U(bolt26, sleeve27)), Lever24_Aft=lever24a, Bolt48_Aft=bolt48a,
        Lever25_Aft=lever25a, Bolt42_Aft=bolt42a, ShaftAssy_Aft=my(shaft_grp),
        Brackets50_51_Aft=my(brackets), CableCasing65_Aft=casing_a, CableWire63_Aft=my(wire),
    )
    return parts

# which rigid group each part belongs to
GROUPS = dict(
    Door20_Right='R', Lever24='R', Bolt48='R',
    Door21_Left='L', Lever25='L', Bolt42='L', Seal73='L',
    ShaftAssy='S', CableWire63='W',
    Lever24_Aft='R', Bolt48_Aft='R', Lever25_Aft='L', Bolt42_Aft='L',
    ShaftAssy_Aft='SA', CableWire63_Aft='WA',
)

def link_shape(A, B):
    """link 36/37 as flat-ish bar with eyes, between points A (top) and B (bottom)"""
    return U(cyl(0.11, A, B), cq.Solid.makeSphere(0.2, V(*A)), cq.Solid.makeSphere(0.2, V(*B)))

def link_points(beta_deg):
    p = P
    gR, gL, th = solve(beta_deg)
    A0, B0 = key_points()
    AR = rot_x_about(A0, p['shaft_y'], p['shaft_z'], th)
    BR = rot_y_about(B0, 0.0, p['piv_z'], gR)
    A0L = (-A0[0], A0[1], A0[2]); B0L = (-B0[0], B0[1], B0[2])
    AL = rot_x_about(A0L, p['shaft_y'], p['shaft_z'], th)
    BL = rot_y_about(B0L, 0.0, p['piv_z'], gL)
    return (AR, BR), (AL, BL)

def stud_point(beta_deg):
    p = P
    _, _, th = solve(beta_deg)
    a60 = math.radians(-60)
    st = (-2.5, p['shaft_y'] + p['act_L'] * math.cos(a60), p['shaft_z'] + p['act_L'] * math.sin(a60))
    return st, rot_x_about(st, p['shaft_y'], p['shaft_z'], th)

def posed(parts, beta_deg):
    """return dict of shapes moved to door angle beta"""
    p = P
    gR, gL, th = solve(beta_deg)
    out = {}
    for n, s in parts.items():
        g = GROUPS.get(n)
        if g == 'R':
            s = s.rotate(V(0, 0, p['piv_z']), V(0, 1, p['piv_z']), math.degrees(gR))
        elif g == 'L':
            s = s.rotate(V(0, 0, p['piv_z']), V(0, 1, p['piv_z']), math.degrees(gL))
        elif g == 'S':
            s = s.rotate(V(0, p['shaft_y'], p['shaft_z']), V(1, p['shaft_y'], p['shaft_z']), math.degrees(th))
        elif g == 'SA':   # rear shaft is a y-mirror: turns the opposite way
            s = s.rotate(V(0, -p['shaft_y'], p['shaft_z']), V(1, -p['shaft_y'], p['shaft_z']), -math.degrees(th))
        elif g == 'W':
            s0, s1 = stud_point(beta_deg)
            s = s.translate(V(0, s1[1] - s0[1], s1[2] - s0[2]))
        elif g == 'WA':
            s0, s1 = stud_point(beta_deg)
            s = s.translate(V(0, -(s1[1] - s0[1]), s1[2] - s0[2]))
        out[n] = s
    (AR, BR), (AL, BL) = link_points(beta_deg)
    out['Link37'] = link_shape(AR, BR)
    out['Link36'] = link_shape(AL, BL)
    my = lambda q: (q[0], -q[1], q[2])
    out['Link37_Aft'] = link_shape(my(AR), my(BR))
    out['Link36_Aft'] = link_shape(my(AL), my(BL))
    return out

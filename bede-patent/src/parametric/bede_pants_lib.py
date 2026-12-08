# -*- coding: utf-8 -*-
"""bede_pants_lib -- parametric model of Bede's wheel pants (US 3,750,986, 1973)
with enlarged doors and an added rear door mechanism.

This module is written to the FreeCAD user-macro folder by Bede_wheel_pants_parametric.FCMacro.
FreeCAD needs it there to rebuild the model when a saved file is reopened.

Model space: inches; origin = axle centre; +x = door-20 side; +y = forward (nose); +z = up.
FreeCAD (world) space: millimetres; nose toward -Y, so FreeCAD's Front view looks at the nose.
The same geometry code runs on two kernels: FreeCAD's Part module (FCK) and CadQuery (CQK,
used only for testing outside FreeCAD).
"""
import math

IN = 25.4

# --------------------------------------------------------------------------------------------
# Parameters: (key, default, unit, group, description).  Lengths in inches.
# --------------------------------------------------------------------------------------------
PARAMS = [
    ('door_open_deg', 0.0, '(degrees)', 'Motion', 'Current door angle (0 = closed). The slider sets this.'),
    ('beta_max', 49.0, '(degrees)', 'Motion', 'Slider / animation limit. Use "Find max opening" to see what is clear.'),
    ('rear_mech', 1.0, '(1 or 0)', 'Motion', '1 = add the rear (bulkhead 18) door mechanism, 0 = patent-style front only'),

    ('seam_deg', 50.0, '(degrees)', 'Doors', 'Door size: seam line angle from straight down, measured at the hinge line'),
    ('open_y_fwd', 9.5, '(inches)', 'Doors', 'Front end of door opening (fwd of axle). Must be ahead of bulkhead 17 front face'),
    ('open_y_aft', -9.5, '(inches)', 'Doors', 'Rear end of door opening (aft of axle is negative)'),
    ('seam_relief_deg', 4.0, '(degrees)', 'Doors', 'Bevel on the inside of the door edges so they can start to swing without rubbing the fixed shell (0 = sharp edge)'),
    ('seal_lip', 0.2, '(inches)', 'Doors', 'Seal strip 74 overlap past the door edge'),

    ('piv_z', -0.5, '(inches)', 'Hinge & levers', 'Height of the hinge line (pivot bolts 26) above the axle'),
    ('shank_tilt_x', 1.3, '(inches)', 'Hinge & levers', 'How far each door lever leans AWAY from its own door (more = more swing)'),
    ('arm_x', 1.45, '(inches)', 'Hinge & levers', 'Sideways reach of the lever arm that the link pulls on'),
    ('arm_dz', -0.3, '(inches)', 'Hinge & levers', 'Height of that arm tip relative to the hinge line'),
    ('leg_taper_deg', 16.0, '(degrees)', 'Hinge & levers', 'Thick part of lever leg stops this far short of the seam'),
    ('leg_end_deg', 10.0, '(degrees)', 'Hinge & levers', 'Thin tip of lever leg stops this far short of the seam'),

    ('shaft_fwd', 2.55, '(inches)', 'Linkage', 'Cross shaft 33 distance ahead of bulkhead 17 front face (mirrored at the rear)'),
    ('shaft_z', 1.6, '(inches)', 'Linkage', 'Cross shaft height'),
    ('shaft_lever_len', 1.5, '(inches)', 'Linkage', 'Shaft lever 34/35 length'),
    ('link_fwd', 1.05, '(inches)', 'Linkage', 'Plane of links 36/37, ahead of bulkhead 17 front face'),
    ('act_L', 1.5, '(inches)', 'Linkage', 'Actuator arm 56 length (cable pulls its tip)'),

    ('bh17_y', 7.6, '(inches)', 'Bulkheads', 'Front bulkhead 17: position of its aft face'),
    ('bh18_y', -8.1, '(inches)', 'Bulkheads', 'Rear bulkhead 18: position of its aft face'),
    ('bh_t', 0.5, '(inches)', 'Bulkheads', 'Bulkhead thickness (patent: about 0.5 in)'),

    ('nose_y', 14.0, '(inches)', 'Fairing', 'Nose tip, ahead of axle'),
    ('max_y', 1.0, '(inches)', 'Fairing', 'Station of the largest cross-section'),
    ('tail_y', -23.0, '(inches)', 'Fairing', 'Tail end, behind axle (negative)'),
    ('half_w', 4.75, '(inches)', 'Fairing', 'Half the maximum width'),
    ('top_z', 8.2, '(inches)', 'Fairing', 'Top of the largest section, above axle'),
    ('bot_z', -7.9, '(inches)', 'Fairing', 'Bottom of the largest section (below the ground line, as in Fig. 1)'),
    ('tail_bot_rise', 11.0, '(inches)', 'Fairing', 'How far the bottom line sweeps up to the tail'),
    ('tail_top_drop', 0.8, '(inches)', 'Fairing', 'How far the top line drops to the tail'),
    ('tail_width_loss', 0.85, '(fraction)', 'Fairing', 'Fraction of width lost by the tail end (0..0.95)'),
    ('shell_t', 0.060, '(inches)', 'Fairing', 'Shell and door thickness (patent: about 0.060 in)'),

    ('tire_R', 7.0, '(inches)', 'Wheel', 'Tire radius (assumed 5.00-5 class, about 14 in OD)'),
    ('tire_W', 5.0, '(inches)', 'Wheel', 'Tire width'),
    ('rim_R', 2.5, '(inches)', 'Wheel', 'Rim radius'),
]
DEFAULTS = {k: v for k, v, *_ in PARAMS}
MOTION_KEYS = ('door_open_deg', 'beta_max')
GEOM_KEYS = [k for k, *_ in PARAMS if k not in MOTION_KEYS]

PART_NAMES = ['FixedShell', 'Door20', 'Door21', 'Bulkhead17', 'Bulkhead18', 'Seal74', 'Seal73',
              'Wheel15', 'Axle16', 'Strut13', 'BracketA',
              'Bolt26', 'Lever24', 'Bolt48', 'Lever25', 'Bolt42', 'ShaftAssy', 'Brackets50_51',
              'CableCasing65', 'CableWire63', 'Link36', 'Link37',
              'Bolt26_Aft', 'Lever24_Aft', 'Bolt48_Aft', 'Lever25_Aft', 'Bolt42_Aft', 'ShaftAssy_Aft',
              'Brackets50_51_Aft', 'CableCasing65_Aft', 'CableWire63_Aft', 'Link36_Aft', 'Link37_Aft']
GROUPS = dict(Door20='R', Lever24='R', Bolt48='R', Lever24_Aft='R', Bolt48_Aft='R',
              Door21='L', Lever25='L', Bolt42='L', Seal73='L', Lever25_Aft='L', Bolt42_Aft='L',
              ShaftAssy='S', CableWire63='W', ShaftAssy_Aft='SA', CableWire63_Aft='WA',
              Link36='K', Link37='K', Link36_Aft='K', Link37_Aft='K')
COLORS = dict(FixedShell=(0.86, 0.87, 0.89), Door20=(0.95, 0.55, 0.15), Door21=(0.95, 0.70, 0.20),
              Bulkhead17=(0.55, 0.70, 0.55), Bulkhead18=(0.55, 0.70, 0.55), Seal74=(0.15, 0.15, 0.15),
              Seal73=(0.15, 0.15, 0.15), Wheel15=(0.25, 0.25, 0.27), Axle16=(0.6, 0.6, 0.6),
              Strut13=(0.5, 0.52, 0.55), BracketA=(0.6, 0.6, 0.6), Bolt26=(0.75, 0.75, 0.2),
              Lever24=(0.25, 0.45, 0.85), Lever25=(0.35, 0.60, 0.95), Bolt48=(0.75, 0.75, 0.2),
              Bolt42=(0.75, 0.75, 0.2), ShaftAssy=(0.2, 0.7, 0.35), Brackets50_51=(0.55, 0.55, 0.6),
              CableCasing65=(0.1, 0.1, 0.1), CableWire63=(0.8, 0.1, 0.1), Link36=(0.85, 0.15, 0.15),
              Link37=(0.85, 0.15, 0.15))

def color_of(name):
    return COLORS.get(name.replace('_Aft', ''), (0.7, 0.7, 0.7))

# parts that are meant to touch / pass through each other (bolted, riveted, cable in casing...)
_EXPECTED = [('Lever24', 'Bolt48'), ('Lever25', 'Bolt42'), ('Bolt26', 'Bulkhead17'), ('Brackets50_51', 'Bulkhead17'),
             ('Strut13', 'Axle16'), ('Axle16', 'Wheel15'), ('BracketA', 'Axle16'), ('BracketA', 'FixedShell'),
             ('BracketA', 'Strut13'), ('CableCasing65', 'Bulkhead17'), ('CableCasing65', 'FixedShell'),
             ('CableWire63', 'CableCasing65'), ('CableWire63', 'ShaftAssy'), ('Link37', 'ShaftAssy'),
             ('Link36', 'ShaftAssy'), ('Link37', 'Bolt48'), ('Link36', 'Bolt42'), ('Strut13', 'FixedShell'),
             ('Bulkhead17', 'FixedShell'), ('Bulkhead18', 'FixedShell'), ('Seal74', 'FixedShell'),
             ('Brackets50_51', 'ShaftAssy'), ('Bolt26', 'Lever24'), ('Bolt26', 'Lever25'),
             ('Door20', 'Lever24'), ('Door21', 'Lever25'), ('Seal73', 'Lever25'), ('Seal73', 'Door21'),
             ('Bulkhead17', 'CableWire63'), ('CableCasing65', 'CableCasing65_Aft'),
             ('Bolt26_Aft', 'Bulkhead18'), ('Brackets50_51_Aft', 'Bulkhead18'), ('CableCasing65_Aft', 'Bulkhead18'),
             ('CableCasing65_Aft', 'FixedShell'), ('CableWire63_Aft', 'CableCasing65_Aft'),
             ('CableWire63_Aft', 'ShaftAssy_Aft'), ('CableWire63_Aft', 'Bulkhead18'), ('Link37_Aft', 'ShaftAssy_Aft'),
             ('Link36_Aft', 'ShaftAssy_Aft'), ('Link37_Aft', 'Bolt48_Aft'), ('Link36_Aft', 'Bolt42_Aft'),
             ('Brackets50_51_Aft', 'ShaftAssy_Aft'), ('Bolt26_Aft', 'Lever24_Aft'), ('Bolt26_Aft', 'Lever25_Aft'),
             ('Lever24_Aft', 'Bolt48_Aft'), ('Lever25_Aft', 'Bolt42_Aft'), ('Door20', 'Lever24_Aft'),
             ('Door21', 'Lever25_Aft'), ('Seal73', 'Lever25_Aft'), ('Lever24', 'Lever24_Aft'), ('Lever25', 'Lever25_Aft')]
EXPECTED = set(frozenset(p) for p in _EXPECTED)


# --------------------------------------------------------------------------------------------
# Kernel adapters
# --------------------------------------------------------------------------------------------
class FCK(object):
    """FreeCAD Part backend"""
    def __init__(self):
        import FreeCAD, Part
        self.App, self.Part = FreeCAD, Part

    def V(self, p):
        return self.App.Vector(float(p[0]), float(p[1]), float(p[2]))

    def ellipse_wire(self, y, a, c, b):
        # ellipse in the plane y = const, half-axis a along x, b along z
        if a >= b:
            s1, s2 = (a, y, c), (0.0, y, c + b)
        else:
            s1, s2 = (0.0, y, c + b), (a, y, c)
        e = self.Part.Ellipse(self.V(s1), self.V(s2), self.V((0.0, y, c)))
        return self.Part.Wire([e.toShape()])

    def ellipse_face_xz(self, cx, cz, ax, bz):
        # ellipse in the plane y = 0 (for the tire profile)
        if ax >= bz:
            s1, s2 = (cx + ax, 0.0, cz), (cx, 0.0, cz + bz)
        else:
            s1, s2 = (cx, 0.0, cz + bz), (cx + ax, 0.0, cz)
        e = self.Part.Ellipse(self.V(s1), self.V(s2), self.V((cx, 0.0, cz)))
        return self.Part.Face(self.Part.Wire([e.toShape()]))

    def loft(self, wires):
        return self.Part.makeLoft(wires, True, False)

    def box(self, x0, x1, y0, y1, z0, z1):
        return self.Part.makeBox(x1 - x0, y1 - y0, z1 - z0, self.V((x0, y0, z0)))

    def cyl(self, r, p0, p1):
        a, b = self.V(p0), self.V(p1)
        d = b - a
        return self.Part.makeCylinder(r, d.Length, a, d)

    def sphere(self, r, p):
        return self.Part.makeSphere(r, self.V(p))

    def prism(self, pts3, dvec):
        w = self.Part.makePolygon([self.V(p) for p in pts3] + [self.V(pts3[0])])
        return self.Part.Face(w).extrude(self.V(dvec))

    def revolve_x(self, face):
        return face.revolve(self.V((0, 0, 0)), self.V((1, 0, 0)), 360)

    def fuse(self, a, b):
        return a.fuse(b)

    def cut(self, a, b):
        return a.cut(b)

    def common(self, a, b):
        return a.common(b)

    def clean(self, s):
        try:
            c = s.removeSplitter()
            return c if c.isValid() else s
        except Exception:
            return s

    def mirror_y(self, s, ym):
        return s.mirror(self.V((0, ym, 0)), self.V((0, 1, 0)))

    def rotate(self, s, centre, axis, deg):
        c = s.copy()
        c.rotate(self.V(centre), self.V(axis), deg)
        return c

    def translate(self, s, v):
        c = s.copy()
        c.translate(self.V(v))
        return c

    def to_world(self, s):
        c = s.mirror(self.V((0, 0, 0)), self.V((0, 1, 0)))   # nose to -Y
        try:
            c.scale(IN)                                      # inches -> mm (in place)
        except AttributeError:
            m = self.App.Matrix()
            m.scale(IN, IN, IN)
            c = c.transformGeometry(m)
        return c

    def volume(self, s):
        return s.Volume

    def is_valid(self, s):
        return s.isValid()

    def bbox(self, s):
        b = s.BoundBox
        return (b.XMin, b.XMax, b.YMin, b.YMax, b.ZMin, b.ZMax)

    def empty(self):
        return self.Part.Shape()


class CQK(object):
    """CadQuery backend (testing outside FreeCAD)"""
    def __init__(self):
        import cadquery as cq
        self.cq = cq
        self.Vec = cq.Vector

    def V(self, p):
        return self.Vec(float(p[0]), float(p[1]), float(p[2]))

    def ellipse_wire(self, y, a, c, b):
        cq, V = self.cq, self.V
        if a >= b:
            return cq.Wire.makeEllipse(a, b, V((0, y, c)), V((0, 1, 0)), V((1, 0, 0)))
        return cq.Wire.makeEllipse(b, a, V((0, y, c)), V((0, 1, 0)), V((0, 0, 1)))

    def ellipse_face_xz(self, cx, cz, ax, bz):
        cq, V = self.cq, self.V
        if ax >= bz:
            w = cq.Wire.makeEllipse(ax, bz, V((cx, 0, cz)), V((0, 1, 0)), V((1, 0, 0)))
        else:
            w = cq.Wire.makeEllipse(bz, ax, V((cx, 0, cz)), V((0, 1, 0)), V((0, 0, 1)))
        return cq.Face.makeFromWires(w)

    def loft(self, wires):
        return self.cq.Solid.makeLoft(wires, ruled=False)

    def box(self, x0, x1, y0, y1, z0, z1):
        return self.cq.Solid.makeBox(x1 - x0, y1 - y0, z1 - z0, self.V((x0, y0, z0)))

    def cyl(self, r, p0, p1):
        a, b = self.V(p0), self.V(p1)
        d = b - a
        return self.cq.Solid.makeCylinder(r, d.Length, a, d.normalized())

    def sphere(self, r, p):
        return self.cq.Solid.makeSphere(r, self.V(p))

    def prism(self, pts3, dvec):
        w = self.cq.Wire.makePolygon([self.V(p) for p in pts3], close=True)
        return self.cq.Solid.extrudeLinear(self.cq.Face.makeFromWires(w), self.V(dvec))

    def revolve_x(self, face):
        return self.cq.Solid.revolve(face, 360, self.V((0, 0, 0)), self.V((1, 0, 0)))

    def fuse(self, a, b):
        return a.fuse(b)

    def cut(self, a, b):
        return a.cut(b)

    def common(self, a, b):
        return a.intersect(b)

    def clean(self, s):
        c = s.clean()
        return c if c.isValid() else s

    def mirror_y(self, s, ym):
        return s.mirror('XZ', self.V((0, ym, 0)))

    def rotate(self, s, centre, axis, deg):
        c = self.V(centre)
        return s.rotate(c, c + self.V(axis), deg)

    def translate(self, s, v):
        return s.translate(self.V(v))

    def to_world(self, s):
        return s.mirror('XZ').scale(IN)

    def volume(self, s):
        return s.Volume()

    def is_valid(self, s):
        return s.isValid()

    def bbox(self, s):
        b = s.BoundingBox()
        return (b.xmin, b.xmax, b.ymin, b.ymax, b.zmin, b.zmax)

    def empty(self):
        return None


# --------------------------------------------------------------------------------------------
# Model
# --------------------------------------------------------------------------------------------
class Model(object):
    NOSE_FR = [12.95 / 13, 12.6 / 13, 11.8 / 13, 10.5 / 13, 8.5 / 13, 6.0 / 13, 3.0 / 13, 0.0]
    TAIL_FR = [0.125, 0.25, 0.375, 0.5, 0.625, 0.75, 0.875, 1.0]

    def __init__(self, P, K):
        self.P = dict(DEFAULTS)
        self.P.update(P)
        self.K = K
        p = self.P
        self.y17f = p['bh17_y'] + p['bh_t']                    # front face of bulkhead 17
        self.ym = (self.y17f + p['bh18_y']) / 2.0              # front<->rear mirror plane
        self.shaft_y = self.y17f + p['shaft_fwd']
        self.link_y = self.y17f + p['link_fwd']
        n, m, tl = p['nose_y'], p['max_y'], p['tail_y']
        self.stations = [m + f * (n - m) for f in self.NOSE_FR] + [m - f * (m - tl) for f in self.TAIL_FR]

    # ---------- shape of the fairing ----------
    def section(self, y):
        """(half_width, centre_z, half_height) of the outer skin at station y"""
        p = self.P
        if y >= p['max_y']:
            f = math.sqrt(max(0.0, 1 - ((y - p['max_y']) / (p['nose_y'] - p['max_y'])) ** 2))
            c = (p['top_z'] + p['bot_z']) / 2
            return p['half_w'] * f, c, (p['top_z'] - p['bot_z']) / 2 * f
        u = min(1.0, max(0.0, (p['max_y'] - y) / (p['max_y'] - p['tail_y'])))
        top = p['top_z'] - p['tail_top_drop'] * u
        bot = p['bot_z'] + p['tail_bot_rise'] * u ** 1.5
        a = p['half_w'] * (1 - p['tail_width_loss'] * u ** 1.3)
        return a, (top + bot) / 2, (top - bot) / 2

    def loft(self, offset, stations):
        ws = []
        for y in stations:
            a, c, b = self.section(y)
            ws.append(self.K.ellipse_wire(y, max(a - offset, 0.02), c, max(b - offset, 0.02)))
        return self.K.loft(ws)

    def seam_point(self, y, phi_deg=None):
        """(x, z) where the seam meets the outer skin at station y"""
        p = self.P
        phi = math.radians(p['seam_deg'] if phi_deg is None else phi_deg)
        a, c, b = self.section(y)
        lo, hi = 0.0, 40.0
        for _ in range(60):
            r = (lo + hi) / 2
            x, z = r * math.sin(phi), p['piv_z'] - r * math.cos(phi)
            if (x / a) ** 2 + ((z - c) / b) ** 2 < 1:
                lo = r
            else:
                hi = r
        return r * math.sin(phi), p['piv_z'] - r * math.cos(phi)

    # ---------- primitive helpers ----------
    def box(self, *a):
        return self.K.box(*a)

    def cyl(self, r, p0, p1):
        return self.K.cyl(r, p0, p1)

    def U(self, *shapes):
        s = shapes[0]
        for o in shapes[1:]:
            s = self.K.fuse(s, o)
        return self.K.clean(s)

    def extrude_xz(self, pts, y0, y1):
        return self.K.prism([(x, y0, z) for x, z in pts], (0, y1 - y0, 0))

    def extrude_yz(self, pts, x0, x1):
        return self.K.prism([(x0, y, z) for y, z in pts], (x1 - x0, 0, 0))

    def wedge(self, phi_deg, y0, y1, R=40.0):
        """everything within phi of straight down, seen from the hinge line"""
        f = math.radians(phi_deg)
        pz = self.P['piv_z']
        pts = [(0.0, pz), (R * math.sin(f), pz - R * math.cos(f)), (R * math.sin(f), pz - 2 * R),
               (-R * math.sin(f), pz - 2 * R), (-R * math.sin(f), pz - R * math.cos(f))]
        return self.extrude_xz(pts, y0, y1)

    def bar_xz(self, p0, p1, w, y0, y1):
        (x0, z0), (x1, z1) = p0, p1
        L = math.hypot(x1 - x0, z1 - z0)
        nx, nz = -(z1 - z0) / L * w / 2, (x1 - x0) / L * w / 2
        s = self.extrude_xz([(x0 + nx, z0 + nz), (x1 + nx, z1 + nz), (x1 - nx, z1 - nz), (x0 - nx, z0 - nz)], y0, y1)
        for (x, z) in (p0, p1):
            s = self.K.fuse(s, self.cyl(w / 2, (x, y0, z), (x, y1, z)))
        return s

    def bar_yz(self, p0, p1, w, x0, x1):
        (y0, z0), (y1, z1) = p0, p1
        L = math.hypot(y1 - y0, z1 - z0)
        ny, nz = -(z1 - z0) / L * w / 2, (y1 - y0) / L * w / 2
        s = self.extrude_yz([(y0 + ny, z0 + nz), (y1 + ny, z1 + nz), (y1 - ny, z1 - nz), (y0 - ny, z0 - nz)], x0, x1)
        for (y, z) in (p0, p1):
            s = self.K.fuse(s, self.cyl(w / 2, (x0, y, z), (x1, y, z)))
        return s

    # ---------- kinematics ----------
    @staticmethod
    def rot_y_about(pt, cx, cz, ang):
        x, y, z = pt
        dx, dz = x - cx, z - cz
        c, s = math.cos(ang), math.sin(ang)
        return (cx + dx * c + dz * s, y, cz - dx * s + dz * c)

    @staticmethod
    def rot_x_about(pt, cy, cz, ang):
        x, y, z = pt
        dy, dz = y - cy, z - cz
        c, s = math.cos(ang), math.sin(ang)
        return (x, cy + dy * c - dz * s, cz + dy * s + dz * c)

    def key_points(self):
        p = self.P
        a30 = math.radians(30)
        A0 = (p['arm_x'], self.shaft_y - p['shaft_lever_len'] * math.cos(a30), p['shaft_z'] - p['shaft_lever_len'] * math.sin(a30))
        B0 = (p['arm_x'], self.link_y, p['piv_z'] + p['arm_dz'])
        return A0, B0

    def solve(self, beta_deg):
        """door angle (deg) -> (gamma_right, gamma_left, shaft_theta) radians. ValueError if out of reach."""
        p = self.P
        if beta_deg <= 1e-9:
            return 0.0, 0.0, 0.0
        b = math.radians(beta_deg)
        A0, B0 = self.key_points()
        dist = lambda u, v: math.sqrt(sum((i - j) ** 2 for i, j in zip(u, v)))
        L = dist(A0, B0)
        B = self.rot_y_about(B0, 0.0, p['piv_z'], -b)
        f = lambda th: dist(self.rot_x_about(A0, self.shaft_y, p['shaft_z'], th), B) - L
        lo, hi = math.radians(-120), 0.0
        if f(lo) * f(hi) > 0:
            raise ValueError('linkage cannot reach %.1f deg' % beta_deg)
        for _ in range(80):
            mid = (lo + hi) / 2
            if f(lo) * f(mid) <= 0:
                hi = mid
            else:
                lo = mid
        return -b, b, (lo + hi) / 2

    def stud0(self):
        p = self.P
        a60 = math.radians(-60)
        return (-2.5, self.shaft_y + p['act_L'] * math.cos(a60), p['shaft_z'] + p['act_L'] * math.sin(a60))

    def link_points(self, beta_deg):
        p = self.P
        gR, gL, th = self.solve(beta_deg)
        A0, B0 = self.key_points()
        AR = self.rot_x_about(A0, self.shaft_y, p['shaft_z'], th)
        BR = self.rot_y_about(B0, 0.0, p['piv_z'], gR)
        A0L, B0L = (-A0[0], A0[1], A0[2]), (-B0[0], B0[1], B0[2])
        AL = self.rot_x_about(A0L, self.shaft_y, p['shaft_z'], th)
        BL = self.rot_y_about(B0L, 0.0, p['piv_z'], gL)
        my = lambda q: (q[0], 2 * self.ym - q[1], q[2])
        return {'Link37': (AR, BR), 'Link36': (AL, BL), 'Link37_Aft': (my(AR), my(BR)), 'Link36_Aft': (my(AL), my(BL))}

    def link_shape(self, A, B):
        K = self.K
        return K.fuse(K.fuse(self.cyl(0.11, A, B), K.sphere(0.2, A)), K.sphere(0.2, B))

    # ---------- build all parts at door angle 0 (model space, inches) ----------
    def build(self):
        p, K = self.P, self.K
        t = p['shell_t']
        st = self.stations
        outer = self.loft(0.0, st)
        inner_st = st[1:-1] + [p['tail_y'] + 0.06]
        inner = self.loft(t, inner_st)
        inner2 = self.loft(2 * t, inner_st[1:-1] + [p['tail_y'] + 0.12])
        skin = K.cut(outer, inner)

        phi = p['seam_deg']
        opening = self.wedge(phi, p['open_y_aft'], p['open_y_fwd'])
        doors = K.common(skin, opening)
        # Door-edge relief: as a door starts to swing, the inner corner of its edge moves straight into
        # the fixed shell edge until the shell's curvature carries the wall away. A stepped bevel on the
        # inside of the edge (outer skin stays flush) removes exactly that corner.
        rel = p['seam_relief_deg']
        if rel > 0:
            N = 4
            for k in range(N):
                band = K.cut(self.wedge(phi - rel * k / N, p['open_y_aft'] - 1, p['open_y_fwd'] + 1),
                             self.wedge(phi - rel * (k + 1) / N, p['open_y_aft'] - 1, p['open_y_fwd'] + 1))
                deep = outer if k == 0 else self.loft(t * k / N, st)
                doors = K.clean(K.cut(doors, K.common(band, deep)))
        door_R = K.common(doors, self.box(0, 20, -40, 40, -30, 30))     # door 20
        door_L = K.common(doors, self.box(-20, 0, -40, 40, -30, 30))    # door 21

        W2 = p['tire_W'] / 2
        s0 = (-(W2 + 0.8), 0.0, 0.0)                                   # strut 13 root at axle inboard end
        s1 = (s0[0] - 8.4, 0.0, 11.2)
        strut = self.cyl(0.6, s0, s1)
        fixed = K.cut(K.cut(skin, opening), self.cyl(0.68, s0, s1))

        def bulkhead(y0):
            slab = K.common(inner, self.box(-20, 20, y0, y0 + p['bh_t'], -30, 30))
            notch = K.cut(self.wedge(phi, y0 - 1, y0 + p['bh_t'] + 1),
                          self.cyl(1.0, (0, y0 - 2, p['piv_z']), (0, y0 + 2, p['piv_z'])))
            return K.cut(slab, notch)
        bh17 = K.cut(bulkhead(p['bh17_y']), self.cyl(0.68, s0, s1))
        bh18 = bulkhead(p['bh18_y'])

        layer = K.cut(inner, inner2)
        e = p['seal_lip']
        de = math.degrees(e / 4.8)
        ring = K.cut(self.wedge(phi + de, p['open_y_aft'] - e, p['open_y_fwd'] + e),
                     self.wedge(phi - de, p['open_y_aft'] + e, p['open_y_fwd'] - e))
        seal74 = K.cut(K.cut(K.common(layer, ring), bh17), bh18)
        seal73 = K.common(K.common(layer, self.box(-0.6, 0.3, p['open_y_aft'] + e + 0.05, p['open_y_fwd'] - e - 0.05, -30, 30)),
                          self.wedge(phi - 2 * de, -40, 40))

        # wheel 15 / axle 16
        R = p['tire_R']
        tr = (R - p['rim_R']) / 2
        tire = K.revolve_x(K.ellipse_face_xz(0.0, p['rim_R'] + tr, W2, tr))
        rim = K.cut(self.cyl(p['rim_R'] + 0.25, (-(W2 - 0.5), 0, 0), (W2 - 0.5, 0, 0)), self.cyl(1.0, (-9, 0, 0), (9, 0, 0)))
        hub = self.cyl(1.2, (-(W2 - 0.2), 0, 0), (W2 - 0.2, 0, 0))
        wheel = self.U(tire, rim, hub)
        axle = self.U(self.cyl(0.375, s0, (W2 + 0.3, 0, 0)), self.cyl(1.0, s0, (s0[0] + 0.5, 0, 0)))
        bracketA = self.box(-(p['half_w'] - 0.13), s0[0], -0.1, 0.1, -0.9, 0.9)

        # ---- front door levers 24 / 25 on pivot bolt 26 ----
        pz = p['piv_z']
        y17f = self.y17f
        bolt26 = self.U(self.cyl(0.125, (0, p['bh17_y'] - 0.1, pz), (0, y17f + 1.3, pz)),
                        self.cyl(0.25, (0, y17f + 1.15, pz), (0, y17f + 1.3, pz)),
                        self.cyl(0.22, (0, y17f, pz), (0, y17f + 0.15, pz)),
                        self.cyl(0.22, (0, y17f + 0.34, pz), (0, y17f + 0.65, pz)))

        leg_thick = K.cut(inner, self.loft(t + 0.19, inner_st[1:-1] + [p['tail_y'] + 0.3]))
        leg_thin = K.cut(inner, self.loft(t + 0.07, inner_st[1:-1] + [p['tail_y'] + 0.3]))
        w_thick = self.wedge(phi - p['leg_taper_deg'], -40, 40)
        w_thin = self.wedge(phi - p['leg_end_deg'], -40, 40)

        def door_lever(sign, y0, y1, legx0, link_plane):
            a, c, b = self.section((y0 + y1) / 2)
            def zin(x):
                return c - (b - t) * math.sqrt(max(0.0, 1 - (x / (a - t)) ** 2))
            hubp = (0.0, pz)
            fx0 = p['shank_tilt_x']
            foot = (-sign * fx0, zin(fx0) + 0.38)                 # shank leans away from its own door
            shank = self.bar_xz(hubp, foot, 0.5, y0, y1)
            fx = legx0 + 0.25
            footbar = self.bar_xz(foot, (sign * fx, zin(fx) + 0.2), 0.3, y0, y1)
            lo_x, hi_x = sorted((sign * legx0, sign * 8))
            band = self.box(lo_x, hi_x, y0, y1, -30, 30)
            leg = K.fuse(K.common(K.common(leg_thick, band), w_thick), K.common(K.common(leg_thin, band), w_thin))
            arm = self.bar_xz(hubp, (sign * p['arm_x'], pz + p['arm_dz']), 0.45, y0, y1)
            hub = self.cyl(0.42, (0, y0, pz), (0, y1, pz))
            lever = K.cut(self.U(shank, footbar, leg, arm, hub), self.cyl(0.13, (0, -40, pz), (0, 40, pz)))
            bt = (sign * p['arm_x'], pz + p['arm_dz'])
            d = 1.0 if link_plane > (y0 + y1) / 2 else -1.0
            yback, yface = (y0 - 0.05, y1) if d > 0 else (y1 + 0.05, y0)
            bolt = self.U(self.cyl(0.125, (bt[0], yback, bt[1]), (bt[0], link_plane + 0.2 * d, bt[1])),
                          self.cyl(0.2, (bt[0], yface, bt[1]), (bt[0], link_plane - 0.1 * d, bt[1])))
            return lever, bolt

        planes24 = (y17f + 0.15, y17f + 0.34)
        planes25 = (y17f + 0.65, y17f + 0.84)
        lever24, bolt48 = door_lever(+1, planes24[0], planes24[1], 0.40, self.link_y)
        lever25, bolt42 = door_lever(-1, planes25[0], planes25[1], 0.70, self.link_y)

        # ---- cross shaft 33, levers 34/35, actuator arm 56, stud 60, brackets 50/51 ----
        sy, sz = self.shaft_y, p['shaft_z']
        A0, B0 = self.key_points()
        shaft = self.cyl(0.25, (-2.6, sy, sz), (2.3, sy, sz))
        lev35 = self.bar_yz((sy, sz), (A0[1], A0[2]), 0.45, 1.58, 1.77)
        lev34 = self.bar_yz((sy, sz), (A0[1], A0[2]), 0.45, -1.77, -1.58)
        pin38 = self.cyl(0.12, (-1.77, A0[1], A0[2]), (-1.2, A0[1], A0[2]))
        pin44 = self.cyl(0.12, (1.2, A0[1], A0[2]), (1.77, A0[1], A0[2]))
        stp = self.stud0()
        lev56 = self.bar_yz((sy, sz), (stp[1], stp[2]), 0.5, -2.52, -2.33)
        stud60 = self.cyl(0.12, (-2.66, stp[1], stp[2]), (-2.33, stp[1], stp[2]))
        shaft_grp = self.U(shaft, lev34, lev35, pin38, pin44, lev56, stud60)

        def bracket(sign):
            xa0, xa1 = sorted((sign * 2.0, sign * 2.12))
            fa = self.extrude_yz([(y17f, 0.9), (sy + 0.55, sz - 0.55), (sy + 0.55, sz + 0.55), (y17f, 2.6)], xa0, xa1)
            fa = K.cut(fa, self.cyl(0.26, (-3, sy, sz), (3, sy, sz)))
            xb0, xb1 = sorted((sign * 1.5, sign * 2.12))
            fb = self.box(xb0, xb1, y17f, y17f + 0.12, 0.6, 2.9)
            bolts = self.U(self.cyl(0.12, (sign * 1.75, p['bh17_y'] - 0.1, 1.0), (sign * 1.75, y17f + 0.25, 1.0)),
                           self.cyl(0.12, (sign * 1.75, p['bh17_y'] - 0.1, 2.5), (sign * 1.75, y17f + 0.25, 2.5)))
            s_a = xa0 - 0.1 if sign > 0 else xa0
            s_b = xa1 + 0.1 if sign > 0 else xa1
            sleeve54 = K.cut(self.cyl(0.34, (s_a, sy, sz), (s_b, sy, sz)), self.cyl(0.26, (-3, sy, sz), (3, sy, sz)))
            return self.U(fa, fb, bolts, sleeve54)
        brackets = self.U(bracket(+1), bracket(-1))

        cx, cz = -2.6, stp[2]
        casing = self.U(self.cyl(0.16, (cx, y17f + 0.4, cz), (cx, p['bh17_y'] - 0.6, cz)),
                        self.cyl(0.16, (cx, p['bh17_y'] - 0.6, cz), (-3.0, 2.5, 7.4)),
                        self.cyl(0.16, (-3.0, 2.5, 7.4), (-5.6, 0.0, 10.5)))
        wire = self.cyl(0.05, (cx, stp[1], cz), (cx, y17f + 0.2, cz))

        parts = dict(FixedShell=fixed, Door20=door_R, Door21=door_L, Bulkhead17=bh17, Bulkhead18=bh18,
                     Seal74=seal74, Seal73=seal73, Wheel15=wheel, Axle16=axle, Strut13=strut, BracketA=bracketA,
                     Bolt26=bolt26, Lever24=lever24, Bolt48=bolt48, Lever25=lever25, Bolt42=bolt42,
                     ShaftAssy=shaft_grp, Brackets50_51=brackets, CableCasing65=casing, CableWire63=wire)

        if p['rear_mech'] >= 0.5:
            ym = self.ym
            mir = lambda y: 2 * ym - y
            my = lambda s: K.mirror_y(s, ym)
            l24a, b48a = door_lever(+1, mir(planes24[1]), mir(planes24[0]), 0.40, mir(self.link_y))
            l25a, b42a = door_lever(-1, mir(planes25[1]), mir(planes25[0]), 0.70, mir(self.link_y))
            casing_a = self.U(self.cyl(0.16, (cx, mir(y17f + 0.4), cz), (cx, mir(p['bh17_y'] - 0.6), cz)),
                              self.cyl(0.16, (cx, mir(p['bh17_y'] - 0.6), cz), (-3.0, mir(2.5), 7.4)),
                              self.cyl(0.16, (-3.0, mir(2.5), 7.4), (-5.6, 0.0, 10.5)))
            parts.update(Bolt26_Aft=my(bolt26), Lever24_Aft=l24a, Bolt48_Aft=b48a, Lever25_Aft=l25a, Bolt42_Aft=b42a,
                         ShaftAssy_Aft=my(shaft_grp), Brackets50_51_Aft=my(brackets),
                         CableCasing65_Aft=casing_a, CableWire63_Aft=my(wire))
        return parts

    # ---------- pose (model space) ----------
    def pose_one(self, name, shape, beta_deg, sol=None):
        p, K = self.P, self.K
        gR, gL, th = sol if sol is not None else self.solve(beta_deg)
        g = GROUPS.get(name)
        if g == 'R':
            return K.rotate(shape, (0, 0, p['piv_z']), (0, 1, 0), math.degrees(gR))
        if g == 'L':
            return K.rotate(shape, (0, 0, p['piv_z']), (0, 1, 0), math.degrees(gL))
        if g == 'S':
            return K.rotate(shape, (0, self.shaft_y, p['shaft_z']), (1, 0, 0), math.degrees(th))
        if g == 'SA':
            return K.rotate(shape, (0, 2 * self.ym - self.shaft_y, p['shaft_z']), (1, 0, 0), -math.degrees(th))
        if g in ('W', 'WA'):
            s0 = self.stud0()
            s1 = self.rot_x_about(s0, self.shaft_y, p['shaft_z'], th)
            dy = s1[1] - s0[1]
            return K.translate(shape, (0, dy if g == 'W' else -dy, s1[2] - s0[2]))
        return shape

    def world_motion(self, name, beta_deg, sol=None):
        """rigid motion of a part in FreeCAD world space (mm, nose toward -Y):
        ('rot', axis, deg, centre) or ('move', vector) or None.  World = model mirrored in y, scaled to mm,
        so rotations about y keep their angle and rotations about x change sign."""
        p = self.P
        gR, gL, th = sol if sol is not None else self.solve(beta_deg)
        g = GROUPS.get(name)
        if g == 'R':
            return ('rot', (0, 1, 0), math.degrees(gR), (0, 0, p['piv_z'] * IN))
        if g == 'L':
            return ('rot', (0, 1, 0), math.degrees(gL), (0, 0, p['piv_z'] * IN))
        if g == 'S':
            return ('rot', (1, 0, 0), -math.degrees(th), (0, -self.shaft_y * IN, p['shaft_z'] * IN))
        if g == 'SA':
            return ('rot', (1, 0, 0), math.degrees(th), (0, -(2 * self.ym - self.shaft_y) * IN, p['shaft_z'] * IN))
        if g in ('W', 'WA'):
            s0 = self.stud0()
            s1 = self.rot_x_about(s0, self.shaft_y, p['shaft_z'], th)
            dy = (s1[1] - s0[1]) * (1 if g == 'W' else -1)
            return ('move', (0, -dy * IN, (s1[2] - s0[2]) * IN))
        return None

    def posed(self, parts, beta_deg):
        sol = self.solve(beta_deg)
        out = {n: self.pose_one(n, s, beta_deg, sol) for n, s in parts.items()}
        lp = self.link_points(beta_deg)
        names = ['Link37', 'Link36'] + (['Link37_Aft', 'Link36_Aft'] if 'Lever24_Aft' in parts else [])
        for n in names:
            out[n] = self.link_shape(*lp[n])
        return out

    # ---------- checks ----------
    def _overlap(self, a, b):
        A, B = self.K.bbox(a), self.K.bbox(b)
        return not (A[1] < B[0] or B[1] < A[0] or A[3] < B[2] or B[3] < A[2] or A[5] < B[4] or B[5] < A[4])

    def clashes(self, parts, beta_deg, quick=False, tol=2e-5):
        """list of (partA, partB, volume in^3) for parts that wrongly overlap at this door angle"""
        try:
            ps = self.posed(parts, beta_deg)
        except ValueError as e:
            return [('linkage', str(e), 0.0)]
        names = sorted(ps)
        if quick:
            mov = [n for n in ('Door20', 'Door21', 'Seal73', 'Lever24', 'Lever25', 'Lever24_Aft', 'Lever25_Aft') if n in ps]
            pairs = [(a, b) for a in mov for b in names if a != b and (b not in mov or a < b)]
        else:
            pairs = [(a, b) for i, a in enumerate(names) for b in names[i + 1:]
                     if (GROUPS.get(a) or GROUPS.get(b)) or beta_deg == 0]
        out = []
        for a, b in pairs:
            if frozenset((a, b)) in EXPECTED:
                continue
            ga, gb = GROUPS.get(a), GROUPS.get(b)
            if ga is not None and ga == gb and ga in ('R', 'L', 'S', 'SA'):
                continue                       # rigidly attached to each other
            if not self._overlap(ps[a], ps[b]):
                continue
            v = self.K.volume(self.K.common(ps[a], ps[b]))
            if v > tol:
                out.append((a, b, v))
        return out

    def find_max_opening(self, parts, step=3.0, resolution=0.25, limit=89.0, progress=None):
        """largest door angle with no clash (quick check). Returns (angle, clashes just beyond it)."""
        ok = 0.0
        for b in (0.25, 0.5, 1.0, 1.5, 2.0, 2.5):          # first degrees: where seam edges rub
            if b >= step:
                break
            if progress:
                progress(b)
            h = self.clashes(parts, b, quick=True)
            if h:
                return ok, h
            ok = b
        b = step
        while b <= limit:
            if progress:
                progress(b)
            h = self.clashes(parts, b, quick=True)
            if h:
                lo, hi = ok, b
                while hi - lo > resolution:
                    mid = (lo + hi) / 2
                    if progress:
                        progress(mid)
                    hm = self.clashes(parts, mid, quick=True)
                    if hm:
                        hi, h = mid, hm
                    else:
                        lo = mid
                return lo, h
            ok = b
            b += step
        return ok, []

    def report(self, beta_deg):
        """numbers worth knowing at this geometry and door angle"""
        p = self.P
        ez = self.seam_point(0.0)[1]
        r_bot = p['piv_z'] - p['bot_z']
        return dict(seam_height_at_axle=ez, tire_below_seam=p['tire_R'] + ez,
                    lowest_door_point=p['piv_z'] - r_bot * math.cos(math.radians(beta_deg)),
                    door_ground_clearance=p['piv_z'] - r_bot * math.cos(math.radians(beta_deg)) + p['tire_R'])


# --------------------------------------------------------------------------------------------
# FreeCAD document objects
# --------------------------------------------------------------------------------------------
_CACHE = {}


def _params_from(obj):
    P = {}
    for k in GEOM_KEYS:
        P[k] = float(getattr(obj, 'p_' + k))
    return P


def get_model_and_parts(geom_obj):
    """(Model, parts) for this geometry object, building them if needed (cached per parameter set)"""
    P = _params_from(geom_obj)
    key = (geom_obj.Document.Name, geom_obj.Name, tuple(sorted(P.items())))
    hit = _CACHE.get(key)
    if hit is None:
        import FreeCAD
        FreeCAD.Console.PrintMessage('Bede pants: building geometry (can take a minute)...\n')
        m = Model(P, FCK())
        parts = m.build()
        for k in [k for k in _CACHE if k[:2] == key[:2]]:
            del _CACHE[k]
        hit = _CACHE[key] = (m, parts)
        FreeCAD.Console.PrintMessage('Bede pants: geometry built.\n')
    return hit


_WORLD = {}


def get_world_shape(geom_obj, role):
    m, parts = get_model_and_parts(geom_obj)
    key = (id(parts), role)
    s = _WORLD.get(key)
    if s is None:
        s = _WORLD[key] = m.K.to_world(parts[role])
    return s


def placement_of(motion):
    import FreeCAD as App
    if motion is None:
        return App.Placement()
    if motion[0] == 'move':
        return App.Placement(App.Vector(*motion[1]), App.Rotation())
    _, axis, deg, c = motion
    rot = App.Rotation(App.Vector(*axis), deg)
    cv = App.Vector(*c)
    return App.Placement(cv - rot.multVec(cv), rot)      # rotate about centre c


class BedeGeometry(object):
    """holds the geometry parameters (bound to the Params spreadsheet) and builds the parts"""
    def __init__(self, obj):
        for k, v, unit, grp, desc in PARAMS:
            if k in MOTION_KEYS:
                continue
            obj.addProperty('App::PropertyFloat', 'p_' + k, grp, '%s [%s]' % (desc, unit))
            setattr(obj, 'p_' + k, float(v))
        obj.addProperty('App::PropertyString', 'Status', 'Status', 'last build result')
        obj.Proxy = self

    def execute(self, obj):
        try:
            m, parts = get_model_and_parts(obj)
            obj.Status = 'ok: %d parts' % len(parts)
        except Exception as e:
            obj.Status = 'FAILED: %s' % e
            import FreeCAD
            FreeCAD.Console.PrintError('Bede pants: build failed: %s\n' % e)

    def __getstate__(self):
        return None

    def __setstate__(self, state):
        return None

    def dumps(self):
        return None

    def loads(self, state):
        return None


class BedePart(object):
    """one part of the model; moving parts follow the DoorAngle property"""
    def __init__(self, obj, role, source):
        obj.addProperty('App::PropertyLink', 'Source', 'Bede', 'geometry object')
        obj.addProperty('App::PropertyString', 'Role', 'Bede', 'which part this is')
        obj.addProperty('App::PropertyFloat', 'DoorAngle', 'Bede', 'door angle, deg')
        obj.Source = source
        obj.Role = role
        obj.Proxy = self

    def execute(self, obj):
        import Part
        try:
            m, parts = get_model_and_parts(obj.Source)
            role = obj.Role
            beta = float(obj.DoorAngle) if role in GROUPS else 0.0
            import FreeCAD as App
            if role.startswith('Link'):
                if role.endswith('_Aft') and 'Lever24_Aft' not in parts:
                    obj.Shape = Part.Shape()
                    return
                A, B = m.link_points(beta)[role]
                obj.Shape = m.K.to_world(m.link_shape(A, B))
                obj.Placement = App.Placement()
                return
            if role not in parts:
                obj.Shape = Part.Shape()
                return
            # FreeCAD positions a part's shape by the object's Placement during recompute, so the shape
            # stays fixed (door-closed position) and the motion goes into Placement.
            obj.Shape = get_world_shape(obj.Source, role)
            obj.Placement = placement_of(m.world_motion(role, beta))
        except ValueError as e:      # linkage out of reach
            import FreeCAD
            FreeCAD.Console.PrintWarning('Bede pants: %s\n' % e)

    def __getstate__(self):
        return None

    def __setstate__(self, state):
        return None

    def dumps(self):
        return None

    def loads(self, state):
        return None


def create_document(name='BedeWheelPants'):
    """make a new FreeCAD document with the Params spreadsheet, geometry object and all parts"""
    import FreeCAD as App
    doc = App.newDocument(name)
    sheet = doc.addObject('Spreadsheet::Sheet', 'Params')
    sheet.set('A1', 'Parameter')
    sheet.set('B1', 'Value')
    sheet.set('C1', 'Unit')
    sheet.set('D1', 'Group')
    sheet.set('E1', 'What it does')
    try:
        sheet.setStyle('A1:E1', 'bold')
    except Exception:
        pass
    for i, (k, v, unit, grp, desc) in enumerate(PARAMS):
        r = i + 2
        sheet.set('A%d' % r, k)
        sheet.set('B%d' % r, repr(float(v)))
        try:
            sheet.setAlias('B%d' % r, k)
        except Exception as e:
            raise RuntimeError('spreadsheet refused alias %r: %s' % (k, e))
        sheet.set('C%d' % r, unit)
        sheet.set('D%d' % r, grp)
        sheet.set('E%d' % r, desc)
    for col, w in (('A', 120), ('B', 70), ('C', 45), ('D', 110), ('E', 560)):
        try:
            sheet.setColumnWidth(col, w)
        except Exception:
            pass
    doc.recompute()

    g = doc.addObject('App::FeaturePython', 'BedeGeometry')
    BedeGeometry(g)
    for k in GEOM_KEYS:
        g.setExpression('p_' + k, 'Params.' + k)

    for role in PART_NAMES:
        o = doc.addObject('Part::FeaturePython', role)
        BedePart(o, role, g)
        if role in GROUPS:
            o.setExpression('DoorAngle', 'Params.door_open_deg')
        if App.GuiUp:
            o.ViewObject.Proxy = 0
            try:
                o.ViewObject.ShapeColor = color_of(role)
            except Exception:
                pass
    doc.recompute()
    if App.GuiUp:
        for n, tr in (('FixedShell', 55), ('Bulkhead17', 35), ('Bulkhead18', 35)):
            try:
                doc.getObject(n).ViewObject.Transparency = tr
            except Exception:
                pass
    return doc


def set_param(doc, key, value):
    sheet = doc.getObject('Params')
    cell = None
    try:
        cell = sheet.getCellFromAlias(key)
    except Exception:
        pass
    if not cell:
        cell = 'B%d' % (2 + [k for k, *_ in PARAMS].index(key))
    sheet.set(cell, repr(float(value)))


def get_param(doc, key):
    sheet = doc.getObject('Params')
    try:
        return float(sheet.get(key))
    except Exception:
        return float(sheet.get(sheet.getCellFromAlias(key)))

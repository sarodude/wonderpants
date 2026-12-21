"""Part numbers for the printed demo: which number each piece gets, and a recessed seven-segment label
cut into a flat face of the piece (in mm, in its printing orientation).

The numbers follow the assembly order of the demo's assembly guide (linked from README.md). Pieces that are the same shape (the 22 link plates,
the 4 bracket ears, the 3 back plates, the 4 sleeves, the 2 couplers) share a number: any one of them fits
any of their places (a flat plate flipped over is its own mirror image).
"""
import math
import cadquery as cq
from shapely.geometry import Polygon, box as sbox
from shapely.ops import unary_union
from shapely import affinity

# piece name (or prefix) -> (part number, short name)
PARTS = [
    ('FixedShell_front', 1, 'Upper shell, front'),
    ('FixedShell_rear', 2, 'Upper shell, rear'),
    ('ShellRight_front', 3, 'Right shell, front'),
    ('ShellRight_rear', 4, 'Right shell, rear'),
    ('ShellLeft_front', 5, 'Left shell, front'),
    ('ShellLeft_rear', 6, 'Left shell, rear'),
    ('Seal73_front', 7, 'Keel strip, front (TPU)'),
    ('Seal73_rear', 8, 'Keel strip, rear (TPU)'),
    ('Bulkhead17', 9, 'Front bulkhead'),
    ('Bulkhead18', 10, 'Rear bulkhead'),
    ('BulkheadTail', 11, 'Tail bulkhead'),
    ('Bracket_F_plate_1', 12, 'Bracket back plate'),
    ('Bracket_R_3', 12, 'Bracket back plate'),
    ('Bracket_T_5', 12, 'Bracket back plate'),
    ('Bracket_F_ear', 13, 'Bracket ear'),
    ('Bracket_R_1', 13, 'Bracket ear'),
    ('Bracket_R_2', 13, 'Bracket ear'),
    ('Bracket_T_', 14, 'Tail sleeve'),                     # Bracket_T_1..4 (Bracket_T_5 matched above)
    ('LinkTR_F_2', 16, 'Right outer front link (with rocker arm)'),
    ('LinkTL_F_2', 17, 'Left outer front link (with rocker arm)'),
    ('Link', 15, 'Link plate'),
    ('Coupler', 18, 'Coupler'),
    ('CrankR', 19, 'Right crank'),
    ('CrankL', 20, 'Left crank'),
    ('Bracket_F_cover', 21, 'Front cover'),
    ('Bracket_F_plate_2', 22, 'Pad'),
    ('Bracket_F_post', 23, 'Post'),
    ('Idler', 24, 'Idler (gear and shaft)'),
    ('Knob', 25, 'Knob'),
    ('Wheel15', 26, 'Wheel'),
    ('Axle16', 27, 'Axle'),
    ('Strut13', 28, 'Strut'),
]


def part_of(name):
    for key, no, label in PARTS:
        if name == key or (name.startswith(key) and key.endswith(('_', 'Link', 'Coupler', 'Bracket_F_ear'))):
            return no, label
    raise KeyError(name)


# ---------- seven-segment digits ----------
SEGS = {'0': 'abcdef', '1': 'bc', '2': 'abged', '3': 'abgcd', '4': 'fgbc', '5': 'afgcd', '6': 'afgedc',
        '7': 'abc', '8': 'abcdefg', '9': 'abcdfg'}
DEPTH = 0.4            # mm: two 0.2 mm layers


def digit_poly(ch, x0, h, w, t):
    """one digit, lower-left corner at (x0, 0), height h, width w, stroke t"""
    hh = h / 2
    seg = {'a': sbox(x0, h - t, x0 + w, h), 'g': sbox(x0, hh - t / 2, x0 + w, hh + t / 2), 'd': sbox(x0, 0, x0 + w, t),
           'f': sbox(x0, hh, x0 + t, h), 'b': sbox(x0 + w - t, hh, x0 + w, h),
           'e': sbox(x0, 0, x0 + t, hh), 'c': sbox(x0 + w - t, 0, x0 + w, hh)}
    return unary_union([seg[s] for s in SEGS[ch]])


def label_poly(text, h):
    t = 0.6 if h <= 4.0 else 0.7
    w = max(0.55 * h, 3 * t)
    polys = [digit_poly(ch, i * (w + t), h, w, t) for i, ch in enumerate(text)]
    p = unary_union(polys)
    minx, miny, maxx, maxy = p.bounds
    return affinity.translate(p, -(minx + maxx) / 2, -(miny + maxy) / 2)


# ---------- finding a flat face with room ----------
def face_frame(f):
    n = f.normalAt()
    c = f.Center()
    # in-plane x axis: along the face's longest edge direction (so labels run along long thin plates)
    best, xd = 0, None
    for e in f.Edges():
        if e.geomType() == 'LINE':
            v = e.endPoint() - e.startPoint()
            if v.Length > best:
                best, xd = v.Length, v.normalized()
    if xd is None:
        xd = cq.Vector(1, 0, 0) if abs(n.x) < 0.9 else cq.Vector(0, 1, 0)
        xd = (xd - n * xd.dot(n)).normalized()
    yd = n.cross(xd)
    return c, n, xd, yd


def face_poly(f, c, xd, yd):
    """the face as a 2D shapely polygon (with its holes), from its triangulation"""
    verts, tris = f.tessellate(0.02, 0.2)
    pts = [((v - c).dot(xd), (v - c).dot(yd)) for v in verts]
    polys = [Polygon([pts[i] for i in t]) for t in tris]
    return unary_union([p.buffer(1e-6) for p in polys if p.area > 1e-9]).buffer(-1e-6)


def place(poly, lab, margin):
    """centre and angle where lab (a shapely shape centred on 0,0) fits inside poly with margin, or None"""
    if poly.is_empty:
        return None
    r = max(lab.bounds[2], lab.bounds[3]) * 0.5
    core = poly.buffer(-(margin + min(lab.bounds[2] - lab.bounds[0], lab.bounds[3] - lab.bounds[1]) / 2))
    if core.is_empty:
        return None
    minx, miny, maxx, maxy = core.bounds
    best = None
    pts = [core.representative_point().coords[0]]
    n = 14
    for i in range(n + 1):
        for j in range(n + 1):
            pts.append((minx + (maxx - minx) * i / n, miny + (maxy - miny) * j / n))
    target = poly.buffer(-margin)
    for (x, y) in pts:
        for ang in (0, 90, 180, 270, 45, 135):
            cand = affinity.translate(affinity.rotate(lab, ang, origin=(0, 0)), x, y)
            if target.contains(cand):
                d = target.exterior.distance(cand.centroid) if hasattr(target, 'exterior') else 0
                if best is None or d > best[0]:
                    best = (d, x, y, ang)
        if best and best[0] > r:
            break
    return best


def add_label(solid, text):
    """cut `text` into the best flat face of `solid` (mm). Returns (solid, info) — info None if no room."""
    faces = [f for f in solid.Faces() if f.geomType() == 'PLANE' and f.Area() > 6.0]
    for h in (5.0, 4.0, 3.5, 3.0, 2.6):
        lab = label_poly(text, h)
        cands = []
        for f in faces:
            c, n, xd, yd = face_frame(f)
            poly = face_poly(f, c, xd, yd)
            pl = place(poly, lab, 0.7)
            if not pl:
                continue
            _, x, y, ang = pl
            p3 = c + xd * x + yd * y
            # enough material behind the label
            if not solid.isInside(p3 - n * (DEPTH + 0.8)):
                continue
            # prefer the top face as printed, avoid the bed face
            score = f.Area() * (2.0 if n.z > 0.9 else (0.3 if n.z < -0.9 else 1.0))
            cands.append((score, f, c, n, xd, yd, x, y, ang))
        if cands:
            _, f, c, n, xd, yd, x, y, ang = max(cands, key=lambda t: t[0])
            a = math.radians(ang)
            xr = xd * math.cos(a) + yd * math.sin(a)
            origin = c + xd * x + yd * y
            plane = cq.Plane(origin=origin.toTuple(), xDir=xr.toTuple(), normal=n.toTuple())
            cut = None
            for g in (lab.geoms if hasattr(lab, 'geoms') else [lab]):
                wp = cq.Workplane(plane).polyline(list(g.exterior.coords)[:-1]).close() \
                    .extrude(-DEPTH, both=False).translate(n * 0.01)
                body = wp.val()
                for hole in g.interiors:
                    body = body.cut(cq.Workplane(plane).polyline(list(hole.coords)[:-1]).close()
                                    .extrude(-DEPTH - 0.1).translate(n * 0.05).val())
                cut = body if cut is None else cut.fuse(body)
            out = solid.cut(cut)
            sols = [s for s in out.Solids() if s.Volume() > 1.0]
            out = sols[0] if len(sols) == 1 else out
            face_dir = 'top' if n.z > 0.9 else ('bottom' if n.z < -0.9 else 'side')
            return out, dict(h=h, face=face_dir)
    return solid, None

"""Data-driven fairing cross-sections (pure python, no CAD calls).
Model space: inches, origin = axle centre, x lateral, y forward (nose), z up.
Mold space (the user's files): mm, X lateral, Z along the pant (+Z = blunt nose), Y across the
split plane (halves congruent, split at Y = SPLIT_Y)."""
import math

N_ANG = 72          # samples around each section (polar, about the section's centre on the split plane)


def _ray_hit(poly, ox, oz, dx, dz):
    """largest t >= 0 where the ray o + t*d crosses the closed polygon; None if no hit"""
    best = None
    n = len(poly)
    for i in range(n):
        (x1, z1), (x2, z2) = poly[i], poly[(i + 1) % n]
        ex, ez = x2 - x1, z2 - z1
        den = dx * ez - dz * ex
        if abs(den) < 1e-12:
            continue
        t = ((x1 - ox) * ez - (z1 - oz) * ex) / den
        u = ((x1 - ox) * dz - (z1 - oz) * dx) / den
        if t >= 0 and -1e-9 <= u <= 1 + 1e-9:
            if best is None or t > best:
                best = t
    return best


class Sections(object):
    def __init__(self, half_sections_mm, split_y_mm, axle_z_mm, axle_up_mm=0.0, scale=1.0):
        """half_sections_mm: list of sections, each a list of (X, Y, Z) mm points of ONE half (U shape,
        open at the split plane). axle_z_mm: mold Z of the axle. axle_up_mm: axle height above the
        split plane. scale: extra uniform scale."""
        IN = 25.4
        self.st = []      # (y_in, [r_k]) sorted by y
        for sec in half_sections_mm:
            Zm = sum(p[2] for p in sec) / len(sec)
            y = (Zm - axle_z_mm) * scale / IN
            half = [(p[0] * scale / IN, (split_y_mm - p[1]) * scale / IN) for p in sec]   # half above split
            full = half + [(x, -z) for (x, z) in reversed(half)]                       # mirror below
            dz0 = -axle_up_mm * scale / IN                                              # axle above split
            full = [(x, z + dz0) for (x, z) in full]
            rs = []
            cz = dz0                                                                    # sample about split-plane centre
            for k in range(N_ANG):
                th = 2 * math.pi * k / N_ANG
                dx, dz = math.sin(th), -math.cos(th)
                t = _ray_hit(full, 0.0, cz, dx, dz)
                rs.append(t if t is not None else 0.0)
            self.st.append((y, cz, rs))
        self.st.sort(key=lambda s: s[0])
        self.y_min, self.y_max = self.st[0][0], self.st[-1][0]
        self.stations = [s[0] for s in self.st]

    def _interp(self, y):
        st = self.st
        if y <= st[0][0]:
            return st[0][1], list(st[0][2])
        if y >= st[-1][0]:
            return st[-1][1], list(st[-1][2])
        for i in range(len(st) - 1):
            if st[i][0] <= y <= st[i + 1][0]:
                f = (y - st[i][0]) / (st[i + 1][0] - st[i][0])
                cz = st[i][1] + f * (st[i + 1][1] - st[i][1])
                return cz, [a + f * (b - a) for a, b in zip(st[i][2], st[i + 1][2])]

    def poly(self, y, offset=0.0):
        """closed polygon [(x, z)] of the skin at station y, moved inward by offset (CCW, starts at bottom)"""
        cz, rs = self._interp(y)
        pts = []
        for k, r in enumerate(rs):
            th = 2 * math.pi * k / N_ANG
            pts.append((r * math.sin(th), cz - r * math.cos(th)))
        if offset:
            n = len(pts)
            out = []
            for i in range(n):
                (xa, za), (xb, zb) = pts[i - 1], pts[(i + 1) % n]
                tx, tz = xb - xa, zb - za
                L = math.hypot(tx, tz) or 1.0
                nx, nz = -tz / L, tx / L                       # left normal of CCW polygon = inward
                out.append((pts[i][0] + offset * nx, pts[i][1] + offset * nz))
            pts = out
        return pts

    def hit(self, y, ox, oz, dx, dz, offset=0.0):
        t = _ray_hit(self.poly(y, offset), ox, oz, dx, dz)
        return None if t is None else (ox + t * dx, oz + t * dz)

    def half_width(self, y, z=None):
        cz, _ = self._interp(y)
        p = self.hit(y, 0.0, cz if z is None else z, 1.0, 0.0)
        return p[0]

    def bottom_z(self, y, x=0.0, offset=0.0):
        cz, _ = self._interp(y)
        p = self.hit(y, x, cz, 0.0, -1.0, offset)
        return p[1]

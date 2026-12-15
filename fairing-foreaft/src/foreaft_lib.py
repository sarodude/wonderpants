"""Fore/aft opening wheel pant (concept study, parallel to fairing-locks).

A fixed centre band around the axle (bottom edge just below the rim), a nose and a tail that each
carry the under-tire tray. The nose and tail each hang on two parallel links per side (lateral pivot
axes) from a side plate beside the tire, so they translate without turning: first forward (aft) and a
little down, past the end of the centre, then up. One crank per side, on the axle centreline above the
axle, drives both the nose and the tail through over-centre crank-rocker locks at both ends.

Reuses the fairing sections, loft and CAD kernels of fd/parallel_lock_lib.py (the real library);
nothing in it is changed.

Coordinates: inches, origin at the axle, +x = aircraft right (outboard on this right-hand pant),
+y = forward, +z = up. Model = right main-gear pant.
"""
import math, os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
for p in ('/home/claude/fd', os.path.join(HERE, '..', 'fd'), os.path.join(HERE, '..', '..', 'fairing-locks', 'src'), HERE):
    if os.path.isdir(p) and p not in sys.path:
        sys.path.insert(0, p)      # last one inserted is searched first: the repo copy wins
import parallel_lock_lib as PL

FA_DEFAULTS = {
    'z_cut': -2.75,        # bottom edge of the fixed centre (rim radius 2.5 + 0.25; ASSUMED wheel = rim)
    'y_c': 5.0,            # centre spans -y_c .. +y_c
    'seam_gap': 0.125,     # nose/centre and tail/centre seams (the over-centre hump moves each part ~0.06 in toward the centre)
    'tray_gap': 0.20,      # nose tray / tail tray seam under the tire
    'link_L': 7.0,
    'a0': -25.0,           # link angle closed (from straight down, + = away from the axle)
    'a1': 85.0,            # link angle open
    'B1': (0.75, -3.40),   # lower rear pivot of the nose links (section-local y, z), closed
    'base_s': 1.5,         # spacing of the two parallel links
    'base_deg': 120.0,     # direction of the spacing (same angle convention as the links)
    'arm_b': 1.5,          # rocker arm on link 1
    'crank_over': 8.0,     # crank travel past dead centre at each end (deg)
    'crank_sense': 1.0,    # +1: crank pins pass over the top
    'shaft_r': 0.25,
    'drum_r': 0.75,
    'pin_r': 0.156,        # 5/16 in shoulder screws
    'link_w': 0.75,
    'coupler_w': 0.5,
    # x-layers (outboard side; inboard is mirrored)
    'x_plate': (2.85, 3.10),     # 1/4 in side plate
    'x_drum': (3.15, 3.38),
    'x_lug': (3.40, 3.50),       # crank stop lug
    'x_link_in': (3.15, 3.275),  # link = pair of 1/8 in G-10 plates ...
    'x_link_out': (3.525, 3.65), # ... straddling the tray ear (pins in double shear at the ears)
    'x_ear': (3.30, 3.50),       # 3/16 in ear between the link plates
    'x_crank': (3.70, 3.95),
    'x_cplN': (4.00, 4.25),
    'x_cplT': (4.30, 4.55),
    'x_strap': (3.70, 3.82),     # outer strap: carries the outer ends of the upper link pins (pins in double support)
    'stop_r': 1.05,              # crank stop pins: radius from the crank axis
    'lug_w': 0.4,
    'bump_rho': 1.3,             # rocker bumpers: distance from the link's upper pivot
    'bump_r': 0.2,
    'land_t': 0.09,              # joggle lands behind the seams (they back the seam and carry the seal)
    'land_w': 0.4,
    'land_clr': 0.06,            # land to the other part's skin (the over-centre hump lifts parts 0.03 in)
    'tray_land_clr': 0.03,
}

D2R = math.radians


def u(phi):
    return (math.sin(phi), -math.cos(phi))


def add(a, b, k=1.0):
    return (a[0] + k * b[0], a[1] + k * b[1])


def dist(a, b):
    return math.hypot(a[0] - b[0], a[1] - b[1])


def ang(v):
    return math.atan2(v[1], v[0])


class FAModel(object):
    def __init__(self, P=None, K=None):
        P = dict(P or {})
        self.F = dict(FA_DEFAULTS)
        self.F.update({k: v for k, v in P.items() if k in FA_DEFAULTS})
        self.base = PL.Model({k: v for k, v in P.items() if k not in FA_DEFAULTS}, K or PL.CQK())
        self.K = self.base.K
        self.sec = self.base.sec
        self.P = self.base.P
        self._kin()

    # ---------------- kinematics (section-local y: + = away from the axle) ----------------
    def _kin(self):
        F = self.F
        L = F['link_L']
        a0, a1 = D2R(F['a0']), D2R(F['a1'])
        self.L, self.a0r, self.a1r = L, a0, a1
        B1 = F['B1']
        A1 = add(B1, u(a0), -L)
        bs = (F['base_s'] * u(D2R(F['base_deg']))[0], F['base_s'] * u(D2R(F['base_deg']))[1])
        self.A1, self.B1 = A1, B1
        self.A2, self.B2 = add(A1, bs), add(B1, bs)
        b = F['arm_b']
        # crank on the axle centreline, at the height that gives a horizontal chord for the nose arm
        self.O = (0.0, A1[1] + b * math.cos(D2R(55.0)))
        self.sec_kin = {}
        sw = F['crank_sense']
        for name, ext_closed, sl in (('N', False, sw), ('T', False, -sw)):
            self.sec_kin[name] = self._solve_section(ext_closed, sl)
        # crank phase: nose pin angle (world) at closed DC; tail pin = nose + phase
        kn, kt = self.sec_kin['N'], self.sec_kin['T']
        self.thN_dc = kn['th_closed_dc']
        self.thT_dc = kt['th_closed_dc']

    def _q(self, A, b, phi):
        return add(A, u(phi), b)

    def _solve_section(self, ext_closed, s_local):
        """find arm offset delta and eps so the over-centre crank-rocker has dead centres just past
        the stops (crank 'crank_over' degrees past dead centre at both ends). Section-local coords;
        local O = (0, Oz)."""
        F = self.F
        A, b, O = self.A1, F['arm_b'], self.O
        best = None
        for eps_deg in [x * 0.05 for x in range(1, 200)]:
            e = D2R(eps_deg)
            ac, ao = self.a0r - e, self.a1r + e            # rocker extremes (dead centres)
            # scan delta for collinearity of O, Q(ac), Q(ao)
            sols = []
            N = 3600
            prev = None
            for i in range(N + 1):
                d = 2 * math.pi * i / N
                Qc, Qo = self._q(A, b, ac + d), self._q(A, b, ao + d)
                cr = (Qc[0] - O[0]) * (Qo[1] - O[1]) - (Qc[1] - O[1]) * (Qo[0] - O[0])
                if prev is not None and (cr > 0) != (prev[1] > 0):
                    # refine
                    lo, hi = prev[0], d
                    for _ in range(40):
                        mid = 0.5 * (lo + hi)
                        Qc, Qo = self._q(A, b, ac + mid), self._q(A, b, ao + mid)
                        cm = (Qc[0] - O[0]) * (Qo[1] - O[1]) - (Qc[1] - O[1]) * (Qo[0] - O[0])
                        if (cm > 0) == (prev[1] > 0):
                            lo = mid
                        else:
                            hi = mid
                    dm = 0.5 * (lo + hi)
                    Qc, Qo = self._q(A, b, ac + dm), self._q(A, b, ao + dm)
                    vc, vo = (Qc[0] - O[0], Qc[1] - O[1]), (Qo[0] - O[0], Qo[1] - O[1])
                    same_side = vc[0] * vo[0] + vc[1] * vo[1] > 0
                    if same_side:
                        rc, ro = math.hypot(*vc), math.hypot(*vo)
                        if (rc > ro) == ext_closed:
                            sols.append((dm, Qc, Qo, rc, ro))
                prev = (d, cr)
            if not sols:
                continue
            # prefer the arm that points up (away from the tray) at mid travel
            sols.sort(key=lambda s: -self._q(A, b, 0.5 * (ac + ao) + s[0])[1])
            dm, Qc, Qo, rc, ro = sols[0]
            r, c = abs(rc - ro) / 2, (rc + ro) / 2
            vc = (Qc[0] - O[0], Qc[1] - O[1])
            th_dc = ang(vc) if ext_closed else ang((-vc[0], -vc[1]))
            k = dict(delta=dm, eps=e, r=r, c=c, th_closed_dc=th_dc, ext_closed=ext_closed, Qc=Qc, Qo=Qo)
            # rocker angle when the crank is crank_over past the closed dead centre
            a_stop = self.rocker_from_crank(k, th_dc - D2R(F['crank_over']) * s_local, ac)
            if a_stop is None:
                continue
            if best is None or abs(a_stop - self.a0r) < abs(best[1] - self.a0r):
                best = (k, a_stop)
            if a_stop <= self.a0r:
                break
        k, a_stop = best
        k['a_stop_closed'] = a_stop
        k['s_local'] = s_local
        # follow the rocker from the closed stop to the open stop
        a = a_stop
        path = []
        n = 400
        T0, T1 = -F['crank_over'], 180.0 + F['crank_over']
        for i in range(n + 1):
            t = T0 + (T1 - T0) * i / n
            a = self.rocker_from_crank(k, k['th_closed_dc'] + s_local * D2R(t), a)
            path.append((t, a))
        k['path'] = path
        k['a_stop_open'] = path[-1][1]
        return k

    def link_angle(self, name, t):
        """section link angle (rad) at crank turn t (deg, 0 = closed dead centre)"""
        path = self.sec_kin[name]['path']
        T0, T1 = path[0][0], path[-1][0]
        f = (min(max(t, T0), T1) - T0) / (T1 - T0) * (len(path) - 1)
        i = min(int(f), len(path) - 2)
        return path[i][1] + (f - i) * (path[i + 1][1] - path[i][1])

    def t_closed(self):
        return -self.F['crank_over']

    def t_open(self):
        return 180.0 + self.F['crank_over']

    def move(self, name, t):
        """world translation (dy, dz) of the nose ('N') or tail ('T') at crank turn t"""
        a = self.link_angle(name, t)
        k = self.sec_kin[name]
        a0 = k['a_stop_closed']
        dy = self.L * (math.sin(a) - math.sin(a0))
        dz = -self.L * (math.cos(a) - math.cos(a0))
        return (dy if name == 'N' else -dy, dz)

    def crank_pins(self, t):
        """world (y, z) of the nose and tail crank pins"""
        out = {}
        for name in ('N', 'T'):
            k = self.sec_kin[name]
            th = k['th_closed_dc'] + k['s_local'] * D2R(t)
            p = (self.O[0] + k['r'] * math.cos(th), self.O[1] + k['r'] * math.sin(th))
            out[name] = p if name == 'N' else (-p[0], p[1])
        return out

    def local_pts(self, name, t):
        """section-local A1, A2, B1, B2, Q at crank turn t"""
        k = self.sec_kin[name]
        a = self.link_angle(name, t)
        L = self.L
        A1, A2 = self.A1, self.A2
        B1, B2 = add(A1, u(a), L), add(A2, u(a), L)
        Q = add(A1, u(a + k['delta']), self.F['arm_b'])
        return dict(A1=A1, A2=A2, B1=B1, B2=B2, Q=Q, a=a)

    def world_pts(self, name, t):
        d = self.local_pts(name, t)
        if name == 'T':
            d = {k: ((-v[0], v[1]) if isinstance(v, tuple) else v) for k, v in d.items()}
        return d

    def report(self):
        out = []
        for name in ('N', 'T'):
            k = self.sec_kin[name]
            out.append('%s: r %.3f c %.3f arm offset %.1f deg, eps %.2f deg, closed stop %.2f deg, open stop %.2f deg, %s at closed'
                       % (name, k['r'], k['c'], math.degrees(k['delta']), math.degrees(k['eps']),
                          math.degrees(k['a_stop_closed']), math.degrees(k['a_stop_open']),
                          'extended' if k['ext_closed'] else 'folded'))
        out.append('A1 %s A2 %s B1 %s B2 %s O %s' % tuple(str(tuple(round(v, 3) for v in p)) for p in (self.A1, self.A2, self.B1, self.B2, self.O)))
        dN, dT = self.move('N', self.t_open()), self.move('T', self.t_open())
        out.append('open: nose moves %.2f fwd %.2f up; tail %.2f aft %.2f up' % (dN[0], dN[1], -dT[0], dT[1]))
        return '\n'.join(out)

    def rocker_from_crank(self, k, th, a_guess):
        """section-local: crank pin at O + r(cos th, sin th); returns link angle a (rad) nearest a_guess"""
        O, A, b, r, c = self.O, self.A1, self.F['arm_b'], k['r'], k['c']
        Pp = (O[0] + r * math.cos(th), O[1] + r * math.sin(th))
        d = dist(Pp, A)
        if d > b + c or d < abs(b - c):
            return None
        x = (b * b - c * c + d * d) / (2 * d)
        h = math.sqrt(max(0.0, b * b - x * x))
        ex = ((Pp[0] - A[0]) / d, (Pp[1] - A[1]) / d)
        base = add(A, ex, x)
        best = None
        for sg in (1, -1):
            Q = (base[0] - sg * h * ex[1], base[1] + sg * h * ex[0])
            # arm angle phi with Q = A + b u(phi)
            phi = math.atan2(Q[0] - A[0], -(Q[1] - A[1]))
            a = phi - k['delta']
            a = (a - a_guess + math.pi) % (2 * math.pi) - math.pi + a_guess
            if best is None or abs(a - a_guess) < abs(best - a_guess):
                best = a
        return best


# ---------------------------------------------------------------- CAD
try:
    from shapely.geometry import Point, MultiPoint
    from shapely.ops import unary_union
except ImportError:          # FreeCAD has no shapely: simple hull fallback below
    Point = None


def _hull_profile(circles, zmin=None, n=24):
    """convex hull of circles [(y, z, r)] as a polygon [(y, z)], optionally cut at z >= zmin"""
    pts = []
    for (y, z, r) in circles:
        for i in range(n):
            t = 2 * math.pi * i / n
            pts.append((y + r * math.cos(t), z + r * math.sin(t)))
    pts = sorted(set((round(a, 5), round(b, 5)) for a, b in pts))
    def cross(o, a, b):
        return (a[0] - o[0]) * (b[1] - o[1]) - (a[1] - o[1]) * (b[0] - o[0])
    lower, upper = [], []
    for p in pts:
        while len(lower) >= 2 and cross(lower[-2], lower[-1], p) <= 0:
            lower.pop()
        lower.append(p)
    for p in reversed(pts):
        while len(upper) >= 2 and cross(upper[-2], upper[-1], p) <= 0:
            upper.pop()
        upper.append(p)
    hull = lower[:-1] + upper[:-1]
    if zmin is not None:            # clip (Sutherland-Hodgman against z >= zmin)
        out = []
        for i in range(len(hull)):
            P, Q = hull[i - 1], hull[i]
            pin, qin = P[1] >= zmin, Q[1] >= zmin
            if qin:
                if not pin:
                    f = (zmin - P[1]) / (Q[1] - P[1]); out.append((P[0] + f * (Q[0] - P[0]), zmin))
                out.append(Q)
            elif pin:
                f = (zmin - P[1]) / (Q[1] - P[1]); out.append((P[0] + f * (Q[0] - P[0]), zmin))
        hull = out
    return hull


def _fa_build(self):
    """returns dict name -> shape (closed position) and self.groups (motion of each part)"""
    K, F, p = self.K, self.F, self.P
    B = self.base
    t_sh = p['shell_t']
    st = B.stations
    g = F['seam_gap']
    yc, zc = F['y_c'], F['z_cut']
    outer = B.loft(0.0, st)
    inner = B.loft(t_sh, st[1:-1])
    skin = K.cut(outer, inner)
    ylo, yhi = st[0] - 1, st[-1] + 1
    box = B.box
    W2 = p['tire_W'] / 2
    s0 = (-(W2 + 0.8), 0.0, 0.0)
    aL = math.radians(p['strut_lean_deg'])
    s1 = (s0[0] - 14 * math.sin(aL), 0.0, 14 * math.cos(aL))
    parts, groups = {}, {}

    def put(name, shape, grp):
        parts[name] = shape
        groups[name] = grp

    centre = K.common(skin, box(-30, 30, -yc + g / 2, yc - g / 2, zc + g / 2, 40))
    centre = K.cut(centre, B.cyl(0.68, s0, s1))
    put('Centre', centre, ('fixed',))
    nose = K.common(skin, K.fuse(box(-30, 30, yc + g / 2, yhi, -40, 40), box(-30, 30, F['tray_gap'] / 2, yc + g / 2, -40, zc - g / 2)))
    tail = K.common(skin, K.fuse(box(-30, 30, ylo, -yc - g / 2, -40, 40), box(-30, 30, -yc - g / 2, -F['tray_gap'] / 2, -40, zc - g / 2)))
    put('Nose', nose, ('N',))
    put('Tail', tail, ('T',))

    # wheel, axle, strut (as in the real model)
    R = p['tire_R']
    tr = (R - p['rim_R']) / 2
    tire = K.revolve_x(K.ellipse_face_xz(0.0, p['rim_R'] + tr, W2, tr))
    rim = K.cut(B.cyl(p['rim_R'] + 0.25, (-(W2 - 0.5), 0, 0), (W2 - 0.5, 0, 0)), B.cyl(1.0, (-9, 0, 0), (9, 0, 0)))
    hub = B.cyl(1.2, (-(W2 - 0.2), 0, 0), (W2 - 0.2, 0, 0))
    put('Wheel', B.U(tire, rim, hub), ('fixed',))
    put('Axle', B.U(B.cyl(0.375, s0, (W2 + 0.3, 0, 0)), B.cyl(1.0, s0, (s0[0] + 0.5, 0, 0))), ('fixed',))
    put('Strut', B.cyl(0.6, s0, s1), ('fixed',))

    pr, hole = F['pin_r'], F['pin_r'] + 0.01
    lw, cw = F['link_w'], F['coupler_w']

    def xr(rng, sx):
        a, b = rng
        return (a, b) if sx > 0 else (-b, -a)

    def prism_yz(poly, xs):
        x0, x1 = xs
        return K.prism([(x0, y, z) for (y, z) in poly], (x1 - x0, 0, 0))

    def bar(p0, p1, w, xs):
        (y0, z0), (y1, z1) = p0, p1
        Ln = math.hypot(y1 - y0, z1 - z0)
        ny, nz = -(z1 - z0) / Ln * w / 2, (y1 - y0) / Ln * w / 2
        s = prism_yz([(y0 + ny, z0 + nz), (y1 + ny, z1 + nz), (y1 - ny, z1 - nz), (y0 - ny, z0 - nz)], xs)
        for (y, z) in (p0, p1):
            s = K.fuse(s, B.cyl(w / 2, (xs[0], y, z), (xs[1], y, z)))
        return s

    def pin(pt, xs, r=pr):
        return B.cyl(r, (xs[0], pt[0], pt[1]), (xs[1], pt[0], pt[1]))

    def holes(s, pts, xs, r=hole):
        for q in pts:
            s = K.cut(s, pin(q, (xs[0] - 0.05, xs[1] + 0.05), r))
        return s

    t0 = self.t_closed()
    pins0 = self.crank_pins(t0)
    W = {n: self.world_pts(n, t0) for n in ('N', 'T')}
    O = self.O
    if not hasattr(self, 'ear_profiles'):
        self.ear_profiles = {}

    def sweep_rel(n, idx):
        from shapely.geometry import LineString
        from shapely.ops import unary_union
        """link idx (1/2) swept region in the ear's (closed) frame, buffered: link bar + arm"""
        polys = []
        T0, T1 = self.t_closed(), self.t_open()
        for i in range(0, 61):
            t = T0 + (T1 - T0) * i / 60.0
            wp = self.world_pts(n, t)
            dy, dz = self.move(n, t)
            A = (wp['A%d' % idx][0] - dy, wp['A%d' % idx][1] - dz)
            Bq = W[n]['B%d' % idx]
            polys.append(LineString([Bq, A]).buffer(lw / 2 + 0.12))
            if idx == 1:
                Q = (wp['Q'][0] - dy, wp['Q'][1] - dz)
                polys.append(LineString([A, Q]).buffer(lw / 2 + 0.12))
        return unary_union(polys)

    def land(off_a, off_b, region):
        return K.common(K.cut(B.loft(off_a, st[1:-1]), B.loft(off_b, st[1:-1])), region)

    lt, lwid, lc = F['land_t'], F['land_w'], F['land_clr']
    # joggle lands: on the nose and tail at the ring seams (reaching under the centre), on the centre along
    # its bottom edges (hanging inside the trays), and on the tail tray at the tray seam (under the nose tray)
    zr = zc + g / 2 + 0.02
    for n, nm, sg in (('N', 'Nose', 1), ('T', 'Tail', -1)):
        ye = sg * (yc + g / 2)
        bond = box(-30, 30, min(ye, ye + sg * lwid), max(ye, ye + sg * lwid), zr, 40)
        proj = box(-30, 30, min(ye, ye - sg * (g + lwid)), max(ye, ye - sg * (g + lwid)), zr, 40)
        ld = B.U(land(t_sh, t_sh + lc + lt, bond), land(t_sh + lc, t_sh + lc + lt, proj))
        if n == 'T':
            tc = F['tray_land_clr']; y0 = -F['tray_gap'] / 2
            zt = zc - 0.5
            ld = B.U(ld, land(t_sh, t_sh + tc + lt, box(-30, 30, y0 - lwid, y0, -40, zt)),
                     land(t_sh + tc, t_sh + tc + lt, box(-30, 30, y0, -y0 + lwid, -40, zt)))
        put(nm + 'Land', ld, (n,))
    ycl = yc - g / 2 - lwid - 0.1          # stop short of the ring lands
    cl = B.U(land(t_sh, t_sh + lc + lt, box(-30, 30, -ycl, ycl, zc + g / 2, zc + g / 2 + lwid)),
             land(t_sh + lc, t_sh + lc + lt, box(-30, 30, -ycl, ycl, zc - lwid, zc + g / 2)))
    put('CentreLand', cl, ('fixed',))

    def ear_profile(n, w):
        """ear plate and web outlines (section y, z), from the links' swept region relative to the tray.
        Needs shapely; the FreeCAD macro carries these precomputed."""
        from shapely.geometry import box as sbox, Point
        from shapely.ops import unary_union
        sw = unary_union([sweep_rel(n, 1), sweep_rel(n, 2)])
        hull = unary_union([Point(w[k_]).buffer(0.625, 32) for k_ in ('B1', 'B2')])     # edge distance 2 d
        ys = sorted([w['B1'][0], w['B2'][0]])
        ytl = F['tray_gap'] / 2 + lwid + 0.2           # clear of the tray land, also over the over-centre hump
        if n == 'N':
            yb0, yb1 = max(ys[0] - 1.2, ytl), min(ys[1] + 1.2, yc - 0.1)
        else:
            yb0, yb1 = max(ys[0] - 1.2, -yc + 0.1), min(ys[1] + 1.2, -ytl)
        zt = zc - lwid - 0.05
        zlow = min(w['B1'][1], w['B2'][1]) - 2.0
        web = sbox(yb0, zlow, yb1, zt).difference(sw)
        if web.geom_type != 'Polygon':
            web = max(web.geoms, key=lambda q: q.area)
        mweb = sbox(min(ys) - 0.4, zlow, max(ys) + 0.4, max(w['B1'][1], w['B2'][1])).difference(sw)
        mid_prof = unary_union([hull, web, mweb])
        if mid_prof.geom_type != 'Polygon':
            parts_ = sorted(mid_prof.geoms, key=lambda q: -q.area)
            mid_prof = [q for q in parts_ if q.intersects(web)]
            assert all(Point(w[k_]).within(unary_union(mid_prof)) for k_ in ('B1', 'B2')), 'ear plate and web do not join'
            mid_prof = unary_union(mid_prof)
        assert mid_prof.geom_type == 'Polygon', 'ear plate and web do not join'
        mid_prof = mid_prof.buffer(0)
        r6 = lambda pts: [(round(a, 6), round(b, 6)) for a, b in pts]
        return r6(list(mid_prof.exterior.coords)[:-1]), r6(list(web.exterior.coords)[:-1]), zt

    for sx, sfx in ((1, '_R'), (-1, '_L')):
        Xp, Xd, Xc = xr(F['x_plate'], sx), xr(F['x_drum'], sx), xr(F['x_crank'], sx)
        Xli, Xlo, Xg = xr(F['x_link_in'], sx), xr(F['x_link_out'], sx), xr(F['x_lug'], sx)
        Xn, Xt, Xe = xr(F['x_cplN'], sx), xr(F['x_cplT'], sx), xr(F['x_ear'], sx)
        Xgap = (min(Xli[1], Xlo[1]) if sx < 0 else Xli[1], max(Xlo[0], Xli[0]) if sx < 0 else Xlo[0])
        Xgap = (min(Xgap), max(Xgap))
        Xall = (min(Xli[0], Xlo[0]), max(Xli[1], Xlo[1]))
        sgn = 1 if sx > 0 else -1
        # side plate (fixed; bolts to the axle outboard, to the brake torque plate inboard)
        Xs = xr(F['x_strap'], sx)
        Sps = {n: (W[n]['A1'][0] + (0.5 if n == 'N' else -0.5), W[n]['A1'][1] + 1.3) for n in 'NT'}
        circ = [(W[n][k][0], W[n][k][1], 0.5) for n in 'NT' for k in ('A1', 'A2')] + [(O[0], O[1], F['stop_r'] + 0.4), (0.0, 0.0, 1.3)]
        circ += [(Sps[n][0], Sps[n][1], 0.4) for n in 'NT']
        pads = []
        for n in 'NT':
            sg = 1 if n == 'N' else -1
            k = self.sec_kin[n]
            for a_, side, key, rho in ((k['a_stop_closed'], -1, 'A1', 3.0), (k['a_stop_open'], 1, 'A2', 1.0)):
                Ap = W[n][key]
                circ.append((Ap[0] + rho * sg * math.sin(a_) + sg * math.cos(a_) * side * (lw / 2 + F['bump_r']),
                             Ap[1] - rho * math.cos(a_) + math.sin(a_) * side * (lw / 2 + F['bump_r']), F['bump_r'] + 0.3))
        prof = _hull_profile(circ, zmin=zc + 0.15)
        plate = prism_yz(prof, Xp)
        plate = K.cut(plate, pin(O, Xp, F['shaft_r'] + 0.01))
        if sx < 0:
            plate = K.cut(plate, B.cyl(1.05, (-3.5, 0, 0), (-2.6, 0, 0)))
        fixed = [plate]
        fixed += [pin(W[n][k], (min(Xp[0], Xs[0]), max(Xp[1], Xs[1]))) for n in 'NT' for k in ('A1', 'A2')]
        for n in 'NT':
            fixed.append(prism_yz(_hull_profile([(W[n]['A1'][0], W[n]['A1'][1], 0.35), (W[n]['A2'][0], W[n]['A2'][1], 0.35),
                                                 (Sps[n][0], Sps[n][1], 0.35)]), Xs))
            fixed.append(pin(Sps[n], (min(Xp[0], Xs[0]), max(Xp[1], Xs[1])), 0.25))      # standoff
        # crank stop pins (hit the stop lug at both ends of the crank travel)
        kN = self.sec_kin['N']
        s_w = kN['s_local']
        psi0 = kN['th_closed_dc'] - s_w * D2R(F['crank_over']) + math.pi   # lug points opposite the nose pin at closed
        dlt = math.asin((F['lug_w'] / 2 + pr) / F['stop_r'])
        travel = D2R(self.t_open() - self.t_closed())
        for ang_ in (psi0 - s_w * dlt, psi0 + s_w * (travel + dlt)):
            c_ = (O[0] + F['stop_r'] * math.cos(ang_), O[1] + F['stop_r'] * math.sin(ang_))
            fixed.append(pin(c_, (min(Xp[0], Xg[0]), max(Xp[1], Xg[1]))))
        # rocker bumpers (compliant pads on the side plate): closed stop on link 1 well down the link (clear of
        # its rocker arm), open stop on link 2 near its pivot; the over-centre hump squeezes the closed pad ~0.02 in
        for n in 'NT':
            sg = 1 if n == 'N' else -1
            k = self.sec_kin[n]
            for a_, side, key, rho in ((k['a_stop_closed'], -1, 'A1', 3.0), (k['a_stop_open'], 1, 'A2', 1.0)):
                Ap = W[n][key]
                d_ = (sg * math.sin(a_), -math.cos(a_)); nrm = (sg * math.cos(a_) * side, math.sin(a_) * side)
                c_ = (Ap[0] + rho * d_[0] + nrm[0] * (lw / 2 + F['bump_r']),
                      Ap[1] + rho * d_[1] + nrm[1] * (lw / 2 + F['bump_r']))
                fixed.append(B.cyl(F['bump_r'], (min(Xp[0], Xli[0]), c_[0], c_[1]), (max(Xp[1], Xli[1]), c_[0], c_[1])))
                pads.append((c_[0], c_[1], F['bump_r'] + 0.3))
        put('SidePlate' + sfx, B.U(*fixed), ('fixed',))
        # crank (two pins), shaft, drum, stop lug
        lug_tip = (O[0] + (F['stop_r'] + 0.25) * math.cos(psi0), O[1] + (F['stop_r'] + 0.25) * math.sin(psi0))
        cr = B.U(bar(O, pins0['N'], lw, Xc), bar(O, pins0['T'], lw, Xc), bar(O, lug_tip, F['lug_w'], Xg),
                 B.cyl(F['shaft_r'], (min(Xp[0], Xc[0]), O[0], O[1]), (max(Xp[1], Xc[1]), O[0], O[1])),
                 B.cyl(F['drum_r'], (Xd[0], O[0], O[1]), (Xd[1], O[0], O[1])),
                 pin(pins0['N'], (min(Xc[0], Xn[0]), max(Xc[1], Xn[1]))),
                 pin(pins0['T'], (min(Xc[0], Xt[0]), max(Xc[1], Xt[1]))))
        put('Crank' + sfx, cr, ('crank', sx))
        for n, nm in (('N', 'Nose'), ('T', 'Tail')):
            w = W[n]
            Xq = Xn if n == 'N' else Xt
            # link 1: two plates (bar + rocker arm), sleeves at the upper pivot and the rocker pin, mid spacer
            def core(A_, B_):
                # full-length 1/4 in core strip bonded between the plates (the pair then buckles as one section)
                L_ = dist(A_, B_); e_ = ((A_[0] - B_[0]) / L_, (A_[1] - B_[1]) / L_)
                return bar(add(B_, e_, 0.9), add(A_, e_, -0.55), 0.4, Xgap)
            l1 = B.U(bar(w['A1'], w['B1'], lw, Xli), bar(w['A1'], w['Q'], lw, Xli),
                     bar(w['A1'], w['B1'], lw, Xlo), bar(w['A1'], w['Q'], lw, Xlo),
                     pin(w['A1'], Xgap, 0.25), pin(w['Q'], Xgap, 0.25), core(w['A1'], w['B1']),
                     pin(w['Q'], (min(Xall[0], Xq[0]), max(Xall[1], Xq[1]))))
            l1 = holes(l1, [w['A1'], w['B1']], Xall)
            l2 = B.U(bar(w['A2'], w['B2'], lw, Xli), bar(w['A2'], w['B2'], lw, Xlo),
                     pin(w['A2'], Xgap, 0.25), core(w['A2'], w['B2']))
            l2 = holes(l2, [w['A2'], w['B2']], Xall)
            put(nm + 'Link1' + sfx, l1, ('link', n, 'A1', sx))
            put(nm + 'Link2' + sfx, l2, ('link', n, 'A2', sx))
            # ear: 3/16 in plate between the link plates, and a web (outside the links' sweep) out to the tray wall
            if n not in self.ear_profiles:
                self.ear_profiles[n] = ear_profile(n, w)
            mid_c, web_c, zt = self.ear_profiles[n]
            mp = prism_yz(mid_c, Xe)
            wp_ = prism_yz(web_c, (Xe[0], 30) if sx > 0 else (-30, Xe[1]))
            tray_reg = box(-30, 30, (F['tray_gap'] / 2) if n == 'N' else -yc - g / 2, (yc + g / 2) if n == 'N' else -F['tray_gap'] / 2, -40, zt)
            ear = B.U(mp, K.common(wp_, K.common(inner, tray_reg)), *[pin(w[k], Xall) for k in ('B1', 'B2')])
            put(nm + 'Ear' + sfx, ear, (n,))
    # holes in links/couplers are cut where pins pass; side plate pins pass link holes (cut above)
    self.parts, self.groups = parts, groups
    self._bar, self._holes, self._xr = bar, holes, xr
    return parts


def _coupler_shapes(self, t):
    F = self.F
    pins = self.crank_pins(t)
    out = {}
    for sx, sfx in ((1, '_R'), (-1, '_L')):
        for n, nm, key in (('N', 'Nose', 'x_cplN'), ('T', 'Tail', 'x_cplT')):
            X = self._xr(F[key], sx)
            w = self.world_pts(n, t)
            c = self._bar(pins[n], w['Q'], F['coupler_w'], X)
            c = self._holes(c, [pins[n], w['Q']], X)
            out[nm + 'Coupler' + sfx] = c
    return out


def _pose(self, name, shape, t):
    """place a closed-position part at crank turn t"""
    K = self.K
    g = self.groups[name]
    if g[0] == 'fixed':
        return shape
    if g[0] in ('N', 'T'):
        dy, dz = self.move(g[0], t)
        return K.translate(shape, (0, dy, dz))
    if g[0] == 'link':
        n, piv = g[1], g[2]
        k = self.sec_kin[n]
        da = math.degrees(self.link_angle(n, t) - k['a_stop_closed'])
        P = self.world_pts(n, t)[piv]
        return K.rotate(shape, (0, P[0], P[1]), (1, 0, 0), da if n == 'N' else -da)
    if g[0] == 'crank':
        kN = self.sec_kin['N']
        dth = kN['s_local'] * (t - self.t_closed())        # world rotation (deg) about +x
        # world angle in (y, z) measured from +y toward +z == rotation about +x
        return K.rotate(shape, (0, self.O[0], self.O[1]), (1, 0, 0), dth)
    raise ValueError(name)


def _posed(self, t):
    out = {n: self.pose(n, s, t) for n, s in self.parts.items()}
    out.update(self.coupler_shapes(t))
    return out


FAModel.build = _fa_build
FAModel.coupler_shapes = _coupler_shapes
FAModel.pose = _pose
FAModel.posed = _posed

# expected contacts (bonded): ear blocks on their trays
EXPECTED = set(frozenset((a + 'Ear' + s, a)) for a in ('Nose', 'Tail') for s in ('_R', '_L'))
EXPECTED |= {frozenset(('Axle', 'Wheel')), frozenset(('Axle', 'Strut'))}
EXPECTED |= {frozenset((a + 'Land', a)) for a in ('Nose', 'Tail')} | {frozenset(('CentreLand', 'Centre'))}
# compliant rocker bumpers on the side plates: touched by link 2 at each stop, squeezed by the over-centre hump
SOFT = {frozenset(('SidePlate' + s, a + 'Link%d' % i + s)) for a in ('Nose', 'Tail') for s in ('_R', '_L') for i in (1, 2)}


def clashes(K, shapes, tol=1e-4, skip=EXPECTED, soft=None):
    names = sorted(shapes)
    bb = {n: K.bbox(shapes[n]) for n in names}
    out = []
    for i, a in enumerate(names):
        for b in names[i + 1:]:
            if frozenset((a, b)) in skip:
                continue
            A, Bb = bb[a], bb[b]
            if any(A[2 * k] > Bb[2 * k + 1] + 1e-6 or Bb[2 * k] > A[2 * k + 1] + 1e-6 for k in range(3)):
                continue
            v = K.volume(K.common(shapes[a], shapes[b]))
            if v > tol:
                out.append((a, b, round(v, 4)) if frozenset((a, b)) not in (soft or set()) else (a, b, round(v, 4), 'bumper'))
    return out


# ---------------------------------------------------------------- rigid motion (for FreeCAD placements)
def _rigid_motion(self, name, t):
    """how part `name` (built at the closed position) moves at crank turn t:
    rotate by `deg` about the model +x axis through (0, cy, cz), then translate by (0, dy, dz)"""
    g = self.groups.get(name) if hasattr(self, 'groups') else None
    if name.startswith(('NoseCoupler', 'TailCoupler')):
        n = 'N' if name.startswith('Nose') else 'T'
        t0 = self.t_closed()
        P0, Q0 = self.crank_pins(t0)[n], self.world_pts(n, t0)['Q']
        P1, Q1 = self.crank_pins(t)[n], self.world_pts(n, t)['Q']
        deg = math.degrees(ang((Q1[0] - P1[0], Q1[1] - P1[1])) - ang((Q0[0] - P0[0], Q0[1] - P0[1])))
        return deg, P0, (P1[0] - P0[0], P1[1] - P0[1])
    if g is None or g[0] == 'fixed':
        return 0.0, (0.0, 0.0), (0.0, 0.0)
    if g[0] in ('N', 'T'):
        return 0.0, (0.0, 0.0), self.move(g[0], t)
    if g[0] == 'link':
        n, piv = g[1], g[2]
        da = math.degrees(self.link_angle(n, t) - self.sec_kin[n]['a_stop_closed'])
        return (da if n == 'N' else -da), self.world_pts(n, t)[piv], (0.0, 0.0)
    if g[0] == 'crank':
        return self.sec_kin['N']['s_local'] * (t - self.t_closed()), self.O, (0.0, 0.0)
    raise ValueError(name)


def _fc_placement(self, App, name, t, IN=25.4):
    """FreeCAD placement in the world frame of the macros (mm, nose toward -Y: model (x,y,z) -> (-x,-y,z) * 25.4)"""
    deg, c, d = self.rigid_motion(name, t)
    R = App.Rotation(App.Vector(-1, 0, 0), deg)          # model +x is world -x
    cw = App.Vector(0, -c[0] * IN, c[1] * IN)
    tw = App.Vector(0, -d[0] * IN, d[1] * IN)
    return App.Placement(cw - R.multVec(cw) + tw, R)


FAModel.rigid_motion = _rigid_motion
FAModel.fc_placement = _fc_placement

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
    'B1': (0.45, -3.40),   # lower rear pivot of the nose links (section-local y, z), closed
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
    'x_plate': (2.85, 3.10),
    'x_drum': (3.15, 3.50),
    'x_link': (3.20, 3.45),
    'x_crank': (3.55, 3.80),
    'x_cplN': (3.85, 4.10),
    'x_cplT': (4.15, 4.40),
    'x_ear': (3.55, 3.80),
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
    for sx, sfx in ((1, '_R'), (-1, '_L')):
        Xp, Xl, Xd, Xc = xr(F['x_plate'], sx), xr(F['x_link'], sx), xr(F['x_drum'], sx), xr(F['x_crank'], sx)
        Xn, Xt, Xe = xr(F['x_cplN'], sx), xr(F['x_cplT'], sx), xr(F['x_ear'], sx)
        # side plate (fixed; bolts to the axle outboard, to the brake torque plate inboard)
        circ = [(W[n][k][0], W[n][k][1], 0.5) for n in 'NT' for k in ('A1', 'A2')] + [(O[0], O[1], 0.6), (0.0, 0.0, 1.3)]
        prof = _hull_profile(circ, zmin=zc + 0.15)
        plate = prism_yz(prof, Xp)
        plate = K.cut(plate, pin(O, Xp, F['shaft_r'] + 0.01))
        if sx < 0:
            plate = K.cut(plate, B.cyl(1.05, (-3.5, 0, 0), (-2.6, 0, 0)))
        pinsA = [pin(W[n][k], (min(Xp[0], Xl[0]), max(Xp[1], Xl[1])) if True else None) for n in 'NT' for k in ('A1', 'A2')]
        put('SidePlate' + sfx, B.U(plate, *pinsA), ('fixed',))
        # crank (two pins), shaft, drum
        cr = B.U(bar(O, pins0['N'], lw, Xc), bar(O, pins0['T'], lw, Xc),
                 B.cyl(F['shaft_r'], (Xp[0] if sx > 0 else Xc[0], O[0], O[1]), (Xc[1] if sx > 0 else Xp[1], O[0], O[1])),
                 B.cyl(F['drum_r'], (Xd[0], O[0], O[1]), (Xd[1], O[0], O[1])),
                 pin(pins0['N'], (min(Xc[0], Xn[0]), max(Xc[1], Xn[1]))),
                 pin(pins0['T'], (min(Xc[0], Xt[0]), max(Xc[1], Xt[1]))))
        put('Crank' + sfx, cr, ('crank', sx))
        for n, nm in (('N', 'Nose'), ('T', 'Tail')):
            w = W[n]
            Xq = Xn if n == 'N' else Xt
            l1 = B.U(bar(w['A1'], w['B1'], lw, Xl), bar(w['A1'], w['Q'], lw, Xl),
                     pin(w['Q'], (min(Xl[0], Xq[0]), max(Xl[1], Xq[1]))))
            l1 = holes(l1, [w['A1'], w['B1']], Xl)
            l2 = holes(bar(w['A2'], w['B2'], lw, Xl), [w['A2'], w['B2']], Xl)
            put(nm + 'Link1' + sfx, l1, ('link', n, 'A1', sx))
            put(nm + 'Link2' + sfx, l2, ('link', n, 'A2', sx))
            # ear on the tray: pivot plate + block bonded to the tray wall (below the centre's edge)
            ep = prism_yz(_hull_profile([(w['B1'][0], w['B1'][1], 0.45), (w['B2'][0], w['B2'][1], 0.45)]), Xe)
            ys = sorted([w['B1'][0], w['B2'][0]])
            yb0, yb1 = ys[0] - 0.45, ys[1] + 0.45
            if n == 'N':
                yb0, yb1 = max(yb0, g), min(yb1, yc)
            else:
                yb0, yb1 = max(yb0, -yc), min(yb1, -g)
            zb0 = min(w['B1'][1], w['B2'][1]) - 0.45
            blk = K.common(inner, box(Xe[1] if sx > 0 else Xe[0], 30 * sx, yb0, yb1, zb0, zc - g / 2 - 0.02))
            ear = B.U(ep, blk, *[pin(w[k], (min(Xl[0], Xe[0]), max(Xl[1], Xe[1]))) for k in ('B1', 'B2')])
            ear = holes(ear, [], Xe)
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


def clashes(K, shapes, tol=1e-4, skip=EXPECTED):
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
                out.append((a, b, round(v, 4)))
    return out

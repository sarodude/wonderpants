
# --------------------------------------------------------------------------------------------
# Model
# --------------------------------------------------------------------------------------------
class Model(object):
    def __init__(self, P, K):
        self.P = dict(DEFAULTS)
        self.P.update(P)
        self.K = K
        p = self.P
        scale, up_mm = p['fairing_scale'], p['axle_above_split_mm']
        if p['fit_to_tire'] >= 0.5:
            h0 = -Sections(HALF_SECTIONS_MM, SPLIT_Y_MM, p['axle_station_mm']).bottom_z(0.0)
            scale = (p['tire_R'] + 0.5 * (p['tire_top_clear'] + p['tire_bottom_clear']) + p['shell_t']) / h0
            up_mm = 0.5 * (p['tire_bottom_clear'] - p['tire_top_clear']) * IN
        self.scale, self.axle_up_mm = scale, up_mm
        self.sec = Sections(HALF_SECTIONS_MM, SPLIT_Y_MM, p['axle_station_mm'], up_mm, scale)
        self.stations = list(self.sec.stations)
        self.zs = -up_mm / IN                                  # split plane height (axle = 0)
        self.T = (p['pivT_x'], self.zs + p['pivT_dz'])        # outer link pivot (right side)
        self.I = (self.T[0] + p['pivI_dx'], self.T[1] + p['pivI_dz'])
        self.y17f = p['bh17_y'] + p['bh_t']
        # station planes: (name, bulkhead face y, direction away from the bulkhead)
        st = [('F', self.y17f, 1.0), ('R', p['bh18_y'], -1.0)]
        if p['tail_links'] >= 0.5:
            st.append(('T', p['tail_station_y'], -1.0))
        self.st = st
        self.yoke_pin_x = 0.35

    # ---------- geometry helpers ----------
    def loft(self, offset, stations):
        k0 = int(round(N_ANG * 100.0 / 360.0))      # spline seams on the side wall, away from every cut
        ws = []
        for y in stations:
            pts = self.sec.poly(y, offset)
            pts = pts[k0:] + pts[:k0]
            ws.append(self.K.spline_wire([(x, y, z) for x, z in pts]))
        return self.K.loft(ws)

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

    def bar_xz(self, p0, p1, w, y0, y1):
        (x0, z0), (x1, z1) = p0, p1
        L = math.hypot(x1 - x0, z1 - z0)
        nx, nz = -(z1 - z0) / L * w / 2, (x1 - x0) / L * w / 2
        s = self.extrude_xz([(x0 + nx, z0 + nz), (x1 + nx, z1 + nz), (x1 - nx, z1 - nz), (x0 - nx, z0 - nz)], y0, y1)
        for (x, z) in (p0, p1):
            s = self.K.fuse(s, self.cyl(w / 2, (x, y0, z), (x, y1, z)))
        return s

    def planes(self, face, d):
        """y-ranges of the layers at a station: bracket, links, rib, drive (moving away from the bulkhead)"""
        def rng(a, b):
            return (face + d * a, face + d * b) if d > 0 else (face + d * b, face + d * a)
        return dict(bracket=rng(0.0, 0.19), links=rng(0.25, 0.44), rib=rng(0.50, 0.69), drive=rng(0.75, 0.94))

    # ---------- kinematics ----------
    @staticmethod
    def rot_y_about(pt, cx, cz, ang):
        x, y, z = pt
        dx, dz = x - cx, z - cz
        c, s = math.cos(ang), math.sin(ang)
        return (cx + dx * c + dz * s, y, cz - dx * s + dz * c)

    def shell_move(self, th_deg):
        th = math.radians(th_deg)
        L = self.P['link_L']
        return L * math.sin(th), L * (1 - math.cos(th))

    def arm_tip(self, th_deg, sign=1):
        """front drive-arm tip (points inboard when closed, swings down as the links open)"""
        th = math.radians(th_deg)
        a = self.P['drive_arm']
        Tx, Tz = self.T
        return (sign * (Tx - a * math.cos(th)), Tz - a * math.sin(th))

    def yoke_z(self, th_deg):
        ax, az = self.arm_tip(th_deg)
        ax0, az0 = self.arm_tip(0.0)
        Lp = self.P['pushrod_len']
        d = ax - self.yoke_pin_x
        if abs(d) >= Lp:
            raise ValueError('pushrod too short for %.1f deg' % th_deg)
        return az + math.sqrt(Lp * Lp - d * d)

    def solve(self, th_deg):
        """kept for the panel/report API: checks the drive can reach this angle"""
        self.yoke_z(th_deg)
        return th_deg

    def motion_model(self, name, th_deg):
        """('rot', axis, deg, centre) or ('move', vec) in model space, or None"""
        g = GROUPS.get(name)
        Tx, Tz = self.T
        Ix, Iz = self.I
        if g in ('R', 'L'):
            dx, dz = self.shell_move(th_deg)
            return ('move', (dx if g == 'R' else -dx, 0.0, dz))
        if g == 'TR':
            return ('rot', (0, 1, 0), -th_deg, (Tx, 0.0, Tz))
        if g == 'IR':
            return ('rot', (0, 1, 0), -th_deg, (Ix, 0.0, Iz))
        if g == 'TL':
            return ('rot', (0, 1, 0), th_deg, (-Tx, 0.0, Tz))
        if g == 'IL':
            return ('rot', (0, 1, 0), th_deg, (-Ix, 0.0, Iz))
        if g == 'Y':
            return ('move', (0.0, 0.0, self.yoke_z(th_deg) - self.yoke_z(0.0)))
        return None

    def world_motion(self, name, th_deg, sol=None):
        """same motion in FreeCAD space (mm, model mirrored in y): y-rotations keep their angle"""
        mo = self.motion_model(name, th_deg)
        if mo is None:
            return None
        if mo[0] == 'move':
            v = mo[1]
            return ('move', (v[0] * IN, -v[1] * IN, v[2] * IN))
        _, ax, deg, c = mo
        if ax == (1, 0, 0):
            deg = -deg
        return ('rot', ax, deg, (c[0] * IN, -c[1] * IN, c[2] * IN))

    def pushrod_points(self, th_deg):
        F = [s for s in self.st if s[0] == 'F'][0]
        yd = sum(self.planes(F[1], F[2])['drive']) / 2
        zy = self.yoke_z(th_deg)
        out = {}
        for nm, sg in (('PushrodR', 1), ('PushrodL', -1)):
            ax, az = self.arm_tip(th_deg, sg)
            out[nm] = ((sg * self.yoke_pin_x, yd, zy), (ax, yd, az))
        return out

    def rod_shape(self, A, B, r=0.1):
        K = self.K
        return K.fuse(K.fuse(self.cyl(r, A, B), K.sphere(r * 1.8, A)), K.sphere(r * 1.8, B))

    # ---------- build all parts closed (model space, inches) ----------
    def build(self):
        p, K = self.P, self.K
        t = p['shell_t']
        st = self.stations
        zs = self.zs
        outer = self.loft(0.0, st)
        inner_st = st[1:-1]
        inner = self.loft(t, inner_st)
        inner2 = self.loft(2 * t, inner_st)
        skin = K.cut(outer, inner)
        ylo, yhi = st[0] - 1, st[-1] + 1

        lower = self.box(-30, 30, ylo, yhi, -40, zs)                    # whole lower half moves
        shells = K.common(skin, lower)
        v_skin, v_sh = K.volume(skin), K.volume(shells)
        if v_sh < 0.05 * v_skin:
            raise RuntimeError('clamshell cut failed (skin %.1f in3, shells %.3f in3)' % (v_skin, v_sh))
        shR = K.common(shells, self.box(0, 30, ylo, yhi, -40, 40))
        shL = K.common(shells, self.box(-30, 0, ylo, yhi, -40, 40))

        W2 = p['tire_W'] / 2
        s0 = (-(W2 + 0.8), 0.0, 0.0)
        aL = math.radians(p['strut_lean_deg'])
        s1 = (s0[0] - 14 * math.sin(aL), 0.0, 14 * math.cos(aL))
        strut = self.cyl(0.6, s0, s1)
        fixed = K.cut(K.cut(skin, lower), self.cyl(0.68, s0, s1))
        if K.volume(fixed) > v_skin - 0.5 * v_sh:
            raise RuntimeError('clamshell cut failed: lower half not removed from the shell')

        upper = self.box(-30, 30, ylo, yhi, zs, 40)
        def bulkhead(y0):
            return K.common(K.common(inner, self.box(-20, 20, y0, y0 + p['bh_t'], -30, 30)), upper)
        bh17 = K.cut(bulkhead(p['bh17_y']), self.cyl(0.68, s0, s1))
        bh18 = bulkhead(p['bh18_y'])
        bht = bulkhead(p['tail_station_y']) if p['tail_links'] >= 0.5 else None

        layer = K.cut(inner, inner2)
        seal73 = K.common(K.common(layer, self.box(-0.6, 0.3, st[1] + 0.5, st[-2] - 0.5, -40, 40)),
                          self.box(-30, 30, ylo, yhi, -40, zs - 1.0))

        # wheel / axle / strut bracket (on the fixed upper half)
        R = p['tire_R']
        tr = (R - p['rim_R']) / 2
        tire = K.revolve_x(K.ellipse_face_xz(0.0, p['rim_R'] + tr, W2, tr))
        rim = K.cut(self.cyl(p['rim_R'] + 0.25, (-(W2 - 0.5), 0, 0), (W2 - 0.5, 0, 0)), self.cyl(1.0, (-9, 0, 0), (9, 0, 0)))
        hub = self.cyl(1.2, (-(W2 - 0.2), 0, 0), (W2 - 0.2, 0, 0))
        wheel = self.U(tire, rim, hub)
        axle = self.U(self.cyl(0.375, s0, (W2 + 0.3, 0, 0)), self.cyl(1.0, s0, (s0[0] + 0.5, 0, 0)))
        zb = zs + 0.3
        bracketA = self.U(self.box(-(self.sec.half_width(0.0, zb + 0.8) - t - 0.02), s0[0] + 0.3, -0.1, 0.1, zb, zb + 1.6),
                          self.box(s0[0], s0[0] + 0.5, -0.1, 0.1, -0.6, zb + 1.6))

        # ---- link stations ----
        L = p['link_L']
        Tx, Tz = self.T
        Ix, Iz = self.I
        lay_band = K.cut(inner, self.loft(t + 0.4, inner_st))          # 0.4 in deep frame round the shell inside
        parts = {}
        ribsR, ribsL = [], []
        for name, face, d in self.st:
            pl = self.planes(face, d)
            ym = (face + pl['rib'][0]) / 2
            hw = self.sec.hit(ym, 0.0, Tz, 1.0, 0.0, offset=t)[0]
            if Tx + 0.35 > hw:
                raise RuntimeError('station %s: outer pivot %.2f in is outside the shell (half-width %.2f in)' % (name, Tx, hw))
            for (px, pz) in ((Tx, Tz - L), (Ix, Iz - L)):
                zbot = self.sec.bottom_z(ym, px, offset=t)
                if pz - 0.25 < zbot:
                    raise RuntimeError('station %s: link end at z %.2f is below the shell (%.2f); shorten link_L' % (name, pz, zbot))
            # fixed drop bracket with pivot pins (inside the skin, hangs from the bulkhead)
            bx = min(Tx + 0.4, hw - 0.15)
            plate = self.extrude_xz([(-bx, Iz - 0.4), (bx, Iz - 0.4), (bx, zs + 0.6), (-bx, zs + 0.6)], *pl['bracket'])
            plate = K.common(plate, inner)
            pins = [self.cyl(0.13, (sx * px, pl['bracket'][0], pz), (sx * px, pl['links'][1] + 0.05, pz))
                    for sx in (1, -1) for (px, pz) in ((Tx, Tz), (Ix, Iz))]
            bracket = self.U(plate, *pins)
            # links (hang straight down when closed)
            links = {}
            for nm, sx, (px, pz) in (('LinkTR', 1, (Tx, Tz)), ('LinkIR', 1, (Ix, Iz)),
                                     ('LinkTL', -1, (Tx, Tz)), ('LinkIL', -1, (Ix, Iz))):
                links[nm] = self.bar_xz((sx * px, pz), (sx * px, pz - L), 0.4, *pl['links'])
            # shell ribs: frame round the inside of the shell + bars up to the link ends + pins
            for sx, lst in ((1, ribsR), (-1, ribsL)):
                side = self.box(0.05, 30, ylo, yhi, -40, zs - 0.05) if sx > 0 else self.box(-30, -0.05, ylo, yhi, -40, zs - 0.05)
                frame = K.common(K.common(lay_band, self.box(-30, 30, pl['rib'][0], pl['rib'][1], -40, 40)), side)
                bars = []
                for (px, pz) in ((Tx, Tz - L), (Ix, Iz - L)):
                    zbot = self.sec.bottom_z(ym, px, offset=t)
                    bars.append(self.bar_xz((sx * px, pz), (sx * px, zbot - 0.05), 0.4, *pl['rib']))
                    bars.append(self.cyl(0.13, (sx * px, min(pl['links'][0], pl['rib'][0]) - 0.03, pz),
                                         (sx * px, max(pl['links'][1], pl['rib'][1]) + 0.03, pz)))
                lst.append(self.U(frame, *bars))
            if name == 'F':
                # drive: arms on the front outer links, sliding yoke on a guide, pushrods (built per pose)
                for nm, sx in (('LinkTR', 1), ('LinkTL', -1)):
                    a0 = self.arm_tip(0.0, sx)
                    arm = self.bar_xz((sx * Tx, Tz), a0, 0.35, *pl['drive'])
                    pin = self.cyl(0.13, (sx * Tx, pl['links'][0], Tz), (sx * Tx, pl['drive'][1], Tz))
                    links[nm] = self.U(links[nm], arm, pin)
                zy0 = self.yoke_z(0.0)
                zmin = self.yoke_z(p['beta_max']) if p['beta_max'] > 0 else zy0
                ydm = sum(pl['drive']) / 2
                guide = self.U(self.cyl(0.12, (0, ydm, zmin - 0.6), (0, ydm, zy0 + 0.9)),
                               self.box(-0.15, 0.15, pl['bracket'][0], pl['drive'][1], zy0 + 0.75, zy0 + 1.0))
                bracket = self.U(bracket, guide)
                yoke = K.cut(self.U(self.box(-0.55, 0.55, pl['drive'][0], pl['drive'][1], zy0 - 0.22, zy0 + 0.22),
                                    self.cyl(0.11, (-0.35, pl['drive'][0] - 0.03, zy0), (-0.35, pl['drive'][1] + 0.03, zy0)),
                                    self.cyl(0.11, (0.35, pl['drive'][0] - 0.03, zy0), (0.35, pl['drive'][1] + 0.03, zy0))),
                             self.cyl(0.13, (0, ydm, zy0 - 1), (0, ydm, zy0 + 1)))
                ytop = self.sec.hit(ydm, 0.0, zy0, 0.0, 1.0)[1]
                wire = self.cyl(0.05, (0.0, ydm, zy0 + 0.22), (0.0, ydm, ytop - 1.2))
                casing = self.U(self.cyl(0.16, (0.0, ydm, ytop - 2.2), (0.0, ydm, ytop - 0.6)),
                                self.cyl(0.16, (0.0, ydm, ytop - 0.6), (0.0, ydm - 6.0, ytop + 2.5)))
                parts.update(Yoke=yoke, CableWire=wire, CableCasing=casing)
            parts['Bracket_' + name] = bracket
            for nm, s in links.items():
                parts[nm + '_' + name] = s

        parts.update(FixedShell=fixed, ShellRight=self.U(shR, *ribsR), ShellLeft=self.U(shL, *ribsL), Seal73=seal73,
                     Bulkhead17=bh17, Bulkhead18=bh18, Wheel15=wheel, Axle16=axle, Strut13=strut, BracketA=bracketA)
        if bht is not None:
            parts['BulkheadTail'] = bht
        return parts

    # ---------- pose (model space) ----------
    def pose_one(self, name, shape, th_deg, sol=None):
        mo = self.motion_model(name, th_deg)
        if mo is None:
            return shape
        if mo[0] == 'move':
            return self.K.translate(shape, mo[1])
        _, ax, deg, c = mo
        return self.K.rotate(shape, c, ax, deg)

    def posed(self, parts, th_deg):
        out = {n: self.pose_one(n, s, th_deg) for n, s in parts.items()}
        for n, (A, B) in self.pushrod_points(th_deg).items():
            out[n] = self.rod_shape(A, B)
        return out

    # ---------- checks ----------
    def _overlap(self, a, b):
        A, B = self.K.bbox(a), self.K.bbox(b)
        return not (A[1] < B[0] or B[1] < A[0] or A[3] < B[2] or B[3] < A[2] or A[5] < B[4] or B[5] < A[4])

    def clashes(self, parts, th_deg, quick=False, tol=2e-5):
        try:
            ps = self.posed(parts, th_deg)
        except ValueError as e:
            return [('linkage', str(e), 0.0)]
        names = sorted(ps)
        if quick:
            mov = [n for n in names if GROUPS.get(n) in ('R', 'L', 'TR', 'TL', 'IR', 'IL')]
            pairs = [(a, b) for a in mov for b in names if a != b and (b not in mov or a < b)]
        else:
            pairs = [(a, b) for i, a in enumerate(names) for b in names[i + 1:]
                     if (GROUPS.get(a) or GROUPS.get(b)) or th_deg == 0]
        out = []
        for a, b in pairs:
            if frozenset((a, b)) in EXPECTED or a in SOFT or b in SOFT:
                continue
            ga, gb = GROUPS.get(a), GROUPS.get(b)
            if ga is not None and ga == gb and ga in RIGID:
                continue
            if not self._overlap(ps[a], ps[b]):
                continue
            v = self.K.volume(self.K.common(ps[a], ps[b]))
            if v > tol:
                out.append((a, b, v))
        return out

    def find_max_opening(self, parts, step=10.0, resolution=1.0, limit=90.0, progress=None):
        ok = 0.0
        for b in (0.5, 2.0, 5.0):
            if progress:
                progress(b)
            h = self.clashes(parts, b, quick=True)
            if h:
                return ok, h
            ok = b
        b = step
        while b <= limit + 1e-9:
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

    def lowest_shell_z(self):
        if not hasattr(self, '_lowz'):
            ys = [self.sec.y_min + i * (self.sec.y_max - self.sec.y_min) / 120 for i in range(121)]
            self._lowz = min(z for y in ys for x, z in self.sec.poly(y) if z < self.zs)
        return self._lowz

    def report(self, th_deg):
        dx, dz = self.shell_move(th_deg)
        low = self.lowest_shell_z() + dz
        return dict(split_height_at_axle=self.zs, tire_below_split=self.P['tire_R'] + self.zs,
                    shell_out=dx, shell_up=dz, lowest_door_point=low,
                    door_ground_clearance=low + self.P['tire_R'],
                    width_open=2 * (self.sec.half_width(0.0, self.zs) + dx))

    def open_for_ground(self, clear=1.0):
        for k in range(0, 91):
            if self.report(k)['door_ground_clearance'] >= clear:
                return k
        return None

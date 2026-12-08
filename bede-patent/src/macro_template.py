# -*- coding: utf-8 -*-
# Bede "Aircraft Pants Structure" (US 3,750,986, 1973) -- FreeCAD model + door animation
#
# HOW TO USE
#   FreeCAD:  Macro > Macros... > (point "User macros location" at this file's folder) > select > Execute
#   or just open this file in FreeCAD and press the green "Execute macro" arrow.
#   A new document is created and a "Bede pants" panel appears on the right:
#   drag the slider to move the doors, or press Play.
#   From the Python console you can also call:  bede_set(20)   bede_play()   bede_stop()
#
# WHAT IS ASSUMED
#   The patent gives no overall dimensions. Sizes are scaled from the drawings around an
#   ASSUMED 14 in x 5 in tire (5.00-5 class). Only the shell (~0.060 in) and bulkhead (~0.5 in)
#   thicknesses come from the patent text. Units in FreeCAD are mm.
#   Axes: +Y = forward (nose), +Z = up, origin = axle centre. Left/right match the patent's Fig. 2
#   (looking aft: door 20 on the right, strut and pull-cable on the left).
#   Door seam (changed from the patent): doors enlarged; the seam is cut along a plane through the
#   hinge line, 50 deg from straight down (patent: horizontal edge 19). A horizontal edge this high
#   would jam into the fixed shell as the door starts to swing.
#   Rear support: an identical (fore-aft mirrored) mechanism sits on the rear bulkhead 18, on the
#   same hinge line as the front pivot. It has its own Bowden cable; both inner wires are meant to
#   hang off the same cockpit knob, so one pull drives both ends of each door. (Not in the patent.)
#   Simplifications: links 36/37 are drawn as rods with ball ends, both forward of the door
#   levers (patent puts link 37 behind lever 24); door-to-wall offsets of Fig. 5 are not modelled
#   (the seal strips 73/74 are).
#
# The parts are stored inside this file (compressed BREP) so no other files are needed.

import math, zlib, base64, os, tempfile

IN = 25.4
P = __PARAMS__
COLORS = __COLORS__
GROUPS = __GROUPS__
BETA_MAX = P['beta_max']

# ---------------- kinematics (inches, un-mirrored model space) ----------------
def _rot_y_about(pt, cx, cz, ang):
    x, y, z = pt
    dx, dz = x - cx, z - cz
    c, s = math.cos(ang), math.sin(ang)
    return (cx + dx * c + dz * s, y, cz - dx * s + dz * c)

def _rot_x_about(pt, cy, cz, ang):
    x, y, z = pt
    dy, dz = y - cy, z - cz
    c, s = math.cos(ang), math.sin(ang)
    return (x, cy + dy * c - dz * s, cz + dy * s + dz * c)

def _dist(a, b):
    return math.sqrt(sum((p - q) ** 2 for p, q in zip(a, b)))

def _key_points():
    a30 = math.radians(30)
    A0 = (P['arm_x'], P['shaft_y'] - P['Ls'] * math.cos(a30), P['shaft_z'] - P['Ls'] * math.sin(a30))
    B0 = (P['arm_x'], P['link_y'], P['piv_z'] + P['arm_dz'])
    return A0, B0

def solve(beta_deg):
    """door angle (deg) -> (gamma_right, gamma_left, shaft_theta) radians, model space"""
    b = math.radians(beta_deg)
    if beta_deg <= 1e-9:
        return 0.0, 0.0, 0.0
    A0, B0 = _key_points()
    L = _dist(A0, B0)
    B = _rot_y_about(B0, 0.0, P['piv_z'], -b)
    f = lambda th: _dist(_rot_x_about(A0, P['shaft_y'], P['shaft_z'], th), B) - L
    lo, hi = math.radians(-120), 0.0
    for _ in range(80):
        m = (lo + hi) / 2
        if f(lo) * f(m) <= 0:
            hi = m
        else:
            lo = m
    return -b, b, (lo + hi) / 2

def _mm_mirror(p):
    return (-p[0] * IN, p[1] * IN, p[2] * IN)

def motions(beta_deg):
    """FreeCAD-space (mm, mirrored) motion of every moving group:
       {group: ('rot', axis, angle_deg, centre) | ('move', vector)} plus link end points"""
    gR, gL, th = solve(beta_deg)
    piv = (0.0, 0.0, P['piv_z'] * IN)
    sh = (0.0, P['shaft_y'] * IN, P['shaft_z'] * IN)
    a60 = math.radians(-60)
    st0 = (-2.5, P['shaft_y'] + P['act_L'] * math.cos(a60), P['shaft_z'] + P['act_L'] * math.sin(a60))
    st1 = _rot_x_about(st0, P['shaft_y'], P['shaft_z'], th)
    m = {
        # mirroring the model in x reverses the sense of rotations about the y axis
        'R': ('rot', (0, 1, 0), -math.degrees(gR), piv),
        'L': ('rot', (0, 1, 0), -math.degrees(gL), piv),
        'S': ('rot', (1, 0, 0), math.degrees(th), sh),
        'W': ('move', (0.0, (st1[1] - st0[1]) * IN, (st1[2] - st0[2]) * IN)),
        # rear (bulkhead 18) mechanism is a fore-aft mirror of the front one: its shaft turns the other way
        'SA': ('rot', (1, 0, 0), -math.degrees(th), (0.0, -P['shaft_y'] * IN, P['shaft_z'] * IN)),
        'WA': ('move', (0.0, -(st1[1] - st0[1]) * IN, (st1[2] - st0[2]) * IN)),
    }
    A0, B0 = _key_points()
    AR = _rot_x_about(A0, P['shaft_y'], P['shaft_z'], th)
    BR = _rot_y_about(B0, 0.0, P['piv_z'], gR)
    A0L, B0L = (-A0[0], A0[1], A0[2]), (-B0[0], B0[1], B0[2])
    AL = _rot_x_about(A0L, P['shaft_y'], P['shaft_z'], th)
    BL = _rot_y_about(B0L, 0.0, P['piv_z'], gL)
    fy = lambda q: (q[0], -q[1], q[2])
    links = {'Link37': (_mm_mirror(AR), _mm_mirror(BR)), 'Link36': (_mm_mirror(AL), _mm_mirror(BL)),
             'Link37_Aft': (_mm_mirror(fy(AR)), _mm_mirror(fy(BR))), 'Link36_Aft': (_mm_mirror(fy(AL)), _mm_mirror(fy(BL)))}
    return m, links

BLOBS = __BLOBS__

# ---------------- FreeCAD part (skipped when run outside FreeCAD) ----------------
try:
    import FreeCAD as App
    import Part
    _HAVE_FC = True
except ImportError:
    _HAVE_FC = False

if _HAVE_FC:
    import FreeCADGui as Gui

    def _load(name):
        data = zlib.decompress(base64.b64decode(BLOBS[name]))
        fn = os.path.join(tempfile.gettempdir(), 'bede_%s.brep' % name)
        with open(fn, 'wb') as fh:
            fh.write(data)
        try:
            return Part.read(fn)
        finally:
            try:
                os.remove(fn)
            except OSError:
                pass

    def _link_shape(A, B):
        a, b = App.Vector(*A), App.Vector(*B)
        d = b - a
        cyl = Part.makeCylinder(0.11 * IN, d.Length, a, d)
        return Part.makeCompound([cyl, Part.makeSphere(0.2 * IN, a), Part.makeSphere(0.2 * IN, b)])

    doc = App.newDocument('BedeWheelPants')
    OBJ = {}
    for name in BLOBS:
        o = doc.addObject('Part::Feature', name)
        o.Shape = _load(name)
        OBJ[name] = o
    for name in ('Link37', 'Link36', 'Link37_Aft', 'Link36_Aft'):
        OBJ[name] = doc.addObject('Part::Feature', name)
    doc.recompute()

    if App.GuiUp:
        for name, o in OBJ.items():
            try:
                o.ViewObject.ShapeColor = tuple(COLORS[name.replace('_Aft', '')])
            except Exception:
                pass
        for name, tr in (('FixedShell', 55), ('Bulkhead17', 35), ('Bulkhead18', 35)):
            try:
                OBJ[name].ViewObject.Transparency = tr
            except Exception:
                pass

    def bede_set(beta):
        """move doors and linkage to 'beta' degrees open (0 = closed)"""
        beta = max(0.0, min(BETA_MAX, float(beta)))
        m, links = motions(beta)
        for name, o in OBJ.items():
            g = GROUPS.get(name)
            if g is None:
                continue
            kind = m[g]
            if kind[0] == 'rot':
                _, axis, ang, c = kind
                o.Placement = App.Placement(App.Vector(0, 0, 0), App.Rotation(App.Vector(*axis), ang), App.Vector(*c))
            else:
                o.Placement = App.Placement(App.Vector(*kind[1]), App.Rotation())
        for name, (A, B) in links.items():
            OBJ[name].Shape = _link_shape(A, B)
        doc.recompute()
        if App.GuiUp:
            Gui.updateGui()
        return beta

    bede_set(0)

    _STATE = {'beta': 0.0, 'dir': 1.0, 'timer': None, 'panel': None}

    def _tick():
        b = _STATE['beta'] + _STATE['dir'] * 1.0
        if b >= BETA_MAX or b <= 0:
            _STATE['dir'] *= -1
            b = max(0.0, min(BETA_MAX, b))
        _STATE['beta'] = bede_set(b)
        pnl = _STATE['panel']
        if pnl is not None:
            pnl.sync(b)

    if App.GuiUp:
        from PySide import QtCore, QtGui      # FreeCAD's own PySide wrapper (Qt5 or Qt6)
        QtW = QtGui
        if not hasattr(QtW, 'QWidget'):
            from PySide import QtWidgets as QtW

        def bede_play():
            if _STATE['timer'] is None:
                t = QtCore.QTimer()
                t.timeout.connect(_tick)
                _STATE['timer'] = t
            _STATE['timer'].start(40)

        def bede_stop():
            if _STATE['timer'] is not None:
                _STATE['timer'].stop()

        class _Panel(QtW.QWidget):
            def __init__(self):
                QtW.QWidget.__init__(self)
                lay = QtW.QVBoxLayout(self)
                self.lab = QtW.QLabel('Doors: 0.0 deg (closed)')
                self.sl = QtW.QSlider(QtCore.Qt.Horizontal)
                self.sl.setRange(0, int(BETA_MAX * 10))
                self.sl.valueChanged.connect(self.moved)
                row = QtW.QHBoxLayout()
                bp = QtW.QPushButton('Play'); bs = QtW.QPushButton('Stop')
                bp.clicked.connect(bede_play); bs.clicked.connect(bede_stop)
                row.addWidget(bp); row.addWidget(bs)
                lay.addWidget(self.lab); lay.addWidget(self.sl); lay.addLayout(row)
                lay.addWidget(QtW.QLabel('Pull cockpit knob = open\nPush = close\n(one knob drives both cables:\nfront and rear mechanisms)'))
                lay.addStretch(1)
                self._quiet = False

            def moved(self, v):
                if self._quiet:
                    return
                b = v / 10.0
                _STATE['beta'] = bede_set(b)
                self.lab.setText('Doors: %.1f deg' % b)

            def sync(self, b):
                self._quiet = True
                self.sl.setValue(int(round(b * 10)))
                self.lab.setText('Doors: %.1f deg' % b)
                self._quiet = False

        try:
            mw = Gui.getMainWindow()
            dock = QtW.QDockWidget('Bede pants', mw)
            pnl = _Panel()
            dock.setWidget(pnl)
            mw.addDockWidget(QtCore.Qt.RightDockWidgetArea, dock)
            _STATE['panel'] = pnl
        except Exception as e:
            App.Console.PrintWarning('Bede pants: could not add panel (%s); use bede_set()/bede_play()\n' % e)

        try:
            v = Gui.ActiveDocument.ActiveView
            v.viewIsometric()
            Gui.SendMsgToActiveView('ViewFit')
        except Exception:
            pass

        # make the helpers reachable from the Python console
        import __main__
        __main__.bede_set, __main__.bede_play, __main__.bede_stop = bede_set, bede_play, bede_stop
    App.Console.PrintMessage('Bede pants loaded. Doors open 0-%.0f deg. bede_set(deg), bede_play(), bede_stop()\n' % BETA_MAX)

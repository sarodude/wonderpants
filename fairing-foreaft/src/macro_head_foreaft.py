# -*- coding: utf-8 -*-
# FORE/AFT OPENING wheel pant (concept, fairing-foreaft __VERSION__). Your fairing (rebuilt from the mold sections) split
# into a FIXED CENTRE band around the axle (y -5 ... +5 in, bottom edge just below the rim) and a NOSE and
# TAIL that each carry half of the tray under the tire. Nose and tail each hang on two parallel links per
# side, beside the tire, so they translate without tilting: out (and a little down) until the tray is past
# the end of the centre, then up. One crank per side, on the axle centreline, drives both through
# over-centre crank-rockers that lock closed and open (8 deg past dead centre, 196 deg of crank travel).
# All hardware is beside the tire (|x| >= 2.85 in); under the tire there is only composite.
#
# HARDWARE: links are pairs of 1/8 in G-10 plates on a bonded 1/4 in core strip; 3/16 in ears on the trays sit
# between the link plates (lower pins in double shear); straps carry the outer ends of the upper pins;
# crank stop pins hit a lug on the crank; compliant pads on the side plates are the rocker bumpers;
# joggle lands sit behind every seam. 5/16 in pins, 1/2 in crank shafts with a drum for pull-pull cables.
# The ear webs are drawn as solid blocks (in reality a foam-cored glass box or a ribbed web).
#
# PART NAMES FOLLOW THE AIRCRAFT (front = nose, right = pilot's right). This is the RIGHT main-gear pant;
# _R parts are outboard, _L parts inboard (gear leg side).
#
# RUN IT
#   Macro > Macros... > Execute this file (or open it and press the green Run arrow).
#   First run: makes a new document "FairingForeAft" and builds the parts (allow a few minutes).
#   Running it again while that document is active just reopens the control panel.
#
# MOVE IT
#   Panel on the right: slider = crank turn from closed-and-locked (0) to open-and-locked (196).
#   Play / Stop animates. Moving is fast (parts are placed, not rebuilt).
#
# CHANGE THE GEOMETRY
#   Edit FA_PARAMS below (inches / degrees), close the old document, run the macro again.
#   The ear outlines come from the links' swept region; if you change link or pivot numbers and your
#   FreeCAD has no 'shapely' module, the old outlines are used and the Report view says so: run
#   'Check clearances' on a few angles after any change.
#
# ORIENTATION: as the other wheel-pant macros. Nose toward -Y, Z up; aircraft right = FreeCAD -X.
#   Front view (key 1) looks at the nose; Left view (key 6) shows the aircraft's right (outboard) side.
#
# SAVING: you can save the document. The parts are plain shapes; the panel needs the two library files this
#   macro writes into your FreeCAD macro folder (parallel_lock_lib.py, foreaft_lib.py).
#
# Not tested inside FreeCAD by its author (FreeCAD wasn't available); errors go to the Report view.

FA_PARAMS = {
    # change any FA_DEFAULTS value here, e.g. 'link_L': 7.5, 'a0': -27.0
}

import os, sys, importlib, math, json

PL_SOURCE = __PL_SOURCE__
FA_SOURCE = __FA_SOURCE__
EAR_PROFILES = json.loads(__EAR_JSON__)      # precomputed for the default parameters
EAR_PARAMS = json.loads(__EAR_PARAMS_JSON__)

import FreeCAD as App

DOC = 'FairingForeAft'
COLORS = {'Centre': (0.80, 0.80, 0.84), 'CentreLand': (0.80, 0.80, 0.84), 'Nose': (0.95, 0.62, 0.25),
          'NoseLand': (0.95, 0.62, 0.25), 'NoseEar': (0.85, 0.50, 0.20), 'Tail': (0.35, 0.62, 0.90),
          'TailLand': (0.35, 0.62, 0.90), 'TailEar': (0.25, 0.50, 0.80), 'Wheel': (0.20, 0.20, 0.22),
          'Axle': (0.55, 0.55, 0.55), 'Strut': (0.45, 0.45, 0.50), 'SidePlate': (0.55, 0.75, 0.45),
          'Crank': (0.85, 0.25, 0.25), 'NoseLink': (0.95, 0.80, 0.20), 'TailLink': (0.30, 0.80, 0.80),
          'NoseCoupler': (0.60, 0.30, 0.70), 'TailCoupler': (0.60, 0.30, 0.70)}
TRANSPARENT = {'Centre': 55, 'Nose': 55, 'Tail': 55, 'CentreLand': 40, 'NoseLand': 40, 'TailLand': 40}
GROUPS = [('Fixed', ('Centre', 'CentreLand', 'Wheel', 'Axle', 'Strut', 'SidePlate')),
          ('NoseGroup', ('Nose', 'NoseLand', 'NoseEar')), ('TailGroup', ('Tail', 'TailLand', 'TailEar')),
          ('Mechanism', ('Crank', 'NoseLink', 'TailLink', 'NoseCoupler', 'TailCoupler'))]


def _write(d, name, src):
    path = os.path.join(d, name)
    old = None
    if os.path.exists(path):
        with open(path, 'r', encoding='utf-8') as fh:
            old = fh.read()
    if old != src:
        with open(path, 'w', encoding='utf-8') as fh:
            fh.write(src)


def _install_libs():
    d = App.getUserMacroDir(True)
    if not os.path.isdir(d):
        os.makedirs(d)
    _write(d, 'parallel_lock_lib.py', PL_SOURCE)
    _write(d, 'foreaft_lib.py', FA_SOURCE)
    if d not in sys.path:
        sys.path.append(d)
    import parallel_lock_lib, foreaft_lib
    importlib.reload(parallel_lock_lib)
    return parallel_lock_lib, importlib.reload(foreaft_lib)


def _model(PL, FL, kernel):
    m = FL.FAModel(dict(FA_PARAMS), kernel)
    try:
        import shapely  # noqa: F401
        have_shapely = True
    except ImportError:
        have_shapely = False
    if not have_shapely:
        m.ear_profiles = {k: (v[0], v[1], v[2]) for k, v in EAR_PROFILES.items()}
        changed = {k: v for k, v in FA_PARAMS.items() if EAR_PARAMS.get(k) != v}
        if changed:
            App.Console.PrintWarning('Fore/aft: no shapely module, so the ear outlines are the precomputed ones; '
                                     'they may not suit the changed parameters %s. Check clearances.\n' % sorted(changed))
    return m


def _role(name):
    for k in sorted(COLORS, key=len, reverse=True):
        if name.startswith(k):
            return k
    return None


def _build(PL, FL):
    K = PL.FCK()
    m = _model(PL, FL, K)
    App.Console.PrintMessage('Fore/aft: building parts (a few minutes)...\n')
    parts = m.build()
    parts.update(m.coupler_shapes(m.t_closed()))
    doc = App.newDocument(DOC)
    grp = {}
    for gname, _ in GROUPS:
        grp[gname] = doc.addObject('App::DocumentObjectGroup', gname)
    for name in sorted(parts):
        o = doc.addObject('Part::Feature', name)
        o.Shape = K.clean(K.to_world(parts[name]))
        role = _role(name)
        for gname, roles in GROUPS:
            if role in roles:
                grp[gname].addObject(o)
        if App.GuiUp and role:
            o.ViewObject.ShapeColor = COLORS[role]
            if role in TRANSPARENT:
                o.ViewObject.Transparency = TRANSPARENT[role]
    doc.recompute()
    return doc, m


def _main():
    PL, FL = _install_libs()
    doc = App.getDocument(DOC) if DOC in App.listDocuments() else None
    if doc is None or doc.getObject('Centre') is None:
        doc, m = _build(PL, FL)
    else:
        m = _model(PL, FL, PL.FCK())                    # kinematics only; nothing is rebuilt
        m.groups = {}
        names = [o.Name for o in doc.Objects if o.TypeId == 'Part::Feature']
        # recover the motion groups from the names
        for n in names:
            if n.startswith(('NoseLink', 'TailLink')):
                m.groups[n] = ('link', n[0], 'A' + n[8], 1 if n.endswith('_R') else -1)
            elif n.startswith('Crank'):
                m.groups[n] = ('crank', 1)
            elif n.startswith(('Nose', 'Tail')) and 'Coupler' not in n:
                m.groups[n] = (n[0],)
            else:
                m.groups[n] = ('fixed',)

    movers = [o for o in doc.Objects if o.TypeId == 'Part::Feature' and m.rigid_motion(o.Name, m.t_closed()) is not None]
    travel = m.t_open() - m.t_closed()

    def set_crank(c):
        t = m.t_closed() + c
        for o in movers:
            o.Placement = m.fc_placement(App, o.Name, t)
        return t

    if not App.GuiUp:
        set_crank(0.0)
        return

    import FreeCADGui as Gui
    from PySide import QtCore, QtGui
    QtW = QtGui
    if not hasattr(QtW, 'QWidget'):
        from PySide import QtWidgets as QtW

    class Panel(QtW.QWidget):
        def __init__(self):
            QtW.QWidget.__init__(self)
            self.timer, self.dir, self.c = None, 1.0, 0.0
            lay = QtW.QVBoxLayout(self)
            self.lab = QtW.QLabel('')
            self.sl = QtW.QSlider(QtCore.Qt.Horizontal)
            self.sl.setRange(0, int(travel * 2))
            self.sl.valueChanged.connect(lambda v: self.go(v / 2.0))
            row = QtW.QHBoxLayout()
            for txt, fn in (('Play', self.play), ('Stop', self.stop), ('Closed', lambda: self.jump(0)), ('Open', lambda: self.jump(travel))):
                b = QtW.QPushButton(txt); b.clicked.connect(fn); row.addWidget(b)
            bc = QtW.QPushButton('Check clearances (this angle)')
            bc.clicked.connect(self.check)
            self.out = QtW.QLabel('Edit sizes: FA_PARAMS at the top of the macro, then run it again\nin a new document.')
            self.out.setWordWrap(True)
            lay.addWidget(self.lab); lay.addWidget(self.sl); lay.addLayout(row); lay.addWidget(bc); lay.addWidget(self.out)
            lay.addStretch(1)
            self.go(0.0)

        def go(self, c):
            self.c = c
            t = set_crank(c)
            dN, dT = m.move('N', t), m.move('T', t)
            self.lab.setText('Crank %.1f of %.0f deg\nnose %.2f in fwd, %.2f in up\ntail %.2f in aft, %.2f in up\nlinks: nose %.1f, tail %.1f deg from down'
                             % (c, travel, dN[0], dN[1], -dT[0], dT[1], math.degrees(m.link_angle('N', t)), math.degrees(m.link_angle('T', t))))
            Gui.updateGui()

        def jump(self, c):
            self.stop()
            self.sl.setValue(int(round(c * 2)))

        def tick(self):
            c = self.c + self.dir * 2.0
            if c >= travel or c <= 0:
                self.dir *= -1
                c = max(0.0, min(travel, c))
            self.sl.blockSignals(True); self.sl.setValue(int(round(c * 2))); self.sl.blockSignals(False)
            self.go(c)

        def play(self):
            if self.timer is None:
                self.timer = QtCore.QTimer(); self.timer.timeout.connect(self.tick)
            self.timer.start(40)

        def stop(self):
            if self.timer is not None:
                self.timer.stop()

        def check(self):
            self.stop()
            self.out.setText('Checking every part pair at crank %.1f...' % self.c); Gui.updateGui()
            QtW.QApplication.setOverrideCursor(QtCore.Qt.WaitCursor)
            try:
                K = PL.FCK()
                shapes = {}
                for o in doc.Objects:
                    if o.TypeId == 'Part::Feature':
                        s = o.Shape.copy()          # .Shape already carries the placement
                        shapes[o.Name] = s
                h = FL.clashes(K, shapes, tol=1e-4 * PL.IN ** 3, soft=FL.SOFT)
            finally:
                QtW.QApplication.restoreOverrideCursor()
            hard = [x for x in h if len(x) == 3]
            soft = [x for x in h if len(x) == 4]
            msg = 'Crank %.1f: %s' % (self.c, 'no clashes' if not hard else 'CLASH\n' + '\n'.join('%s / %s  (%.1f mm3)' % x[:3] for x in hard[:8]))
            if soft:
                msg += '\nbumper contact (intended): ' + ', '.join('%s/%s' % x[:2] for x in soft)
            self.out.setText(msg)
            App.Console.PrintMessage('Fore/aft clearance: ' + msg.replace('\n', ' | ') + '\n')

    mw = Gui.getMainWindow()
    old = mw.findChild(QtW.QDockWidget, 'ForeAftDock')
    if old is not None:
        old.close(); old.setParent(None)
    dock = QtW.QDockWidget('Fore/aft pant', mw)
    dock.setObjectName('ForeAftDock')
    dock.setWidget(Panel())
    mw.addDockWidget(QtCore.Qt.RightDockWidgetArea, dock)
    try:
        Gui.ActiveDocument.ActiveView.viewIsometric()
        Gui.SendMsgToActiveView('ViewFit')
    except Exception:
        pass


try:
    _main()
    App.Console.PrintMessage('Fore/aft pant ready: use the panel on the right to move it.\n')
except Exception:
    import traceback
    App.Console.PrintError('Fore/aft macro FAILED:\n' + traceback.format_exc() + '\n')
    try:
        from PySide import QtGui
        QtGui.QMessageBox.critical(None, 'Fore/aft pant', 'The macro failed. Details are in View > Panels > Report view.\n\n' + traceback.format_exc()[-1500:])
    except Exception:
        pass

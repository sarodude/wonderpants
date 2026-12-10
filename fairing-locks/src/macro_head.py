# -*- coding: utf-8 -*-
# YOUR wheel fairing (rebuilt from the mold sections in WheelPants) with its WHOLE LOWER HALF as a
# two-piece clamshell on PARALLEL LINKS. Each half hangs on two parallel links at the front bulkhead,
# the rear bulkhead and a tail station; swinging the links moves the shell straight out (and a hair
# down), then up, without tilting. Only streamwise seams (top/bottom split line and keel), plain
# split-line joint, everything inside. Drive with OVER-CENTRE LOCKS at both ends: a cable-driven rack
# turns two counter-rotating pinions; each pinion carries a crank that drives a rocker arm on the
# front outer link through a coupler. The crank's two dead centres fall exactly at closed and at open,
# and it runs 3 deg past each onto a stop, so air loads (closed) and shell weight (open) push it
# harder into its stop instead of moving it. The rear and tail links follow through the stiff shell.
# PARAMETRIC FreeCAD model. The slider is the DRIVE CRANK angle (0 = locked closed, about 203 = locked open).
#
# RUN IT
#   Macro > Macros... > Execute this file (or open it in FreeCAD and press the green Run arrow).
#   First run: makes a new document and builds the model (allow a minute or two).
#   Running it again while that document is active just reopens the control panel.
#
# CHANGE THE GEOMETRY
#   Double-click "Params" in the model tree. Edit a value in column B, then press Ctrl+R
#   (or the Recompute button). Every part rebuilds from the numbers. Lengths are inches,
#   angles degrees; FreeCAD shows the model in mm.
#   Each geometry change takes a while to rebuild; moving the doors is quick.
#   After a change, press "Find max opening" in the panel: geometry changes move the limits.
#
# MOVE THE SHELLS
#   Panel on the right: slider, Play/Stop. Or change door_open_deg in Params.
#
# ORIENTATION
#   Nose toward -Y, so FreeCAD's Front view (key 1) looks at the nose, like the patent's Fig. 2;
#   Right view (key 3) shows the side with the nose on the left, like Fig. 1. Z is up.
#
# SAVING
#   You can save the document. The part definitions live in parallel_lock_lib.py, which this
#   macro writes into your FreeCAD macro folder; keep it there or a reopened file can't rebuild.
#
# ASSUMPTIONS (change them in Params): 5.00-5 tire (14 in). The fairing is scaled and the axle placed
# to give 0.75 in over the tire and 0.25 in under it (fit_to_tire, tire_top_clear, tire_bottom_clear);
# axle at the widest section (axle_station_mm); 2.8 mm walls; gear leg leaning 37 deg inboard.
# Links 3.25 in long, closed leaning 12 deg inboard. The rubber keel strip is modelled but allowed
# to touch in the clash checks (it flexes). Gears are shown as plain pitch discs (no teeth).
# Not tested inside FreeCAD by its author (FreeCAD wasn't available); errors go to the Report view.

import os, sys, importlib, math

LIB_SOURCE = __LIB_SOURCE__

import FreeCAD as App

def _install_lib():
    d = App.getUserMacroDir(True)
    if not os.path.isdir(d):
        os.makedirs(d)
    path = os.path.join(d, 'parallel_lock_lib.py')
    old = None
    if os.path.exists(path):
        with open(path, 'r', encoding='utf-8') as fh:
            old = fh.read()
    if old != LIB_SOURCE:
        with open(path, 'w', encoding='utf-8') as fh:
            fh.write(LIB_SOURCE)
    if d not in sys.path:
        sys.path.append(d)
    import parallel_lock_lib
    return importlib.reload(parallel_lock_lib)

def _main():
    global L, doc
    L = _install_lib()

    doc = App.ActiveDocument
    if doc is None or doc.getObject('LockGeometry') is None or doc.getObject('Params') is None:
        App.Console.PrintMessage('Clamshell locks: creating document and building geometry...\n')
        doc = L.create_document()

    if App.GuiUp:
        import FreeCADGui as Gui
        from PySide import QtCore, QtGui
        QtW = QtGui
        if not hasattr(QtW, 'QWidget'):
            from PySide import QtWidgets as QtW

        def _model():
            return L.get_model_and_parts(doc.getObject('LockGeometry'))

        class BedePanel(QtW.QWidget):
            def __init__(self):
                QtW.QWidget.__init__(self)
                self.timer = None
                self.dir = 1.0
                lay = QtW.QVBoxLayout(self)
                self.lab = QtW.QLabel('')
                self.sl = QtW.QSlider(QtCore.Qt.Horizontal)
                self.sl.valueChanged.connect(self.moved)
                row = QtW.QHBoxLayout()
                bp = QtW.QPushButton('Play')
                bs = QtW.QPushButton('Stop')
                bp.clicked.connect(self.play)
                bs.clicked.connect(self.stop)
                row.addWidget(bp)
                row.addWidget(bs)
                bc = QtW.QPushButton('Check clearances (this angle)')
                bm = QtW.QPushButton('Find max opening')
                bi = QtW.QPushButton('Show numbers')
                bc.clicked.connect(self.check)
                bm.clicked.connect(self.find_max)
                bi.clicked.connect(self.numbers)
                self.out = QtW.QLabel('Edit sizes: double-click "Params" in the tree,\nchange column B, then Ctrl+R.')
                self.out.setWordWrap(True)
                for w in (self.lab, self.sl):
                    lay.addWidget(w)
                lay.addLayout(row)
                for w in (bc, bm, bi, self.out):
                    lay.addWidget(w)
                lay.addStretch(1)
                self.sync()

            def beta_max(self):
                return max(1.0, L.get_param(doc, 'beta_max'))

            def sync(self):
                b = L.get_param(doc, 'door_open_deg')
                bm = self.beta_max()
                self.sl.blockSignals(True)
                self.sl.setRange(0, int(bm * 10))
                self.sl.setValue(int(round(min(b, bm) * 10)))
                self.sl.blockSignals(False)
                self.lab.setText('Doors: %.1f deg open   (limit %.1f)' % (b, bm))

            def set_angle(self, b):
                L.set_param(doc, 'door_open_deg', b)
                doc.recompute()
                Gui.updateGui()

            def moved(self, v):
                self.set_angle(v / 10.0)
                self.lab.setText('Doors: %.1f deg open   (limit %.1f)' % (v / 10.0, self.beta_max()))

            def tick(self):
                bm = self.beta_max()
                b = L.get_param(doc, 'door_open_deg') + self.dir * 1.0
                if b >= bm or b <= 0:
                    self.dir *= -1
                    b = max(0.0, min(bm, b))
                self.set_angle(b)
                self.sync()

            def play(self):
                if self.timer is None:
                    self.timer = QtCore.QTimer()
                    self.timer.timeout.connect(self.tick)
                self.timer.start(40)

            def stop(self):
                if self.timer is not None:
                    self.timer.stop()

            def _busy(self, msg):
                self.out.setText(msg)
                Gui.updateGui()

            def check(self):
                self.stop()
                b = L.get_param(doc, 'door_open_deg')
                self._busy('Checking every part pair at %.1f deg...' % b)
                QtW.QApplication.setOverrideCursor(QtCore.Qt.WaitCursor)
                try:
                    m, parts = _model()
                    h = m.clashes(parts, b)
                finally:
                    QtW.QApplication.restoreOverrideCursor()
                if not h:
                    self.out.setText('%.1f deg: no clashes.' % b)
                else:
                    lines = ['%s / %s  (%.1f mm3)' % (a, c, v * L.IN ** 3) for a, c, v in h[:8]]
                    self.out.setText('%.1f deg: CLASH\n' % b + '\n'.join(lines))
                App.Console.PrintMessage('Clamshell locks clearance at %.1f deg: %s\n' % (b, h or 'clear'))

            def find_max(self):
                self.stop()
                QtW.QApplication.setOverrideCursor(QtCore.Qt.WaitCursor)
                try:
                    m, parts = _model()
                    mx, h = m.find_max_opening(parts, progress=lambda a: self._busy('Testing %.1f deg...' % a))
                finally:
                    QtW.QApplication.restoreOverrideCursor()
                what = ', '.join('%s/%s' % (a, c) for a, c, v in h[:3]) if h else 'nothing up to 89 deg'
                r = m.report(mx)
                need = m.open_for_ground(1.0)
                msg = ('Max clear opening: %.1f deg\nFirst contact beyond it: %s\n'
                       'Opening needed for 1 in ground clearance: %s deg\n'
                       'Shell clearance to ground at max: %.2f in\n'
                       '(slider limit beta_max is %.1f; edit it in Params if you want)'
                       % (mx, what, need, r['door_ground_clearance'], self.beta_max()))
                self.out.setText(msg)
                App.Console.PrintMessage('Clamshell locks: ' + msg.replace('\n', ' | ') + '\n')

            def numbers(self):
                m, parts = _model()
                b = L.get_param(doc, 'door_open_deg')
                r = m.report(b)
                self.out.setText('Drive crank %.1f deg -> links %.1f deg\n%s\n'
                                 'Shells %.2f in out, %.2f in up; lowest point %.2f in above ground\n'
                                 'Width %.1f in; rack moved %.2f in\n'
                                 'Crank %.2f in, coupler %.2f in; drive needed for 1 in ground clearance: %s deg'
                                 % (b, r['link_swing'], m.lock_state(b), r['shell_out'], r['shell_up'],
                                    r['door_ground_clearance'], r['width_open'],
                                    m.P['pinion_r'] * math.radians(min(b, m.D)), m.crank_r, m.coupler,
                                    m.open_for_ground(1.0)))

        mw = Gui.getMainWindow()
        old = mw.findChild(QtW.QDockWidget, 'LockClamshellDock')
        if old is not None:
            old.close()
            old.setParent(None)
        dock = QtW.QDockWidget('Clamshell + locks', mw)
        dock.setObjectName('LockClamshellDock')
        dock.setWidget(BedePanel())
        mw.addDockWidget(QtCore.Qt.RightDockWidgetArea, dock)
        try:
            Gui.ActiveDocument.ActiveView.viewIsometric()
            Gui.SendMsgToActiveView('ViewFit')
        except Exception:
            pass


try:
    _main()
    App.Console.PrintMessage('Clamshell with locks ready. Edit Params (column B) and recompute; use the panel to move the doors.\n')
except Exception:
    import traceback
    App.Console.PrintError('Clamshell locks macro FAILED:\n' + traceback.format_exc() + '\n')
    try:
        from PySide import QtGui
        QtGui.QMessageBox.critical(None, 'Clamshell', 'The macro failed. Details are in View > Panels > Report view.\n\n' + traceback.format_exc()[-1500:])
    except Exception:
        pass

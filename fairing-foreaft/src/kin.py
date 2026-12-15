"""Fore/aft study: 2D/point kinematics of a pendulum parallel-link nose and tail."""
import sys, math, numpy as np
import os
for _p in ('/home/claude/fd', os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'fairing-locks', 'src')):
    if os.path.isdir(_p): sys.path.insert(0, _p)
import parallel_lock_lib as L
from matplotlib.path import Path

M = L.Model({}, L.CQK())
S = M.sec
P = M.P
T_SH = P['shell_t']
R, RIM, W2 = P['tire_R'], P['rim_R'], P['tire_W'] / 2
TR = (R - RIM) / 2

def tire_inside(pts, gap=0.0):
    """pts (N,3) x,y,z; True if within tire grown by gap"""
    x, y, z = pts[:, 0], pts[:, 1], pts[:, 2]
    rho = np.hypot(y, z)
    u = (rho - (RIM + TR)) / (TR + gap)
    hw = (W2 + gap) * np.sqrt(np.clip(1 - u * u, 0, None))
    return (np.abs(u) < 1) & (np.abs(x) < hw)

_polys = {}
def polys(y):
    k = round(y, 3)
    if k not in _polys:
        _polys[k] = (Path(np.array(S.poly(y))), Path(np.array(S.poly(y, T_SH))))
    return _polys[k]

def in_skin(pts, grow=0.0):
    """points inside the fairing wall (between outer and inner skin), per station"""
    out = np.zeros(len(pts), bool)
    for i, (x, y, z) in enumerate(pts):
        if y < S.y_min or y > S.y_max: continue
        po, pi = polys(round(y * 20) / 20)
        xz = (x, z)
        if po.contains_point(xz, radius=grow) and not pi.contains_point(xz, radius=-grow):
            out[i] = True
    return out

def skin_points(y0, y1, zmax=None, zmin=None, ny=40, nang=None, which='both'):
    pts = []
    for y in np.linspace(y0, y1, ny):
        for off in ((0.0, T_SH) if which == 'both' else ((0.0,) if which == 'out' else (T_SH,))):
            for (x, z) in S.poly(y, off):
                if zmax is not None and z > zmax: continue
                if zmin is not None and z < zmin: continue
                pts.append((x, y, z))
    return np.array(pts)

def dense_poly(y, off, sub=6):
    p = np.array(S.poly(y, off))
    q = np.roll(p, -1, axis=0)
    out = [p + (q - p) * (k / sub) for k in range(sub)]
    return np.stack(out, 1).reshape(-1, 2)

OFFS = (0.01, T_SH / 2, T_SH - 0.01)
def skin_points2(y0, y1, zmax=None, zmin=None, ny=40, sub=6):
    pts = []
    for y in np.linspace(y0, y1, ny):
        for off in OFFS:
            dp = dense_poly(y, off, sub)
            if zmax is not None: dp = dp[dp[:, 1] <= zmax]
            if zmin is not None: dp = dp[dp[:, 1] >= zmin]
            pts += [(x, y, z) for x, z in dp]
            for zz in (zmax, zmin):
                if zz is None: continue
                for sx in (1, -1):
                    h = S.hit(y, 0, zz, sx, 0, off)
                    if h: pts.append((h[0], y, zz))
    return np.array(pts)

from shapely.geometry import Polygon
from shapely import prepared, points as _spts
_walls = {}
def wall(y, g):
    k = (round(y * 20) / 20, g)
    if k not in _walls:
        yy = k[0]
        o = Polygon(S.poly(yy)).buffer(g)
        i = Polygon(S.poly(yy, T_SH)).buffer(-g)
        _walls[k] = prepared.prep(o.difference(i))
    return _walls[k]
def in_wall(pts, g=0.0):
    out = np.zeros(len(pts), bool)
    if not len(pts): return out
    ys = np.round(pts[:, 1] * 20) / 20
    for yy in np.unique(ys):
        if yy < S.y_min or yy > S.y_max: continue
        m = ys == yy
        w = wall(yy, g)
        out[m] = [w.contains(p) for p in _spts(pts[m][:, [0, 2]])]
    return out

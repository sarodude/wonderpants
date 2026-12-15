import sys; sys.path.insert(0, '.')
from kin import *
import itertools
zc = -2.75; GAP = 0.1
def body_pts(sg, yc):
    if sg > 0:
        return np.vstack([skin_points2(yc, S.y_max - 0.05, ny=60), skin_points2(0.0, yc, zmax=zc, ny=25)])
    return np.vstack([skin_points2(S.y_min + 0.05, -yc, ny=90), skin_points2(-yc, 0.0, zmax=zc, ny=25)])
def centre_edge_pts(sg, yc):
    ye = sg * yc
    pts = [tuple(p) for p in skin_points2(ye, ye, zmin=zc, ny=1)]
    for y in np.linspace(-yc, yc, 40):
        for off in OFFS:
            for sx in (1, -1):
                h = S.hit(y, 0, zc, sx, 0, off)
                if h: pts.append((h[0], y, zc))
    return np.array(pts)
def T(sg, L, a0, a):
    return sg * L * (math.sin(a) - math.sin(a0)), -L * (math.cos(a) - math.cos(a0))
def run(sg, yc, L, a0d, dz_need, gap=0.15, n=40, verbose=False):
    a0 = math.radians(a0d)
    c1 = math.cos(a0) - dz_need / L
    if c1 < -0.3: return None
    a1 = math.acos(max(-1, min(1, c1)))
    NP = body_pts(sg, yc); CE = centre_edge_pts(sg, yc)
    for a in np.linspace(a0, a1, n):
        dy, dz = T(sg, L, a0, a)
        Q = NP + np.array([0, dy, dz])
        if tire_inside(Q, gap).any(): return ('tire', round(math.degrees(a), 1), dy, dz)
        m = (np.abs(Q[:, 1]) < yc - 0.03) & (Q[:, 2] > zc + 0.03)
        if m.any() and in_wall(Q[m], GAP).any(): return ('centre', round(math.degrees(a), 1), dy, dz)
        Cq = CE - np.array([0, dy, dz])
        nm = (sg * Cq[:, 1] > yc + 0.03) | ((sg * Cq[:, 1] > 0) & (Cq[:, 2] < zc - 0.03))
        if nm.any() and in_wall(Cq[nm], GAP).any(): return ('centre-edge', round(math.degrees(a), 1), dy, dz)
    return ('ok', round(math.degrees(a1), 1), *T(sg, L, a0, a1))
if __name__ == '__main__':
    for yc, L_, a0 in itertools.product([3.5, 4.5, 5.5], [6, 7], [-15, -20, -25]):
        print('tail', yc, L_, a0, run(-1, yc, L_, a0, 4.9))

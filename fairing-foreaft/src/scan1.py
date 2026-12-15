import sys; sys.path.insert(0, '.')
from kin import *
import itertools
zc = -2.75
GAP = 0.1
def nose_pts(yf, ys=0.0):
    a = skin_points2(yf, S.y_max - 0.05, ny=50)
    b = skin_points2(ys, yf, zmax=zc, ny=25)
    return np.vstack([a, b])
def centre_edge_pts(ya, yf):
    pts = [tuple(p) for p in skin_points2(yf, yf, zmin=zc, ny=1)]
    for y in np.linspace(ya, yf, 30):
        for off in (0, T_SH):
            for sx in (1, -1):
                h = S.hit(y, 0, zc, sx, 0, off)
                if h: pts.append((h[0], y, zc))
    return np.array(pts)
def T(L, a0, a):
    return L * (math.sin(a) - math.sin(a0)), -L * (math.cos(a) - math.cos(a0))
def run(yf, L, a0d, dz_need, gap=0.25, sign=1, ya=None):
    a0 = math.radians(a0d)
    c1 = math.cos(a0) - dz_need / L
    if c1 < -0.2: return None
    a1 = math.acos(max(-1, min(1, c1)))
    NP = nose_pts(yf) if sign > 0 else None
    CE = centre_edge_pts(-yf if ya is None else ya, yf)
    worst_t, worst_c = 9, 0
    for a in np.linspace(a0, a1, 40):
        dy, dz = T(L, a0, a)
        Q = NP + np.array([0, dy, dz])
        if tire_inside(Q, gap).any(): return ('tire', math.degrees(a), dy, dz)
        # nose points in centre wall
        m = (Q[:, 1] < yf - 0.03) & (Q[:, 2] > zc + 0.03)
        if m.any() and in_wall(Q[m], GAP).any(): return ('centre', math.degrees(a), dy, dz)
        Cq = CE - np.array([0, dy, dz])
        nm = (Cq[:, 1] > yf + 0.03) | ((Cq[:, 1] > 0) & (Cq[:, 2] < zc - 0.03))
        if nm.any() and in_wall(Cq[nm], GAP).any(): return ('centre-edge', math.degrees(a), dy, dz)
    return ('ok', math.degrees(a1), *T(L, a0, a1))
if __name__ == '__main__':
    for yf, L_, a0 in itertools.product([3.5, 4.5, 5.5], [6, 7, 8], [-15, -20, -25, -30]):
        r = run(yf, L_, a0, 4.9, gap=0.15)
        print(yf, L_, a0, r)

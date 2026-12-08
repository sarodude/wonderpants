import math, sys, numpy as np, matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from mpl_toolkits.mplot3d.art3d import Poly3DCollection
import imageio.v2 as imageio
import geom

P = geom.P
parts = geom.build()
COL = dict(FixedShell=(0.86, 0.87, 0.89), Door20_Right=(0.95, 0.55, 0.15), Door21_Left=(0.95, 0.70, 0.20),
           Bulkhead17=(0.55, 0.70, 0.55), Bulkhead18=(0.55, 0.70, 0.55), Seal74=(0.15, 0.15, 0.15),
           Seal73=(0.15, 0.15, 0.15), Wheel15=(0.25, 0.25, 0.27), Axle16=(0.6, 0.6, 0.6),
           Strut13=(0.5, 0.52, 0.55), BracketA=(0.6, 0.6, 0.6), Bolt26=(0.75, 0.75, 0.2),
           Lever24=(0.25, 0.45, 0.85), Lever25=(0.35, 0.60, 0.95), Bolt48=(0.75, 0.75, 0.2), Bolt42=(0.75, 0.75, 0.2),
           ShaftAssy=(0.2, 0.7, 0.35), Brackets50_51=(0.55, 0.55, 0.6), CableCasing65=(0.1, 0.1, 0.1),
           CableWire63=(0.8, 0.1, 0.1), Link36=(0.85, 0.15, 0.15), Link37=(0.85, 0.15, 0.15))

def tris(shape, tol=0.03):
    v, t = shape.tessellate(tol, 0.12)
    v = np.array([(p.x, p.y, p.z) for p in v])
    return v[np.array(t)] if len(t) else np.zeros((0, 3, 3))

def rot_about(T, axis, centre, ang):
    c, s = math.cos(ang), math.sin(ang)
    if axis == 'y':
        M = np.array([[c, 0, s], [0, 1, 0], [-s, 0, c]])
    else:
        M = np.array([[1, 0, 0], [0, c, -s], [0, s, c]])
    C = np.array(centre)
    return (T - C) @ M.T + C

CUT_Y = 9.55
nose_cut = geom.box(-20, 20, CUT_Y, 30, -20, 20)
base_full = {n: tris(s) for n, s in parts.items()}
base_cut = {}
for n, s in parts.items():
    if n in ('FixedShell', 'Door20_Right', 'Door21_Left', 'Seal74', 'Seal73', 'CableCasing65'):
        base_cut[n] = tris(s.cut(nose_cut))
    else:
        base_cut[n] = base_full[n]

tail_cut = geom.box(-20, 20, -40, -CUT_Y, -20, 20)
base_cut_aft = {}
for n, s in parts.items():
    if n in ('FixedShell', 'Door20_Right', 'Door21_Left', 'Seal74', 'Seal73', 'CableCasing65_Aft', 'CableCasing65'):
        base_cut_aft[n] = tris(s.cut(tail_cut))
    else:
        base_cut_aft[n] = base_full[n]

def pose_tris(base, beta):
    gR, gL, th = geom.solve(beta)
    out = []
    for n, T in base.items():
        g = geom.GROUPS.get(n)
        if g == 'R':
            T = rot_about(T, 'y', (0, 0, P['piv_z']), gR)
        elif g == 'L':
            T = rot_about(T, 'y', (0, 0, P['piv_z']), gL)
        elif g == 'S':
            T = rot_about(T, 'x', (0, P['shaft_y'], P['shaft_z']), th)
        elif g == 'SA':
            T = rot_about(T, 'x', (0, -P['shaft_y'], P['shaft_z']), -th)
        elif g == 'W':
            s0, s1 = geom.stud_point(beta)
            T = T + np.array([0, s1[1] - s0[1], s1[2] - s0[2]])
        elif g == 'WA':
            s0, s1 = geom.stud_point(beta)
            T = T + np.array([0, -(s1[1] - s0[1]), s1[2] - s0[2]])
        out.append((n, T))
    (AR, BR), (AL, BL) = geom.link_points(beta)
    out.append(('Link37', tris(geom.link_shape(AR, BR), 0.02)))
    out.append(('Link36', tris(geom.link_shape(AL, BL), 0.02)))
    my = lambda q: (q[0], -q[1], q[2])
    out.append(('Link37', tris(geom.link_shape(my(AR), my(BR)), 0.02)))
    out.append(('Link36', tris(geom.link_shape(my(AL), my(BL)), 0.02)))
    MX = np.array([-1.0, 1.0, 1.0])     # mirror left-right so the view matches the patent's Fig. 2
    return [(n, T * MX) for n, T in out]

light = np.array([0.3, 0.5, 0.8]); light /= np.linalg.norm(light)

def draw(ax, items, elev, azim, lims, title):
    allT, allC = [], []
    for n, T in items:
        if len(T) == 0:
            continue
        nrm = np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0])
        nrm /= np.linalg.norm(nrm, axis=1)[:, None] + 1e-12
        k = 0.35 + 0.65 * np.abs(nrm @ light)
        allT.append(T); allC.append(np.clip(np.array(COL[n.replace('_Aft', '')])[None, :] * k[:, None], 0, 1))
    T = np.concatenate(allT); C = np.concatenate(allC)
    pc = Poly3DCollection(T, facecolors=C, edgecolors='none')
    ax.add_collection3d(pc)
    (x0, x1), (y0, y1), (z0, z1) = lims
    ax.set_xlim(x0, x1); ax.set_ylim(y0, y1); ax.set_zlim(z0, z1)
    ax.set_box_aspect((x1 - x0, y1 - y0, z1 - z0))
    ax.view_init(elev, azim); ax.set_axis_off()
    ax.set_title(title, fontsize=12)
    # ground line
    xs = np.array([x0, x1]); ax.plot(xs, [0, 0], [-P['tire_R']] * 2, color='k', lw=0.8, ls='--')

def frame(beta, path):
    fig = plt.figure(figsize=(18, 6.2), dpi=75)
    ax1 = fig.add_subplot(1, 3, 1, projection='3d')
    draw(ax1, pose_tris(base_full, beta), -22, -40, ((-8, 8), (-24, 15), (-9, 10)), 'Outside, from the front and below')
    ax2 = fig.add_subplot(1, 3, 2, projection='3d')
    draw(ax2, pose_tris(base_cut, beta), 4, 90, ((-8, 8), (-2, 12), (-8.5, 7.5)), 'FRONT: nose cut away, looking aft (like Fig. 2)')
    ax3 = fig.add_subplot(1, 3, 3, projection='3d')
    draw(ax3, pose_tris(base_cut_aft, beta), 4, -90, ((-8, 8), (-12, 2), (-8.5, 7.5)), 'REAR (added): tail cut away, looking forward')
    fig.suptitle('Bede US 3,750,986 wheel pants, enlarged doors + rear mechanism  -  doors %4.1f deg open  (pull knob = open)' % beta, fontsize=13)
    plt.subplots_adjust(left=0, right=1, top=0.9, bottom=0, wspace=0)
    fig.savefig(path); plt.close(fig)

if __name__ == '__main__':
    import os
    os.makedirs('frames', exist_ok=True)
    if len(sys.argv) > 1:
        for b in sys.argv[1:]:
            frame(float(b), 'frames/test_%s.png' % b)
        sys.exit()
    bm = P['beta_max']
    n = 16
    betas = [bm * (1 - math.cos(math.pi * i / n)) / 2 for i in range(n + 1)]
    seq = [0.0] * 4 + betas + [bm] * 5 + betas[::-1] + [0.0] * 2
    imgs = []
    cache = {}
    for i, b in enumerate(seq):
        key = round(b, 4)
        if key not in cache:
            pth = 'frames/f_%03d.png' % len(cache)
            frame(b, pth); cache[key] = imageio.imread(pth)
            print('frame', len(cache), flush=True)
        imgs.append(cache[key])
    imageio.mimsave('bede_wheel_pants_doors.gif', imgs, duration=0.09, loop=0)

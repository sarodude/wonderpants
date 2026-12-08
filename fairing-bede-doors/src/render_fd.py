import sys, math, numpy as np, matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from mpl_toolkits.mplot3d.art3d import Poly3DCollection
import imageio.v2 as imageio
sys.path.insert(0, '/home/claude/fd')
import fairing_doors_lib as L

SEAM = float(sys.argv[1]) if len(sys.argv) > 1 else 50.0
BMAX = float(sys.argv[2]) if len(sys.argv) > 2 else 30.0
m = L.Model({'seam_deg': SEAM}, L.CQK())
parts = m.build()

def tris(shape, tol=0.04):
    v, t = shape.tessellate(tol, 0.15)
    v = np.array([(p.x, p.y, p.z) for p in v])
    return v[np.array(t)] if len(t) else np.zeros((0, 3, 3))

CUT_Y = m.y17f + 1.45
cut_nose = L.CQK().box(-20, 20, CUT_Y, 40, -20, 20)
SKIN = ('FixedShell', 'Door20', 'Door21', 'Seal74', 'Seal73', 'CableCasing65', 'CableCasing65_Aft')
base = {n: tris(s) for n, s in parts.items()}
base_cut = {n: (tris(s.cut(cut_nose)) if n in SKIN else base[n]) for n, s in parts.items()}

def rot(T, axis, c, ang):
    co, si = math.cos(ang), math.sin(ang)
    M = np.array([[co, 0, si], [0, 1, 0], [-si, 0, co]]) if axis == 'y' else np.array([[1, 0, 0], [0, co, -si], [0, si, co]])
    C = np.array(c)
    return (T - C) @ M.T + C

def pose(bs, beta):
    P = m.P
    gR, gL, th = m.solve(beta)
    out = []
    for n, T in bs.items():
        g = L.GROUPS.get(n)
        if g == 'R': T = rot(T, 'y', (0, 0, P['piv_z']), gR)
        elif g == 'L': T = rot(T, 'y', (0, 0, P['piv_z']), gL)
        elif g == 'S': T = rot(T, 'x', (0, m.shaft_y, P['shaft_z']), th)
        elif g == 'SA': T = rot(T, 'x', (0, 2 * m.ym - m.shaft_y, P['shaft_z']), -th)
        elif g in ('W', 'WA'):
            s0 = m.stud0(); s1 = m.rot_x_about(s0, m.shaft_y, P['shaft_z'], th)
            dy = (s1[1] - s0[1]) * (1 if g == 'W' else -1)
            T = T + np.array([0, dy, s1[2] - s0[2]])
        out.append((n, T))
    for n, (A, B) in m.link_points(beta).items():
        out.append((n, tris(m.link_shape(A, B), 0.02)))
    return [(n, T * np.array([-1.0, 1, 1])) for n, T in out]      # view mirrored like Fig. 2

light = np.array([0.3, 0.5, 0.8]); light /= np.linalg.norm(light)
def draw(ax, items, elev, azim, lims, title):
    AT, AC = [], []
    for n, T in items:
        if not len(T): continue
        nr = np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]); nr /= np.linalg.norm(nr, axis=1)[:, None] + 1e-12
        k = 0.35 + 0.65 * np.abs(nr @ light)
        AT.append(T); AC.append(np.clip(np.array(L.color_of(n))[None, :] * k[:, None], 0, 1))
    ax.add_collection3d(Poly3DCollection(np.concatenate(AT), facecolors=np.concatenate(AC), edgecolors='none'))
    (x0, x1), (y0, y1), (z0, z1) = lims
    ax.set_xlim(x0, x1); ax.set_ylim(y0, y1); ax.set_zlim(z0, z1); ax.set_box_aspect((x1 - x0, y1 - y0, z1 - z0))
    ax.view_init(elev, azim); ax.set_axis_off(); ax.set_title(title, fontsize=12)
    ax.plot([x0, x1], [0, 0], [-m.P['tire_R']] * 2, color='k', lw=0.8, ls='--')

def frame(beta, path):
    fig = plt.figure(figsize=(16, 6.2), dpi=75)
    a1 = fig.add_subplot(1, 2, 1, projection='3d')
    draw(a1, pose(base, beta), -20, -40, ((-9, 9), (-29, 18), (-9, 9)), 'Your fairing (scaled), from front and below')
    a2 = fig.add_subplot(1, 2, 2, projection='3d')
    draw(a2, pose(base_cut, beta), 4, 90, ((-9, 9), (-2, 14), (-9, 9)), 'Nose cut away, looking aft')
    fig.suptitle('Bede-style doors on your fairing: seam %.0f deg, doors %.1f deg open' % (SEAM, beta), fontsize=13)
    plt.subplots_adjust(left=0, right=1, top=0.9, bottom=0, wspace=0)
    fig.savefig(path); plt.close(fig)

if __name__ == '__main__':
    import os
    os.makedirs('frames', exist_ok=True)
    if len(sys.argv) > 3 and sys.argv[3] == 'test':
        frame(0, 'frames/t0.png'); frame(BMAX, 'frames/tmax.png'); sys.exit()
    n = 12
    betas = [BMAX * (1 - math.cos(math.pi * i / n)) / 2 for i in range(n + 1)]
    seq = [0.0] * 3 + betas + [BMAX] * 4 + betas[::-1] + [0.0] * 2
    cache, imgs = {}, []
    for b in seq:
        k = round(b, 4)
        if k not in cache:
            p = 'frames/f%03d.png' % len(cache); frame(b, p); cache[k] = imageio.imread(p)
        imgs.append(cache[k])
    imageio.mimsave('fairing_bede_doors.gif', imgs, duration=0.1, loop=0)

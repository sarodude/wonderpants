import sys, math, numpy as np, matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from mpl_toolkits.mplot3d.art3d import Poly3DCollection
import imageio.v2 as imageio
sys.path.insert(0, '/home/claude/fd')
import parallel_lock_lib as L
m = L.Model({}, L.CQK()); parts = m.build()
def tris(shape, tol=0.04):
    v, t = shape.tessellate(tol, 0.15)
    v = np.array([(p.x, p.y, p.z) for p in v])
    return v[np.array(t)] if len(t) else np.zeros((0, 3, 3))
CUT = m.y17f + 1.0
cutter = L.CQK().box(-20, 20, CUT, 40, -20, 20)
SKIN = ('FixedShell', 'ShellRight', 'ShellLeft', 'Seal73', 'CableCasing')
PL = m.planes(m.y17f, 1.0)
CUT = PL['support'][1] + 0.3
cutter = L.CQK().box(-20, 20, CUT, 40, -20, 20)
base = {n: tris(s) for n, s in parts.items()}
sup_cut = L.CQK().box(-20, 20, PL['crank'][1] + 0.05, 40, -20, 20)
base_cut = {n: (tris(s.cut(cutter)) if n in SKIN else (tris(s.cut(sup_cut)) if n == 'Bracket_F' else base[n])) for n, s in parts.items()}
def rot(T, c, ang):
    co, si = math.cos(ang), math.sin(ang)
    M = np.array([[co, 0, si], [0, 1, 0], [-si, 0, co]]); C = np.array(c)
    return (T - C) @ M.T + C
def pose(bs, th):
    out = []
    for n, T in bs.items():
        mo = m.motion_model(n, th)
        if mo is not None:
            if mo[0] == 'move': T = T + np.array(mo[1])
            else: T = rot(T, mo[3], math.radians(mo[2]))
        out.append((n, T))
    for n, (A, B) in m.coupler_points(th).items():
        out.append((n, tris(m.coupler_shape(A, B, n), 0.02)))
    return out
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
    ax.text(x1 * 0.8, 0, z1 * 0.8, 'aircraft RIGHT', fontsize=11, color='firebrick', ha='center')
    ax.text(x0 * 0.8, 0, z1 * 0.8, 'aircraft LEFT', fontsize=11, color='navy', ha='center')
def frame(th, path):
    fig = plt.figure(figsize=(16, 6.2), dpi=75)
    a1 = fig.add_subplot(1, 2, 1, projection='3d')
    draw(a1, pose(base, th), -15, -40, ((-10, 10), (-28, 17), (-8, 9)), 'Outside, from front and below')
    a2 = fig.add_subplot(1, 2, 2, projection='3d')
    draw(a2, pose(base_cut, th), 3, 90, ((-6.5, 6.5), (-2, 14), (-5.5, 5.5)), 'Front drive (bearing and support plates hidden), looking aft')
    r = m.report(th)
    fig.suptitle('Drive crank %.0f deg, links %.1f deg: %s  |  shells %.1f in out, %.1f in up' % (th, r['link_swing'], m.lock_state(th).split(' (')[0], r['shell_out'], r['shell_up']), fontsize=13)
    plt.subplots_adjust(left=0, right=1, top=0.9, bottom=0, wspace=0)
    fig.savefig(path); plt.close(fig)
if __name__ == '__main__':
    import os; os.makedirs('lframes', exist_ok=True)
    if len(sys.argv) > 1 and sys.argv[1] == 'test':
        frame(0, 'lframes/t0.png'); frame(m.D, 'lframes/t90.png'); sys.exit()
    BM = float(sys.argv[1]) if len(sys.argv) > 1 else m.D
    n = 14
    betas = [BM * (1 - math.cos(math.pi * i / n)) / 2 for i in range(n + 1)]
    seq = [0.0] * 3 + betas + [BM] * 4 + betas[::-1] + [0.0] * 2
    cache, imgs = {}, []
    for b in seq:
        k = round(b, 4)
        if k not in cache:
            p = 'lframes/f%03d.png' % len(cache); frame(b, p); cache[k] = imageio.imread(p)
        imgs.append(cache[k])
    imageio.mimsave('clamshell_locks.gif', imgs, duration=0.1, loop=0)

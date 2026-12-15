"""Animation of the fore/aft concept: outside view + outboard side view with the outboard skin cut away."""
import sys, math, os, numpy as np, matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from mpl_toolkits.mplot3d.art3d import Poly3DCollection
import imageio.v2 as imageio
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import foreaft_lib as FL

m = FL.FAModel()
parts = m.build()
F = m.F
COL = {'Centre': (0.80, 0.80, 0.84), 'Nose': (0.95, 0.62, 0.25), 'Tail': (0.35, 0.62, 0.90),
       'Wheel': (0.20, 0.20, 0.22), 'Axle': (0.55, 0.55, 0.55), 'Strut': (0.45, 0.45, 0.50),
       'SidePlate': (0.55, 0.75, 0.45), 'Crank': (0.85, 0.25, 0.25), 'NoseLink': (0.95, 0.80, 0.20),
       'TailLink': (0.30, 0.80, 0.80), 'NoseEar': (0.85, 0.50, 0.20), 'TailEar': (0.25, 0.50, 0.80),
       'NoseCoupler': (0.60, 0.30, 0.70), 'TailCoupler': (0.60, 0.30, 0.70),
       'NoseLand': (0.95, 0.62, 0.25), 'TailLand': (0.35, 0.62, 0.90), 'CentreLand': (0.80, 0.80, 0.84)}
def col(n):
    for k in sorted(COL, key=len, reverse=True):
        if n.startswith(k):
            return COL[k]
    return (0.7, 0.7, 0.7)
def tris(shape, tol=0.03):
    v, t = shape.tessellate(tol, 0.2)
    v = np.array([(p.x, p.y, p.z) for p in v])
    return v[np.array(t)] if len(t) else np.zeros((0, 3, 3))
SHELLS = ('Centre', 'Nose', 'Tail', 'NoseLand', 'TailLand', 'CentreLand')
base = {n: tris(s, 0.05 if n in SHELLS or n == 'Wheel' else 0.02) for n, s in parts.items()}
def cutaway(T, xmax):
    c = T.mean(axis=1)
    return T[c[:, 0] < xmax]
base_cut = {n: (cutaway(T, 4.5) if n in SHELLS else T) for n, T in base.items()}
base_cut = {n: T for n, T in base_cut.items() if not n.endswith('_L') or n.startswith('Side')}   # inboard mech hidden behind the tire anyway

def rotx(T, c, deg):
    a = math.radians(deg)
    co, si = math.cos(a), math.sin(a)
    out = T.copy()
    y, z = T[..., 1] - c[1], T[..., 2] - c[2]
    out[..., 1] = c[1] + y * co - z * si
    out[..., 2] = c[2] + y * si + z * co
    return out

def pose(bs, t):
    out = []
    for n, T in bs.items():
        g = m.groups[n]
        if g[0] in ('N', 'T'):
            dy, dz = m.move(g[0], t)
            T = T + np.array([0, dy, dz])
        elif g[0] == 'link':
            k = m.sec_kin[g[1]]
            da = math.degrees(m.link_angle(g[1], t) - k['a_stop_closed'])
            P = m.world_pts(g[1], t)[g[2]]
            T = rotx(T, (0, P[0], P[1]), da if g[1] == 'N' else -da)
        elif g[0] == 'crank':
            T = rotx(T, (0, m.O[0], m.O[1]), m.sec_kin['N']['s_local'] * (t - m.t_closed()))
        out.append((n, T))
    for n, sh in m.coupler_shapes(t).items():
        if n.endswith('_R') or bs is base:
            out.append((n, tris(sh, 0.02)))
    return out

light = np.array([0.4, 0.3, 0.85]); light /= np.linalg.norm(light)
def draw(ax, items, elev, azim, lims, title, ortho=False, ground=True, zoom=1.0):
    AT, AC = [], []
    for n, T in items:
        if not len(T):
            continue
        nr = np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0])
        nr /= np.linalg.norm(nr, axis=1)[:, None] + 1e-12
        k = 0.35 + 0.65 * np.abs(nr @ light)
        AT.append(T); AC.append(np.clip(np.array(col(n))[None, :] * k[:, None], 0, 1))
    ax.add_collection3d(Poly3DCollection(np.concatenate(AT), facecolors=np.concatenate(AC), edgecolors='none'))
    (x0, x1), (y0, y1), (z0, z1) = lims
    ax.set_xlim(x0, x1); ax.set_ylim(y0, y1); ax.set_zlim(z0, z1)
    ax.set_box_aspect((x1 - x0, y1 - y0, z1 - z0), zoom=zoom)
    if ortho:
        ax.set_proj_type('ortho')
    ax.view_init(elev, azim); ax.set_axis_off(); ax.set_title(title, fontsize=12)
    if ground:
        xg = x1 if ortho else x0
        ax.plot([xg, xg], [y0, y1], [-m.P['tire_R']] * 2, color='k', lw=1.0)
        zf = -(m.P['rim_R'] + 0.5)
        ax.plot([xg, xg], [y0, y1], [zf, zf], color='firebrick', lw=0.9, ls='--')

def frame(t, path, label):
    fig = plt.figure(figsize=(16, 10), dpi=70)
    a1 = fig.add_axes([0.0, 0.47, 0.5, 0.42], projection='3d')
    draw(a1, pose(base, t), -18, -55, ((-8, 8), (-38, 28), (-8, 14)), 'Outside, from ahead, right and below\n(nose orange, tail blue, fixed centre grey)', ground=False, zoom=1.7)
    a2 = fig.add_axes([0.5, 0.47, 0.5, 0.42], projection='3d')
    draw(a2, pose(base_cut, t), 0, 0, ((-6, 6), (-38, 28), (-8, 14)),
         'From outboard (right side), outboard skin cut away\nblack = ground, red dashed = ground with a flat (ASSUMED rim + 0.5 in)', ortho=True, zoom=1.25)
    a3 = fig.add_axes([0.0, 0.0, 1.0, 0.47], projection='3d')
    draw(a3, pose(base_cut, t), 0, 0, ((-6, 6), (-15, 15), (-7.5, 9)),
         'Mechanism close-up from outboard: side plate + pin straps (green) on the axle, crank (red), couplers (purple), nose link pairs (yellow), tail link pairs (teal)', ortho=True, zoom=1.35)
    dN, dT = m.move('N', t), m.move('T', t)
    fig.suptitle('%s   crank %.0f deg   nose %.1f in fwd %.1f in up   tail %.1f in aft %.1f in up'
                 % (label, t - m.t_closed(), dN[0], dN[1], -dT[0], dT[1]), fontsize=14, y=0.985)
    fig.savefig(path); plt.close(fig)

if __name__ == '__main__':
    os.makedirs('frames', exist_ok=True)
    ts = list(np.linspace(m.t_closed(), m.t_open(), 26))
    seq = ts + [ts[-1]] * 4 + ts[::-1] + [ts[0]] * 4
    files = []
    for i, t in enumerate(ts):
        p = 'frames/f%02d.png' % i
        lab = 'CLOSED (locked over centre)' if i == 0 else ('OPEN (locked over centre)' if i == len(ts) - 1 else 'moving')
        frame(t, p, lab)
        files.append(p)
        print(i, end=' ', flush=True)
    order = list(range(len(ts))) + [len(ts) - 1] * 4 + list(range(len(ts) - 1, -1, -1)) + [0] * 4
    imgs = [imageio.imread(files[i]) for i in order]
    imageio.mimsave('fairing_foreaft.gif', imgs, duration=0.12, loop=0)
    import shutil
    shutil.copy(files[0], 'foreaft_closed.png'); shutil.copy(files[-1], 'foreaft_open.png')
    shutil.copy(files[len(ts) // 2], 'foreaft_mid.png')
    print('done')

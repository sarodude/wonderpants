"""CFD surfaces with the parting lines modelled as grooves.

Each seam is a groove of the joint's gap width cut through the shell thickness, closed at the bottom
by the joggle land / seal strip behind it (the body is the closed outer skin, as in the earlier CFD).
Outputs (metres, CFD frame: X = aft along the flow, Y = model x, Z = up):
  fairing_smooth.stl     same tessellation, no grooves (the baseline for the same mesh)
  fairing_clamshell.stl  pr-v08 parting lines: split line both sides + keel
  fairing_foreaft.stl    fore/aft parting lines: two rings, centre bottom edges, tray seam
  seams_marker.stl       all groove cutters of both designs (mesh refinement zone only, not a wall)
"""
import sys, os, json
HERE = os.path.dirname(os.path.abspath(__file__))
for p in ('/home/claude/fd', os.path.join(HERE, '..', '..', 'fairing-locks', 'src'), os.path.join(HERE, '..', '..', 'fairing-foreaft', 'src')):
    if os.path.isdir(p): sys.path.insert(0, p)
import parallel_lock_lib as PL
import foreaft_lib as FL
import cadquery as cq

MIN_W = 0.06      # narrowest groove modelled (in): narrower real gaps are widened to this (conservative)
M = PL.Model({}, PL.CQK())
F = FL.FA_DEFAULTS
K, B, P = M.K, M, M.P
st = M.stations
outer = B.loft(0.0, st)
depth = P['shell_t']
inner_d = B.loft(depth, st[1:-1])
band = K.cut(outer, inner_d)
box = B.box
zs = M.zs
info = {}

def slab_y(y0, w, zlo=-40, zhi=40):
    return box(-30, 30, y0 - w / 2, y0 + w / 2, zlo, zhi)

# pr-v08 clamshell: split line at zs (both sides, full length) and keel at x = 0 below zs
w_split = max(P['split_gap'], MIN_W); w_keel = max(P['keel_gap'], MIN_W)
cl = [K.common(band, box(-30, 30, -40, 40, zs - w_split / 2, zs + w_split / 2)),
      K.common(band, box(-w_keel / 2, w_keel / 2, -40, 40, -40, zs))]
info['clamshell'] = dict(split_line=dict(real=P['split_gap'], modelled=w_split, z=zs), keel=dict(real=P['keel_gap'], modelled=w_keel), depth=depth)
# fore/aft: rings at +-y_c (above the centre's bottom edge), centre bottom edges, tray seam at y = 0
yc, zc, g, tg = F['y_c'], F['z_cut'], F['seam_gap'], F['tray_gap']
fa = [K.common(band, slab_y(yc, g, zc - g / 2, 40)), K.common(band, slab_y(-yc, g, zc - g / 2, 40)),
      K.common(band, box(-30, 30, -yc - g / 2, yc + g / 2, zc - g / 2, zc + g / 2)),
      K.common(band, slab_y(0.0, tg, -40, zc))]
info['foreaft'] = dict(rings=dict(y=[yc, -yc], width=g), side_seams=dict(z=zc, width=g), tray_seam=dict(width=tg), depth=depth)

def to_cfd(shape, path, name='fairing', tol=0.003, ang=0.06):
    v, t = shape.tessellate(tol, ang)
    with open(path, 'w') as f:
        f.write('solid %s\n' % name)
        for a, b, c in t:
            pts = [(-v[i].y * 0.0254, v[i].x * 0.0254, v[i].z * 0.0254) for i in (a, b, c)]
            # normal (outward for a solid tessellated by OCC)
            ux, uy, uz = [pts[1][k] - pts[0][k] for k in range(3)]
            wx, wy, wz = [pts[2][k] - pts[0][k] for k in range(3)]
            n = (uy * wz - uz * wy, uz * wx - ux * wz, ux * wy - uy * wx)
            f.write(' facet normal %g %g %g\n  outer loop\n' % n)
            for p in pts:
                f.write('   vertex %.7f %.7f %.7f\n' % p)
            f.write('  endloop\n endfacet\n')
        f.write('endsolid %s\n' % name)
    return len(t)

if __name__ == '__main__':
    out = {}
    out['smooth'] = to_cfd(outer, 'fairing_smooth.stl')
    out['clamshell'] = to_cfd(K.cut(outer, B.U(*cl)), 'fairing_clamshell.stl')
    out['foreaft'] = to_cfd(K.cut(outer, B.U(*fa)), 'fairing_foreaft.stl')
    out['marker'] = to_cfd(B.U(*(cl + fa)), 'seams_marker.stl', 'seams', tol=0.01)
    for k in ('clamshell', 'foreaft'):
        sh = K.cut(outer, B.U(*(cl if k == 'clamshell' else fa)))
        info[k]['valid'] = bool(K.is_valid(sh))
        info[k]['volume_removed_in3'] = round(K.volume(outer) - K.volume(sh), 3)
    info['triangles'] = out
    json.dump(info, open('seams_info.json', 'w'), indent=1)
    print(json.dumps(info, indent=1))

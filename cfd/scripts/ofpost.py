"""Force / pressure post-processing for the fairing cases (OpenFOAM function objects are broken in
this OpenFOAM build, so forces are integrated here from the written fields).
usage: python3 ofpost.py CASE TIME UINF NU [rho_for_report q_for_report]"""
import sys, re, os, numpy as np

def _bin_lists(path, dtype, count_lists=1):
    b = open(path, 'rb').read()
    i = b.index(b'}', b.index(b'FoamFile')) + 1
    out = []
    for _ in range(count_lists):
        m = re.compile(rb'\n(\d+)\s*\(').search(b, i)
        n = int(m.group(1)); s = m.end()
        if dtype == 'vec':
            nb = n * 24; a = np.frombuffer(b[s:s + nb], '<f8').reshape(n, 3)
        else:
            nb = n * np.dtype(dtype).itemsize; a = np.frombuffer(b[s:s + nb], dtype)
        out.append(a); i = s + nb + 1
    return out

def read_mesh(case):
    pm = os.path.join(case, 'constant/polyMesh')
    pts = _bin_lists(pm + '/points', 'vec')[0]
    off, lab = _bin_lists(pm + '/faces', '<i4', 2)
    own = _bin_lists(pm + '/owner', '<i4')[0]
    nei = _bin_lists(pm + '/neighbour', '<i4')[0]
    bnd = open(pm + '/boundary').read()
    m = re.search(r'fairing\s*\{[^}]*?nFaces\s+(\d+);\s*startFace\s+(\d+);', bnd, re.S)
    nf, sf = int(m.group(1)), int(m.group(2))
    return pts, off, lab, own, nei, nf, sf

def read_field(path, ncomp):
    s = open(path).read()
    i = s.index('internalField')
    m = re.compile(r'nonuniform List<\w+>\s*(\d+)\s*\(').search(s, i)
    n = int(m.group(1)); j = m.end(); k = s.index('\n)', j)
    txt = s[j:k].replace('(', ' ').replace(')', ' ')
    a = np.array(txt.split(), float)
    return (a.reshape(n, ncomp) if ncomp > 1 else a), s

def patch_values(s, patch, ncomp, n):
    i = s.index('boundaryField'); i = s.index(patch, i)
    blk = s[i:s.index('}', i)]
    m = re.search(r'value\s+nonuniform List<\w+>\s*(\d+)\s*\(', blk)
    if not m:
        m2 = re.search(r'value\s+uniform\s+([^;]+);', blk)
        if m2: return np.full(n, float(m2.group(1))) if ncomp == 1 else None
        return None
    j = i + m.end(); k = s.index('\n)', j)
    a = np.array(s[j:k].replace('(', ' ').replace(')', ' ').split(), float)
    return a.reshape(-1, ncomp) if ncomp > 1 else a

def run(case, time, Uinf, nu, Aref_half=0.049815):
    pts, off, lab, own, nei, nf, sf = read_mesh(case)
    fids = np.arange(sf, sf + nf)
    # face centres / area vectors (triangle fan about the face point-average)
    Sf = np.zeros((nf, 3)); Cf = np.zeros((nf, 3))
    for q, f in enumerate(fids):
        P = pts[lab[off[f]:off[f + 1]]]; c = P.mean(0)
        a = np.zeros(3); ac = np.zeros(3); A = 0.0
        for i in range(len(P)):
            t = 0.5 * np.cross(P[i] - c, P[(i + 1) % len(P)] - c); ta = np.linalg.norm(t)
            a += t; ac += ta * (P[i] + P[(i + 1) % len(P)] + c) / 3; A += ta
        Sf[q] = a; Cf[q] = ac / A
    cells = own[fids]
    # owner cell centres: mean of the face centres of all faces of each cell (fine for near-wall prisms)
    cs = set(cells.tolist())
    nint = len(nei)
    sel = np.where(np.isin(own, cells) | np.concatenate([np.isin(nei, cells), np.zeros(len(own) - nint, bool)]))[0]
    acc = {c: [np.zeros(3), 0] for c in cs}
    for f in sel:
        c = pts[lab[off[f]:off[f + 1]]].mean(0)
        for cc in ((own[f],) + ((nei[f],) if f < nint else ())):
            if cc in acc: acc[cc][0] += c; acc[cc][1] += 1
    Cc = np.array([acc[c][0] / acc[c][1] for c in cells])
    td = os.path.join(case, str(time))
    p, _ = read_field(td + '/p', 1)
    U, _ = read_field(td + '/U', 3)
    _, nuts = read_field(td + '/nut', 1)
    nutw = patch_values(nuts, 'fairing', 1, nf)
    n = Sf / np.linalg.norm(Sf, axis=1)[:, None]          # points out of the fluid (into the body)
    magS = np.linalg.norm(Sf, axis=1)
    pf = p[cells]
    Fp = (pf[:, None] * Sf).sum(0)
    Up = U[cells]
    Ut = Up - (Up * n).sum(1)[:, None] * n
    y = np.abs(((Cc - Cf) * n).sum(1))
    tau = (nu + nutw)[:, None] * Ut / y[:, None]            # kinematic wall shear on the body, along the flow
    Fv = (tau * magS[:, None]).sum(0)
    utau = np.sqrt(np.linalg.norm(tau, axis=1)); yplus = utau * y / nu
    qinf = 0.5 * Uinf ** 2
    res = dict(Cd=(Fp[0] + Fv[0]) / (qinf * Aref_half), Cd_p=Fp[0] / (qinf * Aref_half), Cd_v=Fv[0] / (qinf * Aref_half),
               Cl=(Fp[2] + Fv[2]) / (qinf * Aref_half), Cp_min=(pf / qinf).min(),
               yplus_mean=yplus.mean(), yplus_min=yplus.min(), yplus_max=yplus.max(),
               wetted_half=magS.sum())
    return res, dict(Cf=Cf, Sf=Sf, Cp=pf / qinf, tau=tau / qinf)

if __name__ == '__main__':
    case, time, Uinf, nu = sys.argv[1], sys.argv[2], float(sys.argv[3]), float(sys.argv[4])
    r, surf = run(case, time, Uinf, nu)
    print(' '.join('%s %.5g' % kv for kv in r.items()))
    np.savez(os.path.join(case, 'surf_%s.npz' % time), **surf)

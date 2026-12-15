"""Make the seam CFD cases from cfd/case-template: same mesh controls for all three surfaces, plus
distance refinement around every seam of both designs (so the only difference is the grooves)."""
import os, shutil, sys, re
HERE = os.path.dirname(os.path.abspath(__file__))
TPL = os.path.join(HERE, '..', 'case-template')
COND = {'A150': dict(UINF=84.9, NU=1.712e-5, KINF=0.01081, WINF=126),
        'B225': dict(UINF=150.1, NU=2.278e-5, KINF=0.0338, WINF=297)}
GEOM = ('smooth', 'clamshell', 'foreaft')
def make(geom, cond, root):
    case = os.path.join(root, '%s__%s' % (geom, cond))
    if os.path.isdir(os.path.join(case, 'constant', 'polyMesh')) and '--force' not in sys.argv:
        print('exists, skipped', case); return case
    if os.path.isdir(case): shutil.rmtree(case)
    shutil.copytree(TPL, case)
    for d, _, fs in os.walk(case):
        for f in fs:
            p = os.path.join(d, f); s = open(p).read()
            for k, v in COND[cond].items():
                s = re.sub(r'\b%s\b' % k, repr(v), s)
            open(p, 'w').write(s)
    os.makedirs(os.path.join(case, 'constant', 'triSurface'), exist_ok=True)
    shutil.copy(os.path.join(HERE, 'fairing_%s.stl' % geom), os.path.join(case, 'constant', 'triSurface', 'fairing.stl'))
    shutil.copy(os.path.join(HERE, 'seams_marker.stl'), os.path.join(case, 'constant', 'triSurface', 'seams.stl'))
    sh = os.path.join(case, 'system', 'snappyHexMeshDict'); s = open(sh).read()
    s = s.replace("  near { type searchableBox;", "  seams.stl { type triSurfaceMesh; name seams; }\n  near { type searchableBox;")
    s = s.replace("    near { mode inside; levels ((1e15 4)); }",
                  "    seams { mode distance; levels ((0.0015 8) (0.004 7)); }\n    near { mode inside; levels ((1e15 4)); }")
    s = s.replace("maxLocalCells 3000000; maxGlobalCells 6000000;", "maxLocalCells 4000000; maxGlobalCells 8000000;")
    open(sh, 'w').write(s)
    cd = os.path.join(case, 'system', 'controlDict'); s = open(cd).read()
    s = s.replace('endTime 2500;', 'endTime 1500;')
    open(cd, 'w').write(s)
    open(os.path.join(case, 'cond_U'), 'w').write('%r\n' % COND[cond]['UINF'])
    open(os.path.join(case, 'cond_NU'), 'w').write('%r\n' % COND[cond]['NU'])
    print('made', case)
    return case
if __name__ == '__main__':
    conds = [a for a in sys.argv[1:] if a in COND] or ['A150']
    root = os.path.join(HERE, 'cases')
    for c in conds:
        for g in GEOM:
            make(g, c, root)

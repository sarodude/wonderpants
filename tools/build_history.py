"""Build the wonderpants history: one commit per iteration, dated, tagged."""
import os, shutil, subprocess, sys
sys.path.insert(0, '/home/claude/histtools')
from extract import split

R = '/home/claude/wonderpants'
U = '/mnt/user-data/uploads/BedePants'
B = '/home/claude/bede'
F = '/home/claude/fd'
C = '/home/claude/cfd'
H = '/home/claude/histtools'
ENV = dict(os.environ, GIT_AUTHOR_NAME='Claude', GIT_AUTHOR_EMAIL='noreply@anthropic.com',
           GIT_COMMITTER_NAME='Claude', GIT_COMMITTER_EMAIL='noreply@anthropic.com')


def git(*a, date=None):
    env = dict(ENV)
    if date:
        env['GIT_AUTHOR_DATE'] = env['GIT_COMMITTER_DATE'] = date
    subprocess.run(['git', '-C', R] + list(a), check=True, env=env)


def put(src, dst):
    d = os.path.join(R, dst)
    os.makedirs(os.path.dirname(d), exist_ok=True)
    shutil.copy2(src, d)


def write(dst, text):
    d = os.path.join(R, dst)
    os.makedirs(os.path.dirname(d), exist_ok=True)
    open(d, 'w').write(text)


def macro(src, folder, name, libname):
    """commit a generated macro plus the exact library and head it was built from"""
    put(src, f'{folder}/{name}')
    head, lib = split(src)
    write(f'{folder}/src/{libname}', lib)
    write(f'{folder}/src/macro_head.py', head)


def commit(date, msg, tag=None):
    git('add', '-A')
    git('commit', '-q', '-m', msg, date=date)
    if tag:
        git('tag', '-a', tag, '-m', msg.split('\n')[0], date=date)


D = lambda s: s + ' -0800'

# .gitignore first, so it is in every commit
write('.gitignore', '*.FCStd\n*.FCStd1\n__pycache__/\n*.pyc\ncfd/**/processor*/\ncfd/**/polyMesh/\n')

# 1. bede-v1
put(f'{U}/v1/Bede_wheel_pants.FCMacro', 'bede-patent/Bede_wheel_pants.FCMacro')
put(f'{U}/v1/bede_wheel_pants_doors.gif', 'bede-patent/media/bede_wheel_pants_doors.gif')
put(f'{U}/v1/Bede_wheel_pants_closed.step', 'bede-patent/media/Bede_wheel_pants_closed.step')
commit(D('2026-12-07T17:35:00'), 'bede-patent: first model of US 3,750,986\n\n'
       'FreeCAD macro with the geometry baked in, a door animation slider and Play.\n'
       'Assumed 14 x 5 in tire (5.00-5 class); left/right as in the patent\'s Fig. 2.\n'
       'Closed-state STEP export and an animation GIF.', 'bede-v1')

# 2. bede-v2
put(f'{U}/v2/Bede_wheel_pants.FCMacro', 'bede-patent/Bede_wheel_pants.FCMacro')
put(f'{U}/v2/bede_wheel_pants_doors.gif', 'bede-patent/media/bede_wheel_pants_doors.gif')
put(f'{U}/v2/Bede_wheel_pants_closed.step', 'bede-patent/media/Bede_wheel_pants_closed.step')
for f in ('geom.py', 'macro_template.py', 'make_macro.py', 'render.py', 'check.py', 'check2.py',
          'sweep.py', 'export.py', 'colors.py', 'verify_macro.py'):
    put(f'{B}/{f}', f'bede-patent/src/{f}')
commit(D('2026-12-08T07:16:00'), 'bede-patent: bigger doors and a rear-bulkhead mechanism\n\n'
       'Door seam moved up, cut along a plane through the hinge line so the door does not\n'
       'jam into the fixed shell as it starts to swing. A fore-aft mirrored mechanism on the\n'
       'rear bulkhead, on the same cable, supports the rear of each door.\n'
       'Generator scripts added under src/.', 'bede-v2')

# 3-5. parametric
P = 'bede-patent/Bede_wheel_pants_parametric.FCMacro'
put(f'{U}/v3/Bede_wheel_pants_parametric.bad1.FCMacro', P)
h, l = split(f'{U}/v3/Bede_wheel_pants_parametric.bad1.FCMacro')
write('bede-patent/src/parametric/bede_pants_lib.py', l)
write('bede-patent/src/parametric/macro_head.py', h)
commit(D('2026-12-08T08:44:00'), 'bede-patent: parametric macro (broken: produces nothing)\n\n'
       'FeaturePython objects bound to a Params spreadsheet. The macro built nothing: the\n'
       'spreadsheet alias "t" clashes with FreeCAD\'s unit t (tonne).')
put(f'{U}/v3/Bede_wheel_pants_parametric.bad2.FCMacro', P)
h, l = split(f'{U}/v3/Bede_wheel_pants_parametric.bad2.FCMacro')
write('bede-patent/src/parametric/bede_pants_lib.py', l)
write('bede-patent/src/parametric/macro_head.py', h)
commit(D('2026-12-08T08:50:00'), 'bede-patent: rename clashing aliases (doors still do not animate)\n\n'
       't -> shell_t, Ls -> shaft_lever_len; traceback pop-up on errors.\n'
       'Still broken: FreeCAD overwrites shape locations on recompute, so the doors and\n'
       'their arms did not move with the slider.')
put(f'{U}/v3/Bede_wheel_pants_parametric.FCMacro', P)
h, l = split(f'{U}/v3/Bede_wheel_pants_parametric.FCMacro')
write('bede-patent/src/parametric/bede_pants_lib.py', l)
write('bede-patent/src/parametric/macro_head.py', h)
for f in ('test_lib.py', 'pairtime.py'):
    put(f'{B}/param/{f}', f'bede-patent/src/parametric/{f}')
commit(D('2026-12-08T09:03:00'), 'bede-patent: motion through Placement; parametric model works\n\n'
       'Each moving object is driven through its Placement, which survives recompute.',
       'bede-v3')

# 6-8. Bede doors on the user's fairing
FD = 'fairing-bede-doors'
macro(f'{U}/PressureRecovery_v01/Fairing_with_Bede_doors.bad1.FCMacro', FD,
      'Fairing_with_Bede_doors.FCMacro', 'fairing_doors_lib.py')
for f in ('sections_core.py', 'sections_scaled.json', 'finder.py', 'render_fd.py'):
    put(f'{F}/{f}', f'{FD}/src/{f}')
commit(D('2026-12-08T10:56:00'), f'{FD}: Bede doors on the scaled mold fairing (doors missing)\n\n'
       'Fairing rebuilt from the 19 half-sections of the scaled set, mirrored about the split\n'
       'plane (mold Y = 39.85 mm) and lofted. Stepped bevel on the inside of the door edges\n'
       '(seam_relief_deg) after the edges rubbed at 0.5-3 deg.\n'
       'Broken: in FreeCAD everything showed except the doors; the loft\'s spline seam lay on\n'
       'the cut plane and the door cut failed.')
macro(f'{U}/PressureRecovery_v01/Fairing_with_Bede_doors.FCMacro', FD,
      'Fairing_with_Bede_doors.FCMacro', 'fairing_doors_lib.py')
put(f'{U}/PressureRecovery_v01/fairing_bede_doors.gif', f'{FD}/media/fairing_bede_doors.gif')
commit(D('2026-12-08T11:06:00'), f'{FD}: move spline seams onto the side wall\n\n'
       'Loft seams start on the side wall, away from every cut; a failed cut now raises an\n'
       'error. Seam angle vs. opening: 50 -> 33.5 deg, 60 -> 54, 67 -> 45, 74 jams.', 'pr-v01')
macro(f'{U}/PressureRecovery_v02/Fairing_with_Bede_doors_1.FCMacro', FD,
      'Fairing_with_Bede_doors.FCMacro', 'fairing_doors_lib.py')
put(f'{U}/PressureRecovery_v02/fairing_bede_doors.gif', f'{FD}/media/fairing_bede_doors.gif')
commit(D('2026-12-08T12:13:00'), f'{FD}: resize the fairing to the tire\n\n'
       'fit_to_tire: 0.75 in above the tire and 0.25 in below. Scale 0.94 of the scaled set,\n'
       'about 42.7 x 10.75 x 15.2 in; axle 0.25 in below the split line.\n'
       'Default seam 66 deg opens 45 deg, 1.65 in above the ground.')

# 9. hinged clamshell
CS = 'fairing-clamshell'
macro(f'{U}/PressureRecovery_v02/Fairing_clamshell.FCMacro', CS, 'Fairing_clamshell.FCMacro', 'clamshell_lib.py')
for f in ('render_cs.py', 'cschk.py', 'csfinder.py', 'csfull.py'):
    put(f'{F}/{f}', f'{CS}/src/{f}')
put(f'{U}/PressureRecovery_v02/clamshell_concept_32deg.png', f'{CS}/media/clamshell_concept_32deg.png')
commit(D('2026-12-08T12:36:00'), f'{CS}: hinged clamshell, whole lower half\n\n'
       'Only streamwise seams (split line and keel). Limited to about 31 deg by the straight\n'
       'side walls, and the gear leg blocks the inboard shell at about 19 deg: not enough\n'
       'ground clearance.', 'pr-v02')

# 10. parallel links
PL = 'fairing-parallel'
macro(f'{U}/PressureRecovery_v03/Fairing_parallel_clamshell.FCMacro', PL,
      'Fairing_parallel_clamshell.FCMacro', 'parallel_clamshell_lib.py')
for f in ('pl_model.py', 'pl_names.py', 'pl_parts.py', 'plchk.py', 'render_pl.py'):
    put(f'{F}/{f}', f'{PL}/src/{f}')
put(f'{U}/PressureRecovery_v03/parallel_clamshell.gif', f'{PL}/media/parallel_clamshell.gif')
put(f'{F}/parallel_link_concept.png', f'{PL}/media/parallel_link_concept.png')
commit(D('2026-12-08T16:08:00'), f'{PL}: parallel-link clamshell with a yoke drive\n\n'
       'Each shell hangs on two parallel links at the front bulkhead, rear bulkhead and a tail\n'
       'station; the shells move out and up without tilting. Links 3.25 in, 12 deg inboard\n'
       'preset so the shells clear the nose and tail. Yoke and pushrods, no lock.\n'
       'Ground clearance 1 in at 68 deg of link swing; full open at 102 deg.', 'pr-v03')

# 11-12. locks
LK = 'fairing-locks'
macro(f'{U}/PressureRecovery_v04/Fairing_parallel_clamshell_locks.FCMacro', LK,
      'Fairing_parallel_clamshell_locks.FCMacro', 'parallel_lock_lib.py')
put(f'{F}/lkchk.py', f'{LK}/src/lkchk.py')
put(f'{U}/PressureRecovery_v04/clamshell_locks.gif', f'{LK}/media/clamshell_locks.gif')
commit(D('2026-12-09T16:07:00'), f'{LK}: over-centre locks at both ends (rack too short)\n\n'
       'Crank-rocker drive: a crank on each pinion drives a rocker arm on the front outer link\n'
       'through a coupler; dead centres at closed and open, 3 deg of over-centre onto stops.\n'
       'A rack between counter-rotating pinions drives both sides from one push-pull cable.\n'
       'Broken: the rack was too short and slid out of mesh.', 'pr-v04')
macro(f'{U}/PressureRecovery_v05/Fairing_parallel_clamshell_locks.FCMacro', LK,
      'Fairing_parallel_clamshell_locks.FCMacro', 'parallel_lock_lib.py')
put(f'{F}/closeup.py', f'{LK}/src/closeup.py')
put(f'{U}/PressureRecovery_v05/clamshell_locks.gif', f'{LK}/media/clamshell_locks.gif')
put(f'{U}/PressureRecovery_v05/rack_mesh_closeup.png', f'{LK}/media/rack_mesh_closeup.png')
commit(D('2026-12-09T16:45:00'), f'{LK}: lengthen the rack to stay in mesh\n\n'
       'Rack = travel + 2 x 0.4 in engagement; guide rod, support tongue, standoffs and cable\n'
       'moved to suit. Rack travel 2.13 in.', 'pr-v05')

# 13. regenerated Dec 9 evening version
head = open(f'{F}/macro_head_lock.py').read()
i = head.index('# REAL PARTS:')
j = head.index('pulls the shells CLOSED.') + len('pulls the shells CLOSED.\n')
head = head[:i] + head[j:]
for a, b in (('about 210 = locked open', 'about 221 = locked open'),
             ('; pivots on 1/8 in round numbers.', '.'), ('0.06 in apart', '0.04 in apart')):
    assert a in head, a
    head = head.replace(a, b)
lib = open(f'{F}/parallel_lock_lib_v2.py').read()
write(f'{LK}/src/parallel_lock_lib.py', lib)
write(f'{LK}/src/macro_head.py', head)
write(f'{LK}/Fairing_parallel_clamshell_locks.FCMacro', head.replace('__LIB_SOURCE__', repr(lib)))
for f in ('fullchk.py', 'scan_nose.py', 'ttune.py'):
    put(f'{F}/{f}', f'{LK}/src/{f}')
os.remove(f'{R}/{LK}/media/clamshell_locks.gif')
commit(D('2026-12-09T18:30:00'), f'{LK}: [regenerated] left/right fix, 10 deg over-centre, rear drive, 18 deg preset\n\n'
       'Part names follow the aircraft (world transform is now a 180 deg turn, not a mirror);\n'
       'this is the right main-gear pant. Over-centre 10 deg with dead centres just past\n'
       'closed and open; keel and split gaps. Identical drive and lock at the rear bulkhead.\n'
       'A fine sweep found the shells rubbing the upper half at the nose at 26-35 deg of link\n'
       'swing; link preset 12 -> 18 deg clears it.\n\n'
       'Regenerated: the delivered macro was not kept. Library saved just before the next\n'
       'change; header text as of that evening. Its GIF was overwritten, so none here.', 'pr-v06')

# 14. CFD
T = 'cfd/case-template'
for f in ('blockMeshDict', 'snappyHexMeshDict', 'decomposeParDict', 'fvSchemes', 'fvSolution', 'controlDict'):
    put(f'{C}/caseA/system/{f}', f'{T}/system/{f}')
for f in ('U', 'p', 'k', 'omega', 'nut'):
    put(f'{C}/base/0/{f}', f'{T}/0/{f}')
for f in ('transportProperties', 'turbulenceProperties'):
    put(f'{C}/base/constant/{f}', f'{T}/constant/{f}')
put(f'{C}/fairing.stl', 'cfd/fairing.stl')
put(f'{C}/ofpost.py', 'cfd/scripts/ofpost.py')
v = open(f'{C}/vent.py').read().replace("'Cp_i %+.2f out %+4.0f up %+4.0f'", "'Cp_i %+.2f out %+4.0f down %+4.0f'")
write('cfd/scripts/vent.py', v)
put(f'{C}/fairing_Cp_225KIAS.png', 'cfd/fairing_Cp_225KIAS.png')
put(f'{H}/docs/cfd.md', 'docs/cfd.md')
commit(D('2026-12-10T11:50:00'), 'cfd: closed-fairing OpenFOAM runs and the vent model\n\n'
       'simpleFoam, k-omega SST, half model, 0.6 M cells. Cd 0.038-0.040 on frontal area:\n'
       '3.2 lbf per pant at 150 KIAS, 6.8 lbf at 225 KIAS. Coarse-mesh check 0.0427.\n'
       'vent.py: inside pressure from seam leaks and vents, and the resulting shell loads.\n'
       'Case template, STL, post-processing script and surface-pressure plot.')

# 15. real parts
macro(f'{F}/Fairing_parallel_clamshell_locks.FCMacro', LK,
      'Fairing_parallel_clamshell_locks.FCMacro', 'parallel_lock_lib.py')
for f in ('loads.py', 'render_lk.py', 'shscan.py', 'wmchk.py'):
    put(f'{F}/{f}', f'{LK}/src/{f}')
put(f'{F}/clamshell_locks.gif', f'{LK}/media/clamshell_locks.gif')
put(f'{H}/docs/loads-and-sizing.md', 'docs/loads-and-sizing.md')
put(f'{H}/docs/parts-list.csv', 'docs/parts-list.csv')
commit(D('2026-12-10T13:28:00'), f'{LK}: real parts, vents and worst-case sizing\n\n'
       'Vents (2 sq in per pant at the suction peak) keep the inside at low pressure so the\n'
       'shells are pulled closed in flight. McMaster pinions (20 pitch, 24 teeth), racks back\n'
       'to back, 1/2 in crank shafts in two bushings, 5/16 in shoulder-screw pivots, 1/4 in\n'
       'G-10 plates; dimensions on round numbers. Inner pivot lowered for link clearance;\n'
       'rear bulkhead and tail station moved to fit the deeper drive stack.\n'
       'Loads for 250 KIAS closed / 120 KIAS open; see docs/loads-and-sizing.md.', 'pr-v07')

# 16. docs
put(f'{H}/README.md', 'README.md')
put(f'{H}/docs/design-log.md', 'docs/design-log.md')
put(f'{H}/build_history.py', 'tools/build_history.py')
put(f'{H}/extract.py', 'tools/extract_macro_lib.py')
commit(D('2026-12-11T08:00:00'), 'docs: README and design log\n\n'
       'Design log covering every iteration. tools/ holds the scripts that assembled this\n'
       'history from the downloaded macros and the working files.')
print('done')

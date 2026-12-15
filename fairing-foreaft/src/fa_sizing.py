"""Sizing of the fore/aft hardware at ultimate (1.5 x the flat-plate limit loads of fa_loads.py).
Material properties are typical handbook-type values, NOT verified allowables: check against the
supplier's data sheet before relying on any margin here."""
import math, re
ULT = 1.5
E_G10 = 2.4e6          # psi, flexural modulus (typical; data sheets vary ~2.4-2.8 Msi)
txt = open('fa_loads.txt').read()
def worst(sec, key):
    blk = txt.split(sec + ':')[1].split('\n\n')[0]
    return float(re.search(r'worst %s\s+(\d+)' % key, blk).group(1))
lines = []
def out(s=''): print(s); lines.append(s)
out('Ultimate = %.1f x limit; limit = flat plate (Cd 2.0) on the open nose/tail at 120 KIAS, +-0.5 of it vertical.' % ULT)
for sec in ('Nose', 'Tail'):
    f2 = worst(sec, 'link 2 axial') * ULT; R1 = worst(sec, 'link 1 pin load') * ULT
    fc = worst(sec, 'coupler') * ULT; T = worst(sec, 'crank torque') * ULT
    out('\n%s (per side, ultimate): link axial %.0f lbf, link 1 pin %.0f lbf, coupler %.0f lbf, crank %.0f in-lbf' % (sec, f2, R1, fc, T))
    P = max(f2, R1)
    # link: two 1/8 x 3/4 G-10 plates at 0.375 in centres on a bonded full-length 1/4 in core strip (0.8 in short of each end)
    w, t, s, L = 0.75, 0.125, 0.375, 7.0
    A = 2 * w * t
    I_full = 2 * (w * t ** 3 / 12 + w * t * (s / 2) ** 2)
    I_one = w * t ** 3 / 12
    Pcr_full = math.pi ** 2 * E_G10 * I_full / L ** 2
    Pcr_end = 2 * math.pi ** 2 * E_G10 * I_one / (2 * 0.8) ** 2     # plates alone over the 0.8 in ends (fixed-pinned ~ conservative)
    out('  link pair on its core: %.1f ksi axial; buckling (out of plane) %.0f lbf as one section -> margin %.1f; plate ends alone %.0f lbf' %
        (P / A / 1e3, Pcr_full, Pcr_full / P - 1, Pcr_end))
    out('    (with only a mid-length spacer the plates would buckle on their own at about %.0f lbf: not enough)' % (2 * math.pi ** 2 * E_G10 * I_one / (L / 2) ** 2))
    d = 0.3125
    out('  5/16 in pins: link plate bearing %.1f ksi (1/8 in, each plate half the load); ear bearing %.1f ksi (3/16 in); pin double shear %.1f ksi' %
        (P / 2 / (d * t) / 1e3, P / (d * 0.1875) / 1e3, P / (2 * math.pi * d ** 2 / 4) / 1e3))
    # upper pins: side plate + outer strap support both ends; link plates at 0.11 and 0.49 in from the side plate,
    # strap 0.60 in out: simply supported span 0.66 in
    a1, a2, Ls = 0.11 + 0.0625, 0.49 + 0.0625, 0.72
    Rb = (P / 2 * a1 + P / 2 * a2) / Ls; M = max(P / 2 * a1 * (Ls - a1) / Ls + P / 2 * a1 * (Ls - a2) / Ls, 0)
    M_cant = P / 2 * a1 + P / 2 * a2
    Z = math.pi * d ** 3 / 32
    out('  upper pins: bending %.0f ksi with the outer strap (%.0f ksi cantilevered from the side plate without it)' % (M / Z / 1e3, M_cant / Z / 1e3))
    # coupler: 1/4 x 1/2 G-10, length ~3.4
    wc, tc, Lc = 0.5, 0.25, 3.41
    out('  coupler 1/4 x 1/2 G-10: %.1f ksi; buckling (weak axis, pinned) %.0f lbf; bearing %.1f ksi' %
        (fc / (wc * tc) / 1e3, math.pi ** 2 * E_G10 * wc * tc ** 3 / 12 / Lc ** 2, fc / (d * tc) / 1e3))
out('\nCrank per side carries nose + tail: up to about %.0f in-lbf ultimate if both peak together (they do not quite).' %
    ((worst('Nose', 'crank torque') + worst('Tail', 'crank torque')) * ULT))
out('1/2 in crank shaft in torsion at that torque: %.0f ksi.' % (((worst('Nose', 'crank torque') + worst('Tail', 'crank torque')) * ULT) * 16 / (math.pi * 0.5 ** 3) / 1e3))
# nose opening spring (fail open): drag resists opening, weight resists past a = 0
q70 = 0.5 * 0.002377 * (70 * 1.6878) ** 2 / 144
A_n = 126.0; W_nose = 3.0
out('\nNose open spring (fail open), at 70 KIAS, Cd 1.0 on %d in2, nose about %.0f lb (ASSUMED):' % (A_n, W_nose))
for a in (-25, 0, 30, 60, 84):
    ar = math.radians(a)
    Tq = (q70 * A_n * 1.0 * 7 * math.cos(ar) + W_nose * 7 * math.sin(ar)) / 2
    out('  link at %4d deg: %4.0f in-lbf per side to keep it moving open' % (a, Tq))
open('fa_sizing.txt', 'w').write('\n'.join(lines) + '\n')

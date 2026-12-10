# CFD of the closed fairing (2026-12-10)

## Setup

- OpenFOAM v1912 (Debian package), steady incompressible `simpleFoam`, k-ω SST with wall
  functions (mean y+ about 50–65).
- Closed outer skin only (`cfd/fairing.stl`, metres, flow along +X, nose at X = −0.41). No gear
  leg, no seams or gaps, no aircraft around it. Zero angle of attack and sideslip. Fully
  turbulent.
- Half model with a symmetry plane (the fairing is left/right symmetric to about 0.5 mm).
- Domain X −3 to +6 m, Y 0 to 2.5 m, Z ±2.5 m. Background cells 0.16 m; surface level 5
  (about 5 mm); a refinement box around the body and the wake; 6 prism layers from 0.5 mm
  (full coverage). About 0.6 M cells.
- The case template is in `cfd/case-template/`; placeholders `UINF`, `NU`, `KINF`, `WINF` are
  filled per case (values below).
- Function objects crash in this OpenFOAM build (an `IOstream` sha1 error), so forces are
  integrated from the written fields by `cfd/scripts/ofpost.py` (pressure plus wall-function
  shear from the near-wall cells).

## Conditions

At a given indicated airspeed the dynamic pressure barely changes between 6,500 and 17,500 ft,
so drag in pounds depends almost entirely on KIAS. Altitude changes Mach and Reynolds number.

| Case | TAS | Mach | U (m/s) | ν (m²/s) | k | ω | Re on 1.085 m |
|---|---|---|---|---|---|---|---|
| A: 150 KIAS, 6,500 ft | 165 kt | 0.25 | 84.9 | 1.712e-5 | 0.01081 | 126 | 5.4 M |
| B: 225 KIAS, 17,500 ft | 292 kt | 0.47 | 150.1 | 2.278e-5 | 0.0338 | 297 | 7.2 M |

## Results

| | Cd (frontal 1.07 ft², 0.0996 m²) | Friction share | Drag per pant |
|---|---|---|---|
| A | 0.0395 | 74% | 3.2 lbf |
| B | 0.0380 | 74% | 6.8 lbf |

- Drag area about 0.041–0.042 ft² per pant.
- Both runs met the residual targets in about 350 iterations; Cd at iteration 250 and at the end
  agreed to the third digit.
- **Mesh check:** a coarser mesh (0.16 M cells, surface level 4) gave Cd 0.0427, nearly all of
  the difference in pressure drag. Best estimate 0.038–0.040, about ±5% from the mesh alone.
- Lift essentially zero.
- Lowest Cp about −0.46 incompressible (−0.54 corrected to M 0.47); critical Mach about 0.71.
  Compressibility is not a concern up to 250 KIAS.
- Flow stays attached to the tail (Cp about +0.15 there).
- Surface pressure at 225 KIAS: `cfd/fairing_Cp_225KIAS.png`.

## What it doesn't tell you

- Drag from seams, gaps and vents; the gear leg and its junction (likely a fair share);
  installation effects of the wing and fuselage; any laminar run on the nose (would lower the
  friction).
- Open-configuration loads. Steady CFD of the open, blunt shape would give average loads only,
  not buffet.

## Reproducing

```
# per case: copy the template, fill the placeholders, then
blockMesh
decomposePar -force             # system/decomposeParDict: hierarchical (1 1 2)
mpirun -np 2 snappyHexMesh -parallel -overwrite
reconstructParMesh -constant
mpirun -np 2 simpleFoam -parallel
reconstructPar -latestTime
python3 cfd/scripts/ofpost.py <case> <time> <U> <nu>
```
The Debian OpenFOAM package needs `WM_PROJECT_DIR=/usr/share/openfoam` and
`FOAM_ETC=/usr/share/openfoam/etc` set. `ofpost.py` reads a binary mesh: if the mesh was
written in ASCII, run `foamFormatConvert -constant` with `writeFormat binary` first.

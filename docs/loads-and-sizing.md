# Loads and sizing (as of `pr-v08`)

## Design speeds

- Never above **250 KIAS** with the pants closed.
- Opened, closed, or flown open only below **120 KIAS**.
- Actuation (manual lever or electric) not decided yet.

Dynamic pressure at a given indicated airspeed barely changes with altitude, so loads are worked
from KIAS: 250 KIAS ≈ 10.1 kPa (211 psf), 120 KIAS ≈ 2.3 kPa (48.7 psf).

## Vents and the pressure inside the pant

The closed-shell air load depends almost entirely on the pressure inside the fairing.
`cfd/scripts/vent.py` treats the seams and vents as orifices, using the outside pressures along
the split line and keel from the CFD, and solves for the inside pressure.

Right-shell load per pant at 250 KIAS (lbf; negative outboard = inboard, negative down = up):

| Vent area per pant | Seams open (split 0.012, keel 0.040 in) | Keel sealed | Seals leaking 0.003 in |
|---|---|---|---|
| 0 | Cp −0.09: out 24, down 18 | Cp −0.12: out 15, down 12 | Cp −0.10: out 20, down 15 |
| 1 sq in | Cp −0.20: out −13, down −6 | Cp −0.31: out −51, down −30 | Cp −0.38: out −77, down −47 |
| **2 sq in (chosen)** | Cp −0.27: out −37, down −21 | **Cp −0.37: out −71, down −44** | Cp −0.41: out −86, down −53 |
| 4 sq in | Cp −0.34: out −62, down −37 | Cp −0.40: out −83, down −51 | Cp −0.42: out −89, down −55 |

The outside pressure reaches Cp +0.77 on the split line and +0.84 on the keel near the nose, so
those seams are the ones to seal.

For reference, at fixed inside pressures:

| Inside Cp | Outboard | Vertical |
|---|---|---|
| −0.42 (fully vented) | about −90 (inboard) | about 55 up |
| 0 | about 55 | about 38 down |
| +1.0 (nose leak, vents blocked) | 401 | 262 down |

Outboard and down is the opening direction. With the vents working the load is closing, and it
goes into the keel strip and the split-line joint, which must be built as bearing surfaces.

## Load cases (limit, per shell; ultimate = 1.5 × limit)

| Case | Load | Goes into |
|---|---|---|
| C1 closed, 250 KIAS, vented | 90 in, 55 up | keel strip, split joint |
| C2 closed, 250 KIAS, vents blocked + nose leak (designed out, not sized) | 401 out, 262 down | the lock (crank on its stop) |
| O1 open, 120 KIAS, flat plate | ±144 lateral (Cn 1.2 on 2.46 ft²), ±64 vertical, 42 aft (Cd 1.4 on 0.62 ft²) | links, lock, pins |
| O2 open, landing, 15 g | ±32 vertical (shell about 2.1 lb), ±10.5 fore-aft and lateral (5 g) | links, pins |

Assumptions: any one link station carries 60% of a shell's in-plane load; either drive carries
75% of the drive torque. Shell weight is for a 2.8 mm PETG print; a glass shell is similar.

## Design rules (2026-12-11)

- **Fail open.** The open side of the drive (open cable, its casing, the return pulley, and the
  holding feature at the actuator, or a pawl at the drum) holds a closing gust mid-travel. Any
  overload release goes on the close side.
- **C2 is designed out:** several vent slots that can't all block, and an inspected seal at the
  nose. It is no longer a sizing case.

## Mechanism stresses at ultimate (`fairing-locks/src/sizing.py`)

Cases: O1 = open and locked, flat plate at 120 KIAS. G = closing gust held mid-travel (worst
position, crank 105°). A = realistic actuation (limit). Each link station takes 60% of a shell's
load; each drive takes 75% of the drive torque.

| Part | Case | Load | Stress | Against |
|---|---|---|---|---|
| Coupler 1/8 × 3/4 G-10 | G | 475 lbf | 8.7 ksi net, 12.2 ksi bearing | 35–50 ksi tensile; bearing not verified |
| Pin 5/16 shoulder screw | G | 475 lbf | 6.2 ksi single shear | 140 ksi tensile screw |
| Rocker arm 1/4 × 7/8 G-10 | G | 573 lb·in | 18.0 ksi root bending | flexural not verified |
| Outer link pair 2 × 1/8 × 13/16 | G | 573 lb·in | 20.8 ksi root bending | flexural not verified |
| Crank 1/4 × 7/8 G-10 | G | 465 lb·in | 14.6 ksi root bending | flexural not verified |
| Crank shaft 1/2 in | G | 475 lbf at 0.62 in, 465 lb·in | 40.8 ksi von Mises | C25 steel; yield not verified |
| Crank stop screw | O1 | 144 lbf | — | crank on its stop; bands and cables unloaded |
| Link pair, axial | O1 | 130 lbf | 1.7 ksi bearing per plate | — |
| Link pair, fore-aft sway | O1 + 5 g | 24 lbf per link | 1.2 ksi | the pair acts as a box section |
| Band, per drum, if the cable holds | G | 775 lbf | — | belt or cable rating |
| Open cable, per drive, if it holds | G | 1,549 lbf | — | cable rating |
| Anti-close pawl at the drum, if one holds | G | 664 lbf | — | keeps bands and cables unloaded |
| Drive cable, realistic actuation | A | 113 lbf per drive | — | actuation force |

**Open decision:** hold the gust with the open cable (1/8 in class cable and a strong return
pulley and actuator), or with a pawl at each drum that blocks closing until the close cable lifts
it, so the cables only ever see actuation loads.

## Materials

- Plates: 1/8 in G-10 for link pairs and couplers, 3/16 in for brackets, ears and ribs, 1/4 in
  for rocker arms, cranks, bearing and support plates (or the user's own flat glass layup). These
  parts are limited by pin bearing and strength, not stiffness, so glass is the right choice.
- Carbon, if anywhere, belongs in the shells, where bending stiffness over large panels keeps
  the seams flush under the vent and air loads.
- The rocker arm and its link should become one stiff part; a forged or hybrid part suits it.

## Open items

- Pawl or cable for holding the gust; belt or cable ratings; return pulley size.
- G-10 bearing and flexural allowables; crank shaft yield.
- Face-mount collar part number; drum design and band clamps.
- Real gear leg geometry; cable routing; tying front and rear drives together.
- Actuator choice and the close-side overload release.
- Nesting the plates (G-10 counts are estimates).
- Open-configuration CFD.

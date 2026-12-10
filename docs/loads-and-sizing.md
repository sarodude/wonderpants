# Loads and sizing (as of `pr-v07`)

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
| C2 closed, 250 KIAS, vents blocked + nose leak | 401 out, 262 down | the lock (crank on its stop) |
| O1 open, 120 KIAS, flat plate | ±144 lateral (Cn 1.2 on 2.46 ft²), ±64 vertical, 42 aft (Cd 1.4 on 0.62 ft²) | links, lock, pins |
| O2 open, landing, 15 g | ±32 vertical (shell about 2.1 lb), ±10.5 fore-aft and lateral (5 g) | links, pins |

Assumptions: any one link station carries 60% of a shell's in-plane load; either drive carries
75% of the drive torque. Shell weight is for a 2.8 mm PETG print; a glass shell is similar.

## Mechanism forces (`fairing-locks/src/loads.py`)

| | Limit |
|---|---|
| Coupler, C2 | 1,114 lbf |
| Coupler, O1 | 282 lbf |
| Crank stop, C2 | about 100 lbf |
| Rack force per drive, realistic actuation (120 KIAS, 10° sideslip, 12 lbf side, weight + 10 lbf) | about 113 lbf |
| Rack force per drive, flat-plate gust mid-travel | about 1,000 lbf |

The cable chosen is rated 130 lb push, so actuation margin is thin. No cable can hold the
mid-travel gust case: the actuator end needs an override or slip so a gust drives the shells to
an end stop rather than stripping the gears.

Each over-centre lock holds in one direction: closed, against opening loads; open, against
closing loads. A load the other way moves the crank toward dead centre (0.41° of link swing
closed, 2.5° open), where the toggle itself stops it. The ball-plunger detents return the crank
to its stop.

## Checks at ultimate (C2 included)

| Item | Stress | Against |
|---|---|---|
| 5/16 in alloy shoulder screw, single shear | about 22 ksi | 140 ksi tensile screw; large margin |
| G-10 coupler 1/4 × 3/4 in, net section | about 21 ksi | 35–50 ksi tensile (McMaster listing) |
| Bronze bushing, projected area | about 14 ksi | **not verified** |
| G-10 bearing at the bushing OD | about 15 ksi | **not verified** |
| Crank shaft 1/2 in, bending (pin overhangs the bushing by about 0.75 in) | **about 100 ksi** | fails; O1 alone gives about 26 ksi |
| Pinion tooth (Lewis), realistic actuation | about 7 ksi | steel; fine |

The crank shaft in C2 is the weak point. Options: make C2 impossible (vents that can't all
block, a reliable nose seal), or rework the crank into a fork around the coupler so the pin is
in double shear and the overhang goes away.

## Materials

- Plates (links, rocker arms, cranks, couplers, brackets, bearing and support plates, rack
  spacers, ribs): 1/4 in glass/epoxy (G-10, or the user's own flat layup). These parts are
  limited by pin bearing and strength, not stiffness, so glass is the right choice.
- Carbon, if anywhere, belongs in the shells, where bending stiffness over large panels keeps
  the seams flush under the vent and air loads.
- The rocker arm and its link should become one stiff part; a forged or hybrid part suits it.

## Open items

- Crank-shaft margin in C2.
- Bronze and G-10 bearing allowables.
- Face-mount collar part number.
- Real gear leg geometry; tire size if it changes.
- Actuator choice and its override.
- Nesting the plates (the G-10 sheet count is an estimate).
- Open-configuration CFD.

# fairing-foreaft: nose and tail open fore and aft (concept study)

A parallel study to `fairing-locks/`. Nothing in `fairing-locks/`, `demo/` or the real library was
changed; this folder imports `fairing-locks/src/parallel_lock_lib.py` for the fairing sections, the
loft, the tire and gear leg, and the CAD kernels.

![fore/aft opening](media/fairing_foreaft.gif)

## The idea

- **The centre is fixed.** It is a band around the axle from y = −5 to +5 in. Its bottom edge is at
  z = −2.75 in: rim radius 2.5 in plus 0.25 in. So with a flat tire, the wheel and the centre's
  bottom edge reach the ground at about the same time.
- **The nose and the tail each carry half of the under-tire tray.** The tray is the part of the
  fairing below the centre's bottom edge. The two halves meet under the tire, at the axle station,
  in a transverse seam.
- **The nose and the tail each hang on two parallel links per side.** The links are 7 in long,
  pivot about lateral axes, and hang from a side plate beside the tire. Because the links are
  parallel, the nose and the tail translate without rotating.
- **Each moves in two stages.** First it moves forward (or aft) and a little down (0.65 in at
  most), until its tray has passed the end of the centre. Then it moves up. Open, each has moved
  9.9 in fore or aft and 5.7 in up.
- **Under the tire there is only composite.** The links, pivots, crank and couplers all sit in the
  2 in of space between the tire's sidewall and the fairing wall.
- **One crank per side drives both the nose and the tail.**
  - The crank sits on the axle centreline, 3.8 in above the axle, and carries two pins.
  - Each pin drives a coupler to a rocker arm on one of the links.
  - Both crank-rocker linkages pass a dead centre at the same crank angles (0° and 180°). The crank
    stops 8° past each one, so both the nose and the tail are locked over centre when closed and
    when open.
  - Total crank travel is 196°. The crank shaft carries a 1.5 in drum for the pull-pull cables, as
    in `fairing-locks`.
- **The side plates are fixed.** The outboard plate bolts to the axle; the inboard plate bolts to
  the brake torque plate. Each carries the four link pivots and the crank bearing.

| Part | Where (x, outboard side; inboard mirrored) | Notes |
|---|---|---|
| Centre | y −5 … +5, above z −2.75 | fixed; gear leg passes through it |
| Nose | y > 5, plus tray y 0.1 … 5 below z −2.75 | moves 9.92 in fwd, 5.66 in up |
| Tail | y < −5, plus tray y −5 … −0.1 below z −2.75 | moves 9.93 in aft, 5.68 in up |
| SidePlate_R / _L | 2.85 … 3.10 | 1/4 in; link pivots, crank bearing, crank stop pins, rocker bumpers |
| Pin straps | 3.70 … 3.82 | carry the outer ends of the upper link pins, on a standoff to the side plate |
| Links (8) | plates 3.15 … 3.275 and 3.525 … 3.65 | each a pair of 1/8 in G-10 plates on a bonded 1/4 in core strip; 7.0 in; −25° closed, about +84° open |
| Ears (4) | 3/16 in plate 3.30 … 3.50 between the link plates, web out to the tray wall | lower pins in double shear; web stays out of the links' sweep |
| Crank_R / _L | arms 3.70 … 3.95; drum 3.15 … 3.38; stop lug 3.40 … 3.50 | two pins, r = 1.24 in |
| Couplers (4) | nose 4.00 … 4.25, tail 4.30 … 4.55 | 3.71 in |
| Lands | behind every seam | joggle lands that back the seams and carry the seals (see below) |

All figures are in inches. Coordinates: origin at the axle, +x is aircraft right (outboard on this
right-hand pant), +y is forward, +z is up.

## Steps toward reality (fa-v02)

- **Links.** Each link is now a pair of 1/8 in G-10 plates bonded to a full-length 1/4 in core
  strip. On its own a 1/4 in bar buckles at about 470 lbf.
  - The core strip stops 0.9 in short of the lower pivot and 0.55 in short of the upper one.
  - With only a mid-length spacer, the plates would each buckle at about 470 lbf. The full-length
    core lets the pair act as one section.
- **Ears.** A 3/16 in plate sits between the link plates, so the lower pins are in double shear.
  - Edge distance is 2 pin diameters.
  - A web joins the ear to the tray wall. The web's outline is the region the links never sweep
    through, relative to the tray, worked out from the motion.
- **Upper pins.** A strap carries the outer end of each upper pin, on a standoff from the side
  plate.
  - Without it, the pins would be cantilevered from the side plate. At ultimate that is 78 ksi of
    bending (nose) and 115 ksi (tail). With the strap it is 18 and 27 ksi.
- **Stops.**
  - **Crank:** pins on the side plate hit a lug on the crank at both ends of its travel. These are
    hard stops, 8° past the dead centres.
  - **Rocker bumpers:** compliant pads on the side plate.
    - Closed: on link 1, 3 in down the link, clear of its rocker arm.
    - Open: on link 2, near its pivot.
    - Going over centre squeezes the closed pad by about 0.01 in.
- **Joggle lands behind every seam.** They back the seam (the groove depth in the CFD) and carry the
  seal.
  - The nose and tail lands reach under the centre's ends. They move away first, and keep 0.06 in
    clear of the centre's skin.
  - The centre's bottom edges carry lands that hang down inside the trays.
  - The tail tray carries the land under the tray seam: the nose drops faster than the tail at the
    start of the travel, so that is the side that separates.
- **Pivot positions.** The lower pivots moved 0.3 in further from the axle (y 0.75), to give the
  nose and tail ears their edge distance without touching each other. The motion of the shells is
  unchanged.

## Checks (`results/`)

- **Solid clash check, all parts:** clear at crank −8, 16, 28, 60, 100, 140 and 188.
- **Ears, lands, links and shells only, after the last ear change:** clear at −8, 0, 8 and 16.
- **Bumpers:** at 0 (the over-centre hump), the only contacts are the rocker bumpers being
  squeezed, as intended.
- **Tire:** the gap between shell and tire is at least 0.19 in along the whole path.
- **Centre edges:** each tray is about 1.2 in past the end of the centre before it starts to rise.
- **Seams** (nominal, then smallest during the over-centre hump):
  - nose and tail to centre: 1/8 in, 0.06 in smallest;
  - tray seam: 0.2 in, 0.08 in smallest.

**Ground clearance open: Rutan-style canard.** The aircraft is tricycle and parks kneeling on its
nose. The builders' rules of thumb are:
- 1.5–2 in under the front of the pant when parked nose-down;
- the pant stays off the ground with a flat;
- the Long-EZ manual limits rotation on the rollout to 12°.

The kneeling angle is not known; it is ASSUMED to be 10°.

| Case | Nose | Tail | Centre edge |
|---|---|---|---|
| inflated, level | 5.3 | 5.3 | 4.25 |
| flat tire, level (ground ASSUMED at rim + 0.5) | 1.3 | 1.3 | 0.25 |
| **parked kneeling, 10° nose down** (want 1.5–2) | **3.3** | 7.1 | 3.4 |
| flat tire and kneeling 10° | −0.7 | 3.1 | −0.6 |
| rollout, 12° nose up | 7.4 | 2.1 | 3.2 |
| flat tire and 12° nose up | 3.4 | −1.9 | −0.8 |

- The design meets all three rules: 3.3 in kneeling, 1.3 in with a flat, 2.1 in at full rotation.
- A flat combined with kneeling or full rotation puts the centre itself on the ground, with any
  fixed centre at rim level.

**Closed**, the pant bottom is 0.36 in below the tire, so the tire is fully enclosed (same fairing
and clearances as `fairing-locks`).

## Loads and sizing (`results/fa_loads.txt`, `results/fa_sizing.txt`)

**Load case.**
- Open at 120 KIAS, using flat-plate drag (Cd 2.0) on each part's frontal area:
  - nose: 126 in², 85 lbf;
  - tail: 142 in², 96 lbf.
- Plus or minus half of that drag vertically.
- The load is applied at the part's centroid, and the same load is used along the whole travel.
- Ultimate is 1.5 × that.

**Ultimate loads, per side:**

| | Nose | Tail |
|---|---|---|
| link axial | 650 lbf | 950 lbf |
| coupler | 610 lbf | 700 lbf |
| crank torque | 410 in-lbf | 560 in-lbf |

**Stresses and margins at ultimate:**

| Part | Result |
|---|---|
| Link pair, axial | 3.4–5.1 ksi |
| Link pair, buckling | 3,300 lbf (margin 2.5) |
| Pin bearing, link plates | 8.4–12.3 ksi |
| Pin bearing, ears | 11–16 ksi |
| Pins, double shear | 4–6 ksi |
| Upper pins, bending (with straps) | 18–27 ksi |
| Couplers, 1/4 × 1/2 G-10 | 5–6 ksi, buckling 1,300 lbf |
| 1/2 in crank shaft, torsion | 39 ksi, if nose and tail peak together |

- The G-10 values are typical figures (modulus 2.4 Msi), not checked against a data sheet.

**Nose open spring (fail open).**
- Estimate at 70 KIAS, Cd 1.0, with a nose of about 3 lb (ASSUMED): it needs about 50 in-lbf per
  side early in the travel, falling to 16 in-lbf open.
- That is a torsion spring at an upper pivot, or a small gas spring. It is not placed yet.

## How it fails (reasoning, not CFD)

- **Closed, in flight.** Ram pressure on the nose pushes it aft, onto its closed bumper. Opening
  loads drive the crank against its hard stop past dead centre, so the lock holds.
- **Opening.** The air resists the nose opening and helps the tail open.
- **Drive dead or released mid-travel.** The tail drifts open and the nose drifts closed, so the
  nose needs the open spring.
  - The "pull in event of clusterfuck" release would pull the coupler pins. The tail then opens on
    drag and the nose on its spring.
- **Landing on a closed pant.** The tire lands on bare composite trays. The ears, links and pivots
  are beside the tire (|x| > 2.85 in).

## Against the side-opening clamshell (`fairing-locks`)

**Better**
- No hardware under or across the tire.
- More open ground clearance: 5.3 in, against 2.7 in. It meets the canard kneeling and flat-tire
  rules.
- One crank per side locks both ends.

**Worse**
- **The transverse seams cost drag.**
  - The CFD with the parting lines modelled (`cfd/seams/`) gives +7% drag with open 1/8–0.2 in
    grooves: 3.4 against 3.2 lbf at 150 KIAS.
  - The clamshell's streamwise seams cost nothing measurable.
  - Two thirds of the fore/aft penalty is the tray seam under the tire.
  - Seals filling the gaps flush, and a narrower tray seam, should recover most of it. Not run yet.
- Open, the pant is 62.6 in long, and the top of the tail is 13.3 in above the axle.
- Bigger loads (bluff bodies on 7 in links), and the nose does not fail open by itself.

## Assumptions and open items

- **Assumed:**
  - "Lowest point of the wheel" is taken as the rim plus 0.25 in.
  - Flat-tire ground at rim + 0.5 in.
  - Kneeling angle 10°.
  - Gear leg as in `fairing-locks`.
  - Nose weight 3 lb.
- **Brake caliper and torque plate are not modelled.**
- **Not designed yet:**
  - the nose spring's placement;
  - the seal sections;
  - drum and cable routing;
  - ribs at the centre's ends;
  - the ear webs as real parts (modelled as solid blocks, about 10 in³ each; in reality a
    foam-cored glass box or a ribbed web);
  - a FreeCAD macro.

## Files

- `src/foreaft_lib.py`: parameters (`FA_DEFAULTS`), kinematics (crank-rocker solve with over-centre
  tuning), CAD build, posing, clash check.
- `src/kin.py`, `src/fa_checks.py`: fast point-based path, seam and ground checks →
  `results/fa_checks.txt`.
- `src/fa_loads.py`: planar statics → `results/fa_loads.txt`.
- `src/chk.py`: solid clash check (`python3 chk.py -8 30 70 …`) → `results/clash_checks.txt`.
- `src/fa_sizing.py`: stresses at ultimate → `results/fa_sizing.txt`.
- `src/render_fa.py`: GIF and stills. `src/export_step.py`: closed and open STEP assemblies in
  FreeCAD's frame (mm, nose toward −Y). They are about 24 MB each, so they are not in the repo.
- `src/scan1.py`, `src/scan2.py`: the first parameter scans (link length, preset, centre length).

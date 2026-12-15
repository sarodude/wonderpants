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

| Part | Where | Notes |
|---|---|---|
| Centre | y −5 … +5, above z −2.75 | fixed; gear leg passes through it |
| Nose | y > 5, plus tray y 0.1 … 5 below z −2.75 | moves 9.93 in fwd, 5.65 in up |
| Tail | y < −5, plus tray y −5 … −0.1 below z −2.75 | moves 9.93 in aft, 5.68 in up |
| SidePlate_R / _L | x ±2.85 … 3.10 | four link pivots, crank bearing |
| Links (8) | x ±3.20 … 3.45 | 7.0 in, closed at −25°, open at about +84° from straight down |
| Ears (4) | on the trays, beside the tire | lower link pivots; bonded to the tray wall below the centre's edge |
| Crank_R / _L | x ±3.55 … 3.80, with drum at ±3.15 … 3.50 | two pins, r = 1.24 in |
| Couplers (4) | nose x ±3.85 … 4.10, tail x ±4.15 … 4.40 | 3.41 in |

All figures are in inches. Coordinates: origin at the axle, +x is aircraft right (outboard on this
right-hand pant), +y is forward, +z is up.

## Checks (`results/`)

- **Solid clash check:** every part pair is clear at crank −8, 30, 70, 90, 110, 140 and 188
  (`src/chk.py`, CadQuery).
  - An earlier layout had the inboard nose coupler touching the gear leg at mid-travel. Raising
    all pivots by 0.3 in cleared it.
- **Tire:** the gap between shell and tire is at least 0.19 in along the whole path; it is 0.22
  closed.
- **Centre edges:** each tray clears the end of the centre by about 1.2 in before it starts to rise.
  So nothing slides along the centre's wall.
- **Seams:** going over the dead centre pushes the nose and tail about 0.06 in toward the centre,
  so the seams are wider than in `fairing-locks`:
  - nose-to-centre and tail-to-centre seams are 1/8 in nominal (smallest 0.064 in during travel);
  - the tray seam under the tire is 0.2 in nominal (smallest 0.086 in during travel).

**Open ground clearance**, measured from the lowest moving part. The contact point is under the
axle.

| Case | Nose | Tail | Centre edge |
|---|---|---|---|
| inflated, level | 5.3 | 5.3 | 4.25 |
| flat tire, level (ground at −3.0, ASSUMED) | 1.3 | 1.3 | 0.25 |
| inflated, nose down 10° | 3.3 | 7.1 | 3.4 |
| inflated, tail down 12° | 7.4 | 2.1 | 3.2 |
| flat, nose down 5° | 0.4 | 2.2 | −0.2 |
| flat, tail down 12° | 3.4 | **−1.9** | **−0.8** |

**Closed**, the pant bottom is 0.36 in below the tire, so the tire is fully enclosed (same fairing
and clearances as `fairing-locks`).

## Loads (rough, `results/fa_loads.txt`)

**Load case.**
- Open at 120 KIAS, using flat-plate drag (Cd 2.0) on each part's frontal area:
  - nose: 126 in², 85 lbf;
  - tail: 142 in², 96 lbf.
- Plus or minus half of that drag vertically.
- The load is applied at the part's centroid, and the same load is used at every point of the
  travel. So the mid-travel numbers are conservative.

**Results, per side:**

| | Nose | Tail |
|---|---|---|
| link axial | 440 lbf | 640 lbf |
| pin load | 440 lbf | 640 lbf |
| coupler | 415 lbf | 470 lbf |
| crank torque, mid-travel | 270 in-lbf | 380 in-lbf |

- Both nose and tail sit on the same crank, so the worst case for one side is roughly 650 in-lbf.
  That is about 870 lbf on a cable at a 0.75 in drum radius, the same order as `fairing-locks`.
- When open, the links lie almost horizontal. Drag then goes into the links along their length and
  barely loads the crank (under 50 in-lbf).
- **The links need to be more than a 1/4 in G-10 bar.** A 1/4 × 3/4 in bar of 7 in buckles (weak
  axis, pinned ends) at about 470 lbf. Use a tube (aluminium or a glass/aramid wrap) with clevis
  ends, or two plates spaced apart.
- Minimum transmission angle is 32°, near each closed/open end of the travel.

## How it fails (reasoning, not CFD)

- **Closed, in flight.** Ram pressure on the nose pushes it aft, onto its closed stop. The tail is
  held by its lock.
- **Opening.** The nose moves forward into the wind, so the air resists opening it and helps close
  it. The tail moves with the wind, so drag helps it open.
- **Drive dead or released mid-travel.** The tail drifts open; the nose drifts closed.
  - A closed nose leaves its tray under the front half of the contact patch.
  - So the nose needs an opening bias: a gas spring or a torsion spring on a link.
  - Rough size: about 50 in-lbf per side at 70 KIAS, assuming Cd about 1. Not yet checked.
  - The "pull in event of clusterfuck" release would pull the coupler pins. The tail then opens on
    drag and the nose on its spring.
- **Landing on a closed pant.** The tire lands on two bare composite trays that meet at the
  transverse seam. There is no hardware under the tire: the ears, links and pivots are beside the
  tire (|x| > 2.85 in), which was the point of this layout.

## Against the side-opening clamshell (`fairing-locks`)

**Better**
- No hardware under or across the tire.
- More open ground clearance: 5.3 in, against 2.7 in for the clamshell's open shells. There is
  still 1.3 in with a flat in a level attitude.
- One crank per side locks both ends.
- Lots of drag when open (welcome on approach).

**Worse**
- Three transverse seams cross the airflow:
  - nose-to-centre and tail-to-centre, all the way round;
  - one under the tire.
  - Lap each seam downstream (nose lip outside the centre, centre lip outside the tail) and seal
    with lip seals. Closed CFD with the seams has not been run.
- Open, the pant is 62.6 in long, and the top of the tail is 13.3 in above the axle. Check the clearance to the gear leg fairing,
  the flaps and the ground in a crab.
- Big bluff bodies sit on 7 in links, so the links carry more load.
- The nose does not fail open by itself.
- The tail-down case with a flat puts the tail on the ground. Is the airplane a taildragger?

## Assumptions and open items

- **Assumed:**
  - "Lowest point of the wheel" is taken as the rim (2.5 in) plus 0.25 in (`z_cut`).
  - Flat-tire ground at rim + 0.5 in.
  - Gear leg as in `fairing-locks`: 36.9° inboard lean, at the axle station.
- **Brake caliper and torque plate are not modelled.** The inboard side plate, links and crank
  must clear them.
- **Not designed yet:**
  - nose open spring;
  - stops (compliant closed stops take up the 0.06 in hump);
  - drum and cable routing;
  - lip seals;
  - flanges and ribs at the centre's ends;
  - link tubes;
  - a FreeCAD macro.

## Files

- `src/foreaft_lib.py`: parameters (`FA_DEFAULTS`), kinematics (crank-rocker solve with over-centre
  tuning), CAD build, posing, clash check.
- `src/kin.py`, `src/fa_checks.py`: fast point-based path, seam and ground checks →
  `results/fa_checks.txt`.
- `src/fa_loads.py`: planar statics → `results/fa_loads.txt`.
- `src/chk.py`: solid clash check (`python3 chk.py -8 30 70 …`) → `results/clash_checks.txt`.
- `src/render_fa.py`: GIF and stills. `src/export_step.py`: closed and open STEP assemblies in
  FreeCAD's frame (mm, nose toward −Y). They are about 24 MB each, so they are not in the repo.
- `src/scan1.py`, `src/scan2.py`: the first parameter scans (link length, preset, centre length).

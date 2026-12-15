# Design log

One section per iteration, oldest first. Each section names the commit tag (if any), what changed,
why, the key numbers, and what was checked. Dates are Pacific time.

Conventions used throughout:

- Units are inches unless stated. Model space: origin at the axle centre, +x = aircraft right,
  +y = forward (nose), +z = up.
- FreeCAD space is millimetres. From `pr-v06` on, the model is turned 180° about Z so the nose
  points to −Y (FreeCAD's Front view looks at the nose) and aircraft right is FreeCAD −X.
  Earlier models mirrored instead, which swapped left and right.
- Geometry was built and checked with CadQuery (same OpenCascade kernel as FreeCAD), because
  FreeCAD could not be installed in the build environment. The macros were run by hand in FreeCAD.
- "Clash checks" are boolean intersections between every pair of parts at a set of drive angles,
  with a tolerance of 2e-5 in³. Pairs that are meant to touch (pins in their holes, a rack in
  its pinion) are listed as expected and skipped.
- A tag marked "regenerated" was rebuilt from a saved library, not from a file that was run.

---

## Part 1: the Bede patent (folder `bede-patent/`)

### `bede-v1` — first model of US 3,750,986 (2026-12-07)

- What the patent shows: a wheel pant whose lower side doors swing open on a lever-and-link
  mechanism on the front bulkhead, pulled by a single cable, so the pant clears the ground on
  rough fields.
- FreeCAD macro with the geometry baked in, an animation slider and Play button.
- Assumed tire 14 × 5 in (5.00-5 class); shell about 0.060 in, bulkhead about 0.5 in. The patent
  gives no overall dimensions.
- Left and right follow the patent's Fig. 2 (looking aft: door on the right, strut and cable on
  the left).
- Simplifications: links drawn as rods with ball ends; door-to-wall offsets of Fig. 5 left out.

### `bede-v2` — bigger doors and a rear mechanism (2026-12-08)

- Doors enlarged: the fore-aft seam moved up, cut along a plane through the hinge line so the
  door does not jam into the fixed shell as it starts to swing.
- A second, fore-aft mirrored mechanism on the rear bulkhead, driven by the same cable, so the
  rear of each door is supported.
- Front/back orientation was queried during this step (the blunt end is the front) and settled.
- Generator scripts committed in `bede-patent/src/` (geometry, macro template, sweeps, checks,
  STEP export, render).

### Parametric version, first try (2026-12-08 08:44)

- Rewritten as a parametric FreeCAD model: FeaturePython objects bound to a `Params` spreadsheet.
- **Bug:** the macro produced nothing. A spreadsheet alias named `t` clashes with FreeCAD's unit
  `t` (tonne).

### Parametric version, second try (2026-12-08 08:50)

- Alias renamed (`shell_t`; `Ls` became `shaft_lever_len`), and a traceback pop-up added.
- **Bug:** the animation moved some inner parts but not the doors and their arms. FreeCAD
  overwrites shape locations on recompute, so motion set on the shape was lost.

### `bede-v3` — working parametric version (2026-12-08 09:03)

- Motion is now applied through each object's `Placement`, which survives recompute.
- Door geometry, seam and mechanism dimensions are all spreadsheet parameters.

---

## Part 2: Bede doors on your fairing (folder `fairing-bede-doors/`)

The fairing is rebuilt from the 19 half-sections of the scaled set in
`WheelPants/macros/build_wheelpant_scaled.FCMacro`, mirrored about the split plane at mold
Y = 39.85 mm, resampled to 48 points and lofted with periodic splines. The rebuilt shape is
within about 0.7% of the volume of `solid_top/bottom_scaled.step` and within about 1 mm of its
surface. The sections are in `fairing-bede-doors/src/sections_scaled.json`.

### Doors on the scaled fairing, first try (2026-12-08 10:56)

- The Bede mechanism applied to the user's scaled fairing.
- Door edges rubbed the fixed shell in the first few degrees of opening (0.5–3°), which the first
  sweeps (starting at 6°) missed. Fixed with a stepped bevel on the inside of the door edges
  (`seam_relief_deg`) and checks at small angles.
- **Bug:** in FreeCAD everything showed except the doors. The loft's spline seam lay on the cut
  plane, so the door cut failed.

### `pr-v01` — seam fix (2026-12-08 11:06)

- Spline seams moved onto the side wall (sample index round(48 × 100/360)), away from every cut,
  and cut failures now raise an error.
- Seam angle against opening on the scaled fairing: 50° → 33.5°, 60° → 54°, 67° → 45°, 74° jams.

### Resized to the tire (2026-12-08 12:13)

- `fit_to_tire`: the fairing is scaled for 0.75 in above the tire and 0.25 in below it.
  Scale = (R + mean clearance + t) / h0 = 0.94 of the scaled set, about 42.7 × 10.75 × 15.2 in.
  The axle sits 0.25 in below the split line.
- Measured: 0.75 in at the top; 0.24 in at the bottom (the deepest point is slightly ahead of
  the axle).
- Seam 60° opens 46.5° (1.8 in above the ground); default seam 66° opens 45° (1.65 in), 4.1 in of
  tire below the seam. Every part pair clear closed and at 44.5°.

---

## Part 3: clamshells (folders `fairing-clamshell/`, `fairing-parallel/`)

Aerodynamic idea: make the entire lower half one two-piece clamshell split on the keel, so the
only seams (split line and keel) run with the airflow.

### `pr-v02` — hinged clamshell (2026-12-08 12:36)

- Each lower half hinged on a fore-aft axis.
- Limits found: the straight side walls cap the swing at about 2 × atan(hinge height ÷ half-width
  at the split), 31° with the hinge 1.5 in above the split; the assumed 37° gear leg blocks the
  inboard shell at about 19°. Not enough ground clearance. Superseded.

### `pr-v03` — parallel-link clamshell, yoke drive (2026-12-08 16:08)

- Each shell hangs on two parallel links at three stations: front bulkhead, rear bulkhead and a
  tail station at y = −11.5. Swinging the links moves the shell out (and slightly down), then up,
  without tilting it.
- Links 3.25 in. Outer pivot 3.1 in out and 0.55 in below the split; inner pivot 1.2 in further
  inboard and 0.8 in lower, an offset that never lines up with the links, so the parallelogram
  cannot fold flat.
- Links lean 12° inboard when closed. Without the preset the shells rubbed the upper half at the
  nose and tail tips.
- A cable casing through bulkhead 17 needed a hole.
- Drive: a sliding yoke and two pushrods, no lock.
- Ground clearance 0.5 in at 57° of link swing, 1 in at 68°; full open at 102°.

---

## Part 4: over-centre locks (folder `fairing-locks/`)

A slider-crank (the yoke) can only be over centre at one end of its travel, so the drive became
a crank-rocker: a crank on each pinion drives a rocker arm on the front outer link through a
coupler, with dead centres at closed and at open. A rack between two counter-rotating pinions
drives both sides from one push-pull cable.

### `pr-v04` — first locks (2026-12-09 16:07)

- Rocker arm 1.3 in at 258°; crank shaft at (1.5, split − 0.45); pinion pitch radius 0.6.
- Crank about 1.0 in, coupler about 1.49 in, crank turn 197.3° between dead centres; 3° of
  over-centre at each end. Minimum transmission angle about 43° in mid-travel.
- Locked closed: link swing 0.023°. Locked open: 101.8°.
- **Bug (found by the user):** the rack was too short and slid out of mesh with the pinions.

### `pr-v05` — rack fixed (2026-12-09 16:45)

- Rack length = travel + 2 × 0.4 in of engagement; guide rod, support-plate tongue, standoffs,
  cable wire and casing moved to suit. Rack travel 2.13 in.
- Clear at crank 0, 60, 130 and 203.3°.
- Close-up of the mesh in `fairing-locks/media/rack_mesh_closeup.png`.

### `pr-v06` [regenerated] — left/right, stronger lock, rear drive (2026-12-09 evening)

- **Left/right fixed.** Part names follow the aircraft. The world transform became a 180° turn
  about Z (two mirrors) instead of one mirror, and the motion transform was changed to match.
  As modelled this is the right main-gear pant.
- **Over-centre 10°** (was 3°). The dead centres were moved just past closed and just past open
  (iterated so the crank on its stop holds exactly closed / exactly open). Keel gap 0.04 in and
  split gap 0.012 in added so the shells never touch hard; the rubber keel strip takes the
  preload.
- **Rear drive** added: an identical crank-rocker, rack and cable at the rear bulkhead (`_Aft`
  parts, `rear_drive` parameter). The tail station stays passive.
- **Nose rub found and fixed.** A fine sweep found the shells rubbing the upper half at the blunt
  nose at 26–35° of link swing (about 0.004 in³). The earlier coarse checks had missed it (it
  was probably present in `pr-v03` to `pr-v05` too). A 16° link preset still left a sliver at
  34.5°; **18°** clears the whole travel.
- Crank about 1.05 in, coupler about 1.54 in, crank turn 220.8° in total, rack travel 2.31 in.
  Ground clearance 0.5 in at crank 137°, 1 in at 151°. Fully open: shells 4.25 in out and 3.1 in
  up, 2.7 in above the ground, 19.3 in wide.
- Checks: every part pair clear at 12 crank angles; shells clear every 4°, and every 1° from 70°
  to 130°; FreeCAD motion matches the checked model.
- This macro was delivered but not kept; it is rebuilt from the library saved just before the
  next change, with the header text of that time.

### CFD of the closed fairing (2026-12-10)

See `docs/cfd.md`. Drag coefficient 0.038–0.040 on frontal area, 3.2 lbf per pant at 150 KIAS,
6.8 lbf at 225 KIAS. The pressure inside the closed pant decides the shell loads.

### `pr-v07` — real parts, vents, worst-case sizing (2026-12-10)

- **Vents:** four 2.0 × 0.25 in slots in the upper half, 1–3 in aft of the axle (2 sq in per
  pant), at the suction peak. With the keel sealed, the inside runs at about Cp −0.37, and the air
  load pulls the shells closed: about 71 lbf inboard and 44 lbf up per shell at 250 KIAS, sized
  for up to 90 and 55 with full venting.
- **Catalog parts** (see `docs/parts-list.csv`): 20-pitch steel pinions (24 teeth, 1.2 in pitch
  diameter, so the pitch radius stayed 0.6), two 1/2 × 1/2 in racks back to back on a 1/4 in
  G-10 spacer, 1/2 in crank shafts in two bronze bushings each (a bearing plate was added next to
  each crank), 5/16 in shoulder-screw pivots in flanged bronze bushings, 1/4 in G-10 plates,
  3 in-stroke push-pull cables, ball-plunger detents and set-screw stops.
- **Round numbers:** outer pivot (3.125, −0.5), inner pivot offset (−1.25, −1.0), rocker arm
  1.25 in at 250°, crank shaft 0.5 in below the split at x = ±1.175 (set by the rack stack). The
  crank throw (1.02 in) and coupler (1.90 in) remain derived hole spacings.
- Layer gap 1/8 in (bushing flanges and protrusion); the plate stack is 3.94 in deep at each
  drive. The rear bulkhead moved to y = −7.75 and the tail station to −11.6 to fit it.
- The inner pivot was lowered (−0.75 → −1.0) because the 3/4 in links collided near open.
  Keel gap 0.06 in. Rib bars shortened so nothing pokes through the skin.
- Crank turn 209.5°, rack travel 2.19 in. Ground clearance 0.5 in at crank 126°, 1 in at 140°.
  Fully open: shells 4.25 in out, 3.1 in up, 2.7 in above the ground.
- Checks: every part pair clear at crank 0, 6, 10, 40, 105, 150, 180, 195, 200, 203, 206 and
  209.5°; shells clear every 4° and every 1° from 60° to 140°; FreeCAD motion matches.
- Sizing and open items: `docs/loads-and-sizing.md`.

### `pr-v08` — drums, pull-pull cables, fail-open, thin plates (2026-12-11)

Decisions made with the user on 2026-12-11:

- **Fail open.** Any drive failure must leave the pants open or locked, never stuck near closed:
  closed, the shells sit 0.25 in below the tire, so a landing with them closed puts them on the
  runway first. The open side of the drive is the strong side; any overload release belongs on
  the close side, at the actuator.
- **"Vents blocked plus a nose leak" is designed out, not sized for.** That case had driven the
  1/4 in plates and failed the crank shaft. Several vent slots and an inspected nose seal make it
  a failure to prevent. The open flat-plate case and the held-open gust now govern.
- **Drums instead of rack and pinions.** Each crank shaft carries a drum. Two bands per drum, each
  anchored on the drum and on a slider between the drums, make the drums turn in opposite
  directions and stay in step. The crank turns only about 210°, so the bands are clamped and
  cannot skip. Timing belt for the prototype; belt or stainless cable for flight.
- **Cased pull-pull cables instead of push-pull.** The close cable pulls the slider up from its
  top. The open cable comes down beside the slider, round a return pulley, and pulls it down from
  its bottom (the slider moves down as the shells open). Casings make gear-leg flex irrelevant.
- **Thin plates.** Each link is a pair of 1/8 in G-10 plates straddling a 3/16 in bracket ear
  (top) and the 3/16 in shell rib (bottom), so pins are in double shear and the pair resists the
  fore-aft drag of an open shell. Couplers 1/8 in. Rocker arms, cranks, bearing and support plates
  stay 1/4 in, because they carry bending in the held-open gust case. Pins run in reamed holes;
  the 1/2 in crank shafts keep bronze bushings.
- At the narrow tail station the rib sits behind the link pair with spacer sleeves between the
  plates, because the rib frame and the pivots would otherwise share a plane.
- Outer links 13/16 in wide (they carry the drive bending next to the rocker arm), inner links
  3/4 in. The 7/8 in outer links grazed the upper half at the open dead centre.
- The stack is 3.19 in deep (was 3.94), so the rear bulkhead went back to y = −8.1 and the tail
  station to −11.5.
- Kinematics unchanged: crank turn 209.5°, slider travel 2.19 in, same ground clearances.
- Checks: every part pair clear at crank 0, 6, 10, 40, 70, 105, 130, 150, 180, 195, 200, 206 and
  209.5°; links clear the upper half every 1° from 180° to open; shells clear every 4° and every
  1° from 60° to 140°; nothing outside the skin; FreeCAD motion matches.
- Sizing (`fairing-locks/src/sizing.py`, `docs/loads-and-sizing.md`): with the cable holding a
  closing gust mid-travel, the open cable of one drive sees about 1,550 lbf at ultimate (775 per
  band). A pawl at each drum that stops closing motion until the close cable lifts it would keep
  that load off the bands and cables (about 660 lbf on the pawl). Not decided yet.
- Priced parts (McMaster) dropped from about $2,018 to about $638 for two pants, before drums,
  bands, cables and pulleys, which are not priced yet.

### Library refactor and a pin fix (2026-12-11)

- The drive is now built by its own method (`build_drive`), so variants such as the printed demo
  can swap it. Every part came out identical before and after (`src/partsig.py`).
- Bug found while building the demo: at the rear and tail stations the drawn pivot pins had zero
  length (the code assumed the links lie forward of the bracket). They now run through the bracket
  plate and both link plates. Only `Bracket_R` and `Bracket_T` changed; clash checks at crank 0,
  40, 105, 180, 200 and 209.5° are clear.

## Fore/aft opening study (fairing-foreaft, 2026-12-14)

A parallel concept, asked for as "one more big swing": open the pant fore and aft around a fixed
centre section, with the centre's bottom near the bottom of the wheel to handle flats, and the
mechanism beside the tire so a failure is less likely to put hardware into the tire. `fairing-locks`
is untouched.

- Fixed centre band y −5 … +5, bottom edge at z −2.75 (rim + 0.25, ASSUMED). The nose and the tail
  each carry half of the under-tire tray; the trays meet under the axle.
- Each of nose and tail hangs on two parallel 7 in links per side, pendulum style, from a side
  plate on the axle (outboard) or torque plate (inboard). Closed 25° aft of vertical: the part
  moves out and slightly down until its tray is clear of the centre (about 1.2 in clear), then up.
  Open: 9.9 in out, 5.7 in up.
- First scans (link 6–8 in, preset −15 … −30°, centre half-length 3.5–5.5 in) showed the tail is
  the tighter one: with too little preset its tray would rise under the centre's edge.
- One crank per side on the axle centreline drives both nose and tail: two crank pins, each a
  crank-rocker with its folded dead centre at closed and extended at open. Both pass dead centre
  at the same crank angles, so one crank locks both, closed and open (8° past; 196° total).
- A first layout put the nose rocker arm across the second nose link; switching both linkages to
  folded-at-closed fixed it. Then the inboard nose coupler grazed the gear leg mid-travel; raising
  all pivots 0.3 in cleared it.
- Going over the dead centre pushes the parts 0.06 in toward the centre, so seams are 1/8 in
  (0.2 in for the tray seam under the tire).
- Checks: all part pairs clear at 7 positions; tire gap ≥ 0.19 in; open ground clearance 5.3 in
  (1.3 in with a flat, level). Flat-plate loads at 120 KIAS: links up to 640 lbf, so links must be
  tubes or spaced plates, not 1/4 in G-10 bars.
- Open questions: nose needs an open spring to fail open; three transverse seams (aero untested);
  62.6 in long when open; taildragger tail-down attitude with a flat puts the tail on the ground.

## Fore/aft steps toward reality, and CFD with the parting lines (fa-v02, 2026-12-15)

- The aircraft is a Rutan-style canard: tricycle, parks kneeling on the nose. The ground checks now
  use the builders' rules: 1.5–2 in under the front of the pant kneeling (10° ASSUMED), off the
  ground with a flat, and 12° rotation on rollout (Long-EZ manual). Open fore/aft pant: 3.3 in
  kneeling, 1.3 in flat, 2.1 in at 12°.
- Links became pairs of 1/8 in G-10 plates on a bonded full-length core (a mid spacer alone left
  each plate buckling at about 470 lbf); ears are 3/16 in plates between the link plates (double
  shear, edge distance 2d) with webs shaped from the links' swept region; straps carry the outer
  ends of the upper pins (115 → 27 ksi bending, tail, ultimate); crank stop pins and lug; compliant
  rocker bumpers; joggle lands behind every seam. Lower pivots moved to y 0.75 for the ears.
- Clash fixes on the way: ear hull across link 1's core, ring and side lands overlapping at the
  corners, the closed bumper sitting in link 1's rocker-arm sweep, and the ear web against the
  tray land during the over-centre hump.
- CFD with the parting lines as grooves (`cfd/seams/`), same mesh for all, 150 KIAS: smooth Cd
  0.0396, clamshell seams 0.0395 (no measurable change), fore/aft seams 0.0424 (+7%, two thirds of
  it the 0.2 in tray seam under the tire). Open grooves, no seals: an upper bound for the seams.

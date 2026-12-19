# Printed hand-held demo (1:4)

A desk-top demonstrator of the parallel-link clamshell wheel pant: turn the knob on the nose and
both lower shells swing out and up, then lock over centre at each end. It is **not** a structural
prototype and carries no load.

![demo](demo_clamshell.gif)

## How it relates to the real design

- The real design in `fairing-locks/` is the single source of truth. `demo_lib.py` imports its
  library and changes only what the demo needs, so rerunning the scripts here picks up any change to
  the real design. Nothing here feeds back into it; observations go in `NOTES.md`.
- Demo commits are prefixed `demo:` and tagged `demo-vNN`.

## What's different from the real design

- **Scale 1:4.** About 276 × 70 × 98 mm (10.9 × 2.7 × 3.9 in) closed. Every piece fits the AD5M's
  220 mm bed: the shells and the upper half are split once, at the axle station.
- **Gears instead of the band drive.** The two cranks carry equal 17-tooth gears that mesh with
  each other, so the shells stay in step. A third, equal idler gear meshes with the right gear and
  carries a shaft out through the nose to the knob. The knob turns about 210° from closed to open.
- **Stops:** a peg on each gear runs onto a boss on the front cover at each end.
- **Printable sizes:** 3 mm plates, 1.6 mm shell wall, 0.4 mm gaps between layers, 5.2 mm-wide
  links. Because of the thicker wall, the fairing comes out about 2% larger than the real one.
- **Bought hardware:** a 2 mm steel dowel pin at every pivot and an M3 button-head screw as each
  crank axle; no nuts (see `parts-list.csv`). The plate layers are only 0.4 mm apart, so there is no
  room for a screw head or nut inside the linkage. The pins sit inside the plate stack, held by a press
  fit: link pins in both plates of the link (so each link is a clevis that traps the bracket ear or
  shell rib), the rocker pin in the arm, and the crank pin in the coupler (so each coupler is held
  between the arm at one end and the crank at the other). The M3 screws go in from the front, through
  the cover and its bearing boss, into the crank hub.
- **Geometry:** link length, lean and the crank/coupler geometry are the real ones, so the motion
  is the same. The inner pivot sits 1/8 in (full size) further out so the wider links clear each
  other, and the tail station is 1.2 in further forward, where the shell is wider.
- **Left out:** bearing plate, slider, return pulley, cables, rear drive (the rear and tail links
  follow through the shell), vents, the axle bracket.

## Files

| File | What it is |
|---|---|
| `demo_lib.py` | The demo model: the real model plus the changes above |
| `export_stl.py` | Writes one STL per printed piece (mm, 1:4) plus `manifest.json` with sizes and hardware |
| `democheck.py`, `dshscan.py`, `dscan.py` | Clash checks |
| `render_demo.py` | The animation |
| `stl/` | The printed pieces, oriented for printing |
| `parts-list.csv` | Pieces to print and hardware to buy |
| `NOTES.md` | What the demo teaches about the real design |

Regenerate with `python3 export_stl.py stl` (CadQuery; the real library is found in
`../fairing-locks/src`).

## Printing

- PLA or PETG, 0.4 mm nozzle, 0.2 mm layers; plates and gears at 100% infill or at least four
  walls. Print the keel strip (`Seal73_*`) in TPU.
- Holes are drawn by job. **Press holes** (2.0 mm: every hole in a link plate, and the crank-pin hole
  in each coupler) print a little small; don't drill them. Press the pin in with a vise. Try one spare
  plate first: if a pin goes in loose, a drop of thin CA in that hole only. **Running holes** (2.2 mm:
  brackets, shell ribs, the coupler's rocker-pin hole, the crank's crank-pin hole; 3.2 mm: the cover's
  axle holes) get a 2.0 or 3.0 mm drill, then work a pin round in them until it turns freely with no
  shake: slop eats the over-centre. **Tapping holes** (2.6 mm: the crank hubs) need no drill; the M3
  screw cuts its own thread.
- Pins sit inside the stack: press each one until both ends are below the outer faces, roughly the
  same amount each end.
- Supports needed under the gear rim of each crank (crank plate down, gear above) and under the
  overhang of the outer link pieces that carry the rocker arm. Shell and upper-half pieces print
  open side down with supports, or open side up with tree supports, whichever your slicer handles
  better.

## Assembly, in order

1. Glue the front and rear halves of the upper shell and of each lower shell (butt joints at the
   axle station; CA or epoxy, a strip of tape inside while it sets).
2. Glue the bulkheads and the brackets' back plates into the upper shell. The small square pad
   goes on the front bulkhead above the bracket plate; the standoff post later sits on it.
3. Hang the links: each link is two plates either side of a bracket ear (front and rear stations)
   or a printed sleeve (tail station). Press a pin through the first plate, slide on the ear, then press
   the second plate on until the joint turns freely with no end shake.
4. Fit each lower shell to its three link pairs (the rib sits between the plates at the front and
   rear, behind them at the tail).
5. Press a 6 mm pin into each outer link's arm and into the crank end of each coupler; slide each
   coupler onto its arm pin. On the bench, fit the cranks to the cover: M3 button-head screw in from
   the front, through the cover and boss, into the crank hub, until the crank turns freely with a
   little end play. Do this before the cover goes in: once it's in, there's only about 13 mm in front
   of the screw heads. Put the idler's shaft out through the nose, glue the post to the pad, then fit
   the cover over the idler shaft, with each crank's pin hole onto its coupler's pin. Press the knob on.
6. Glue the TPU keel strip to one shell.
7. Turn the knob: the shells should snap shut and stay shut when you push on them, and snap open
   and stay open. If they don't quite reach a stop, sand the boss a little.

# wonderpants

Retractable-clearance wheel pants: from a model of the Bede patent (US 3,750,986) to a
parallel-link clamshell on a scaled mold fairing, with over-centre locks, vents and catalog parts.

**Current design:** `fairing-locks/Fairing_parallel_clamshell_locks.FCMacro` (tag `pr-v08`): parallel-link
clamshell, over-centre locks at both bulkheads, band-and-drum drive on cased pull-pull cables,
designed to fail open.

![current design](fairing-locks/media/clamshell_locks.gif)

## Layout

| Folder | What's in it |
|---|---|
| `bede-patent/` | Model of the patent: original, bigger doors with a rear mechanism, then a parametric version |
| `fairing-bede-doors/` | Bede-style doors on the user's fairing, rebuilt from the mold sections |
| `fairing-clamshell/` | Hinged clamshell (whole lower half, streamwise seams only); superseded |
| `fairing-parallel/` | Parallel-link clamshell with a yoke drive; superseded |
| `fairing-locks/` | Parallel-link clamshell with over-centre locks at both bulkheads: the current design |
| `fairing-foreaft/` | Parallel study: fixed centre band, nose and tail open fore and aft on parallel links beside the tire; concept with checks, no macro yet |
| `cfd/seams/` | CFD of both designs with their parting lines modelled as grooves |
| `cfd/` | OpenFOAM case template, STL, post-processing and vent model |
| `demo/` | Printed 1:4 hand-held demo, generated from the real design (gears, knob, M2/M3 screws); STLs in `demo/stl/` |
| `docs/` | Design log, loads and sizing, CFD summary, parts list |

Each design folder has its macro at the top, `src/` with the library the macro embeds plus the
scripts that build, check and render it, and `media/` with GIFs, images and STEP files.

## Running a macro

Copy the `.FCMacro` to your FreeCAD macro folder and run it. It writes its library to your
FreeCAD user-macro folder, builds a parametric model bound to a `Params` spreadsheet, and opens a panel with a
slider, Play, clearance checks and live numbers. Change dimensions in the spreadsheet and
recompute.

The macros are generated: each embeds its library verbatim (`LIB_SOURCE`). To rebuild one after
editing `src/`, substitute `repr(library source)` for `__LIB_SOURCE__` in `src/macro_head.py`.

The check and render scripts in `src/` were written for CadQuery (the libraries run on either
FreeCAD or CadQuery) and assume the working folders they were run from; adjust paths to use them.

## History

One commit per iteration, dated when it happened. Tags: `bede-v1` … `bede-v3`, `pr-v01` …
`pr-v08`, matching the folders the macros were downloaded to, `demo-vNN` for the printed demo and
`fa-vNN` for the fore/aft study.
A commit marked `[regenerated]` was rebuilt from a saved library rather than from the file that was run. See
`docs/design-log.md` for the story of each step.

Not in the repo: the FreeCAD `.FCStd` session files (large, and every macro rebuilds its model),
and the CFD meshes and results.

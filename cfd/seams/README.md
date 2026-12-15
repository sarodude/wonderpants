# CFD with the parting lines (2026-12-14)

The earlier CFD (`docs/cfd.md`) used a smooth closed skin. Here each design's parting lines are cut
into the same skin as grooves, so the CFD sees the seams.

**How the seams are modelled**
- Each groove is the joint's gap width wide.
- It is 0.11 in deep (the shell thickness), down to the land or seal behind it.
- Inside the pant is still not modelled.

**The three surfaces**

| Surface | Seams | Gap modelled |
|---|---|---|
| `smooth` | none (baseline) | — |
| `clamshell` (`pr-v08`) | split line, both sides, full length | 0.06 in (the real gap is 0.012 in; widened to what the mesh can resolve, so conservative) |
| | keel | 0.06 in |
| `foreaft` | ring seam at y +5, round the pant | 1/8 in |
| | ring seam at y −5, round the pant | 1/8 in |
| | centre bottom edges (longitudinal, both sides) | 1/8 in |
| | tray seam under the tire | 0.2 in |

**Mesh**
- All three cases use the same mesh controls.
- Cells within 1.5 mm of any seam of either design are refined to level 8 (0.6 mm), and level 7 out
  to 4 mm. So the only difference between the cases is the grooves.
- About 0.94–1.18 M cells.
- Everything else is the `cfd/case-template` setup: half model, k-ω SST, wall functions.

## Results, 150 KIAS at 6,500 ft (case A)

| Surface | Cd | Pressure | Friction | Change | Drag per pant |
|---|---|---|---|---|---|
| smooth | 0.0396 | 0.0098 | 0.0298 | — | 3.2 lbf |
| clamshell | 0.0395 | 0.0095 | 0.0300 | −0.2% (noise) | 3.2 lbf |
| foreaft | 0.0424 | 0.0138 | 0.0286 | **+7.0%** | 3.4 lbf |

**What this shows**
- **Streamwise seams cost nothing measurable.** That is the clamshell's split line and keel.
- **Seams across the flow cost about 7%.** They are the fore/aft design's ring and tray seams.
- **Where the fore/aft drag comes from**, by station:
  - the tray seam under the tire: about +0.0019, two thirds of the increase;
  - the front ring: about +0.0009;
  - the rear ring: about +0.0010;
  - the longitudinal centre edges: nothing measurable.
- The extra drag is pressure drag. The grooves face the flow, and the Cp in them reaches −2.6.
- At 225 KIAS the same 7% would be about 0.5 lbf per pant. That is scaled from case A, not run.

**Caveats**
- These are open grooves: no seal is fitted.
  - A seal strip filling the gap flush would recover most of the fore/aft penalty.
  - So would a narrower tray seam: it is 0.2 in only because the over-centre hump closes it by
    0.12 in.
  - Neither is run yet.
- Wall functions (y+ about 50) don't resolve the flow inside a 3 mm groove. Treat the deltas as
  indicative.
- The mesh alone was worth about ±5% in the earlier mesh check. The +7% here is a difference
  between cases on the same mesh, so it is more reliable than the absolute numbers.
- **Convergence:**
  - The smooth and fore/aft cases met the residual targets: 442 and 419 iterations.
  - The clamshell case stalled with the pressure residual at 4.5e-5 (target 1e-5). It was
    post-processed at iteration 500 and again later; see `results.md`.
- No gear leg, vents, or aircraft. Zero angle of attack and sideslip.

## Running it

Make the surfaces first; this needs CadQuery and the two libraries:
```
python3 make_seam_stl.py
```

Make the cases; `B225` is also available:
```
python3 make_cases.py A150
```

Mesh and solve each case (`NP` = cores). The Debian OpenFOAM needs
`WM_PROJECT_DIR=/usr/share/openfoam` and `FOAM_ETC=/usr/share/openfoam/etc`.
```
./run_case.sh cases/foreaft__A150 NP
```

Get the forces (`ofpost.py` wants a binary mesh and ASCII fields; this converts):
```
./post_case.sh cases/foreaft__A150
```

On the PC, with 16 cores, each case should take well under an hour. Here, on 2 cores, it took
about an hour each.

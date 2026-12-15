# Seam CFD results, case A (150 KIAS, 6,500 ft)

| Surface | Iterations | Cd | Cd pressure | Cd friction | Cp min | Cells |
|---|---|---|---|---|---|---|
| smooth | 442 (converged) | 0.03959 | 0.00980 | 0.02978 | −0.66 | 0.94 M |
| clamshell (pr-v08 seams) | 500 | 0.03951 | 0.00949 | 0.03002 | −0.72 | 1.18 M |
| clamshell (pr-v08 seams) | 750 (p residual stalled at 4.5e-5) | 0.03944 | 0.00948 | 0.02996 | −0.72 | 1.18 M |
| foreaft | 419 (converged) | 0.04236 | 0.01377 | 0.02859 | −2.60 | 0.99 M |

Cd on the full-pant frontal area (half model, 0.049815 m² per half), as in docs/cfd.md.

**Drag by station (Cd contribution, y in inches, + = forward):**

| Station | smooth | foreaft | Change |
|---|---|---|---|
| −6 … −4 (rear ring) | 0.02395 | 0.02494 | +0.00099 |
| −1 … +1 (tray seam) | −0.00594 | −0.00407 | +0.00187 |
| +4 … +6 (front ring) | −0.02747 | −0.02662 | +0.00085 |
| rest | — | — | −0.0009 (noise and side edges) |

# 01 — Requirements

## R1. Media (see `params/media.yaml`)
- A3 (landscape on the bed), A4, A5, A4 drawing sheets (0.15–0.35 mm thick).
- Indian notebooks: Classmate long book (297 × 210), Classmate spiral B5 (240 × 180), small notebooks (~190 × 155), stitched or spiral, up to ~20 mm thick.
- Any sheet the camera can see inside the paper zone. The size catalogue only gives it a name.
- Pre-printed forms, such as exam forms, envelopes and cheque leaves, via templates. Text fields only, never signatures.

## R2. Work area (machine coordinates, mm)
| Item | Value |
|---|---|
| Pen travel X × Y × Z | 460 × 360 × 45 |
| Paper zone | x 15–445, y 40–350 (430 × 310) |
| Priming strip (dry-pen revival) | x 15–200, y 6–30 |
| Tallest object on bed (incl. coil) | 30 |
| Machine footprint (frame ring) | 610 × 600, plus electronics bay at the rear |

## R3. Precision targets (measured on the real machine, see docs/09)
| Metric | Target |
|---|---|
| Repeatability (return to same point, 50×) | ≤ 0.05 mm |
| Absolute accuracy over A3 after calibration | ≤ 0.2 mm |
| 200 mm square, diagonal difference | ≤ 0.2 mm |
| 50 mm circle, roundness error | ≤ 0.15 mm |
| Backlash / reversal error | ≤ 0.03 mm |
| Z contact repeatability | ≤ 0.02 mm |
| Contact detection force | adjustable 3–20 gf |
| Writing force range | 30–150 gf, controllable during a stroke |
| Pen lift (1.5 mm up and down) | ≤ 80 ms |
| Writing speed without visible ringing | up to 60 mm/s |
| Paper position from camera | ≤ 0.5 mm (after height refinement) |

## R4. Smart pen features (hardware must support them now; software comes in later phases)
1. **Contact sensing.** The pen knows the moment it touches paper and how hard it is pressing.
2. **Adaptive height.** Each pen-down measures the real surface height, which builds a live height map. This handles curved notebook pages and thick stacks. Measuring happens on strokes that are written anyway, so it leaves no extra dots.
3. **Ink verification.** The nib camera checks that ink appears behind the nib, and the overhead camera checks whole lines afterwards.
4. **Dry-pen revival.** If no ink is detected, the machine goes to the priming strip, scribbles with a bit more force, re-checks, and comes back. After 3 failures it pauses and reports "pen dry/empty".
5. **Paper finding.** The overhead camera finds the sheet, its size, rotation, ruled lines, margin line, spiral coil and any form fields.
6. **Pressure realism.** Z modulates force along a stroke for human-like ink density.

## R5. Look and feel ("premium")
- Black anodised extrusion, matte black printed covers, one accent colour (to be chosen from renders).
- Hidden wiring: cable chains on X and Y, rear electronics bay, single power inlet with a switch and fuse.
- Neutral-white (5000 K, CRI > 90) diffused LED light on the camera bridge, which also gives the camera consistent lighting.
- No visible zip-tie mess. Every cable path is designed in CAD.

## R6. Machine split
| Unit | Job |
|---|---|
| Laptop (RTX 3050) | Handwriting style engine. Outputs stroke paths plus a pressure profile as a job file. |
| Raspberry Pi 4 | Receives jobs over LAN, runs cameras, plans pen-downs, streams G-code, watches force and ink, runs the safety logic and web UI. |
| ESP32 + FluidNC | Motion only (X, Y, Z, homing, probe input). |
| Arduino Uno (sense board) | Hall sensor → contact signal + force stream. |

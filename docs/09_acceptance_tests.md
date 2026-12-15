# 09 — Acceptance tests

Record every result in `tests/results.md` with the date, the numbers and a photo. "It looks fine" is not a result.

## Virtual (before printing)
| ID | Test | Pass |
|---|---|---|
| V0 | `python3 tools/check_params.py` | ALL PASS |
| V1 | Belt loop length over a 50 × 50 grid | variation < 0.01 mm |
| V2 | Varying belt segments parallel to rails | ≤ 0.1 mm |
| V3 | Belt clearance | ≥ 2 mm everywhere |
| V4 | Collision sweep | 0 intersections, min clearance ≥ 2 mm |
| V5 | Kinematics round trip | < 1e-9 mm |
| V6 | Toolhead mass | ≤ 450 g |
| V7 | Every printed part fits the print volume, with no supports on precision faces | yes |
| V8 | Screw-length asserts (MGN12 ≤ 3.5 mm engagement, etc.) | all pass |

## Physical — one subsystem at a time, in this order
| ID | Test | Method | Pass |
|---|---|---|---|
| H1 | Tolerance coupon | calipers | fits match params within 0.1 |
| H2 | Frame squareness | measure ring diagonals | difference ≤ 0.3 mm |
| H3 | Rail parallelism (Y rails) | dial gauge or feeler along the length | ≤ 0.1 mm |
| H4 | Each motor alone (no belts) | FluidNC jog, listen and feel | smooth, correct direction |
| H5 | Belt tension match | phone tuner, pluck the same span | A and B within 3 Hz |
| H6 | Steps/mm | 100 mm and 400 mm moves, measured | error ≤ 0.1% |
| H7 | Repeatability | go to a point 50× from random directions, mark with a fine pen, view under phone macro | ≤ 0.05 mm |
| H8 | Square and circle | draw a 200 mm square and a 50 mm circle, measure | diagonals within 0.2, roundness ≤ 0.15 |
| H9 | Backlash | approach a line from both sides | ≤ 0.03 mm |
| H10 | Ringing | write zig-zags at 20/40/60 mm/s, inspect | no visible waves at 60 |
| H11 | Z probe | 20 contacts at one point | spread ≤ 0.02 mm |
| H12 | Force calibration | kitchen scale, 0–150 gf | fit error ≤ 3 gf |
| H13 | Pen lift timing | log 100 lifts | ≤ 80 ms up and down |
| H14 | Camera calibration | dot-grid residual | ≤ 0.3 mm |
| H15 | Paper finding | 10 placements of A4, A5, a notebook | position error ≤ 0.5 mm |
| H16 | Ink check | write with a pen that's almost dry | INK_MISSING raised within 5 mm, revival works |
| H17 | Endurance | write 5 A4 pages non-stop | no missed steps (compare start/end marks), no thermal drift > 0.1 mm |

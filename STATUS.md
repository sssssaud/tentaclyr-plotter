# STATUS — TENTACLYR Plotter Mk1

Session save-file. Re-read at session start; update + commit after each meaningful step.

## Now
Phase 1 DONE (2026-12-15). Next: Phase 2 (frame + motion CAD) — waiting for Saud's OK. docs/11 Q12 (belt-line X positions → motor mounts) needs a decision early in Phase 2.

## Done
- 2026-12-15 Spec pack v0.1 unzipped and read in full. V0 `tools/check_params.py`: ALL PASS (38/38).
- 2026-12-15 Spec review: 5 inconsistencies found and logged with their arithmetic as docs/11 Q10–Q14.
- 2026-12-15 Decisions (Saud): purchased-part data goes in `params/parts.yaml` (option A); project lives at `~/Desktop/Projects/tentaclyr-plotter`; public repo `sssssaud/tentaclyr-plotter`.

## Phase 1 steps
- [x] 1.0 repo: .gitignore, STATUS.md, docs/11 Q10–Q14, git init, first commit, GitHub push
- [x] 1.1 env: uv venv (Python 3.12) + CadQuery stack; smoke test cube → STEP/STL → trimesh volume 1000
- [x] 1.2 `params/parts.yaml` + `cad/params.py`; V0 still 38 PASS
- [x] 1.3 extrusions 2040 / 2020 (P8)
- [x] 1.4 NEMA 17 + pancake (P1, P2)
- [x] 1.5 MGN12H / MGN7H + rails (P3, P4)
- [x] 1.6 GT2 belt, 20T pulley, idlers (P5–P7)
- [x] 1.7 T8 screw, nut, coupler (P10, P11)
- [x] 1.8 electronics + sensors: camera (P9), magnet (P13), Pi 4 (P15), PSU (P20) modelled. Skipped until a dimension exists: P12 thickness, P14 raw stock, P16 hole Ø/thickness (Q16), P17 (Q1), P18 height, P19, P21 length
- [x] Phase 1 gate: V0 ALL PASS · pytest 282 passed · 253/253 features within 0.01 mm · 21/21 models have STEP + preview · 51 MEASURE rows printed by `cad/export.py`

## Blockers
- None for Phase 1. Phase 0 measurements (docs/11 Q1–Q9) are Saud's.

## Verified facts
- 2026-12-15: step 1.8 — Pi 4 board from the official drawing RP-008343 (85 x 56, r 3.0, 4 x Ø2.7 on 58 x 49 at 3.5 from the edges; parts up to Z 16.0 carried as refs, not geometry); camera from the CM3 product brief p.4 (PCB 1.12, lens block 10.8 square, 12.4 envelope); magnet and PSU as MEASURE boxes. 28 features within 0.01 mm (253/253 total). Mutation (Pi corner fillet +0.1) failed exactly the 1 corner-radius row. Pi board thickness 1.6 is a placeholder (Q16).
- 2026-12-15: step 1.7 — T8 screw (Ø8 x 100, no threads), brass nut (flange, 4 holes on PCD 16), 5->8 coupler (bores split at half length, placeholder). 20 features within 0.01 mm (225/225 total). Mutation (nut holes 1% out) failed exactly the 4 PCD rows. Screw length 100 still conflicts with the toolhead envelope (docs/11 Q13).
- 2026-12-15: step 1.6 — pulley + toothed/smooth idlers as clearance envelopes (flange OD cylinder, belt-width groove to tip/contact Ø, centred placeholder); hub/flange split and set screws not in docs/02. Pitch Ø kept as refs['pitch_point']. Belt = 100 mm sample strip (paths swept in Phase 2/5). 24 features within 0.01 mm (205/205 total). Mutation (groove +0.05 up) failed exactly the 3 groove-centre rows.
- 2026-12-15: step 1.5 — MGN12H/MGNR12R (450, 550) + MGN7H/MGN7 rail (100). 71 probed features within 0.01 mm (181/181 total). Mutation (thread holes +0.05 deep) failed exactly the 8 thread-depth rows. Spec gap: E=10 can't be symmetric on 450/550 rails (430/25 not whole) -> symmetric E=12.5, MEASURE; MGN7 E not given (source page 403) -> largest symmetric pattern with E >= counterbore radius = 5, MEASURE. Ball grooves, seals, running clearance not modelled.
- 2026-12-15: step 1.4 — NEMA 17 + pancake (face z=0, shaft +Z, flat +X). 48 probed features within 0.01 mm (110/110 total). Mutation (hole square +0.1 in X) failed exactly the 8 hole-centre-x rows. Mass unknown (weigh). SVG previews now rotated 180° about the view axis: OCC drew +Z down for every iso direction tried.
- 2026-12-15: step 1.3 — extrusions modelled from docs/02 P8 + the linked haluminium datasheet (slot opening 6.2, depth 6.1). `cad/export.py`: 62/62 probed features within 0.01 mm (max |delta| 0.0001 = probe resolution); STEP + SVG in out/. Mutation (side slots +0.05) failed exactly the 10 side-slot opening rows. Slot T-cavity/inner hollows not modelled (no source); mass from datasheet kg/m. Vendor conflict logged: datasheet centre hole φ5 vs our Ø4.2 for M5 taps (docs/11 Q15).
- 2026-12-15: step 1.2 — `params/parts.yaml` holds every docs/02 number (same units); machine.yaml `parts:` removed, check_params reads parts.yaml and derives the 20T pitch Ø = teeth x pitch / pi. V0 output byte-identical before/after (40 lines). `pytest -q`: 8 passed; mutation test (MGN12H W 27 -> 28) caught by 2 tests.
- Not in docs/02, so `null` until sourced/measured: MGN7 rail end distance, Camera Module 3 hole positions (official drawing doesn't dimension them), DRV5055 thickness, Uno hole Ø, endstop (all), endoscope length. Placeholders take the worst-case end of docs/02 ranges.
- 2026-12-15: repo public at github.com/sssssaud/tentaclyr-plotter, first commit `288b2b3`.
- 2026-12-15: .venv = CPython 3.12.13, cadquery 2.8.0 (OCP 7.9.3.1.1), manifold3d 4.0.0, trimesh 5.2.5, numpy 2.5.5. `pytest -q`: 2 passed (cube STEP/STL round trip = 1000 mm³ exact, manifold intersection = 500 mm³). V0 ALL PASS in the venv.
- 2026-12-15: check_params 38/38 PASS on the unmodified spec pack.

# STATUS — TENTACLYR Plotter Mk1

Live save-file (format: end of docs/12). Resume rule: read `CLAUDE.md`, then this file, then continue the next task. Never redo finished work.
Mode: **autonomous** (Saud, 2026-12-16): execute docs/12 Phase 1 → Phase 8 handover without stopping between tasks.

## Current phase / task
Phase 2 — Frame and motion. 2.0–2.2 + 2.5 done. Next: task 2.3 X-joints.

## Done (with proof: test names, files)
- 2026-12-15 Spec pack v0.1 read in full. `tools/check_params.py` (V0): ALL PASS 38/38 (still ALL PASS after every task).
- 2026-12-15 Spec review: 5 inconsistencies logged with arithmetic → docs/11 Q10–Q14 (later Q15, Q16).
- 2026-12-15 Repo public: github.com/sssssaud/tentaclyr-plotter (first commit `288b2b3`).
- 2026-12-15 1.1 Environment: `.venv` CPython 3.12.13 via uv; `requirements.txt` pinned + commented (cadquery 2.8.0 / OCP 7.9.3.1.1, pyyaml 6.0.5, numpy 2.5.5, trimesh 5.2.5, manifold3d 4.0.0, pytest 9.2.0). Proof: `tests/test_env_smoke.py` (cube STEP/STL round trip = 1000 mm³ exact, manifold intersection = 500 mm³).
- 2026-12-15 1.2 `params/parts.yaml` (every docs/02 number, same units) + `cad/params.py` (one loader; `part()` merges `base:`; null → ValueError). Proof: `tests/test_params.py` (transcription test: every non-MEASURE number appears in its docs/02 section; null raises; pancake inherits flange). V0 output byte-identical after moving `parts:` out of machine.yaml.
- 2026-12-15 1.4 Purchased-part models in `cad/parts/` (21 models), each with `refs` (named points) and a `measure` list:
  - `extrusion.py` 2040 × 600/570, 2020 × 600 (P8, slot opening 6.2 / depth 6.1 from the haluminium datasheet)
  - `motors.py` NEMA 17 + pancake (P1, P2)
  - `rails.py` MGN12 rail 450/550 + MGN12H, MGN7 rail 100 + MGN7H (P3, P4)
  - `belt_drive.py` 20T pulley, toothed + smooth idler (clearance envelopes), GT2 belt sample (P5–P7)
  - `z_drive.py` T8 screw, brass nut, 5→8 coupler (P10, P11)
  - `electronics.py` Camera Module 3 Wide (product brief p.4), Pi 4 (official drawing RP-008343), magnet, LRS-150-24 box (P9, P13, P15, P20)
- 2026-12-15 1.5 Proof: `tests/test_parts.py` — every model `isValid()`, every probed feature within 0.01 mm. Features are measured off the solid (`cad/model.py: boundary()` bisection on `isInside`, 1e-4 mm), not read back from params. `python3 cad/export.py` → **253/253 features within 0.01 mm**, STEP + iso SVG per model in `out/`. pytest: 282 passed. One deliberate mutation per module failed exactly the predicted rows (W 27→28; side slots +0.05; hole square +0.1; thread depth +0.05; groove +0.05; nut PCD ×1.01; Pi fillet +0.1), each restored byte-for-byte.
- 2026-12-15 STEP header timestamp pinned in `cad/export.py`: two exports are byte-identical (clean git diffs).
- 2026-12-16 Spec pack v0.2 merged: docs/10, docs/12, PROMPT, README copied; CLAUDE.md = v0.2 rules + parts.yaml lines; machine.yaml version 0.2.0 (its only change).

- **2.0 Phase 2 start values** — `belt_x_inner` 516, `joint_idler_dy` −17.5, `joint_half_depth_y` 27, `rear_idler_y` 454, `motor_pulley_y` 487; GT2 tooth 0.75 / PLD 0.254. Proof: `tools/check_params.py` ALL PASS incl. new checks "Toolhead vs joint idlers" (5.63), "Rear idlers vs gantry" (5.0), "Motor plate vs rear idler" (2.85); 391 tests pass.
- **2.1 Frame ring** — `cad/assembly.py` (`Placed`, `at()`, `frame()`, `build()`), `cad/parts/frame_parts.py` (base panel, steel + vinyl cut to the ring opening, rubber feet, 2040 corner bracket envelope), `cad/model.py` `gap()`/`overlap()`; `out/step/assembly.step` + `assembly_iso/top.svg`. Proof: `tests/test_frame.py` 7 tests (footprint 610 × 600 × 40, diagonals ≤ 0.3, butt joints touch with 0 overlap, sheets fill the opening exactly, bed surface z 0.9, feet carry the panel, every bracket bridges one side + one cross beam, no frame part overlaps another); 353/353 features; mutation front beam +0.5 → sheet-fit + no-overlap tests fail (restored, `cmp` OK). 418 tests.
- **2.2 Rails, beam, carriages** — `cad/assembly.py` `gantry(p, x, y)`, `carriage_y()`. Proof: `tests/test_gantry.py` 31 tests at 5 poses (corners pen-up, centre pen-down): docs/03 height stack (carriage top 53, beam 59–79, X rail 63–75, X block 55.5–82.5), carriages follow the pen (cy = y + 53, range 53…413), blocks stay on their rails, beam ends land on the Y carriages, seated parts touch with 0 overlap, X block clears the beam face by H1 = 3, no moving part overlaps a fixed one. Mutation pen-offset sign → 10 fail (restored).
- **2.5 Belt geometry** — `cad/belts.py`: docs/03 §5 topology as wheel order + turn direction; idler kind from topology (turns like the motor → teeth touch → toothed: 6 toothed + 2 smooth, the joint A-right and B-left idlers are smooth); pitch radii toothed 6.366 / smooth 6.476; wheel centres from x_i (front-right idler + motor A at x 522.476, axles + rear-right at 509.634, left mirrored about x 230); clamps at pen x ± 25 on each X-run's tangent line; exact tangent runs + wraps for any pose; motor coordinates a/b. Each loop 2083.50 mm (two = 4.17 m of the 5 m buy). Proof: `tests/test_belts.py` 10 tests (constant loop length on a 5 × 5 grid, da = dy − dx / db = dy + dx at 20 random poses to 1e-9, golden rule ≤ 0.1 mm, BOM idler counts, smooth radius, docs/03 reference geometry + mirror, planes, x_o clears the joint flanges ≥ 2, 5 m purchase, no crossing). Mutation: front idler at x_i + Dp/2 (ignoring the smooth idler) → golden rule 0.1097 + loop/CoreXY tests fail (restored).

## Phase 1 gaps vs docs/12 (do these first)
- [x] 1.1b `scripts/setup.sh` — proof: fresh `git archive` copy, `setup.sh --clean` → venv in 8 s, V0 ALL PASS, smoke tests 2 passed
- [x] 1.2b skeleton `sim/`, `node/`, `vision/` (+ existing cad/, firmware/, tests/, out/); `cad/params.py` frozen — proof: tests/test_params.py::test_params_are_frozen, ::test_missing_key_fails_loudly_with_its_path, ::test_null_part_value_is_still_probeable; 285 passed; re-export byte-identical
- [x] 1.3 `build_all.py` (check_params → CAD/exports → tests → report → renders; `--fast` skips renders; logs in out/reports/) — proof: `python3 build_all.py --fast` exit 0; mutation pulley_teeth 20→21 stops at check_params (76.19 steps/mm) with exit 1
- [x] 1.4b NEMA 17 `body_len` parameter; new models: Uno, TMC2209 (`electronics.py`), DRV5055, optical endstop, endoscope, magnet (`sensors.py`), M3 × 6/8/10/12/16/20 + M5 × 8/10/12 screws, M3/M5 T-nuts, M3 insert (`fasteners.py`); `hole_xyd()` probe helper
- [x] 1.5b proof: `python3 build_all.py --fast` → **338/338 features within 0.01 mm**, **391 tests passed** (incl. test_nema17_body_length_is_parametric, test_rails_and_extrusions_take_any_length). Mutations: endstop gap +0.1 → 1 row; screw heads +0.05 r → 9 head-dia rows; Uno holes +0.1 x → 4 rows; all restored
- **Phase 1 DONE vs docs/12 (2026-12-16).**

## Next 3 tasks
1. 2.3 X-joints with stacked idlers (printed, mirrored; axle nut pocket in front of the beam)
2. 2.4 rear corner blocks (motor mount + rear idler), front idler tensioners, motor covers
3. 2.6 endstop mounts X-min / Y-min (Z-max with the toolhead in Phase 3)

## Open MEASURE placeholders
Questions for Saud: docs/11 Q1–Q16 (Q10–Q16 are spec flags raised during the build). Per model (placeholder used, flagged):
- ext2040 / ext2020: lip_t (slot lip thickness, T-cavity not modelled)
- nema17, nema17_pancake: body_len, corner_chamfer, shaft_flat_depth, shaft_flat_len, shaft_len
- mgn12 rails: end (E = 12.5 symmetric; docs/02 says 10, impossible symmetric on 450/550 at pitch 25)
- mgn7 rail: end (5 = counterbore radius rule); mgn12h, mgn7h: L
- gt2_pulley_20t: flange_od, length · idlers: flange_od, width (+ contact_od smooth) · belt: thickness
- t8_nut: body_d, flange_d, flange_t, hole_d, hole_pcd, length · coupler_5_8: bore_depth, d, length
- camera_module3_wide: hole_positions (not on the official drawing), lens_center_y
- raspberry_pi4: pcb_t (1.6 placeholder) · magnet: d, t · psu: size
- Sourced placeholders (public listings, docs/02 notes): DRV5055 thickness 1.52; Uno hole Ø3.2 + board 1.6; TMC2209 board 1.5 + heatsink 9×9×12; endstop PCB 33×20, TCST2103 body 24.5×6.3×10.8, gap 3.1, slot 7 deep, tab holes Ø3.3 on 19; T-nut 10×9×4.5 with 6×1.5 tongue; insert OD = hole 4.2
- **Unsourced**: endoscope tip length 40 (docs/11 Q17)

## Saud must run (sudo/dnf commands)
(none yet — Blender is already at /usr/bin/blender; ImageMagick + Inkscape present)

## Decisions made during the build (with reason)
- Purchased-part numbers live in `params/parts.yaml`, not machine.yaml (Saud chose option A, 2026-12-15): one machine-readable copy of docs/02, transcription-tested.
- Project folder `~/Desktop/Projects/tentaclyr-plotter`, public repo `sssssaud/tentaclyr-plotter` (Saud, 2026-12-15).
- Feature checks probe the real solid (bisection), not the params: a wrong CAD operation can't pass by echoing its input.
- Rail end distance: symmetric E = 12.5 on 450/550 rails (docs/02 E = 10 can't be symmetric at pitch 25); MGN7 E = largest symmetric pattern with E ≥ counterbore radius. Both MEASURE.
- Pulleys/idlers modelled as clearance envelopes (flange OD with a belt-width groove): docs/02 gives no hub/flange split; an envelope is never smaller than the real part, so clearance checks stay safe. Belt maths uses the pitch circle (Dp = 20 × 2 / π = 12.73).
- Camera lens block runs to the 12.4 envelope (real lens is lower): clearance-safe.
- Pi 4 component stack carried as `refs["component_top"]` (Z 16.0), not geometry; overhang past the edge is Q16.
- SVG previews rotate the shape 180° about the view axis: OpenCascade draws +Z downward for this projection.
- Params are frozen read-only mappings (lists → tuples), not per-section dataclasses: same guarantee docs/12 asks for (immutable, missing key fails loudly with its YAML path) without repeating every YAML key in code, and the Phase 1 dict access stays.
- Parts docs/02 lists without numbers (endstop, TMC2209 height, DRV5055 thickness, Uno holes, T-nuts, inserts): placeholders taken from the maker's datasheet or a common listing, cited in docs/02, flagged MEASURE — a cited number beats an invented one, and build_all.py regenerates after measuring.
- Screw heads: ISO 4762 (M3 Ø5.5 × 3, M5 Ø8.5 × 5) — a standard, not a placeholder.
- Extrusion slot: opening 6.2 and depth 6.1 are exact (datasheet); the inner T-cavity has no source, so it isn't modelled (lip_t MEASURE). T-nuts and screw tips are checked against the slot depth instead.
- Sensors split into `cad/parts/sensors.py` (magnet moved there): one module per family.
- STEP header timestamp pinned to 1970-01-01: unchanged geometry → byte-identical files.
- Q12 resolved: x_i = 516 = the smallest value whose joint idler flanges clear the toolhead at x 460 by 5 (460 + 35 + 5 + 9 + 6.37 = 515.4). Motors then sit at x ≈ 522.5 and overhang the 610 ring by ≈ 8.6 mm per side (≈ 627 wide with motors). docs/01 R2's 610 × 600 is the frame ring; the motors are outside it, like the electronics bay. Not a contradiction, logged here.
- Joint idler axle 17.5 mm in front of the Y-carriage centre (not over the X beam): the M5 axle nut sits in a printed pocket below the idlers, and over the beam there is no room for it (beam top z 79, idler B bottom z 85.5). Keeps the rear half of the beam top free for the X cable chain (docs/03 §8). Joint grows to ±27 in Y, so the rear idlers move to y 454 and the motors to y 487 (motor B's plate must clear the rear-left idler, which sits on its belt plane).
- Smooth idlers ride the belt's back: pitch radius = contact_od/2 + 0.376 (2GT profile), not Dp/2. belts.py uses each idler's real pitch radius so every Y-run stays parallel to its rail.
- CAD z = 0 is the base-panel top = ring bottom, so every frame height in machine.yaml holds as written. The bed surface (vinyl top) is then at CAD z 0.9 (steel 0.8 + vinyl 0.1). Machine Z = 0 is found by probing anyway (docs/03 §1), so the offset only shifts the pen's CAD height.
- Task order 2.1 → 2.2 → 2.5 → 2.3 → 2.4 → 2.6 → 2.7: the joints and idler blocks are positioned from belts.py, so it comes first.
- Pen axis on the X carriage's centre line in X (not in the spec; the belt clamps at pen x ± 25 are symmetric about it). Phase 3 may offset it; the toolhead then carries the offset.

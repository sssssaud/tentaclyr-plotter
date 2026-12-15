# 12 — Execution plan (Claude Code follows this top to bottom)

Each phase lists **tasks → files → proof**. A phase is done only when its proof passes.
After every task: update `STATUS.md`, run the tests, commit, and push. Then move straight to the next task.

---

## Phase 1 — Foundation and purchased parts
1. **Environment.** Create the venv per docs/07 with Python 3.12 via `uv`. Write `requirements.txt` (pinned) and `scripts/setup.sh`.
   If a system package is missing, write the exact `sudo dnf ...` line into `STATUS.md` under "Saud must run", and continue with everything else.
2. **Skeleton.** Create `cad/`, `sim/`, `node/`, `vision/`, `firmware/`, `tests/`, `out/`, plus `cad/params.py`.
   `params.py` loads both YAMLs into frozen dataclasses and fails loudly on missing keys.
3. **One-command build.** `build_all.py` (or a Makefile) runs: check_params → CAD → exports → virtual tests → reports → (optional) renders. Flags: `--fast` skips renders.
   This is how Saud regenerates everything after measuring.
4. **Purchased-part models** in `cad/parts/` exactly per docs/02: NEMA 17 (parametric body length), pancake NEMA 17, MGN12H block + rail (any length), MGN7H block + rail, GT2 pulley, toothed and smooth idlers, 2040 and 2020 extrusion (correct slot profile, any length), T8 screw + nut, coupler, Camera Module 3 Wide, Pi 4, Uno, TMC2209 stepstick, optical endstop, DRV5055 TO-92, magnet, LRS-150-24 box, endoscope, M3/M5 screws, T-nuts, heat-set inserts.
   Each model exposes named reference points (e.g. `top_center`, `hole_pattern`) and a `MEASURE` list.
5. **Proof:** `tests/test_parts.py` measures every model's bounding box, hole pattern and key diameters with CadQuery, and asserts them against the docs/02 values (tolerance 0.01 mm).

## Phase 2 — Frame and motion
1. Ring: 4 × 2040 + corner brackets, base panel, steel sheet + vinyl (thin bodies), rubber feet.
2. Y rails on the side beams, X beam + X rail, Y carriages, X carriage, at any (x, y) pose.
3. X-joints (printed): carry the beam ends and the stacked joint idlers on M5 axles supported top and bottom. Leave the ≥ 2 mm pass-through gap for the outer belt line (docs/03 §5).
4. Rear motor mounts A and B (motor shaft down, pulley at its belt plane, printed cover), rear idler blocks, front idler tensioner blocks with a sliding M3/M5 tension screw.
5. `cad/belts.py`: generate pulley centres from docs/03 §5 (x_i, Dp rules), mirrored for the left side, and output belt path polylines for any pose.
6. Endstop mounts: X-min (on the left joint or beam), Y-min (front), Z-max (toolhead).
7. **Proof:** the assembly builds at 5 poses. Screw-length asserts pass. Every printed part has metadata (material, mass, print orientation).

## Phase 3 — Toolhead
1. Back plate on the MGN12H (screw engagement ≤ 3.5 mm asserted).
2. Z axis: pancake motor on top, coupler, T8 screw, MGN7H rail, Z carriage with a floating nut joint.
3. Flexure stage: two shim leaves (0.15 mm, parametric), clamp blocks, ±2 mm hard stops, pen carrier, magnet pocket, Hall sensor pocket with a parametric gap.
4. Pen clamp for Ø7–16, gripping ≤ 15 mm above the cone.
5. Nib-camera bracket on the Z carriage (distance and angle from docs/04 §5).
6. Belt clamps for A and B at their planes, X cable-chain anchor, Z-max endstop flag.
7. **Proof:** toolhead mass ≤ 450 g (from volumes × densities + purchased masses). Its envelope stays inside machine.yaml `toolhead` limits at Z = 0 and Z = 45.
   `sim/flexure.py` estimates leaf stiffness (beam theory, two parallel guided leaves) and shows the 50 gf/mm target is reachable with the chosen leaf size.

## Phase 4 — Bridge, bay, covers, look
1. Camera bridge (2 × 2020 uprights + crossbar, spacer blocks if needed for belt clearance) with a camera mount (±3° tilt adjust) and an LED channel.
2. Electronics bay at the rear: PSU, buck, Pi 4, ESP32 + driver carrier (placeholder box until Q1), Uno, terminal blocks, IEC inlet, fan, separated mains section, lid.
3. Cable chains X and Y (bend radius modelled), cable paths as tubes.
4. Covers: motor covers, joint covers, toolhead cover with the TENTACLYR wordmark, front bezel. Black + one accent colour.
5. **Proof:** full assembly exports to STEP and GLB, and renders in 3 accent colours (`out/renders/look_<colour>.png`).

## Phase 5 — Digital twin (docs/08)
1. `sim/kinematics.py`, `sim/planner.py` (trapezoid), `sim/belts.py`, `sim/collisions.py`, `sim/report.py`.
2. Tests V1–V8 (docs/09) as pytest tests. Write a machine report to `out/report.md` (masses, clearances, closest pairs, torque, timings).
3. Blender scripts for the 5 animations, rendered to `out/video/`. If Blender isn't installed yet, add the dnf line to "Saud must run" and continue. Renders happen once it exists.
4. **Proof:** all V-tests green, report written, videos present (or queued).

## Phase 6 — Manufacturing pack
1. Tolerance coupon STL (docs/07 §3), placed first in the print list.
2. All printed parts as STL in print orientation, plus a `print_list.csv`: part, qty, material, colour, est. grams, est. hours, notes.
3. Drawings (`out/drawings/*.pdf`) for every printed part, plus extrusion cut-and-tap drawings.
4. `out/bom.csv` + `out/shopping_list.md` (purchased parts, qty, spec to ask the seller for, MEASURE flags).
5. `out/assembly_guide.md`: steps with images from the assembly-sequence renders, screw sizes per step, and a torque/"don't overtighten" note for rails.
6. `out/wiring.md` + wiring diagram (SVG): every connection from docs/05, with pins marked TBD until Q1.
7. **Proof:** every printed part appears in print_list, BOM, drawings and the guide (a cross-check script asserts this).

## Phase 7 — Firmware and software, proven on fake data
1. **FluidNC config:** generate `firmware/fluidnc/config.yaml` from machine.yaml (pins TBD, clearly listed).
2. **Sense board:** `firmware/sense_board/sense_board.ino`. Sampling, baseline tracking, threshold, probe output, serial stream, EEPROM calibration, and a `CAL` command mode.
   Compile with `arduino-cli` (install it into the user's home, no sudo). Host-side tests for the force/threshold logic in Python.
3. **FluidNC emulator** `node/emulator.py`: a virtual serial device that speaks the FluidNC/GRBL protocol subset (ok/error, `?` status, `$H` homing, G0/G1/G38.2 probe). It uses a virtual bed height map so probes trigger realistically.
4. **Machine node** `node/` (runs on the Pi, also on the laptop with `--sim`):
   job loader (job format below), paper placement, line planning, adaptive pen-down with the live height map, G-code streaming with flow control, force monitor, safety rules (force > 200 gf, INK_MISSING, endstop sanity), and pause/resume.
5. **Vision** `vision/`:
   - Synthetic data generator: Blender (or OpenCV warping) renders of the bed seen from the Camera Module 3 Wide (intrinsics from docs/02). It covers random A3/A4/A5/notebook placements, rotation, ruled lines, a margin line, a spiral coil, ArUco markers, lighting changes and a sample form.
   - Modules: lens + pose calibration, paper finding, size classification, ruled-line and margin detection, coil keep-out, form registration (template + fields.json), ink coverage check, nib-camera ink check (synthetic stroke images).
   - **Proof:** on 200 synthetic images, paper corner error ≤ 0.5 mm (95th percentile), classification 100% correct, line positions ≤ 0.3 mm.
6. **Web UI** (served by the node): status, live camera with detection overlay, job queue, start/pause/stop, force graph, calibration wizards. Plain, clean and dark, and it must not look template-generated.
7. **Test-job generator** `tools/make_test_job.py`: text → simple single-stroke font → job file with small natural jitter. This lets the whole machine run before the handwriting AI exists.
8. **End-to-end sim:** test job → node (`--sim`) → emulator → recorded motion → twin animation of the pen writing on the detected sheet.
9. Hardware test helpers for Phase 8: G-code generators for H6–H10 (rulers, squares, circles, zig-zags, repeatability), force-calibration wizard, camera-calibration wizard, and a results logger into `tests/results.md`.
10. **Proof:** full pytest suite green. The end-to-end sim video exists.

## Phase 8 handover (Claude Code stops here)
Write `HANDOVER.md`: what was built, what's verified, every MEASURE placeholder still open, the exact order of Saud's steps
(measure → edit params → `build_all.py` → print coupon → order parts → print → assemble → run H-tests with the helper scripts), and the "Saud must run" commands.

---

## Job format (interface for the future handwriting AI)
`*.tjob.json`:
```json
{
  "version": 1,
  "units": "mm",
  "target": {"medium": "A4", "frame": "paper"},
  "pen": {"id": "gel_0.5", "write_force_gf": 70},
  "lines": [
    {"baseline_index": 3, "strokes": [
      {"points": [[x, y, force_gf, t_s], ...]}
    ]}
  ]
}
```
- Coordinates are in **paper frame** (mm from the paper's top-left corner, x right, y down). The node maps them to machine coordinates using the camera result.
- `force_gf` per point allows pressure variation. `t_s` gives timing (speed realism). Both are optional.
- `baseline_index` snaps a line onto a detected ruled line. It's optional, and absolute coordinates are used without it.

## STATUS.md format (keep it current, it's how sessions resume)
```
## Current phase / task
## Done (with proof: test names, files)
## Next 3 tasks
## Open MEASURE placeholders
## Saud must run (sudo/dnf commands)
## Decisions made during the build (with reason)
```

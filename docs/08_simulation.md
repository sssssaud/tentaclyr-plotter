# 08 — Digital twin: simulation and animation

Goal: prove the machine works **before** printing anything, and show how it is built, like a company design review.

## 1. Kinematic model (`sim/kinematics.py`)
- Inputs: machine.yaml + assembly reference points.
- `forward(a, b, z)` and `inverse(x, y, z)` for CoreXY (Δa = Δy − Δx, Δb = Δy + Δx, signs as configured).
- Round-trip test on 10,000 random points: error < 1e-9 mm.
- A G-code reader (G0/G1/G38.2 subset) plus a trapezoid motion planner using the machine.yaml speeds and accelerations.
  Outputs time-stamped (x, y, z, a, b) samples at 100 Hz.

## 2. Belt model (`sim/belts.py`)
- From the actual CAD pulley centres, radii (pitch line) and wrap directions, compute each belt's path length at any (x, y).
- **V1 loop-length test:** over a 50 × 50 grid of the full travel, each loop length varies < 0.01 mm.
- **V2 parallelism test:** every varying segment is parallel to its rail within 0.1 mm over its full length.
- **V3 clearance test:** each belt keeps ≥ 2 mm from every non-pulley part in every grid pose (A plane and B plane checked separately).

## 3. Collision sweep (`sim/collisions.py`)
- Poses: 21 × 21 X/Y grid × Z in {0, 10, 30, 45}, plus home, park and the four corners.
- Moving bodies: toolhead groups (fixed body + moving low parts), X carriage, X beam, joints, Y carriages, belts, cable chains (as their bend envelope).
- Static bodies: frame, rails, motors, idlers, camera bridge, electronics bay, bed, the **tallest-object box** (30 mm) over the paper zone, and a spiral-coil box on one edge.
- Use trimesh + manifold3d for intersection volumes. **V4: zero intersections, and report the minimum clearance per pair (target ≥ 2 mm).**
- Write a CSV of the 10 closest pairs so tight spots are visible.

## 4. Mass and stiffness report (`sim/report.py`)
- Sum of masses: toolhead (≤ 450 g), Y moving mass, total machine.
- Moving-mass centre of gravity relative to the X carriage centre (keep the toolhead CG within 15 mm of the rail plane in Y if possible).
- Torque check like check_params, but with real CAD masses.

## 5. Animations (Blender, rendered on the RTX 3050)
Render each as an MP4 at 1080p, 30 fps, into `out/video/`:
1. **Turntable** of the finished machine (10 s).
2. **Exploded view:** parts fly apart along their mount axes, hold, then re-assemble (15 s).
3. **Assembly sequence:** the order Saud will build it (frame → rails → gantry → belts → toolhead → electronics → covers), one step per few seconds, with captions. This doubles as the build manual.
4. **Belt path explainer:** belt A highlighted red, belt B blue, the gantry moving in X only, then Y only, then diagonally, so the CoreXY idea is visible.
5. **Writing demo:** the planner drives the twin to "write" the word TENTACLYR (simple single-stroke font) on an A4 sheet, with pen-up/down shown and the ink trail drawn on the paper.
Blender scripts live in `sim/blender/` and run headless: `blender -b -P sim/blender/render_<name>.py`.

## 6. Exit criteria for the virtual phase
V1–V4 pass, mass budget met, all animations rendered, `tools/check_params.py` ALL PASS, and Saud has watched the videos and said OK.
Only then are STLs sent for printing.

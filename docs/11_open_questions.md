# 11 — Open questions (Saud answers these; Claude Code never guesses them)

| ID | Question | How to answer | Blocks |
|---|---|---|---|
| Q1 | Which controller/driver board do you have? (ESP32 CNC shield, Arduino CNC Shield V3, MKS DLC32, other?) | Clear photos of both sides + any printed model name | Pin plan, electronics bay layout |
| Q2 | Your two NEMA 17 motors | Photo of the label (model, step angle, rated current). Calipers: body length, shaft length from the face, shaft flat depth | Motor mounts, steps/mm, driver current |
| Q3 | Print service limits | Ask them: max part size, materials (PETG/ASA/ABS), colours, nozzle size, cost per gram | Part splitting, material |
| Q4 | Budget ceiling for bought parts | A number in ₹ | Genuine vs clone rails/belts |
| Q5 | Pens you want to use | Calipers: barrel diameter near the tip, cone length, total length (3–4 favourite pens) | Pen clamp range |
| Q6 | Your notebooks | Calipers: closed thickness, coil outer diameter, page size | max_object_height, media.yaml |
| Q7 | Table space | Width × depth × height free (machine ~610 × 600, plus electronics bay, plus camera bridge ~340 tall) | Frame size, bay position |
| Q8 | ESP32 board | Photo + model (DevKit V1 30/38-pin, WROOM-32E, ...) | Pin plan |
| Q9 | After purchase: rails, pulleys, idlers, pancake motor, lead screw nut, coupler, endstops, endoscope, extrusion slot lip thickness, Camera Module 3 hole centres | Calipers on every value marked MEASURE in docs/02 | Final CAD |
| Q10 | Flexure stroke vs force (spec review F1): ±2 mm × 50 gf/mm = **100 gf** at the hard stop, but `write_force_gf` goes to 150 and the safety trip is 200 gf. Rest the pen on its lower stop (4 mm one-way → 200 gf), or stiffen the leaves? | Decide in the flexure bench test | Flexure design, Phase 3 |
| Q11 | Pen lift vs flexure deflection (F2): a lift must undo the deflection *plus* an air gap. At 150 gf that is 3 + 0.5–1 mm → **128–140 ms** round trip by check 18's own formula, vs the 80 ms target (R3). The 1.5 mm / 77 ms figure only holds up to ~50 gf. Relax the target at high force, write lighter, or raise Z accel? | Decision (Saud + Claude) | R3, check 18, Phase 3 |
| Q12 | **Resolved 2026-12-18:** `belt_x_inner` x_i = 516 (joint idler flanges clear the toolhead by 5.0), x_o = 528.7, motor A shaft at x ≈ 522.5, so each motor body overhangs the 610 ring by ≈ 8.6 mm (≈ 627 wide incl. motors, not 668: the joint keeps its upper part inboard of x_o instead of a full ±22 block). Original note: Belt-line X positions (F3): `x_i` / `x_o` are not in machine.yaml. With `joint_half_width_x` 22, belt A's return line needs x ≥ 549, so motor A's body edge is ≥ 563.8 (**28.8 mm outside the ring**, mirrored left) → machine ≥ **668 mm** wide, not 610. Check 11 only checks motor Y. | Add `x_i` to machine.yaml + an X-footprint check in Phase 2 | Phase 2, Q7 table space, camera bridge |
| Q13 | T8 screw length (F4): the fixed toolhead body spans z 50–165 (115 mm). Minus pancake body (≥ 20) and coupler (25) leaves a screw of **≤ ~82 mm**; P10 lists 100 mm, which would hang below z 50 into the notebook clearance. Cut it, or buy the integrated-screw pancake (P2 option)? | Decide before ordering | Phase 3, order list (Phase 6) |
| Q14 | Stacked joint idlers (F5): belt planes are 10 mm apart and idlers are ~9 mm wide (MEASURE) → **~1 mm** for a spacer, unchecked. If measured idlers are > 9.5 mm, widen `belt_planes_z`. | Calipers on the idlers (Q9) | Phase 2 X-joints |
| Q15 | Extrusion centre hole: this design taps **M5** into the beam ends, which needs a **Ø4.2** core hole (docs/02 P8). The haluminium 20-series datasheet shows **φ5**, which can't take an M5 tap. | Ask the seller before ordering (with Q4) | Frame joints, Phase 2 + order |
| Q16 | Owned boards (measurable now): Pi 4 board thickness + how far USB/Ethernet stick out past the edge; Arduino Uno hole Ø, board thickness, tallest part (USB-B / barrel jack) | Calipers | Pi model placeholder, Uno model (deferred), bay layout Phase 4 |
| Q17 | Unsourced placeholders: endoscope rigid tip length (P21) 40; rubber feet Ø20 × 8; bed vinyl 0.1 | Calipers on arrival | Nib-camera bracket clearance (Phase 3) |

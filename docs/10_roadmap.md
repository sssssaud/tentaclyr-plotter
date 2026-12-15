# 10 — Roadmap

Small wins first. Each phase ends with a GitHub commit and a short note in `STATUS.md`.

| Phase | What | Done when | Status |
|---|---|---|---|
| **0** | Inventory: photos + model names of boards, motor labels, caliper measurements (docs/11) | docs/11 answered, machine.yaml MEASURE values replaced | ⏳ next |
| **1** | Environment + purchased-part models (exact, from docs/02) | Each part renders, dims printed next to the datasheet values, V0 passes | ✅ done 2026-12-15 (253/253 features, STATUS.md) |
| **2** | Frame + motion CAD: ring, rails, gantry, X-joints, motor mounts, idlers, belt paths | Static assembly complete | pending |
| **3** | Toolhead CAD: back plate, Z axis, flexure pen, Hall mount, nib camera, belt clamps, chain anchors | Toolhead sub-assembly ≤ 450 g | pending |
| **4** | Camera bridge, electronics bay, covers, bed, cable chains → premium look | Full assembly renders | pending |
| **5** | Digital twin: kinematics, belts, collisions, report, 5 animations | V1–V8 pass, Saud approves the videos | pending |
| **6** | Print prep: tolerance coupon → STL export → drawings → BOM → order parts | Coupon fits confirmed, parts ordered | pending |
| **7** | Real build, subsystem by subsystem (H1 → H13) | Square + circle pass | pending |
| **8** | Vision + smart pen software (H14 → H17) | Paper finding + ink check pass | pending |
| **9** | Handwriting style engine on the laptop (separate spec) | — | later |

Realistic timeline (college alongside): Phases 0–1 take about 1 week. Phases 2–5 take 3–5 weeks. Parts shipping takes 1–3 weeks (it overlaps with Phase 5). Phase 7 takes 2–3 weeks.

## Blockers right now
1. Board identity (Q1) blocks the pin plan, but **not** CAD Phases 1–5.
2. Motor measurements (Q2) and print-service limits (Q3) block final CAD of the motor mounts and part splitting.

# 10 — Roadmap

**Claude Code runs Phases 1 → 7 by itself, end to end, without waiting for approval between phases.**
Everything in those phases is virtual (CAD, simulation, firmware, software tested on fake data), so a computer can do all of it.
Phase 8 needs Saud's hands (buying, printing, assembling). Claude Code prepares everything for it, then hands over.
The detailed task list for every phase is in `docs/12_execution_plan.md`.

| Phase | Who | What | Done when |
|---|---|---|---|
| **1** | Claude Code | Environment, project skeleton, one-command build, exact purchased-part models | Part dims match docs/02 in tests, V0 passes |
| **2** | Claude Code | Frame + motion CAD: ring, rails, gantry, X-joints, motor mounts, idlers, tensioners, belt paths | Static assembly builds, belt geometry generated from params |
| **3** | Claude Code | Toolhead CAD: back plate, Z axis, flexure pen, Hall mount, nib camera, belt clamps, chain anchors | Toolhead ≤ 450 g, fits its envelope |
| **4** | Claude Code | Camera bridge, electronics bay, covers, bed, cable chains, premium look | Full assembly renders in 3 accent colours |
| **5** | Claude Code | Digital twin: kinematics, belts, collisions, report, 5 animations | V1–V8 pass, videos rendered |
| **6** | Claude Code | Manufacturing pack: tolerance coupon, STLs, drawings, BOM + shopping list, assembly guide, wiring diagram | Pack complete in `out/` |
| **7** | Claude Code | Firmware + software, tested in simulation: FluidNC config, sense-board sketch, machine node, FluidNC emulator, vision on synthetic photos, web UI, test-job generator, full end-to-end sim run | All software tests pass on fake data |
| **8** | **Saud** (+ Claude Code scripts) | Measure → update params → rebuild → print coupon → order parts → print → assemble → H1–H17 tests | Square + circle + paper finding + ink check pass |
| **9** | Later | Handwriting style engine (separate TENTACLYR plan) plugs in through the job format in docs/12 | — |

Saud's measurements (docs/11) are **not** a blocker for Phases 1–7. Claude Code uses the flagged placeholder values.
Because everything is parametric, Saud later edits `params/machine.yaml` and runs one command to regenerate the CAD, STLs, drawings, tests and videos.

## Realistic expectations
- Phases 1–7 take many hours of agent work across several Claude Code sessions. `STATUS.md` lets each new session continue exactly where the last one stopped.
- Phase 8: parts shipping 1–3 weeks, printing about 1 week, building and testing 2–3 weeks, alongside college.

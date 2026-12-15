# TENTACLYR Plotter Mk1 — spec pack v0.1

What this is: the complete engineering spec for the machine, so Claude Code can model it **exactly** instead of guessing.

## Status
**Phase 1 ✅ done (2026-12-15) → Phase 2 next.** 0 measurements ⏳ (Saud) · **1 part models ✅** · **2 frame + motion ← next** · 3 toolhead · 4 bridge/electronics/covers · 5 digital twin · 6 print prep · 7 real build · 8 vision + smart pen · 9 handwriting engine.
Details: `STATUS.md` (session log) and `docs/10_roadmap.md` (what each phase must prove).

## How to use it
1. Unzip into your projects folder → `tentaclyr-plotter/`.
2. `cd tentaclyr-plotter && git init && git add . && git commit -m "spec pack v0.1"`, then push to a new GitHub repo.
3. Start Claude Code in that folder (plan mode). Paste the prompt from `PROMPT_FOR_CLAUDE_CODE.md`.
4. While it plans, do **Phase 0**: answer the questions in `docs/11_open_questions.md` (photos + caliper measurements).

## What's inside
| File | What |
|---|---|
| `docs/00_decisions.md` | Every major choice and why (CoreXY, rails, Z axis, force-sensing pen, cameras) |
| `docs/01_requirements.md` | Paper sizes, work area, precision targets, smart-pen features |
| `docs/02_purchased_parts.md` | Exact dimensions of every bought part with sources, plus the BOM |
| `docs/03_frame_and_motion.md` | Coordinates, frame, height stack, belt paths, homing |
| `docs/04_toolhead.md` | Z axis, floating pen (flexure + Hall sensor), pen clamp, nib camera |
| `docs/05_electronics.md` | Wiring, power, sense board, FluidNC |
| `docs/06_vision.md` | Camera calibration, paper finding, height map, forms, ink check |
| `docs/07_cad_rules.md` | CadQuery setup, print tolerances, outputs, drawings |
| `docs/08_simulation.md` | Digital twin tests + the 5 animations |
| `docs/09_acceptance_tests.md` | Pass/fail numbers, virtual and real |
| `docs/10_roadmap.md` | Phases, status, blockers |
| `docs/11_open_questions.md` | What you need to measure / tell |
| `params/machine.yaml` | **All dimensions in one place** |
| `params/media.yaml` | Paper and notebook catalogue |
| `params/parts.yaml` | docs/02 purchased-part numbers in machine-readable form (MEASURE lists, nulls fail loudly) |
| `tools/check_params.py` | 38 automatic checks (currently ALL PASS) |
| `firmware/fluidnc_config_TEMPLATE.yaml` | Motion firmware starting point (pins TBD) |

Run the checks yourself: `pip install pyyaml && python3 tools/check_params.py`

# TENTACLYR Plotter Mk1 — spec pack v0.2

What this is: the complete engineering spec **and build plan** for the whole machine.
Claude Code builds Phases 1–7 by itself: CAD, digital twin, animations, manufacturing files, firmware and software (tested on fake data).
It then hands over to you for the physical build (Phase 8).

## How to use it
1. Unzip into your projects folder → `tentaclyr-plotter/`.
2. `cd tentaclyr-plotter && git init && git add . && git commit -m "spec pack v0.2"`, then create an empty GitHub repo and push.
3. Start Claude Code in that folder (normal or auto mode, not plan mode). Paste the prompt from `PROMPT_FOR_CLAUDE_CODE.md`.
4. It works through `docs/12_execution_plan.md` on its own. If a session ends or it stops, just say **"continue"**. It resumes from `STATUS.md`.
5. Check `STATUS.md` → "Saud must run" now and then for the `sudo dnf` commands it needs (e.g. Blender).
6. Whenever you're free, answer `docs/11_open_questions.md` (photos + caliper measurements). Put the numbers into `params/machine.yaml` and run `python3 build_all.py` to regenerate everything.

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
| `docs/12_execution_plan.md` | **Every task of Phases 1–7 with files and proof**, plus the job format for the future handwriting AI |
| `STATUS.md` | Live progress. Claude Code keeps it updated so it can resume anytime. |
| `params/machine.yaml` | **All dimensions in one place** |
| `params/parts.yaml` | docs/02 purchased-part numbers in machine-readable form (MEASURE lists, nulls fail loudly) |
| `params/media.yaml` | Paper and notebook catalogue |
| `tools/check_params.py` | 38 automatic checks (currently ALL PASS) |
| `firmware/fluidnc_config_TEMPLATE.yaml` | Motion firmware starting point (pins TBD) |

Run the checks yourself: `pip install pyyaml && python3 tools/check_params.py`

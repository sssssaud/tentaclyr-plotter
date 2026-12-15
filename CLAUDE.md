# TENTACLYR Plotter Mk1 — Claude Code project instructions

## Project goal
Design a premium A3/A4 handwriting plotter **fully in 3D first**: every purchased part modelled exactly, every printed part parametric.
Prove it works in a digital twin (kinematics, belts, collisions, animations), then print and build it.
The handwriting AI comes later. This project is the machine.

## Read before doing anything
1. `docs/00_decisions.md` — locked decisions and the non-negotiable rules
2. `params/machine.yaml` — the single source of truth for dimensions
3. The doc for the phase you're working on (see `docs/10_roadmap.md`)

## Directory map
```
CLAUDE.md, README.md, PROMPT_FOR_CLAUDE_CODE.md, STATUS.md (live progress), HANDOVER.md (end of Phase 7)
docs/       00 decisions … 12 execution plan (the spec)
build_all.py  one command: checks → CAD → exports → tests → reports → renders   (to create)
node/       machine node: job runner, G-code streamer, FluidNC emulator, safety, web UI (to create)
vision/     calibration, paper finding, lines, forms, ink checks, synthetic data   (to create)
params/     machine.yaml, media.yaml, parts.yaml (single source of truth; parts.yaml = docs/02 numbers)
tools/      check_params.py (must print ALL PASS)
firmware/   fluidnc_config_TEMPLATE.yaml
cad/        params.py (the one loader), parts/, printed/, assembly.py, export.py      (to create)
sim/        kinematics.py, belts.py, collisions.py, report.py, blender/ (to create)
out/        step/, stl/, glb/, drawings/, video/, bom.csv            (generated)
tests/      test_*.py (pytest), results.md (physical test log)
```

## Stack
Python 3.12 venv (via `uv`) · CadQuery · PyYAML · numpy · trimesh + manifold3d · pytest · Blender (headless renders) · FluidNC (ESP32)
Host: Nobara Linux 44 (Fedora-based): **use `dnf`, never `apt`**. RTX 3050 6 GB.

## Commands
```bash
uv venv --python 3.12 && source .venv/bin/activate
uv pip install cadquery pyyaml numpy trimesh manifold3d pytest
python3 tools/check_params.py          # parameter checks: ALL PASS required
pytest -q                              # unit + virtual tests (V1–V8)
python3 cad/export.py                  # STEP/STL/GLB/drawings/BOM into out/
blender -b -P sim/blender/render_<name>.py
```

## Working rules
- **Autonomous mode.** Execute `docs/12_execution_plan.md` from Phase 1 to Phase 7 without stopping for approval. For each task: short plan in STATUS.md → build → test → commit → push → next.
- **Only stop for:** a sudo/dnf install (write the command under "Saud must run" and keep working on other tasks), a contradiction in the spec you can't resolve safely, or the Phase 8 handover.
  Small design decisions are yours: choose the option that best meets the requirements, then log it with the reason under "Decisions made" in STATUS.md.
- **Resume rule.** At the start of every session, and after any context reset, read `CLAUDE.md`, then `STATUS.md`, then continue the next task. Never redo finished work.
- **No magic numbers.** Dimensions come from params or the purchased-part tables in docs/02. Add new ones to machine.yaml with a comment, then re-run the checks.
- **Never guess a dimension.** Unknown → add to docs/11 and use a clearly flagged placeholder.
- **Prove it.** Every claim ("fits", "clears", "works") is backed by a check, test or render, never "should work".
- **Git:** commit at each working checkpoint with a clear message, and push to GitHub (Saud's backup).
- **sudo:** never run it with a stored password. Ask Saud to run system installs himself.
- **Guardrail:** the machine fills text fields only. No signature generation or copying, ever.
- Keep code minimal and modular: one function per part, no unused abstractions.

## Current status
Live status is in `STATUS.md`. Summary at pack time:
- Done: spec pack v0.2 merged (2026-12-16) on top of the finished v0.1 Phase 1 (21 part models, 253/253 features within 0.01 mm).
- Next: close the Phase 1 gaps against docs/12 (setup.sh, skeleton, frozen params, build_all.py, remaining part models), then Phase 2.
- Not blockers for Phases 1–7: Saud's measurements (use flagged placeholders) and board identity (pins stay TBD).

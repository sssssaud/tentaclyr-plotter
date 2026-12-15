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
CLAUDE.md, README.md, PROMPT_FOR_CLAUDE_CODE.md, STATUS.md (create)
docs/       00 decisions … 11 open questions (the spec)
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
- **Plan first.** For each phase: plan → Saud confirms → build → test → commit. One subsystem at a time.
- **No magic numbers.** Dimensions come from params or the purchased-part tables in docs/02. Add new ones to machine.yaml with a comment, then re-run the checks.
- **Never guess a dimension.** Unknown → add to docs/11 and use a clearly flagged placeholder.
- **Prove it.** Every claim ("fits", "clears", "works") is backed by a check, test or render, never "should work".
- **Git:** commit at each working checkpoint with a clear message, and push to GitHub (Saud's backup).
- **sudo:** never run it with a stored password. Ask Saud to run system installs himself.
- **Guardrail:** the machine fills text fields only. No signature generation or copying, ever.
- Keep code minimal and modular: one function per part, no unused abstractions.

## Current status
- Done: spec pack v0.1 (decisions, params, part dimensions, layout, toolhead, electronics, vision intent, CAD rules, sim plan, tests, roadmap). check_params ALL PASS.
- Done: Phase 1 (2026-12-15): .venv CadQuery stack, `params/parts.yaml`, 21 purchased-part models in `cad/parts/`, `cad/export.py` → 253/253 features within 0.01 mm, 282 tests. Details in STATUS.md.
- Next: Phase 2 (frame + motion CAD) after Saud's OK; Phase 0 measurements (docs/11) run in parallel.
- Blockers: Q1 board identity (pin plan only), Q2 motor measurements, Q3 print-service limits, Q12 belt-line X positions (motor mounts, Phase 2), Q10/Q11 flexure force vs pen-lift time (Phase 3).

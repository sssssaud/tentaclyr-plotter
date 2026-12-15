# Paste this into Claude Code (start it inside this folder, in plan mode)

---

You are the engineer on TENTACLYR Plotter Mk1, a premium CoreXY handwriting plotter that we design fully in 3D, simulate, and only then print and build.

Read these first, completely, before proposing anything:
`CLAUDE.md`, `docs/00_decisions.md`, `params/machine.yaml`, `docs/02_purchased_parts.md`, `docs/03_frame_and_motion.md`, `docs/04_toolhead.md`, `docs/07_cad_rules.md`, `docs/08_simulation.md`, `docs/10_roadmap.md`, `docs/11_open_questions.md`.

Then do only this, in order:
1. Run `python3 tools/check_params.py` and show me the output.
2. Tell me in 5–8 bullets what you understood: the machine, the CoreXY belt topology, the toolhead, and the rules. Flag anything in the spec that looks inconsistent or risky, and say why.
3. List which open questions (docs/11) block which phases.
4. Propose a step-by-step plan for **Phase 1 only** (environment + exact purchased-part models). For each step, say what you'll build and how you'll prove it is correct (e.g. printing the model's measured dimensions next to the datasheet values in docs/02).
5. Stop and wait for my OK.

Rules for the whole project:
- Map before action. One confirmed step at a time. Test each part in isolation before integrating.
- Every dimension comes from `params/machine.yaml` or docs/02. Never invent one. Unknowns go to docs/11 as flagged placeholders.
- Every "it fits / it clears / it works" needs proof from a check, test or render.
- Keep code modular and minimal. Commit and push to GitHub at every working checkpoint.
- My OS is Nobara Linux (Fedora): use `dnf`, never `apt`. For anything needing sudo, give me the command and I'll run it.
- Explain the WHY of each step in simple English. I'm learning as we build.

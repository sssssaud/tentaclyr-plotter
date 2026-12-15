# 00 — Locked decisions (read first)

TENTACLYR Mk1 is a premium A3/A4 handwriting plotter, built from scratch.
It is designed fully in 3D, simulated as a digital twin, then 3D printed and assembled.
The handwriting-style algorithm comes **after** the hardware passes its tests.

| # | Decision | Why |
|---|----------|-----|
| D1 | **CoreXY kinematics, stacked belts (no crossing)**, Voron/UMMD style | Both motors stay fixed, so only the light toolhead moves. That gives the smoothest curves, which matter most for letters. |
| D2 | **MGN12H linear rails** on X and Y (3 rails) | Zero wobble, premium feel, far better than V-wheels or rods. |
| D3 | **GT2 6 mm belts (genuine Gates or LDO), 20T pulleys** | Belts beat ball screws for a pen: light, fast, cheap, and they lose nothing visible at writing forces. 80 steps/mm = 12.5 µm per microstep. |
| D4 | **Real Z axis**: pancake NEMA 17 + T8 lead screw (lead 8) on an MGN7H rail | It handles everything from a 0.1 mm sheet to a 20 mm notebook plus coil, and allows precise height and pen-pressure control. A hobby servo can't do this. |
| D5 | **Floating pen on a flexure + magnet + linear Hall sensor (DRV5055)** | This is the CNC "touch probe" idea adapted to paper. It measures contact *and* writing force continuously, with no friction or stiction. |
| D6 | **TMC2209 drivers at 24 V** | Near-silent, with smooth 256-step interpolation. |
| D7 | **ESP32 + FluidNC** for motion (CoreXY built in). Fallback: GRBL 1.1 on an Uno + CNC shield with `COREXY` enabled | The ESP32 only drives motors. Nothing smart runs there. |
| D8 | **Arduino Uno as the "sense board"**: reads the Hall sensor and drives the FluidNC probe pin, and streams force to the Pi | Deterministic contact detection. The Uno's 5 V ADC is ratiometric with the 5 V DRV5055. |
| D9 | **Raspberry Pi 4** = machine brain: cameras, job runner, safety, web UI | Already owned. The laptop runs the heavy handwriting AI and sends finished stroke jobs. |
| D10 | **Overhead Camera Module 3 Wide** at z = 320 mm plus a **USB nib camera** on the Z carriage | The overhead camera finds paper, size, lines and forms. The nib camera confirms ink is actually going down. |
| D11 | **Frame: 2040 extrusion ring, 2020 X beam, black bed with steel sheet** | Rigid and premium-looking, and the dark bed gives high camera contrast with white paper. |
| D12 | **CAD in CadQuery (Python), renders/animation in Blender** | Fully parametric. Every number comes from `params/machine.yaml`. |

## Non-negotiable engineering rules

1. **Single source of truth.** Every dimension lives in `params/machine.yaml` or a purchased-part table in `docs/02`. Code reads it; nothing is hard-coded.
2. **Purchased parts are modelled exactly** (datasheet values), and any value marked MEASURE is replaced by Saud's caliper reading before final CAD.
3. **Checks before progress.** `tools/check_params.py` must print ALL PASS. The digital twin must pass every virtual test in `docs/09` before anything is printed.
4. **One subsystem at a time.** Build it, test it, commit to GitHub, then move on.
5. **Never guess.** If a dimension is unknown, stop and add it to `docs/11_open_questions.md`.
6. **Safety guardrail.** The machine fills text fields on forms but never generates or copies signatures.

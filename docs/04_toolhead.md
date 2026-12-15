# 04 — Toolhead: Z axis, floating pen, sensing

The toolhead is the heart of the "smart pen". **Mass budget: ≤ 450 g total** (checked in CAD by summing part masses).

## 1. Stack (outside → in)
```
X carriage (MGN12H)
 └─ toolhead back plate (printed, 6 mm, bolts to the 20 × 20 M3 pattern; screws engage ≤ 3.5 mm)
     ├─ belt clamps A and B (top rear, reaching over the X beam to the belt lines)
     ├─ Z motor: pancake NEMA 17, shaft DOWN, on top
     │    └─ 5→8 coupler → T8 lead screw (lead 8, 100 mm), free lower end (optional 688 bearing)
     ├─ MGN7H rail (100 mm), vertical, on the front face of the back plate
     │    └─ Z carriage (MGN7H block) + brass T8 nut  ← moves 45 mm
     │         ├─ FLEXURE STAGE (floating pen carrier)
     │         │    ├─ pen clamp (Ø7–16 pens)
     │         │    └─ magnet (Ø4 × 2)
     │         ├─ Hall sensor DRV5055 (fixed on the Z carriage, facing the magnet)
     │         └─ nib camera (USB endoscope) aimed at the nib
     └─ Z-max optical endstop flag
```

## 2. Z axis
| Item | Value |
|---|---|
| Stroke (pen tip) | 0 → 45 mm |
| Resolution | 400 steps/mm = 2.5 µm per microstep |
| Speed / accel | 80 mm/s, 4000 mm/s² → 1.5 mm lift up and down in ~77 ms (checked) |
| Home | Top (Z-max endstop), then the bed is found by probing |
| Anti-backlash | Spring-loaded anti-backlash T8 nut preferred; otherwise preload by the flexure force (writing always pushes the same way) |

Alignment rule: the lead screw axis is parallel to the MGN7 rail within 0.1 mm over 100 mm.
The nut-to-carriage joint may float sideways (an Oldham-style slot) so screw wobble never loads the rail.

## 3. Floating pen = the touch probe
This is the CNC touch-probe idea turned into a force sensor that works on paper.

```
      Z carriage (rigid)
   ┌─────────────────────┐
   │  leaf ─────────── ║ │   two parallel spring-steel leaves
   │                   ║ │   (parallelogram flexure → pure vertical motion,
   │  pen carrier ←magnet│    no friction, no play)
   │  leaf ─────────── ║ │
   └─────────│───────────┘   Hall sensor faces the magnet across a small gap
             │ pen
             ▼ nib
```
| Parameter | Start value | How it's finalised |
|---|---|---|
| Leaves | 2 × spring steel 0.15 mm, free length ~30, width ~12 | Bench test, adjust thickness/length |
| Stiffness | 50 gf/mm | 3 mm deflection = 150 gf max writing force |
| Stroke | ±2 mm (4 total), hard stops at both ends | Stops protect the leaves |
| Magnet | Ø4 × 2 mm N35–N52 on the carrier | Choose so the field stays inside the sensor's linear range over the full stroke |
| Sensor | DRV5055A1 (100 mV/mT); A2 if the field is too strong | Bench test |
| Contact threshold | 5 gf (≈ 0.1 mm deflection) | Tuned in software on the sense board |

Fallback if the flexure is hard to get right: the pen carrier slides on 2 × Ø3 ground pins in PTFE/brass bushings with a light spring. Same sensor and magnet. Expect slightly worse force readings due to friction.

Why this matters:
- **Contact:** the sense board raises the FluidNC probe signal the instant the force crosses the threshold.
- **Force:** writing pressure = (commanded Z below contact) × stiffness, measured live, so pressure can vary along a stroke.
- **Safety:** if the force exceeds 200 gf, the Pi pauses the job (pen jammed or paper bump).

## 4. Pen clamp
- Accepts round or hex pens Ø7–16. Use a V-groove plus a thumb screw with a soft pad, or a printed collet with an O-ring.
- Grip the pen **as close to the tip as possible** (≤ 15 mm above the cone) for stiffness.
- The pen axis stays vertical within 0.5° once clamped.
- Pen XY offset is calibrated by the camera (docs/06), so the clamp doesn't need to be perfectly centred.

## 5. Nib camera
- 8 mm USB endoscope, mounted **on the Z carriage** so its distance to the nib never changes. Fixed focus works.
- View: about 30–40 mm from the nib, at ~35° from vertical, looking at the area just behind the nib.
- Use its LEDs for even lighting. Route the cable through the X chain.

## 6. Moving envelope (must match machine.yaml)
| Part group | x (rel. pen) | y (rel. pen) | z |
|---|---|---|---|
| Fixed body | −35…35 | −25…60 | 50…165 absolute |
| Moving low parts | −25…25 | −30…20 | tip + 8 … tip + 60 |
If the CAD grows beyond these, update machine.yaml and re-run the checks.

## 7. Priming station (on the bed)
A replaceable strip of paper or sticky notes in the priming zone (x 15–200, y 6–30), held by magnets.
Revival routine: small zigzag scribbles at higher force (≈ 120 gf) → nib camera checks for ink → up to 3 tries.

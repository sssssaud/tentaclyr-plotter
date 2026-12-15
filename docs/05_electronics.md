# 05 — Electronics and firmware

## 1. Block diagram
```
                     LAN (Wi-Fi/Ethernet)
   LAPTOP ─────────────────────────────────► RASPBERRY PI 4  (job runner, vision, safety, web UI)
   (style engine, stroke jobs)                 │ CSI   ◄── Camera Module 3 Wide (overhead)
                                               │ USB   ◄── nib endoscope camera
                                               │ USB   ◄─► ESP32 + FluidNC  (G-code stream)
                                               │ USB   ◄─► Arduino Uno "sense board" (force stream)
                                               │ GPIO  ──► MOSFET ──► 24 V LED strip (camera light)

   ESP32 + FluidNC ── STEP/DIR ─► TMC2209 ×3 ─► Motor A, Motor B, Z motor
        ▲  ▲  ▲
        │  │  └── PROBE (active low) ◄── NPN open-collector ◄── Uno D2
        │  └───── X-min, Y-min, Z-max optical endstops (3.3 V logic!)
        └──────── Feed-hold / reset buttons

   Uno A0 ◄── RC filter (1 kΩ / 100 nF) ◄── DRV5055 OUT   (5 V, GND, shielded cable)
```

## 2. Power
| Rail | Source | Feeds |
|---|---|---|
| Mains | IEC C14 inlet with switch + fuse | PSU only |
| 24 V | Mean Well LRS-150-24 | Driver VMOT (100 µF cap at each driver input), LED strip, buck |
| 5 V | Buck 24→5 V 5 A | Pi 4 (via its 5 V input). The Pi then powers the ESP32 and Uno over USB. |
- Earth the PSU case and the aluminium frame.
- Never plug or unplug motors while the drivers are powered.
- Set each driver's current from the motor's rated current (label or datasheet, Q2): RMS current ≈ 0.7–0.8 × rated.

## 3. Pin plan
The pins depend on Saud's board (Q1). **Fill this table after identifying the board, then check that no pin is used twice, and that the ESP32 boot-strapping pins (GPIO 0, 2, 5, 12, 15) aren't used for anything that is pulled high or low at boot.**
| Function | ESP32 pin | Notes |
|---|---|---|
| A step / dir | TBD | |
| B step / dir | TBD | |
| Z step / dir | TBD | |
| Shared enable | TBD | active low |
| X-min / Y-min / Z-max | TBD | input-only pins (34–39) are fine for these, add external pull-ups |
| Probe | TBD | from the Uno via NPN, pull-up to 3.3 V |
| Feed hold / reset | TBD | |

## 4. Sense board (Arduino Uno)
- DRV5055 powered from the Uno 5 V. OUT → RC filter → A0. The ADC reference is the same 5 V, so supply drift cancels (ratiometric).
- Read A0 at ≥ 1 kHz with oversampling. Track a baseline (zero force) while the pen is up.
- Contact = force > threshold (default 5 gf) for 2 consecutive samples → D2 HIGH → NPN pulls the ESP32 probe pin LOW.
- Stream `t_ms, raw, force_gf, contact` over USB serial at 115200 to the Pi.
- Calibrate force with a kitchen scale under the pen: 5 points from 0 to 150 gf, fitted with a 2nd-order polynomial, saved to EEPROM.

## 5. FluidNC config
A starting template is in `firmware/fluidnc_config_TEMPLATE.yaml`. Pins are `TBD`. The numbers match machine.yaml.
Key points:
- `kinematics: corexy:`. Homing runs one axis per cycle: Z (cycle 1), Y (cycle 2), X (cycle 3).
- Steps/mm: X/Y = 80, Z = 400. Validate with a 100 mm move measured with a steel rule and the camera.
- Probe: `G38.2 Z-.. F120` style searches for the bed. The Pi plans these.
- If the board turns out to be an Uno + CNC shield instead: GRBL 1.1 with `#define COREXY` in config.h, probe on A5. Same numbers.

## 6. Pi software (later phases, listed so the hardware supports it)
`tentaclyr-node` service: job queue, G-code sender with planner look-ahead, force monitor, cameras, calibration store, web UI (status, camera view, start/pause), and safety rules (force limit, ink-missing pause, endstop sanity).

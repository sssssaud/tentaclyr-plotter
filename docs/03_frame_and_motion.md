# 03 — Frame and motion system

All numbers below come from `params/machine.yaml`. If they ever disagree, **the YAML wins**.

## 1. Coordinate system
- X = left → right, Y = front → back, Z = up. Right-handed.
- Origin: pen tip at home = **front-left corner of travel**.
- Z = 0 is the finished bed surface, found by probing.

## 2. Top view (not to scale)

```
 y=540 +----------------------------------------------------------+  <- rear 2040 beam (y 520..540)
       |  [Motor B]                                      [Motor A]|  motor shafts at y=480
       |    rear-left idler (A plane)      rear-right idler (B)   |
 y=458 |  ||                                                  ||  |  <- Y rails (MGN12, 450 long)
       |  ||   (gantry at max Y: beam centre y=413)           ||  |
       |  ||======================X beam (2020)==============||  |
       |  ||               [ toolhead ]                       ||  |
       |  ||                                                  ||  |
       |  ||    paper zone  x15..445  y40..350                ||  |
       |  ||                                                  ||  |
       |  ||    priming strip  x15..200  y6..30               ||  |
  y=8  |  ||                                                  ||  |
       |  front-left idler (B plane)       front-right idler (A)  |  front idlers at y=0
 y=-60 +----------------------------------------------------------+  <- front 2040 beam (y -60..-40)
       x=-75                                                   x=535
       side beams 2040 at x -75..-55 and 515..535 (Y rails on top, centred at x -65 and 525)
```

## 3. Height stack (Z, mm)
| z | What |
|---|---|
| 0 | Bed surface (vinyl over steel sheet, on the 6 mm base panel) |
| 0–40 | 2040 ring, standing on edge |
| 40 | Y rails mounted on top of the side beams |
| 53 | Y carriage top (40 + H 13) |
| 53–59 | X-joint base plates |
| 59–79 | X beam (2020) |
| 63–75 | X rail on the beam's front face (centre z = 69) |
| 55.5–82.5 | X carriage block (27 wide, centred z = 69) |
| 87–93 | Belt B (lower plane, centre z = 90) |
| 97–103 | Belt A (upper plane, centre z = 100) |
| ≥ 50 | Lowest fixed toolhead part |
| ≤ 165 | Top of the toolhead (Z motor cover) |
| 320 | Overhead camera lens |

## 4. Gantry
- Y carriages ride the two Y rails. An **X-joint** (printed, or later CNC aluminium) sits on each Y carriage and carries the X beam ends plus the stacked joint idlers.
- X beam: 2020 × 600, spans x −70…530, bottom at z 59.
- X rail: MGN12 × 550 on the **front face** of the X beam, x −45…505.
- Toolhead plate bolts to the X carriage. **Pen axis is 53 mm in front of the X-beam centre.**
- Y carriage centre = pen Y + 53, so it ranges over 53…413. The rail allows 31.8…434.2.
- Sag of the X beam under a 450 g toolhead ≈ 0.04 mm, constant and absorbed by the height map.

## 5. CoreXY belt topology (stacked planes, no crossing)
Two closed belts. **Belt A on the upper plane (z 100), belt B on the lower plane (z 90).**

```
Belt A:  carriage -> right-joint idler -> FRONT-RIGHT idler -> MOTOR A (rear-right)
                  -> REAR-LEFT idler -> left-joint idler -> back to carriage
Belt B:  carriage -> left-joint idler  -> FRONT-LEFT idler  -> MOTOR B (rear-left)
                  -> REAR-RIGHT idler -> right-joint idler -> back to carriage
```
Loop length stays constant. For belt A, the X terms (x_R − x) + (x − x_L) and the Y terms y + (y_rear − y) cancel.
Motor relationship: **Δa = Δy − Δx, Δb = Δy + Δx** (sign depends on motor direction). FluidNC's `corexy` handles the maths.
Fix any sign problem by inverting a direction pin in config, after the simulation shows which one is wrong.

### Reference geometry, right side (mirror it for the left)
Let `Dp` = pitch diameter of the pulleys (12.73) and `x_i` = the inner belt line on the right side.
- Belt A runs from the joint to the front idler on line **x_i**, wraps the front-right idler, and returns to motor A on line **x_o = x_i + Dp**.
- Front-right idler centre and motor A shaft are both at **x = x_i + Dp/2**.
- The right-joint idlers for A (upper) and B (lower) are **stacked on one axle** at **x = x_i − Dp/2**.
- Belt B comes from the rear-right idler (centre **x = x_i − Dp/2**) along line x_i, wraps the lower joint idler, and goes to the carriage.
- The return line x_o of belt A passes **outboard** of the right X-joint on the A plane. **The joint must leave a ≥ 2 mm gap for it.**

Use the belt's **pitch line** (not its outer edge) for all of this. For smooth idlers touched on the belt's back, compute the effective radius from the measured OD plus the belt thickness offset.

### The golden rule (from Mark Rehorst's CoreXY layout guide)
Every belt segment whose length changes as the machine moves **must be parallel to its guide rail**:
X-direction segments parallel to the X rail, Y-direction segments parallel to the Y rails.
Target: ≤ 0.1 mm out of parallel over the segment length. Verify it in simulation (docs/08, test V2).
Source: [CoreXY mechanism layout and belt tensioning](https://drmrehorst.blogspot.com/2018/08/corexy-mechanism-layout-and-belt.html).

## 6. Motor mounts and idlers
- Motors A and B sit at the rear corners with shafts **vertical**, body above the belt planes (shaft down), and printed covers over them.
  Each pulley sits exactly at its belt plane height.
- Every idler axle (M5) is supported **top and bottom**, so it can't tilt under belt tension.
- Rear idlers: place each one **forward (smaller y) of the neighbouring motor**. For example, the rear-right idler (B plane) sits in front of motor A.
  This keeps belt B's line x_i from touching motor A's pulley. Rear runs along X have constant length, so their Y position is free.
  Final placement is done in CAD and proven by the collision sweep (docs/08).
- **Tensioning:** front idler blocks slide in Y on a screw. Tension both belts equally by matching their pluck frequency with a phone tuner app.
- Motor pulley y = 480 and front idler y = 0 are starting values. Keep ≥ 5 mm to the gantry at its extremes (checked).

## 7. Homing and limits
| Axis | Sensor | Home position | Order |
|---|---|---|---|
| Z | Optical endstop, top | z = 45 (pen fully up) | 1st |
| Y | Optical endstop, front | y = 0 | 2nd |
| X | Optical endstop, left | x = 0 | 3rd |
- CoreXY needs one axis per homing cycle. Never home X and Y together.
- After homing, Z = 0 is found by touching the bed (probe) at the calibration point.
- Soft limits are on. Hard limits are off (an optical endstop is not a crash sensor).

## 8. Cable routing
- X cable chain: toolhead → right X-joint, lying on top of the X beam behind the belts.
- Y cable chain: right X-joint → rear right corner → electronics bay.
- Toolhead cables: Z motor (4 wires), Hall sensor (shielded 4-core: 5 V, GND, OUT, shield), nib camera USB, X endstop if mounted on the head.

## 9. Camera bridge
- Two 2020 uprights outboard of the side beams at y ≈ 180, plus one 2020 crossbar on top.
  The camera lens sits at **(230, 180, 320)** looking straight down, with the long sensor axis along X.
- The uprights must clear every belt line by ≥ 5 mm. Add spacer blocks outboard if needed.
- LED diffuser strip along the crossbar, aimed down. No direct glare toward the lens.
- The bridge must be rigid. Even a slight wobble breaks camera calibration, and ArUco markers on the bed re-anchor it each photo anyway.

## 10. Electronics bay
Rear box behind the rear beam, full width. It holds the PSU, buck converter, Pi 4, ESP32 + driver carrier, Uno, terminal blocks, inlet and switch, and a 40 mm fan.
Mains side and low-voltage side are physically separated, and the frame is earthed. Removable lid for service.

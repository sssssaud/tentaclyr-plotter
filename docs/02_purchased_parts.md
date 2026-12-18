# 02 — Purchased parts: exact dimensions + BOM

Model every part below in `cad/parts/` exactly as listed. Values marked **MEASURE** vary between sellers.
Use the listed value as a placeholder, flag it in the model, and replace it with Saud's caliper reading (docs/11) before final CAD.
Tolerance notes are for printed parts that mate with these parts (see docs/07).
The numbers code reads live in `params/parts.yaml` (same units as these tables). `tests/test_params.py` fails if a non-MEASURE value there is missing from its section here.

---

## P1. NEMA 17 stepper (Saud owns 2 → motors A and B)
| Feature | Value | Notes |
|---|---|---|
| Faceplate | 42.3 × 42.3 | Square, corner chamfers. Standardised by the frame size. |
| Mounting holes | 4 × M3 on a **31.0 × 31.0** square, ~4.5 deep | Standardised. |
| Pilot boss | **Ø22.0**, ~2.0 high | Standardised. Use it to centre the motor. |
| Shaft | Ø5.0, D-flat 0.5 deep | Common practice. **MEASURE** the flat. |
| Shaft length from face | 24 (typ. 20–24) | **MEASURE** |
| Body length | 34–60 depending on model | **MEASURE** |
| Step angle / current / torque | from the label | **MEASURE** (Q2) |

Sources: [NEMA 17 frame standard values](https://webiano.digital/knowledge-base/3d-printing-making/3d-printer-hardware/nema-17/), [Nippon Pulse PR42 drawing (42.3, 31 ± 0.2, 4-M3 deep 4.5, Ø22 boss)](https://www.slideshare.net/slideshow/npm-pr42-specsheet/40436069), [MCAD stepper model (boss 1.8–1.9 high, 0.5 mm flat)](https://www.github.com/openscad/MCAD/blob/master/stepper.scad).

## P2. NEMA 17 pancake (BUY, 1 pc, Z axis)
Same flange as P1 (42.3 square, 31 × 31 M3, Ø22 boss), body length ~20–25, Ø5 shaft. **MEASURE everything on arrival.**
Option: a NEMA 17 with an integrated T8 lead screw (no coupler). If chosen, model the integrated screw instead of P10 + P11.

## P3. MGN12H linear guide (BUY: 2 × 450 mm rail + block for Y, 1 × 550 mm rail + block for X)
Block (HIWIN MGN12H):
| Symbol | Value | Meaning |
|---|---|---|
| H | 13 | Rail bottom to block top (assembly height) |
| H1 | 3 | Rail bottom to block bottom |
| N | 7.5 | Rail side to block side |
| W | 27 | Block width |
| B × C | 20 × 20 | Block mounting-hole pattern (4 × M3) |
| M × l | M3 × 3.5 | Thread depth. **Screws must not engage more than 3.5 mm.** |
| L1 / L | 32.4 / 45.4 | Steel body / overall length with end seals. Clones measure up to 47.6, so **MEASURE**. |
| Mass | 0.050 kg | |

Rail MGNR12R:
| Symbol | Value |
|---|---|
| WR × HR | 12 × 8 |
| Counterbore D × h, through hole d | 6 × 4.5, Ø3.5 (M3 × 8 screws) |
| Hole pitch P | 25 |
| End distance E | 10 (standard, symmetric) |
| Mass | 0.65 kg/m |

Sources: [HIWIN MGN/MGW catalogue 2023 (Table 3.79)](https://damencnc.com/userdata/file/3455-3_HIWIN_MGN_and_MGW_Product_Catalog_2023.pdf), [clone data sheet (block length 47.6, rail D 6 / h 4.5 / d 3.5, P 25, E 10)](https://www.lily-bearing.com/products/mgn12h2r145z0cm/).
End distance note: 450 − 2 × 10 = 430 is not a whole number of 25 mm pitches, so E = 10 can't be symmetric on these rails. Symmetric ends give **E = 12.5** on both the 450 and 550 rails; E = 10 at one end leaves 15 at the other. It depends on the seller's cut: **MEASURE** (Q9).
Rail-to-extrusion fixing: M3 screws into **M3 T-nuts for 20-series 6 mm slot**, centred on the extrusion face.

## P4. MGN7H linear guide (BUY: 1 × 100 mm rail + block, Z axis on the toolhead)
| Item | Value |
|---|---|
| Assembly height H / H1 | 8 / 1.5 |
| N / W | 5 / 17 |
| B × C | 12 × 13 (4 × M2, thread depth 2.5) |
| Block length L | 30.8 (**MEASURE**) |
| Rail WR × HR | 7 × 4.8 |
| Rail holes D × h, d / pitch | 4.2 × 2.3, Ø2.4 / 15 (M2 × 6) |
| Block mass | 0.012 kg |

Source: [MGN7H data sheet](https://www.lily-bearing.com/products/mgn7h1r70z0c/) and [rail data](https://www.lily-bearing.com/products/mgn7h2r70z0c/).

## P5. GT2 belt, 6 mm (BUY 5 m, genuine Gates 2GT or LDO)
| Item | Value |
|---|---|
| Pitch | 2.0 |
| Width | 6.0 |
| Total thickness | ~1.38 (**MEASURE**) |
| Tooth height | 0.75 |
| PLD (pitch line differential) | 0.254 |
Profile values (2GT): tooth 0.75, backing 0.63, PLD 0.254, so the pitch line is 0.376 from the belt's back (lithuanianbots.com/gt2belt, TurtleCrawler Fusion belt generator, Handsontec GT2 datasheet). A smooth idler touched on the back carries the pitch line at contact_od/2 + 0.376.
Both belts must be the same make, cut from the same roll.

## P6. GT2 20T drive pulley, 5 mm bore (BUY 2)
| Item | Value |
|---|---|
| Pitch diameter | **12.73** (= 20 × 2 / π) |
| Tooth tip diameter | ~12.2 |
| Flange OD | 16 (**MEASURE**) |
| Overall length | 16 (**MEASURE**) |
| Set screws | 2 × M3, one on the shaft flat |

Sources: [McMaster Gates 2GT 20T, pitch Ø12.73](https://www.mcmaster.com/sprockets/high-strength-corrosion-resistant-htd-timing-belt-pulleys/), [Adafruit 20T: 16 mm long, 16 mm flange, 12.2 mm teeth](https://www.adafruit.com/products/1251).

## P7. GT2 20T idlers, 5 mm bore, bearing inside (BUY 6 toothed + 4 smooth, includes spares)
| Item | Value |
|---|---|
| Toothed: pitch diameter | 12.73 |
| Smooth: belt-contact OD | ~12.2 (**MEASURE**) |
| Flange OD | 18 (**MEASURE**) |
| Width | ~8.5–9 (**MEASURE**) |
Rule: where the belt's **teeth** touch the idler → toothed idler; where the belt's **back** touches → smooth idler.
Source: [20T idler OD 18](https://sharvielectronics.com/product/gt2-6mm-belt-width-20-teeth-5mm-bore-timing-pulley/), [LDO smooth idler](https://printedsolid.com/products/ldo-2gt-20t-smooth-idler-with-5mm-bore-for-6mm-belt-smooth).
Idler axles: M5 bolts with shoulder or M5 + spacer, supported on **both** ends (double shear).

## P8. Aluminium extrusion, 20-series, 6 mm slot (BUY, black anodised)
| Profile | Section | Slot | Centre hole | Mass | Second moment |
|---|---|---|---|---|---|
| 2040 | 20 × 40 | 6 | Ø4.2 (tap M5) | 0.93 kg/m | 5.4 / 1.52 cm⁴ |
| 2020 | 20 × 20 | 6 | Ø4.2 (tap M5) | ~0.50 kg/m | 0.72 cm⁴ |

Slot detail, from the [haluminium S6 20-series datasheet](https://fabacademy.org/2021/labs/agrilab/students/antonio-anaya/files/week10/profile_alum_2020_datasheet.pdf): slot opening **6.2**, slot depth (face → slot bottom) **6.1**, diagonal webs 1.5. No source dimensions the T-cavity behind the lips or the inner hollows, so the CAD models each slot as a plain 6.2 × 6.1 groove and takes mass from the kg/m above. **MEASURE** the lip thickness (Q9).
Vendor note: that datasheet shows a **φ5** centre hole, and its 2040 at 0.90 kg/m, 4.64 / 1.42 cm⁴. This design taps M5 into the beam ends, which needs **Ø4.2**: confirm with the seller (Q15).

Cut list: 2040 × 2 @ 600 (sides), 2040 × 2 @ 570 (front/rear), 2020 × 1 @ 600 (X beam), 2020 for the camera bridge (2 uprights + 1 crossbar, lengths from CAD).
Ask the seller for **square, deburred cuts ±0.2** and tapped M5 ends where butt joints are used.
Sources: [2040 6 mm slot data sheet](https://www.systeal.com/en/profiles-20-series/31-aluminium-profile-6mm-slot-20x40.html), [2020 data](https://fab.academany.org/2021/labs/agrilab/students/antonio-anaya/files/week10/profile_alum_2020_datasheet.pdf).

## P9. Raspberry Pi Camera Module 3 **Wide** (BUY 1) + 500 mm CSI cable
| Item | Value |
|---|---|
| PCB | 25 × 23.86 |
| Mounting holes | Ø2.2, same positions as Camera Module 2 (**verify on the official drawing**) |
| Height (wide variant) | 12.4 |
| Sensor | IMX708, 4608 × 2592 |
| FOV (wide) | 120° diagonal, **102° H × 67° V** |
| Focus | 5 cm – ∞, autofocus |

Product brief p.4 drawing (Wide): PCB **1.12** thick, lens housing **10.8 × 10.8** centred left-right, lens Ø6.95, lens tip → back connector **12** (the brief's text says 12.4: kept as the envelope). Hole centres are not dimensioned ("same as Camera Module 2"): **MEASURE** on arrival.
Sources: [Camera Module 3 product brief](https://cdn.sparkfun.com/assets/c/b/3/a/1/Camera_Module_3_Product_Brief.pdf), [sensor assembly brief (H/V FOV)](https://datasheets.raspberrypi.com/camera/sensor-assembly-product-brief.pdf), [hackster spec (25 × 24 × 12.4 wide)](https://hackster.io/products/buy/102466).

## P10. T8 lead screw, lead 8, 100 mm + brass nut (BUY 1)
Typical nut: flange Ø22 × 3.5, body Ø10.2, overall 15, 4 × Ø3.5 holes on Ø16 PCD. **MEASURE**.

## P11. Flexible coupler 5 → 8 mm (BUY 1)
Typical Ø19 × 25 long. **MEASURE**.

## P12. DRV5055 linear Hall sensor, TO-92 (BUY: 1 × A1 + 1 × A2)
| Item | Value |
|---|---|
| Package body (TO-92 / LPG) | 4.00 × 3.15 (plus leads) |
| Pins (TO-92) | 1 = VCC, 2 = GND, 3 = OUT |
| Supply | 3.3 V or 5 V. Use 5 V (ratiometric with the Uno ADC). |
| Output | VCC/2 at 0 mT |
| A1 sensitivity | 100 mV/mT, ±21 mT (at 5 V) |
| A2 sensitivity | 50 mV/mT, ±42 mT (at 5 V) |
| Sensing axis | Flux perpendicular to the package face |
Put a 0.01 µF (or larger) ceramic capacitor from VCC to GND at the sensor.
Source: [TI DRV5055 datasheet](https://www.ti.com/lit/gpn/DRV5055), [A1 part details](https://ti.com/product/DRV5055/part-details/DRV5055A1QLPG).
Fallback if unavailable: SS49E plus an ADS1115 16-bit ADC.
Thickness: TI datasheet Rev. C lists the LPG package as "4 mm × 1.52 mm"; modelled as 1.52 thick (**MEASURE**).

## P13. Neodymium magnets N35–N52 disc, Ø4 × 2 (BUY a pack). Final size is chosen in the flexure bench test.

## P14. Spring-steel shim 0.10 / 0.15 / 0.20 mm (BUY a small assortment), for the flexure leaves.

## P15. Raspberry Pi 4 (owned)
85 × 56 board, 4 × Ø2.7 holes (M2.5) on a **58 × 49** pattern, 3.5 from the edges.
Official drawing (RP-008343) adds: corner radius **3.0**, tallest parts **Z = 16.0** above the board (USB stacks; Ethernet 13.5, GPIO 8.5). Board thickness and connector overhang past the edge are not on it: **MEASURE** (Q16).
Source: [Pi 4 mechanical drawing](https://docs.rs-online.com/538b/A700000008186857.pdf), [official RP-008343](https://datasheets.raspberrypi.com/rpi4/raspberry-pi-4-mechanical-drawing.pdf).

## P16. Arduino Uno R3 (owned)
68.6 × 53.3. Holes at (13.97, 2.54), (15.24, 50.8), (66.04, 7.62), (66.04, 35.56) from the lower-left corner. **Verify against your board.**
Hole Ø3.2 and board 1.6 thick per the Arduino Uno R3 product reference manual (clones: 1.2–1.6): **MEASURE** (Q16).

## P17. ESP32 board + stepstick driver carrier (owned, **identity unknown → Q1**)
Do not model until Saud sends photos and model names.

## P18. TMC2209 stepstick drivers (BUY 3 + 1 spare)
15.24 × 20.32 footprint (0.6" × 0.8"). Standalone mode microsteps are set by MS1/MS2 (MS1 = MS2 = high → 16).
Height not in BTT's data: board 1.5 + heatsink 9 × 9 × 12 as measured by a user (github DFR-RollerBlinds #13): **MEASURE**.

## P19. Optical endstops, slot type (BUY 3: X-min, Y-min, Z-max)
Common modules output 5 V logic. ESP32 inputs are 3.3 V, so use a divider, a 3.3 V supply if the module allows, or a level shifter. **MEASURE** PCB and slot.
Placeholders until measured: module PCB 33 × 20 (Botland RAMPS optical endstop), TCST2103 body 24.5 × 6.3 × 10.8 with a 3.1 gap (Vishay), slot 7 deep (RoboticsDNA), tab holes Ø3.3 on 19 (BC Robotics).

## P20. Power
| Part | Spec |
|---|---|
| PSU | Mean Well LRS-150-24 (24 V 6.5 A). Size ~159 × 97 × 30, **verify on its datasheet**. |
| Buck converter | 24 → 5 V, 5 A, for the Pi |
| Inlet | IEC C14 with switch + fuse |
| Stop button | Panel push button wired to FluidNC feed-hold/reset |

## P21. USB nib camera: 8 mm endoscope, 720p, fixed focus ~3–8 cm, with LEDs (BUY 1). **MEASURE** tube Ø and length.
Rigid tip length: no listing gives it (only cable length) → 40 placeholder, unsourced (docs/11 Q17).

## P22. Misc (BUY)
Cable chains 10 × 10 (~1.5 m), 4-core shielded cable (Hall sensor), motor extension cables, 24 V COB LED strip 5000 K CRI > 90 (1 m) + aluminium diffuser channel, logic-level MOSFET module, M3/M5 T-nuts for 6 mm slot (×60), M3 heat-set inserts (×60), M3 screws 6/8/10/12/16/20, M5 screws 8/10/12, 2040 corner brackets ×8, 2020 brackets ×4, rubber feet ×4, flexible magnet strips (paper hold-down).
Modelled fasteners: socket heads per ISO 4762 (M3 head Ø5.5 × 3.0, M5 head Ø8.5 × 5.0); clearance holes Ø3.4 / Ø5.5 and the M3 heat-set insert hole Ø4.0–4.2 × 5.7 per docs/07. T-nut placeholder: hammer-head 10 × 9 × 4.5 with a 6 × 1.5 tongue (common listing), **MEASURE**.
Nuts per ISO 4032: M3 5.5 AF × 2.4, M5 8 AF × 4.7. Idler axle bolts: M5 ISO 4762 in 25 / 30 / 35 / 40 (length chosen in CAD, asserted). 2040 corner bracket placeholder: cast L 38 × 38 × 18, 20 g = 0.02 kg (Ampere / Flux Electronix listing), **MEASURE**. Rubber feet: no size given → Ø20 × 8 unsourced placeholder (docs/11 Q17).

## P23. Bed
6 mm aluminium composite panel (or 6 mm acrylic), 610 × 600 base. Inside the ring opening, a 0.5–0.8 mm galvanised steel sheet (for magnets) topped with matte black vinyl.
Flatness goal ≤ 0.3 mm. The adaptive height map corrects the rest.
CAD placeholders: steel 0.8 (thick end of 0.5–0.8), vinyl 0.1 (unsourced, docs/11 Q17).

---

## BOM summary
| Have | Buy |
|---|---|
| 2 × NEMA 17, ESP32, Arduino Uno, driver carrier board, Pi 4, Pi 3, Pi Zero 2 W | 1 × pancake NEMA 17, MGN12H rails (2 × 450, 1 × 550), MGN7H 100, 5 m GT2 belt, 2 pulleys, 10 idlers, extrusions, T8 lead screw + nut + coupler, 4 × TMC2209, 3 × optical endstops, DRV5055 A1 + A2, magnets, shim, Camera Module 3 Wide + cable, USB endoscope, PSU + buck + inlet, cable chains, LED strip, fasteners, bed materials |

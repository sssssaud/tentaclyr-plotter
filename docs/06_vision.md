# 06 — Vision and smart sensing (design intent)

The hardware phases must **mount and wire** everything here. The software is built in later phases (docs/10).
Division of labour: **the camera finds X/Y, the pen measures Z.**

## 1. Overhead camera setup
- Camera Module 3 Wide at (230, 180, 320), looking down. It covers x −165…625, y −32…392 at 5.8 px/mm (checked).
- Lighting: diffused 5000 K LED on the bridge, PWM-dimmable from the Pi. The matte black bed gives strong contrast with paper.
- Before every snapshot the toolhead parks at (230, 360) with the pen up. The parked head is out of the sightline (checked).

## 2. Calibration (one-time, then auto-checked every photo)
1. **Lens intrinsics:** checkerboard (or ChArUco board) photos → OpenCV calibration. Use the fisheye model if the wide lens needs it, and keep reprojection error < 0.3 px.
2. **Camera ↔ machine:** the pen draws a 9 × 7 dot grid on a sheet. The camera detects the dots, which gives the camera pose relative to the bed (solvePnP), with target residual < 0.3 mm.
3. **Bed markers:** 4–6 ArUco markers stuck in the marker band around the paper zone. Their machine coordinates are computed once from step 2. Every later photo re-solves the pose from these markers, so a bumped camera self-corrects.
4. **Pen offset:** after every pen change, the pen draws a small cross. The camera measures the cross centre to get the nib's XY offset.
5. **Height-aware mapping:** a point seen on a notebook at height h is projected onto the plane z = h, not z = 0. This removes parallax error on thick books.

## 3. Paper finding
1. Photo → undistort → segment the bright sheet against the dark bed → find the quadrilateral → refine corners to sub-pixel.
2. Map the corners to machine coordinates (z = 0 first).
3. Classify: compare the measured size with `params/media.yaml` (±4 mm). Report orientation and skew angle.
4. **Ruled lines:** deskew, take a horizontal projection profile / Hough lines → baseline y-positions and spacing. Also detect the red margin line.
   Writing is then placed on the lines, like a human would.
5. **Spiral coil:** detect the repeating ring pattern → keep-out band (default 12 mm) + travel height over it.
6. Show the detected sheet, lines and keep-outs as an overlay in the web UI for a one-click OK before writing.

## 4. Height (Z) — measured by the pen, not the camera
- The first pen-down of each line does a **search descent**: fast to (predicted height + 2 mm), then 2 mm/s down until contact (5 gf).
- Every contact point (x, y, h) goes into a **live height map**, fitted as a local plane/bilinear surface.
  Later pen-downs on that line go fast to (h + 0.3 mm), then slow.
- Contacts happen on strokes that are written anyway, so **there are no extra probe dots**.
- Optional "survey mode": touch 4–9 points in the margins before writing. It leaves tiny dots, so it's opt-in.
- Height map + camera corners → final paper pose accurate to ≤ 0.5 mm.

## 5. Forms and templates
- A template = a clean scan of the blank form + `fields.json` (field name, box in template mm, font size range, alignment).
- On the bed: ORB/SIFT features + RANSAC homography from the template to the live photo → every field box in machine coordinates.
- Optional check: confirm the printed box lines in the photo match the predicted boxes within 0.5 mm, else ask the user.
- **Guardrail:** text fields only. Signature fields are refused by the software.

## 6. Ink verification ("is the pen actually writing?")
- **Nib camera, live:** compare the patch just behind the nib with what the planner expects. If no dark stroke pixels show up over the last 5 mm of a pen-down stroke, flag `INK_MISSING`.
- **Force sanity:** a pen-down with zero force means the pen is not touching (pen slipped in the clamp, or a height-map error).
- **Overhead camera, per line:** render the expected strokes, register them to the photo, and compute coverage. Below 90% means a partial line is reported with its position.
- **Revival:** on `INK_MISSING`, go to the priming strip, scribble at 120 gf, re-check with the nib camera, then return and redraw the missed segment. After 3 failures, pause with "pen dry or empty".

## 7. Data the hardware must provide (checklist for the CAD/electronics phases)
- [ ] Rigid camera bridge, camera at (230, 180, 320), adjustable tilt ±3° for setup
- [ ] Dimmable diffused LED on the bridge
- [ ] Marker band on the bed (18 mm) kept clear of screws and clamps
- [ ] Nib camera bracket on the Z carriage, cable through the X chain
- [ ] Hall sensor + magnet on the flexure with a shielded cable to the sense board
- [ ] Priming strip holder in the priming zone

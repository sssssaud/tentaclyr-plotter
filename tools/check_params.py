#!/usr/bin/env python3
"""TENTACLYR Mk1 parameter checks.

Run after ANY change to params/*.yaml:
    python3 tools/check_params.py

Prints one line per check and exits non-zero if anything fails.
Reads params/machine.yaml, media.yaml and parts.yaml. Only needs PyYAML.
"""
import math
import sys
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parent.parent
M = yaml.safe_load((ROOT / "params" / "machine.yaml").read_text())
MEDIA = yaml.safe_load((ROOT / "params" / "media.yaml").read_text())
P = yaml.safe_load((ROOT / "params" / "parts.yaml").read_text())

results = []


def check(name, ok, detail):
    results.append((ok, name, detail))


t = M["travel"]
f = M["frame"]
th = M["toolhead"]
mo = M["motion"]
z_paper = M["zones"]["paper"]
L_block = P["mgn12h"]["L"]

# 1. Steps per mm -------------------------------------------------------------
full_steps = 360.0 / mo["motor_step_angle_deg"]
spm_xy = full_steps * mo["microsteps"] / (mo["pulley_teeth"] * mo["belt_pitch"])
spm_z = full_steps * mo["microsteps"] / mo["z_lead_mm"]
check("XY steps/mm", abs(spm_xy - round(spm_xy)) < 1e-9,
      f"{spm_xy:.3f} steps/mm -> {1000/spm_xy:.2f} um per microstep")
check("Z steps/mm", True, f"{spm_z:.1f} steps/mm -> {1000/spm_z:.2f} um per microstep")

# 2. X rail covers X travel -----------------------------------------------------
xr0 = f["x_rail"]["x0"]
xr1 = xr0 + f["x_rail"]["length"]
blk_min, blk_max = xr0 + L_block / 2, xr1 - L_block / 2
need_min, need_max = 0, t["x"]            # X carriage centre == pen X
m = min(need_min - blk_min, blk_max - need_max)
check("X rail covers travel", m >= 5,
      f"block centre range {blk_min:.1f}..{blk_max:.1f}, need {need_min}..{need_max}, margin {m:.1f}")

# 3. X rail sits on the X beam ------------------------------------------------
xb0 = f["x_beam"]["x0"]
xb1 = xb0 + f["x_beam"]["length"]
check("X rail within X beam", xb0 <= xr0 and xr1 <= xb1, f"rail {xr0}..{xr1}, beam {xb0}..{xb1}")

# 4. Y rail covers Y travel ---------------------------------------------------
off = -f["pen_offset_from_beam_center_y"]       # carriage centre = pen y + off
yr0 = f["y_rails"]["y0"]
yr1 = yr0 + f["y_rails"]["length"]
yb_min, yb_max = yr0 + L_block / 2, yr1 - L_block / 2
need_min, need_max = 0 + off, t["y"] + off
m = min(need_min - yb_min, yb_max - need_max)
check("Y rails cover travel", m >= 5,
      f"block centre range {yb_min:.1f}..{yb_max:.1f}, need {need_min}..{need_max}, margin {m:.1f}")

# 5. Y rails sit on the side beams -------------------------------------------
ro = f["ring_outer"]
lw = f["ring_wall"]
left_c = ro["x0"] + lw / 2
right_c = ro["x1"] - lw / 2
check("Y rails centred on side beams",
      f["y_rails"]["x_center"] == [left_c, right_c],
      f"rails at {f['y_rails']['x_center']}, beam centres at {[left_c, right_c]}")
check("Y rails within side beams", ro["y0"] <= yr0 and yr1 <= ro["y1"], f"rail {yr0}..{yr1}")
check("Beam lengths match ring",
      f["side_beam_length"] == ro["y1"] - ro["y0"]
      and f["front_rear_beam_length"] == (ro["x1"] - ro["x0"]) - 2 * lw,
      f"side {f['side_beam_length']}, front/rear {f['front_rear_beam_length']}")

# 6. X beam ends land on the Y carriages -------------------------------------
half_w = P["mgn12h"]["W"] / 2
ok = (left_c - half_w <= xb0 <= left_c + half_w) and (right_c - half_w <= xb1 <= right_c + half_w)
check("X beam ends over Y carriages", ok, f"beam {xb0}..{xb1}, carriages {left_c}+/-{half_w}, {right_c}+/-{half_w}")

# 7. Toolhead clears the X-joints at both ends --------------------------------
jw = f["joint_half_width_x"]
clr_l = (0 + th["fixed_body"]["x"][0]) - (left_c + jw)
clr_r = (right_c - jw) - (t["x"] + th["fixed_body"]["x"][1])
mn = M["clearances"]["min_moving"]
check("Toolhead vs X-joints", min(clr_l, clr_r) >= mn, f"left {clr_l:.1f}, right {clr_r:.1f} (min {mn})")
# joint idlers sit at x_i - Dp/2 (docs/03 §5); their flanges reach inboard of the joint body
dp = mo["pulley_teeth"] * mo["belt_pitch"] / math.pi
idl_in = f["belt_x_inner"] - dp / 2 - P["gt2_idler_toothed"]["flange_od"] / 2
check("Toolhead vs joint idlers", idl_in - (t["x"] + th["fixed_body"]["x"][1]) >= mn,
      f"gap {idl_in - (t['x'] + th['fixed_body']['x'][1]):.2f} (idler flange at x {idl_in:.2f})")

# 8. Low moving toolhead parts clear the ring's inner faces -------------------
ix0, ix1 = ro["x0"] + lw, ro["x1"] - lw
iy0, iy1 = ro["y0"] + lw, ro["y1"] - lw
ml = th["moving_low"]
c = [
    (0 + ml["x"][0]) - ix0,
    ix1 - (t["x"] + ml["x"][1]),
    (0 + ml["y"][0]) - iy0,
    iy1 - (t["y"] + ml["y"][1]),
]
check("Pen-level parts vs ring", min(c) >= mn, f"clearances L/R/F/B = {[round(v, 1) for v in c]}")

# 9. Fixed toolhead body passes over the ring and the tallest object ---------
zmin = th["fixed_body"]["z_min_abs"]
check("Toolhead body over ring", zmin - f["ring_height"] >= mn, f"body bottom {zmin}, ring top {f['ring_height']}")
media_top = M["media"]["max_object_height"] + M["media"]["safe_clearance"]
check("Toolhead body over tallest object", zmin >= media_top, f"body bottom {zmin}, object+clearance {media_top}")
check("Z stroke clears tallest object", t["z"] >= media_top + 5,
      f"z stroke {t['z']}, needs >= {media_top + 5}")

# 10. Belt planes clear the X beam and X carriage ------------------------------
bw = f["belt_width"]
belt_low = min(f["belt_planes_z"].values()) - bw / 2
beam_top = f["x_beam"]["z0"] + 20
carriage_top = f["x_beam"]["z0"] + 10 + P["mgn12h"]["W"] / 2
gap_planes = abs(f["belt_planes_z"]["A"] - f["belt_planes_z"]["B"]) - bw
check("Belts above X beam", belt_low - beam_top >= M["clearances"]["min_belt"], f"gap {belt_low - beam_top:.1f}")
check("Belts above X carriage", belt_low - carriage_top >= M["clearances"]["min_belt"],
      f"gap {belt_low - carriage_top:.1f}")
check("Gap between belt planes", gap_planes >= M["clearances"]["min_belt"], f"gap {gap_planes:.1f}")
check("Y carriage top = joint plate base",
      f["y_rails"]["mount_z"] + P["mgn12h"]["H"] <= f["x_beam"]["z0"],
      f"carriage top {f['y_rails']['mount_z'] + P['mgn12h']['H']}, beam bottom {f['x_beam']['z0']}")

# 11. Motors and front idlers stay clear of the X-joints ----------------------
jd = f["joint_half_depth_y"]
r_idl = P["gt2_idler_toothed"]["flange_od"] / 2
rear_gap = f["motor_pulley_y"] - r_idl - (t["y"] + off + jd)
front_gap = (0 + off - jd) - (f["front_idler_y"] + r_idl)
check("Rear pulleys vs gantry", rear_gap >= mn, f"gap {rear_gap:.1f}")
check("Front idlers vs gantry", front_gap >= mn, f"gap {front_gap:.1f}")
rear_idl_gap = f["rear_idler_y"] - r_idl - (t["y"] + off + jd)
check("Rear idlers vs gantry", rear_idl_gap >= mn, f"gap {rear_idl_gap:.1f}")
plate_gap = f["motor_pulley_y"] - P["nema17"]["face"] / 2 - (f["rear_idler_y"] + r_idl)
check("Motor plate vs rear idler", plate_gap >= M["clearances"]["min_belt"], f"gap {plate_gap:.2f}")
check("Motor pulleys inside footprint", f["motor_pulley_y"] + 21 <= ro["y1"],
      f"motor body back edge {f['motor_pulley_y'] + 21}, ring back {ro['y1']}")

# 12. Zones inside travel ------------------------------------------------------
for zn in ("paper", "priming_strip"):
    z = M["zones"][zn]
    ok = 0 <= z["x0"] < z["x1"] <= t["x"] and 0 <= z["y0"] < z["y1"] <= t["y"]
    check(f"Zone '{zn}' inside travel", ok, str(z))

# 13. Every medium fits the paper zone ------------------------------------------
zw, zh = z_paper["x1"] - z_paper["x0"], z_paper["y1"] - z_paper["y0"]
for md in MEDIA["media"]:
    w, h = md["size"]
    fits = (w <= zw and h <= zh) or (h <= zw and w <= zh)
    check(f"Medium {md['id']} fits", fits, f"{w}x{h} in zone {zw}x{zh}")

# 14. Overhead camera coverage and resolution ---------------------------------
cam = M["camera_overhead"]
H = cam["position"]["z"]
cov_x = 2 * H * math.tan(math.radians(cam["hfov_deg"] / 2))
cov_y = 2 * H * math.tan(math.radians(cam["vfov_deg"] / 2))
band = M["zones"]["marker_band"]
need = {
    "x0": min(z_paper["x0"], M["zones"]["priming_strip"]["x0"]) - band,
    "x1": max(z_paper["x1"], M["zones"]["priming_strip"]["x1"]) + band,
    "y0": min(z_paper["y0"], M["zones"]["priming_strip"]["y0"]) - band,
    "y1": max(z_paper["y1"], M["zones"]["priming_strip"]["y1"]) + band,
}
cx, cy = cam["position"]["x"], cam["position"]["y"]
ok = (cx - cov_x / 2 <= need["x0"] and need["x1"] <= cx + cov_x / 2
      and cy - cov_y / 2 <= need["y0"] and need["y1"] <= cy + cov_y / 2)
check("Camera sees paper + markers", ok,
      f"covers x {cx - cov_x/2:.0f}..{cx + cov_x/2:.0f}, y {cy - cov_y/2:.0f}..{cy + cov_y/2:.0f}; needs {need}")
ppm = cam["sensor_px"][0] / cov_x
check("Camera resolution", ppm >= cam["min_px_per_mm"], f"{ppm:.2f} px/mm (0.5 mm ink line = {0.5*ppm:.1f} px)")

# 15. Parked toolhead does not hide the far paper edge -------------------------
park_y = cam["park_pen"]["y"]
obst_front_y = park_y + th["fixed_body"]["y"][0]
obst_top_z = th["fixed_body"]["z_top_abs"]
far_y = need["y1"]
y_at_top = cy + (far_y - cy) * (H - obst_top_z) / H     # sightline y at obstacle height
check("Parked toolhead out of view", y_at_top < obst_front_y,
      f"sightline at z={obst_top_z} is y={y_at_top:.0f}, toolhead front at y={obst_front_y:.0f}")
check("Camera above toolhead", H - obst_top_z >= 50, f"camera z {H}, toolhead top {obst_top_z}")

# 16. X-beam sag under the toolhead -------------------------------------------
span = right_c - left_c
F = th["mass_budget_g"] / 1000 * 9.81
E = P["materials"]["aluminium_E_mpa"]
I = P["ext2020"]["I_cm4"] * 1e4     # cm^4 -> mm^4
d = F * span ** 3 / (48 * E * I)
check("X beam mid-span sag", d <= M["beam_deflection_limit_mm"], f"{d:.4f} mm over {span} mm span")

# 17. Motor torque margin for Y moves -----------------------------------------
mass = sum(M["y_moving_mass_g"].values()) / 1000
force = mass * mo["max_accel_xy"] / 1000
r = mo["pulley_teeth"] * mo["belt_pitch"] / math.pi / 2 / 1000   # pitch radius, m
torque = force * r            # worst case: one motor alone
margin = mo["motor_holding_torque_nm"] / torque
check("Torque margin (Y accel)", margin >= 5, f"need {torque*1000:.1f} mN.m, have {mo['motor_holding_torque_nm']*1000:.0f} -> x{margin:.0f}")

# 18. Pen lift time ------------------------------------------------------------
s = mo["pen_lift_mm"]
a = mo["max_accel_z"]
vmax = mo["max_speed_z"]
t_tri = 2 * math.sqrt(s / a)
v_peak = math.sqrt(s * a)
t_one = t_tri if v_peak <= vmax else s / vmax + vmax / a
check("Pen lift up+down time", 2 * t_one <= 0.08, f"{2 * t_one * 1000:.0f} ms for {s} mm up and down")

# 19. Step rate within FluidNC comfort zone ------------------------------------
rate_xy = spm_xy * mo["max_speed_xy"]
rate_z = spm_z * mo["max_speed_z"]
check("Step rates", max(rate_xy, rate_z) <= 40000, f"XY {rate_xy/1000:.1f} kHz, Z {rate_z/1000:.1f} kHz")

# ------------------------------------------------------------------------------
w = max(len(n) for _, n, _ in results)
fails = 0
for ok, name, detail in results:
    fails += not ok
    print(f"{'PASS' if ok else 'FAIL'}  {name:<{w}}  {detail}")
print()
print("ALL PASS" if fails == 0 else f"{fails} FAILED")
sys.exit(1 if fails else 0)

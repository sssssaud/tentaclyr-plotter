"""CoreXY belt geometry (docs/03 §5): wheel centres from x_i and the pitch radii, mirrored left; belt paths at any pose.

Pure maths, no CAD. Machine frame (docs/03). Every number is the belt's PITCH LINE:
  toothed pulley / idler (teeth engage)  r = Dp/2 = teeth x pitch / (2 pi)
  smooth idler (belt back on it)         r = contact_od/2 + (thickness - tooth_h - PLD)
A wheel's kind follows from topology: it turns the belt the same way as the motor -> the teeth touch it -> toothed.

Each belt is open at the toolhead: clamp -> wheels ... -> clamp. Motor coordinates (for kinematics):
  a = belt A length from its right clamp to motor A,  b = belt B length from its left clamp to motor B,
so that  da = dy - dx,  db = dy + dx  (docs/03 §5).
"""
import math
from dataclasses import dataclass

from cad.params import part

CCW, CW = 1, -1

# (wheel, turn) in loop order, right side of belt A first. docs/03 §5 topology; the left side is the mirror.
LOOPS = {
    "A": [("clamp_A_right", 0), ("joint_right_A", CW), ("front_right", CCW), ("motor_A", CCW),
          ("rear_left", CCW), ("joint_left_A", CCW), ("clamp_A_left", 0)],
    "B": [("clamp_B_left", 0), ("joint_left_B", CCW), ("front_left", CW), ("motor_B", CW),
          ("rear_right", CW), ("joint_right_B", CW), ("clamp_B_right", 0)],
}
MOTOR = {"A": "motor_A", "B": "motor_B"}


@dataclass(frozen=True)
class Wheel:
    name: str
    x: float
    y: float
    z: float          # belt plane
    r: float          # pitch-line radius (0 for a clamp point)
    turn: int         # CCW / CW as the belt runs along the loop; 0 for a clamp
    kind: str         # motor | toothed | smooth | clamp
    moves: str        # fixed | y (gantry) | xy (toolhead)


@dataclass(frozen=True)
class Path:
    belt: str
    runs: list[tuple[str, str, tuple[float, float], tuple[float, float]]]   # (from, to, start, end), loop order
    wraps: dict[str, float]             # wheel -> wrap angle, degrees
    length: float                       # clamp to clamp along the pitch line (runs + wraps)
    to_motor: float                     # first clamp -> the point where the belt meets its motor pulley


def radii(p) -> dict[str, float]:
    mo, b = p["machine"]["motion"], part(p, "gt2_belt")
    toothed = mo["pulley_teeth"] * mo["belt_pitch"] / (2 * math.pi)
    back_to_pitch = b["thickness"] - b["tooth_h"] - b["pld"]
    return {"toothed": toothed, "motor": toothed,
            "smooth": part(p, "gt2_idler_smooth")["contact_od"] / 2 + back_to_pitch}


def kinds() -> dict[str, str]:
    """toothed / smooth for every idler, from its turn vs its belt's motor turn."""
    out = {}
    for belt, loop in LOOPS.items():
        motor_turn = dict(loop)[MOTOR[belt]]
        for name, turn in loop:
            if name.startswith("clamp"):
                out[name] = "clamp"
            elif name.startswith("motor"):
                out[name] = "motor"
            else:
                out[name] = "toothed" if turn == motor_turn else "smooth"
    return out


def wheels(p, x: float, y: float) -> dict[str, Wheel]:
    """Every wheel and clamp point with the pen at (x, y)."""
    m = p["machine"]
    f = m["frame"]
    planes, r, kind = f["belt_planes_z"], radii(p), kinds()
    turn = {n: t for loop in LOOPS.values() for n, t in loop}
    ro = f["ring_outer"]
    mid = (ro["x0"] + ro["x1"]) / 2                       # mirror line (ring and travel are symmetric about it)
    rk = lambda n: r[kind[n]]
    ax = f["belt_x_inner"] - r["toothed"]                 # right joint axle: x_i - Dp/2 (docs/03 §5)
    cy = y - f["pen_offset_from_beam_center_y"]
    yj = cy + f["joint_idler_dy"]
    # right side; front-right idler + motor A sit on belt A's outer line (A's joint line + both radii)
    right = {
        "joint_right_A": (ax, yj), "joint_right_B": (ax, yj),
        "front_right": (ax + rk("joint_right_A") + rk("front_right"), f["front_idler_y"]),
        "rear_right": (ax, f["rear_idler_y"]),
    }
    right["motor_A"] = (right["front_right"][0], f["motor_pulley_y"])
    pos = dict(right)
    mirror = {"joint_right_A": "joint_left_B", "joint_right_B": "joint_left_A", "front_right": "front_left",
              "rear_right": "rear_left", "motor_A": "motor_B"}
    for n, ln in mirror.items():
        pos[ln] = (2 * mid - right[n][0], right[n][1])
    plane = {n: planes["A"] if n.endswith("_A") or n in ("front_right", "rear_left") else planes["B"] for n in turn}
    out = {}
    for n in turn:
        if n.startswith("clamp"):
            continue
        moves = "y" if n.startswith("joint") else "fixed"
        out[n] = Wheel(n, *pos[n], plane[n], rk(n), turn[n], kind[n], moves)
    # clamps: on the line where each X-run leaves its joint wheel parallel to X (tangent point of a horizontal run)
    dx = m["toolhead"]["belt_clamp_dx"]
    for belt, loop in LOOPS.items():
        names = [n for n, _ in loop]
        for i in (0, len(names) - 1):
            joint = out[names[1] if i == 0 else names[-2]]
            right_side = names[i].endswith("right")
            # travel direction along the X-run: towards the joint for the first clamp, away from it for the last
            d = (1 if right_side else -1) * (1 if i == 0 else -1)
            ny = joint.turn * (-d)                      # tangent-point normal y for a horizontal run
            out[names[i]] = Wheel(names[i], x + (dx if right_side else -dx), joint.y + joint.r * ny,
                                  joint.z, 0.0, 0, "clamp", "xy")
    return out


def _tangent(a: Wheel, b: Wheel) -> tuple[tuple[float, float], tuple[float, float]]:
    """Pitch-line run leaving wheel a and arriving at wheel b, each wrapped in its own turn direction."""
    dx, dy = b.x - a.x, b.y - a.y
    length = math.hypot(dx, dy)
    k = b.r * b.turn - a.r * a.turn
    if abs(k) > length:
        raise ValueError(f"no belt run from {a.name} to {b.name}: wheels overlap")
    th = math.atan2(dy, dx) - math.asin(k / length)
    mx, my = math.sin(th), -math.cos(th)                  # normal for a CCW wrap; CW flips it
    return ((a.x + a.r * a.turn * mx, a.y + a.r * a.turn * my),
            (b.x + b.r * b.turn * mx, b.y + b.r * b.turn * my))


def _wrap(w: Wheel, arrive, leave) -> float:
    """Angle the belt turns through on w, radians, from the arrival to the departure tangent point."""
    a0 = math.atan2(arrive[1] - w.y, arrive[0] - w.x)
    a1 = math.atan2(leave[1] - w.y, leave[0] - w.x)
    return ((a1 - a0) * w.turn) % (2 * math.pi)


def path(p, belt: str, x: float, y: float) -> Path:
    ws = wheels(p, x, y)
    loop = [ws[n] for n, _ in LOOPS[belt]]
    runs = [(a.name, b.name, *_tangent(a, b)) for a, b in zip(loop, loop[1:])]
    wraps, length, to_motor = {}, 0.0, None
    for i, (fa, tb, s, e) in enumerate(runs):
        length += math.dist(s, e)
        if i + 1 < len(runs):                              # wrap on the wheel this run arrives at
            w = ws[tb]
            ang = _wrap(w, e, runs[i + 1][2])
            wraps[tb] = math.degrees(ang)
            if tb == MOTOR[belt]:
                to_motor = length                          # clamp -> motor arrival point
            length += w.r * ang
    return Path(belt, runs, wraps, length, to_motor)


def motor_coords(p, x: float, y: float) -> tuple[float, float]:
    """(a, b): belt length from belt A's right clamp to motor A, and belt B's left clamp to motor B."""
    return path(p, "A", x, y).to_motor, path(p, "B", x, y).to_motor

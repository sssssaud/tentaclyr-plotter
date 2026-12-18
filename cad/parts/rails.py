"""P3 MGN12H + MGNR12R and P4 MGN7H + MGN7 rail.

Frame: rail bottom on z=0, rail centred on y=0. Rails run along +X from x=0; blocks are centred on x=0.
Exact: rail section, counterbored holes and pitch; block outline, H/H1, mounting-hole pattern and depth.
Simplified (no source dimensions them): ball grooves, end seals, the block's running clearance (its
channel is exactly the rail section). Rail end distance E is a placeholder: see docs/02 P3.
"""
import math

import cadquery as cq

from cad.model import Model, Row, boundary
from cad.params import part

RAIL_OF = {"mgn12h": "mgn12_rail", "mgn7h": "mgn7_rail"}


def hole_xs(r, length: float) -> list[float]:
    """Largest symmetric hole pattern whose end distance is >= E (or the counterbore radius if E unknown)."""
    e_min = r.get("end") if r.get("end") is not None else r["cbore_d"] / 2
    gaps = math.floor((length - 2 * e_min) / r["pitch"])
    e = (length - gaps * r["pitch"]) / 2
    return [e + i * r["pitch"] for i in range(gaps + 1)]


def make_rail(p, name: str, length: float) -> Model:
    r = part(p, name)
    pts = [(x, 0) for x in hole_xs(r, length)]
    xy = cq.Workplane("XY")
    rail = (
        xy.center(length / 2, 0).rect(length, r["WR"]).extrude(r["HR"])
        .cut(xy.pushPoints(pts).circle(r["hole_d"] / 2).extrude(r["HR"]))
        .cut(xy.workplane(offset=r["HR"] - r["cbore_h"]).pushPoints(pts)
             .circle(r["cbore_d"] / 2).extrude(r["cbore_h"]))
    )
    per_m = r.get("mass_kg_per_m")
    return Model(
        name=f"{name}_{length:g}",
        shape=rail,
        material="steel",
        purchased=True,
        mass_kg=per_m * length / 1000 if per_m else None,
        measure=r.measure,
        refs={"bottom_start": (0, 0, 0), "top_start": (0, 0, r["HR"])},
        colour="rail",
    )


def make_block(p, name: str) -> Model:
    b, r = part(p, name), part(p, RAIL_OF[name])
    H, H1 = b["H"], b["H1"]
    on = lambda z: cq.Workplane("XY").workplane(offset=z)
    block = (
        on(H1).rect(b["L"], b["W"]).extrude(H - H1)
        .cut(on(H1).rect(b["L"], r["WR"]).extrude(r["HR"] - H1))          # channel = rail section
        .cut(on(H).rect(b["C"], b["B"], forConstruction=True).vertices()
             .circle(b["hole_d"] / 2).extrude(-b["thread_depth"]))
    )
    return Model(
        name=name,
        shape=block,
        material="steel",
        purchased=True,
        mass_kg=b["mass_kg"],
        measure=b.measure,
        refs={"top_center": (0, 0, H)},
        colour="rail",
    )


def models(p) -> list[Model]:
    f = p["machine"]["frame"]
    return [
        make_rail(p, "mgn12_rail", f["y_rails"]["length"]),
        make_rail(p, "mgn12_rail", f["x_rail"]["length"]),
        make_block(p, "mgn12h"),
        make_rail(p, "mgn7_rail", part(p, "mgn7_rail")["length"]),
        make_block(p, "mgn7h"),
    ]


def _rail_rows(m: Model, r, length: float) -> list[Row]:
    xs = hole_xs(r, length)
    rad, rcb, n = r["hole_d"] / 2, r["cbore_d"] / 2, m.name
    s, z_cb = m.shape, r["HR"] - 1
    bb = s.val().BoundingBox()
    rows = [Row(n, "length", length, bb.xlen), Row(n, "width WR", r["WR"], bb.ylen),
            Row(n, "height HR", r["HR"], bb.zlen)]
    for label, x0 in (("first", xs[0]), ("second", xs[1]), ("last", xs[-1])):
        xp = boundary(s, (x0, 0, z_cb), (x0 + 2 * rcb, 0, z_cb))
        xm = boundary(s, (x0, 0, z_cb), (x0 - 2 * rcb, 0, z_cb))
        rows.append(Row(n, f"{label} hole centre x", x0, x0 + (xp - xm) / 2, label != "second"))
    x0, r_mid = xs[0], (rad + rcb) / 2
    rows += [
        Row(n, "counterbore dia", r["cbore_d"], 2 * boundary(s, (x0, 0, z_cb), (x0 + 2 * rcb, 0, z_cb))),
        Row(n, "counterbore depth", r["cbore_h"],
            r["HR"] - (0.3 + boundary(s, (x0 + r_mid, 0, 0.3), (x0 + r_mid, 0, r["HR"] - 0.1)))),
        Row(n, "through hole dia", r["hole_d"], 2 * boundary(s, (x0, 0, 0.5), (x0 + 2 * rcb, 0, 0.5))),
    ]
    return rows


def _block_rows(m: Model, b, r) -> list[Row]:
    s, n, H, H1 = m.shape, m.name, b["H"], b["H1"]
    bb = s.val().BoundingBox()
    low = (0, 0, H1 + 0.2)                              # inside the rail channel
    rows = [
        Row(n, "length L", b["L"], bb.xlen, "L" in b.measure),
        Row(n, "width W", b["W"], bb.ylen),
        Row(n, "bottom H1", H1, bb.zmin),
        Row(n, "top H", H, bb.zmax),
        Row(n, "rail channel width", r["WR"], 2 * boundary(s, low, (0, b["W"] / 2, H1 + 0.2))),
        Row(n, "rail channel top", r["HR"], H1 + 0.2 + boundary(s, low, (0, 0, H - 0.2))),
    ]
    d, z = b["hole_d"], H - 1
    for sx in (1, -1):
        for sy in (1, -1):
            cx, cy, tag = sx * b["C"] / 2, sy * b["B"] / 2, f"hole ({sx:+d},{sy:+d})"
            xp, xm = boundary(s, (cx, cy, z), (cx + d, cy, z)), boundary(s, (cx, cy, z), (cx - d, cy, z))
            yp, ym = boundary(s, (cx, cy, z), (cx, cy + d, z)), boundary(s, (cx, cy, z), (cx, cy - d, z))
            rows += [
                Row(n, f"{tag} centre x", cx, cx + (xp - xm) / 2),
                Row(n, f"{tag} centre y", cy, cy + (yp - ym) / 2),
                Row(n, f"{tag} dia", d, xp + xm),
                Row(n, f"{tag} thread depth", b["thread_depth"], 1 + boundary(s, (cx, cy, z), (cx, cy, H1))),
            ]
    return rows


def checks(p) -> list[Row]:
    rows = []
    for m in models(p):
        if m.name in RAIL_OF:
            rows += _block_rows(m, part(p, m.name), part(p, RAIL_OF[m.name]))
        else:
            name, length = m.name.rsplit("_", 1)
            rows += _rail_rows(m, part(p, name), float(length))
    return rows

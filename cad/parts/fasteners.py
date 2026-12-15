"""P22 fasteners: M3/M5 socket head screws (ISO 4762 heads), 6 mm-slot T-nuts, M3 heat-set inserts.
Threads are modelled at nominal diameter. Screw: underside of the head on z = 0, shank down to -length
(ISO length is measured under the head). T-nut: tongue top on z = 0. Insert: top face on z = 0.
"""
import cadquery as cq

from cad.model import Model, Row, boundary
from cad.params import part

STEEL_DENSITY = 7.85e-6       # kg/mm³ (estimate for screw mass; purchased parts are otherwise weighed)


def make_screw(p, size: str, length: float) -> Model:
    s = part(p, f"screw_{size}")
    xy = cq.Workplane("XY")
    shape = xy.circle(s["head_d"] / 2).extrude(s["head_h"]).union(xy.circle(s["d"] / 2).extrude(-length))
    return Model(f"screw_{size}x{length:g}", shape, "steel 12.9", True, None, s.measure,
                 {"under_head": (0, 0, 0), "tip": (0, 0, -length), "head_top": (0, 0, s["head_h"])})


def make_tnut(p, thread: str) -> Model:
    n, d = part(p, "tnut_6slot"), part(p, f"screw_{thread}")["d"]
    (tw, th) = n["tongue"]
    xy = cq.Workplane("XY")
    shape = (xy.workplane(offset=-th - n["height"]).box(n["length"], n["width"], n["height"], centered=(True, True, False))
             .union(xy.workplane(offset=-th).box(n["length"], tw, th, centered=(True, True, False)))
             .cut(xy.workplane(offset=-th - n["height"]).circle(d / 2).extrude(th + n["height"])))
    return Model(f"tnut_{thread}", shape, "steel", True, None, n.measure,
                 {"thread_top": (0, 0, 0), "thread_bottom": (0, 0, -th - n["height"])})


def make_insert(p) -> Model:
    i, d = part(p, "insert_m3"), part(p, "screw_m3")["d"]
    shape = cq.Workplane("XY").circle(i["od"] / 2).circle(d / 2).extrude(-i["length"])
    return Model("insert_m3", shape, "brass", True, None, i.measure, {"top": (0, 0, 0), "bottom": (0, 0, -i["length"])})


def models(p) -> list[Model]:
    screws = [make_screw(p, size, L) for size in ("m3", "m5") for L in part(p, f"screw_{size}")["lengths"]]
    return [*screws, make_tnut(p, "m3"), make_tnut(p, "m5"), make_insert(p)]


def checks(p) -> list[Row]:
    rows = []
    for m in models(p):
        bb, n = m.shape.val().BoundingBox(), m.name
        if n.startswith("screw_"):
            size, L = n.split("_")[1].split("x")
            s = part(p, f"screw_{size}")
            r_mid = (s["d"] / 2 + s["head_d"] / 2) / 2                 # between shank and head rim
            rows += [Row(n, "head dia", s["head_d"], bb.xlen),
                     Row(n, "head height", s["head_h"], boundary(m.shape, (r_mid, 0, 0.01), (r_mid, 0, s["head_h"] + 1)) + 0.01),
                     Row(n, "length under head", float(L), boundary(m.shape, (0, 0, -0.01), (0, 0, -float(L) - 1)) + 0.01),
                     Row(n, "shank dia", s["d"], 2 * boundary(m.shape, (0, 0, -1), (s["head_d"], 0, -1)))]
        elif n.startswith("tnut_"):
            t, d = part(p, "tnut_6slot"), part(p, f"screw_{n[5:]}")["d"]
            tw, th = t["tongue"]
            y_out = (tw / 2 + t["width"] / 2) / 2                       # beside the tongue, over the body
            rows += [Row(n, "length", t["length"], bb.xlen, True), Row(n, "width", t["width"], bb.ylen, True),
                     Row(n, "overall height", t["height"] + th, bb.zlen, True),
                     Row(n, "tongue width", tw, 2 * boundary(m.shape, (t["length"] / 2 - 1, 0, -th / 2), (t["length"] / 2 - 1, t["width"], -th / 2)), True),
                     Row(n, "body height", t["height"], boundary(m.shape, (0, y_out, -th - 0.01), (0, y_out, -th - t["height"] - 1)) + 0.01, True),
                     Row(n, "thread dia", d, 2 * boundary(m.shape, (0, 0, -th - 1), (t["length"] / 2 - 0.5, 0, -th - 1)))]
        else:
            i, d = part(p, "insert_m3"), part(p, "screw_m3")["d"]
            rows += [Row(n, "od", i["od"], bb.xlen, True), Row(n, "length", i["length"], bb.zlen),
                     Row(n, "thread dia", d, 2 * boundary(m.shape, (0, 0, -1), ((d + i["od"]) / 4, 0, -1)))]
    return rows

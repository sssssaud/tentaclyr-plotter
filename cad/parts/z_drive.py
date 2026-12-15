"""P10 T8 lead screw + brass nut, P11 5->8 flexible coupler. Axis along +Z, bottom face on z=0.

Screw: Ø8 cylinder (threads not modelled). Nut: flange at the bottom, 4 holes on the PCD at 0/90/180/270°
(rotation about the screw is set at assembly), bore = screw Ø. Coupler: Ø x length with the 5 mm bore in
the bottom half and the 8 mm bore in the top half (bore depths not given: placeholder); helix cut not modelled.
All values are docs/02 "typical", flagged MEASURE (docs/11 Q9, Q13).
"""
import math

import cadquery as cq

from cad.model import Model, Row, boundary
from cad.params import part


def make_screw(p) -> Model:
    s = part(p, "t8_screw")
    return Model("t8_screw", cq.Workplane("XY").circle(s["d"] / 2).extrude(s["length"]), "stainless steel",
                 True, None, s.measure, {"bottom": (0, 0, 0), "top": (0, 0, s["length"])})


def _nut_holes(n) -> list[tuple[float, float]]:
    r = n["hole_pcd"] / 2
    return [(r * math.cos(2 * math.pi * i / n["holes"]), r * math.sin(2 * math.pi * i / n["holes"]))
            for i in range(n["holes"])]


def make_nut(p) -> Model:
    n, bore = part(p, "t8_nut"), part(p, "t8_screw")["d"]
    xy = cq.Workplane("XY")
    nut = (
        xy.circle(n["flange_d"] / 2).extrude(n["flange_t"])
        .union(xy.circle(n["body_d"] / 2).extrude(n["length"]))
        .cut(xy.circle(bore / 2).extrude(n["length"]))
        .cut(xy.pushPoints(_nut_holes(n)).circle(n["hole_d"] / 2).extrude(n["flange_t"]))
    )
    return Model("t8_nut", nut, "brass", True, None, n.measure, {"flange_face": (0, 0, 0)})


def make_coupler(p) -> Model:
    c = part(p, "coupler_5_8")
    half = c["length"] / 2
    xy = cq.Workplane("XY")
    body = (
        xy.circle(c["d"] / 2).extrude(c["length"])
        .cut(xy.circle(c["bore_motor"] / 2).extrude(half))
        .cut(xy.workplane(offset=half).circle(c["bore_screw"] / 2).extrude(half))
    )
    return Model("coupler_5_8", body, "aluminium", True, None, c.measure,
                 {"motor_end": (0, 0, 0), "screw_end": (0, 0, c["length"])})


def models(p) -> list[Model]:
    return [make_screw(p), make_nut(p), make_coupler(p)]


def checks(p) -> list[Row]:
    screw, nut, coupler = models(p)
    s, n, c = part(p, "t8_screw"), part(p, "t8_nut"), part(p, "coupler_5_8")
    rows = []
    bb = screw.shape.val().BoundingBox()
    rows += [Row("t8_screw", "dia", s["d"], bb.xlen), Row("t8_screw", "length", s["length"], bb.zlen)]

    sh, nm, ph = nut.shape, "t8_nut", lambda k: k in n.measure
    bb = sh.val().BoundingBox()
    diag = n["hole_pcd"] / 2 / math.sqrt(2)                       # 45°: between two holes
    rows += [
        Row(nm, "flange dia", n["flange_d"], bb.xlen, ph("flange_d")),
        Row(nm, "overall length", n["length"], bb.zlen, ph("length")),
        Row(nm, "flange thickness", n["flange_t"], 1 + boundary(sh, (diag, diag, 1), (diag, diag, n["length"] - 1)),
            ph("flange_t")),
        Row(nm, "body dia", n["body_d"], 2 * (s["d"] / 2 + 0.5 + boundary(
            sh, (s["d"] / 2 + 0.5, 0, n["length"] - 1), (n["flange_d"] / 2, 0, n["length"] - 1))), ph("body_d")),
        Row(nm, "bore dia (= screw)", s["d"], 2 * boundary(sh, (0, 0, n["length"] - 1), (s["d"] / 2 + 0.5, 0, n["length"] - 1))),
    ]
    for i, (hx, hy) in enumerate(_nut_holes(n)):
        r = math.hypot(hx, hy)
        ux, uy = hx / r, hy / r
        reach = n["hole_d"] / 2 + 0.5                              # stays inside the flange rim
        out = boundary(sh, (hx, hy, 1), (hx + ux * reach, hy + uy * reach, 1))
        inn = boundary(sh, (hx, hy, 1), (hx - ux * reach, hy - uy * reach, 1))
        rows += [Row(nm, f"hole {i} PCD", n["hole_pcd"], 2 * (r + (out - inn) / 2), ph("hole_pcd")),
                 Row(nm, f"hole {i} dia", n["hole_d"], out + inn, ph("hole_d"))]

    sh, cm = coupler.shape, "coupler_5_8"
    bb = sh.val().BoundingBox()
    mid_r = (c["bore_motor"] + c["bore_screw"]) / 4                # between the two bore radii
    top = c["length"] - 1
    rows += [
        Row(cm, "dia", c["d"], bb.xlen, True),
        Row(cm, "length", c["length"], bb.zlen, True),
        Row(cm, "motor bore dia", c["bore_motor"], 2 * boundary(sh, (0, 0, 1), (c["d"] / 2 - 1, 0, 1))),
        Row(cm, "screw bore dia", c["bore_screw"], 2 * boundary(sh, (0, 0, top), (c["d"] / 2 - 1, 0, top))),
        Row(cm, "screw bore depth", c["length"] / 2, c["length"] - (1 + boundary(sh, (mid_r, 0, 1), (mid_r, 0, top))),
            True),
    ]
    return rows

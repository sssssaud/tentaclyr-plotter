"""P9 overhead camera, P13 magnet, P15 Raspberry Pi 4, P20 PSU: bottom face on z=0.

Skipped until a dimension a solid needs exists (no invented numbers): P12 DRV5055 (thickness), P14 shim
(raw stock, cut in Phase 3), P16 Uno (hole Ø, board thickness: Q16), P17 ESP32 (Q1), P18 TMC2209 (height),
P19 endstop, P21 endoscope (length). Their known numbers stay in parts.yaml for the Phase 4 bay layout.
"""
import math

import cadquery as cq

from cad.model import Model, Row, boundary
from cad.params import part


def make_camera(p) -> Model:
    c = part(p, "camera_module3_wide")
    w, h = c["pcb"]
    xy = cq.Workplane("XY")
    shape = (xy.box(w, h, c["pcb_t"], centered=(True, True, False))
             .union(xy.workplane(offset=c["pcb_t"]).box(c["lens_block"], c["lens_block"], c["height"] - c["pcb_t"],
                                                        centered=(True, True, False))))
    # ponytail: lens block runs to the full 12.4 envelope (real lens is 8.3 above the board, Ø6.95): clearance-safe
    return Model("camera_module3_wide", shape, "PCB / plastic", True, None, c.measure,
                 {"lens_axis": (0, 0, 0), "lens_top": (0, 0, c["height"])})


def pi_holes(b) -> list[tuple[float, float]]:
    e, (px, py) = b["hole_edge"], b["hole_pattern"]
    return [(e + i * px, e + j * py) for j in (0, 1) for i in (0, 1)]


def make_pi4(p) -> Model:
    b = part(p, "raspberry_pi4")
    w, h = b["pcb"]
    shape = (cq.Workplane("XY").box(w, h, b["pcb_t"], centered=False).edges("|Z").fillet(b["corner_r"])
             .faces(">Z").workplane().pushPoints(pi_holes(b)).hole(b["hole_d"]))
    # component stack not modelled: refs carry its height; overhang past the edge is Q16
    return Model("raspberry_pi4", shape, "FR-4", True, None, b.measure,
                 {"corner_00": (0, 0, 0), "component_top": (w / 2, h / 2, b["pcb_t"] + b["component_z_max"])})


def make_magnet(p) -> Model:
    m = part(p, "magnet")
    return Model("magnet_4x2", cq.Workplane("XY").circle(m["d"] / 2).extrude(m["t"]), "NdFeB", True, None, m.measure,
                 {"pole_face": (0, 0, m["t"])})


def make_psu(p) -> Model:
    s = part(p, "psu")
    return Model("psu_lrs150_24", cq.Workplane("XY").box(*s["size"], centered=(True, True, False)), "steel case",
                 True, None, s.measure)


def models(p) -> list[Model]:
    return [make_camera(p), make_pi4(p), make_magnet(p), make_psu(p)]


def _bbox_rows(m: Model, spec: list[float], names: list[str], placeholder: bool) -> list[Row]:
    bb = m.shape.val().BoundingBox()
    return [Row(m.name, n, v, got, placeholder) for n, v, got in zip(names, spec, (bb.xlen, bb.ylen, bb.zlen))]


def checks(p) -> list[Row]:
    cam, pi, mag, psu = models(p)
    c, b, mg, ps = (part(p, n) for n in ("camera_module3_wide", "raspberry_pi4", "magnet", "psu"))
    rows = []

    s, lb, pt = cam.shape, c["lens_block"], c["pcb_t"]
    corner = (c["pcb"][0] / 2 - 1, c["pcb"][1] / 2 - 1)
    mid = pt + (c["height"] - pt) / 2
    rows += _bbox_rows(cam, [*c["pcb"], c["height"]], ["pcb x", "pcb y", "overall height (envelope)"], False)
    rows += [
        Row(cam.name, "pcb thickness", pt, 0.01 + boundary(s, (*corner, 0.01), (*corner, pt + 1))),
        Row(cam.name, "lens block x", lb, 2 * boundary(s, (0, 0, mid), (c["pcb"][0], 0, mid))),
        Row(cam.name, "lens block y", lb, 2 * boundary(s, (0, 0, mid), (0, c["pcb"][1], mid))),
    ]

    s, t = pi.shape, b["pcb_t"]
    r = b["corner_r"]
    d = boundary(s, (-1, -1, t / 2), (r / 2, r / 2, t / 2)) - math.sqrt(2)   # diagonal; ends clear of hole 0
    rows += _bbox_rows(pi, [*b["pcb"]], ["pcb x", "pcb y"], False)
    rows += [Row(pi.name, "pcb thickness", t, pi.shape.val().BoundingBox().zlen, True),
             Row(pi.name, "corner radius", r, d / (math.sqrt(2) - 1))]
    reach = b["hole_d"] / 2 + 0.5
    for i, (hx, hy) in enumerate(pi_holes(b)):
        xp = boundary(s, (hx, hy, t / 2), (hx + reach, hy, t / 2))
        xm = boundary(s, (hx, hy, t / 2), (hx - reach, hy, t / 2))
        yp = boundary(s, (hx, hy, t / 2), (hx, hy + reach, t / 2))
        ym = boundary(s, (hx, hy, t / 2), (hx, hy - reach, t / 2))
        rows += [Row(pi.name, f"hole {i} x", hx, hx + (xp - xm) / 2),
                 Row(pi.name, f"hole {i} y", hy, hy + (yp - ym) / 2),
                 Row(pi.name, f"hole {i} dia", b["hole_d"], xp + xm)]

    rows += _bbox_rows(mag, [mg["d"], mg["d"], mg["t"]], ["dia x", "dia y", "thickness"], True)
    rows += _bbox_rows(psu, ps["size"], ["length", "width", "height"], True)
    return rows

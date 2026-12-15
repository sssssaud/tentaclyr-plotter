"""Boards and boxes: P9 overhead camera, P15 Raspberry Pi 4, P16 Arduino Uno, P18 TMC2209, P20 PSU.
Bottom face on z = 0. P17 (ESP32 + carrier) waits for Q1: Phase 4 uses a placeholder box.
"""
import math

import cadquery as cq

from cad.model import Model, Row, boundary, hole_xyd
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


def _board(size, t, holes, hole_d, corner_r=0.0) -> cq.Workplane:
    """PCB with its lower-left corner at the origin."""
    b = cq.Workplane("XY").box(*size, t, centered=False)
    if corner_r:
        b = b.edges("|Z").fillet(corner_r)
    return b.faces(">Z").workplane().pushPoints(list(holes)).hole(hole_d)


def make_pi4(p) -> Model:
    b = part(p, "raspberry_pi4")
    w, h = b["pcb"]
    # component stack not modelled: refs carry its height; overhang past the edge is Q16
    return Model("raspberry_pi4", _board(b["pcb"], b["pcb_t"], pi_holes(b), b["hole_d"], b["corner_r"]), "FR-4",
                 True, None, b.measure,
                 {"corner_00": (0, 0, 0), "component_top": (w / 2, h / 2, b["pcb_t"] + b["component_z_max"])})


def make_uno(p) -> Model:
    u = part(p, "arduino_uno")
    # component heights (USB-B, barrel jack) not given: Q16
    return Model("arduino_uno", _board(u["pcb"], u["pcb_t"], u["holes"], u["hole_d"]), "FR-4", True, None,
                 u.measure, {"corner_00": (0, 0, 0)})


def make_tmc2209(p) -> Model:
    d = part(p, "tmc2209")
    (w, h), t, (hx, hy, hz) = d["footprint"], d["pcb_t"], d["heatsink"]
    xy = cq.Workplane("XY")
    shape = xy.box(w, h, t, centered=(True, True, False)).union(
        xy.workplane(offset=t).box(hx, hy, hz, centered=(True, True, False)))
    # header pins not modelled: the socket height belongs to the carrier board (Q1)
    return Model("tmc2209", shape, "PCB / aluminium", True, None, d.measure,
                 {"pcb_bottom_center": (0, 0, 0), "heatsink_top": (0, 0, t + hz)})


def make_psu(p) -> Model:
    s = part(p, "psu")
    return Model("psu_lrs150_24", cq.Workplane("XY").box(*s["size"], centered=(True, True, False)), "steel case",
                 True, None, s.measure)


def models(p) -> list[Model]:
    return [make_camera(p), make_pi4(p), make_uno(p), make_tmc2209(p), make_psu(p)]


def bbox_rows(m: Model, spec, names, placeholder: bool) -> list[Row]:
    bb = m.shape.val().BoundingBox()
    return [Row(m.name, n, v, got, placeholder) for n, v, got in zip(names, spec, (bb.xlen, bb.ylen, bb.zlen))]


def _hole_rows(m: Model, holes, hole_d, z, placeholder_d: bool) -> list[Row]:
    rows = []
    for i, (hx, hy) in enumerate(holes):
        cx, cy, d = hole_xyd(m.shape, hx, hy, z, hole_d / 2 + 0.5)
        rows += [Row(m.name, f"hole {i} x", hx, cx), Row(m.name, f"hole {i} y", hy, cy),
                 Row(m.name, f"hole {i} dia", hole_d, d, placeholder_d)]
    return rows


def checks(p) -> list[Row]:
    cam, pi, uno, tmc, psu = models(p)
    c, b, u, d, ps = (part(p, n) for n in ("camera_module3_wide", "raspberry_pi4", "arduino_uno", "tmc2209", "psu"))
    rows = []

    s, lb, pt = cam.shape, c["lens_block"], c["pcb_t"]
    corner = (c["pcb"][0] / 2 - 1, c["pcb"][1] / 2 - 1)
    mid = pt + (c["height"] - pt) / 2
    rows += bbox_rows(cam, [*c["pcb"], c["height"]], ["pcb x", "pcb y", "overall height (envelope)"], False)
    rows += [
        Row(cam.name, "pcb thickness", pt, 0.01 + boundary(s, (*corner, 0.01), (*corner, pt + 1))),
        Row(cam.name, "lens block x", lb, 2 * boundary(s, (0, 0, mid), (c["pcb"][0], 0, mid))),
        Row(cam.name, "lens block y", lb, 2 * boundary(s, (0, 0, mid), (0, c["pcb"][1], mid))),
    ]

    t, r = b["pcb_t"], b["corner_r"]
    diag = boundary(pi.shape, (-1, -1, t / 2), (r / 2, r / 2, t / 2)) - math.sqrt(2)   # ends clear of hole 0
    rows += bbox_rows(pi, [*b["pcb"]], ["pcb x", "pcb y"], False)
    rows += [Row(pi.name, "pcb thickness", t, pi.shape.val().BoundingBox().zlen, True),
             Row(pi.name, "corner radius", r, diag / (math.sqrt(2) - 1))]
    rows += _hole_rows(pi, pi_holes(b), b["hole_d"], t / 2, False)

    rows += bbox_rows(uno, [*u["pcb"], u["pcb_t"]], ["pcb x", "pcb y", "pcb thickness"], False)
    rows[-1].placeholder = True
    rows += _hole_rows(uno, u["holes"], u["hole_d"], u["pcb_t"] / 2, True)

    (w, h), dt, (hx, hy, hz) = d["footprint"], d["pcb_t"], d["heatsink"]
    rows += bbox_rows(tmc, [w, h, dt + hz], ["footprint x", "footprint y", "height (pcb + heatsink)"], False)
    rows[-1].placeholder = True
    top = dt + hz / 2
    rows += [Row(tmc.name, "heatsink x", hx, 2 * boundary(tmc.shape, (0, 0, top), (w, 0, top)), True),
             Row(tmc.name, "heatsink y", hy, 2 * boundary(tmc.shape, (0, 0, top), (0, h, top)), True)]

    rows += bbox_rows(psu, ps["size"], ["length", "width", "height"], True)
    return rows

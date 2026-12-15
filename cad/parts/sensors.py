"""P12 DRV5055 Hall sensor, P13 magnet, P19 optical endstop, P21 nib endoscope. Bottom on z = 0.
All P19 / P21 numbers are placeholders from public listings (docs/02), flagged MEASURE.
"""
import cadquery as cq

from cad.model import Model, Row, boundary, hole_xyd
from cad.params import part


def make_drv5055(p) -> Model:
    s = part(p, "drv5055")
    (w, h), t = s["body"], s["thickness"]
    # body only: leads are bent to suit the pocket in Phase 3. Sensing axis = y (flux through the flat face).
    return Model("drv5055_to92", cq.Workplane("XY").box(w, t, h, centered=(True, True, False)), "epoxy", True, None,
                 s.measure, {"sense_face_center": (0, -t / 2, h / 2), "leads_exit": (0, 0, 0)})


def make_magnet(p) -> Model:
    m = part(p, "magnet")
    return Model("magnet_4x2", cq.Workplane("XY").circle(m["d"] / 2).extrude(m["t"]), "NdFeB", True, None, m.measure,
                 {"pole_face": (0, 0, m["t"])})


def make_endstop(p) -> Model:
    e = part(p, "endstop")
    (pw, ph), t, (bl, bw, bh) = e["pcb"], e["pcb_t"], e["body"]
    xy = cq.Workplane("XY")
    body = (xy.workplane(offset=t).box(bl, bw, bh, centered=(True, True, False))
            .cut(xy.workplane(offset=t + bh - e["slot_depth"]).box(e["gap"], bw + 2, e["slot_depth"],
                                                                     centered=(True, True, False)))
            .cut(xy.pushPoints([(-e["tab_pitch"] / 2, 0), (e["tab_pitch"] / 2, 0)])
                 .circle(e["tab_hole_d"] / 2).extrude(t + bh)))
    # ponytail: body is the sensor's envelope (towers + tabs as one block), never smaller than the real part
    shape = xy.box(pw, ph, t, centered=(True, True, False)).union(body)
    return Model("endstop_tcst2103", shape, "PCB / plastic", True, None, e.measure,
                 {"slot_center": (0, 0, t + bh - e["slot_depth"] / 2), "slot_bottom": (0, 0, t + bh - e["slot_depth"])})


def make_endoscope(p) -> Model:
    e = part(p, "endoscope")
    return Model("endoscope_8mm", cq.Workplane("XY").circle(e["tube_d"] / 2).extrude(e["tube_len"]), "steel", True,
                 None, e.measure, {"lens_center": (0, 0, 0), "cable_end": (0, 0, e["tube_len"])})


def models(p) -> list[Model]:
    return [make_drv5055(p), make_magnet(p), make_endstop(p), make_endoscope(p)]


def _bbox(m: Model):
    bb = m.shape.val().BoundingBox()
    return bb.xlen, bb.ylen, bb.zlen


def checks(p) -> list[Row]:
    drv, mag, es, scope = models(p)
    s, mg, e, sc = (part(p, n) for n in ("drv5055", "magnet", "endstop", "endoscope"))
    rows = []
    x, y, z = _bbox(drv)
    rows += [Row(drv.name, "body width", s["body"][0], x), Row(drv.name, "body height", s["body"][1], z),
             Row(drv.name, "thickness", s["thickness"], y, True)]
    x, y, z = _bbox(mag)
    rows += [Row(mag.name, "dia x", mg["d"], x, True), Row(mag.name, "dia y", mg["d"], y, True),
             Row(mag.name, "thickness", mg["t"], z, True)]

    t, (bl, bw, bh) = e["pcb_t"], e["body"]
    x, y, z = _bbox(es)
    rows += [Row(es.name, "pcb x", e["pcb"][0], x, True), Row(es.name, "pcb y", e["pcb"][1], y, True),
             Row(es.name, "overall height", t + bh, z, True)]
    zs = t + bh - e["slot_depth"] / 2                             # mid-slot
    end = e["gap"] / 2 + 1                                      # stops before the tab holes
    gap = boundary(es.shape, (0, 0, zs), (end, 0, zs)) + boundary(es.shape, (0, 0, zs), (-end, 0, zs))
    rows += [Row(es.name, "slot gap", e["gap"], gap, True),
             Row(es.name, "slot depth", e["slot_depth"], boundary(es.shape, (0, 0, t + bh + 1), (0, 0, t + 0.1)) - 1, True)]
    for i, sx in enumerate((-1, 1)):
        cx, _, d = hole_xyd(es.shape, sx * e["tab_pitch"] / 2, 0, t + 1, e["tab_hole_d"] / 2 + 0.4)
        rows += [Row(es.name, f"tab hole {i} x", sx * e["tab_pitch"] / 2, cx, True),
                 Row(es.name, f"tab hole {i} dia", e["tab_hole_d"], d, True)]

    x, y, z = _bbox(scope)
    rows += [Row(scope.name, "tube dia", sc["tube_d"], x, True), Row(scope.name, "tip length", sc["tube_len"], z, True)]
    return rows

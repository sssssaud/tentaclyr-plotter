"""P8 aluminium extrusion, 20-series 6 mm slot. Section centred in XY, length along +Z.

Exact: outline, slot openings, depths and positions, centre holes (docs/02 P8 + linked datasheet).
Simplified: no source dimensions the T-cavity behind the slot lips or the inner hollows, so each slot
is a plain groove, and mass comes from the datasheet kg/m, not from the volume.
"""
import math

import cadquery as cq

from cad.model import Model, Row, boundary
from cad.params import part


def _cell_centres(e) -> list[float]:
    w, h = e["section"]
    cells = round(h / w)                 # 2020 -> 1 cell, 2040 -> 2 cells of 20 x 20
    return [(i - (cells - 1) / 2) * w for i in range(cells)]


def make_extrusion(p, name: str, length: float) -> Model:
    e = part(p, name)
    w, h = e["section"]
    opening, depth, hole = e["slot_opening"], e["slot_depth"], e["center_hole_d"]
    centres = _cell_centres(e)
    xy = cq.Workplane("XY")
    side_slots = [(sx * (w - depth) / 2, yc) for sx in (-1, 1) for yc in centres]
    end_slots = [(0, sy * (h - depth) / 2) for sy in (-1, 1)]
    body = (
        xy.rect(w, h).extrude(length)
        .cut(xy.pushPoints(side_slots).rect(depth, opening).extrude(length))
        .cut(xy.pushPoints(end_slots).rect(opening, depth).extrude(length))
        .cut(xy.pushPoints([(0, yc) for yc in centres]).circle(hole / 2).extrude(length))
    )
    return Model(
        name=f"{name}_{length:g}",
        shape=body,
        material="aluminium, black anodised",
        purchased=True,
        mass_kg=e["mass_kg_per_m"] * length / 1000,
        measure=e.measure,
        refs={"end0_center": (0, 0, 0), "end1_center": (0, 0, length)},
        colour="extrusion",
    )


def models(p) -> list[Model]:
    """The frame cut list (docs/02 P8). Camera-bridge lengths come from CAD later."""
    f = p["machine"]["frame"]
    return [
        make_extrusion(p, "ext2040", f["side_beam_length"]),
        make_extrusion(p, "ext2040", f["front_rear_beam_length"]),
        make_extrusion(p, "ext2020", f["x_beam"]["length"]),
    ]


def _slot_rows(m: Model, mouth, outward, along, opening, depth, label) -> list[Row]:
    """Probe one slot: both side walls (opening, centring) and its bottom (depth)."""
    v = lambda t: cq.Vector(t)
    mouth, outward, along = v(mouth), v(outward), v(along)
    just_in = mouth - outward * 0.5
    plus = boundary(m.shape, just_in, just_in + along * opening)
    minus = boundary(m.shape, just_in, just_in - along * opening)
    bottom = 0.1 + boundary(m.shape, mouth - outward * 0.1, mouth - outward * (depth + 1))
    return [
        Row(m.name, f"{label} opening", opening, plus + minus),
        Row(m.name, f"{label} centre offset", 0, (plus - minus) / 2),
        Row(m.name, f"{label} depth", depth, bottom),
    ]


def checks(p) -> list[Row]:
    rows = []
    for m in models(p):
        e = part(p, m.name.rsplit("_", 1)[0])
        w, h = e["section"]
        opening, depth, hole = e["slot_opening"], e["slot_depth"], e["center_hole_d"]
        length = m.refs["end1_center"][2]
        z = length / 2
        bb = m.shape.val().BoundingBox()
        rows += [Row(m.name, "width", w, bb.xlen), Row(m.name, "height", h, bb.ylen),
                 Row(m.name, "length", length, bb.zlen)]
        for sy in (1, -1):
            rows += _slot_rows(m, (0, sy * h / 2, z), (0, sy, 0), (1, 0, 0), opening, depth,
                               f"end slot y{sy * h / 2:+g}")
        for yc in _cell_centres(e):
            for sx in (1, -1):
                rows += _slot_rows(m, (sx * w / 2, yc, z), (sx, 0, 0), (0, 1, 0), opening, depth,
                                   f"side slot x{sx * w / 2:+g} y{yc:+g}")
            diag = (3 / math.sqrt(2), 3 / math.sqrt(2), 0)      # 3 mm out: past the hole, short of the slots
            r = boundary(m.shape, (0, yc, z), (diag[0], yc + diag[1], z))
            rows.append(Row(m.name, f"centre hole y{yc:+g} dia", hole, 2 * r))
    return rows

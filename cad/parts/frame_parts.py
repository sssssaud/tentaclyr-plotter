"""P22/P23 frame extras: base panel, steel bed sheet + vinyl, rubber feet, 2040 corner brackets.

Plates: lower-left corner on the origin, bottom on z = 0. Foot: cylinder, top on z = 0 (hangs under the panel).
Bracket: the cast L modelled as its triangular envelope (legs along +X and +Y from the inside corner, width +Z),
never smaller than the real part. Sizes of the foot, vinyl and bracket are placeholders (MEASURE, docs/11 Q17).
"""
import cadquery as cq

from cad.model import Model, Row
from cad.parts.fasteners import STEEL_DENSITY
from cad.params import part


def opening(p) -> tuple[float, float, float, float]:
    """Ring opening (x0, x1, y0, y1): inside the four 2040 beams."""
    f = p["machine"]["frame"]
    ro, w = f["ring_outer"], f["ring_wall"]
    return ro["x0"] + w, ro["x1"] - w, ro["y0"] + w, ro["y1"] - w


def _plate(w: float, d: float, t: float) -> cq.Workplane:
    return cq.Workplane("XY").box(w, d, t, centered=False)


def make_panel(p) -> Model:
    b = part(p, "bed")
    (w, d), t = b["panel"], b["panel_t"]
    return Model("base_panel", _plate(w, d, t), "6 mm aluminium composite (or acrylic)", True, None, [],
                 {"top_corner": (0, 0, t)}, colour="extrusion")


def make_sheet(p, layer: str) -> Model:
    """layer: 'steel' or 'vinyl', cut to the ring opening."""
    b = part(p, "bed")
    x0, x1, y0, y1 = opening(p)
    t = b[f"{layer}_t"]
    mass = (x1 - x0) * (y1 - y0) * t * STEEL_DENSITY if layer == "steel" else None
    return Model(f"bed_{layer}", _plate(x1 - x0, y1 - y0, t),
                 "galvanised steel" if layer == "steel" else "matte black vinyl", True, mass,
                 [k for k in b.measure if k == f"{layer}_t"],
                 {"top_corner": (0, 0, t)}, colour="steel" if layer == "steel" else "bed")


def make_foot(p) -> Model:
    f = part(p, "foot")
    shape = cq.Workplane("XY").circle(f["d"] / 2).extrude(-f["h"])
    return Model("rubber_foot", shape, "rubber", True, None, f.measure, {"top": (0, 0, 0)}, colour="printed")


def make_corner_bracket(p) -> Model:
    c = part(p, "corner_bracket")
    a, b, w = c["size"]
    shape = cq.Workplane("XY").polyline([(0, 0), (a, 0), (0, b)]).close().extrude(w)
    return Model("corner_bracket_2040", shape, "cast aluminium", True, c["mass_kg"], c.measure,
                 {"corner_bottom": (0, 0, 0), "corner_mid": (0, 0, w / 2)}, colour="extrusion")


def models(p) -> list[Model]:
    return [make_panel(p), make_sheet(p, "steel"), make_sheet(p, "vinyl"), make_foot(p), make_corner_bracket(p)]


def checks(p) -> list[Row]:
    b, f, c = part(p, "bed"), part(p, "foot"), part(p, "corner_bracket")
    x0, x1, y0, y1 = opening(p)
    spec = {
        "base_panel": (*b["panel"], b["panel_t"]),
        "bed_steel": (x1 - x0, y1 - y0, b["steel_t"]),
        "bed_vinyl": (x1 - x0, y1 - y0, b["vinyl_t"]),
        "rubber_foot": (f["d"], f["d"], f["h"]),
        "corner_bracket_2040": tuple(c["size"]),
    }
    rows = []
    for m in models(p):
        bb = m.shape.val().BoundingBox()
        sheet = m.name.startswith("bed_")       # a sheet's only placeholder is its thickness (z)
        rows += [Row(m.name, axis, want, got, bool(m.measure) and (axis == "z size" or not sheet))
                 for axis, want, got in zip(("x size", "y size", "z size"), spec[m.name], (bb.xlen, bb.ylen, bb.zlen))]
    return rows

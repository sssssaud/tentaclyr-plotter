"""The full machine, every part placed by params + named refs. Machine frame: docs/03 (CAD z 0 = base-panel top).

    build(p, x, y, z) -> [Placed]     pen at machine (x, y, z); z is the pen tip above the bed surface
"""
from dataclasses import dataclass

import cadquery as cq

from cad.model import Model
from cad.parts import extrusion, frame_parts


@dataclass
class Placed:
    name: str                 # instance name, unique in the assembly
    model: Model
    loc: cq.Location
    moves: str = "fixed"      # fixed | y (gantry) | xy (X carriage, toolhead)

    def shape(self) -> cq.Shape:
        return self.model.shape.val().moved(self.loc)

    def ref(self, key: str) -> cq.Vector:
        return cq.Vector((self.loc * cq.Location(cq.Vector(self.model.refs[key]))).toTuple()[0])


def at(origin, xdir=(1, 0, 0), zdir=(0, 0, 1)) -> cq.Location:
    """Location whose local X -> xdir and local Z -> zdir (local Y = zdir x xdir)."""
    return cq.Location(cq.Plane(cq.Vector(origin), cq.Vector(xdir), cq.Vector(zdir)))


def frame(p) -> list[Placed]:
    """Task 2.1: 2040 ring on edge, base panel under it, steel + vinyl in the opening, feet, corner brackets."""
    f = p["machine"]["frame"]
    ro, w, h = f["ring_outer"], f["ring_wall"], f["ring_height"]
    x0, x1, y0, y1 = frame_parts.opening(p)
    side = extrusion.make_extrusion(p, "ext2040", f["side_beam_length"])
    cross = extrusion.make_extrusion(p, "ext2040", f["front_rear_beam_length"])
    out = [
        # side beams: length along +Y, the 40 side vertical (section y -> -Z, symmetric)
        Placed("ring_left", side, at((ro["x0"] + w / 2, ro["y0"], h / 2), (1, 0, 0), (0, 1, 0))),
        Placed("ring_right", side, at((ro["x1"] - w / 2, ro["y0"], h / 2), (1, 0, 0), (0, 1, 0))),
        # front / rear beams between the side beams: length along +X, section y -> +Z
        Placed("ring_front", cross, at((x0, ro["y0"] + w / 2, h / 2), (0, 1, 0), (1, 0, 0))),
        Placed("ring_rear", cross, at((x0, ro["y1"] - w / 2, h / 2), (0, 1, 0), (1, 0, 0))),
    ]
    panel = frame_parts.make_panel(p)
    t_panel = panel.refs["top_corner"][2]
    out.append(Placed("base_panel", panel, at((ro["x0"], ro["y0"], -t_panel))))
    steel, vinyl = frame_parts.make_sheet(p, "steel"), frame_parts.make_sheet(p, "vinyl")
    out.append(Placed("bed_steel", steel, at((x0, y0, 0))))
    out.append(Placed("bed_vinyl", vinyl, at((x0, y0, steel.refs["top_corner"][2]))))
    foot, inset = frame_parts.make_foot(p), f["foot_inset"]
    for i, (fx, fy) in enumerate([(ro["x0"] + inset, ro["y0"] + inset), (ro["x1"] - inset, ro["y0"] + inset),
                                  (ro["x1"] - inset, ro["y1"] - inset), (ro["x0"] + inset, ro["y1"] - inset)]):
        out.append(Placed(f"foot_{i}", foot, at((fx, fy, -t_panel))))
    # two brackets per inside corner, centred on the 2040's two side-slot rows (z = h/2 -/+ 10 for a 40 side)
    br = frame_parts.make_corner_bracket(p)
    half_w = br.refs["corner_mid"][2]
    slot_rows = extrusion._cell_centres(p["parts"]["ext2040"])
    corners = [((x0, y0), (1, 0, 0)), ((x1, y0), (0, 1, 0)), ((x1, y1), (-1, 0, 0)), ((x0, y1), (0, -1, 0))]
    for i, ((cx, cy), leg) in enumerate(corners):
        for j, zc in enumerate(slot_rows):
            out.append(Placed(f"bracket_{i}{j}", br, at((cx, cy, h / 2 + zc - half_w), leg)))
    return out


def build(p, x: float, y: float, z: float) -> list[Placed]:
    """The machine with the pen at (x, y, z). Phase 2 grows this task by task."""
    return frame(p)

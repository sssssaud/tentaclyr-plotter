"""A built part, and a probe that measures a solid independently of how it was built."""
from dataclasses import dataclass, field

import cadquery as cq
from OCP.BRepExtrema import BRepExtrema_DistShapeShape

PROBE_RESOLUTION = 1e-4   # mm, bisection stop


@dataclass
class Model:
    name: str
    shape: cq.Workplane
    material: str
    purchased: bool
    mass_kg: float | None                       # bought parts: datasheet value; None = unknown, weigh it
    measure: list[str] = field(default_factory=list)
    refs: dict[str, tuple[float, float, float]] = field(default_factory=dict)   # named points for placement
    colour: str = ""                            # look key in machine.yaml `look` (render colour)
    print_up: tuple[float, float, float] | None = None   # printed parts: local direction that faces up on the bed


@dataclass
class Row:
    """One spec-vs-model line of the proof table."""
    part: str
    feature: str
    spec: float
    measured: float
    placeholder: bool = False                   # spec is a MEASURE placeholder

    @property
    def delta(self) -> float:
        return self.measured - self.spec


def boundary(shape: cq.Workplane, a, b) -> float:
    """Distance from a, along a->b, to the solid's surface. a and b must lie on opposite sides of it."""
    solid = shape.val()
    start, end = cq.Vector(a), cq.Vector(b)
    inside_at_start = solid.isInside(start)
    if inside_at_start == solid.isInside(end):
        raise ValueError(f"probe {tuple(start)} -> {tuple(end)} does not cross the surface")
    lo, hi, length = 0.0, 1.0, (end - start).Length
    while (hi - lo) * length > PROBE_RESOLUTION:
        mid = (lo + hi) / 2
        if solid.isInside(start + (end - start) * mid) == inside_at_start:
            lo = mid
        else:
            hi = mid
    return (lo + hi) / 2 * length


def hole_xyd(shape: cq.Workplane, x: float, y: float, z: float, reach: float) -> tuple[float, float, float]:
    """Centre x, centre y and diameter of a vertical hole near (x, y), probed at height z.
    reach must exceed the hole radius but stay inside the surrounding material."""
    xp = boundary(shape, (x, y, z), (x + reach, y, z))
    xm = boundary(shape, (x, y, z), (x - reach, y, z))
    yp = boundary(shape, (x, y, z), (x, y + reach, z))
    ym = boundary(shape, (x, y, z), (x, y - reach, z))
    return x + (xp - xm) / 2, y + (yp - ym) / 2, xp + xm


def gap(a: cq.Shape, b: cq.Shape) -> float:
    """Smallest distance between two solids (0 when they touch or overlap)."""
    d = BRepExtrema_DistShapeShape(a.wrapped, b.wrapped)
    d.Perform()
    if not d.IsDone():
        raise RuntimeError("distance computation failed")
    return d.Value()


def overlap(a: cq.Shape, b: cq.Shape) -> float:
    """Volume two solids share, mm³. Touching faces share 0."""
    return a.intersect(b).Volume()

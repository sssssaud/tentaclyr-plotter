"""P1 NEMA 17 and P2 pancake NEMA 17. Face at z=0, body below (-Z), shaft up (+Z), D-flat facing +X.

Exact: 42.3 face, 4 x M3 on the 31.0 square and their depth, Ø22 pilot boss, Ø5 shaft and its flat depth.
Placeholders (MEASURE, docs/11 Q2/Q9): body length, shaft length, flat depth.
Not in docs/02, so not modelled: corner chamfer size, flat length (the flat runs the whole exposed shaft).
"""
import cadquery as cq

from cad.model import Model, Row, boundary
from cad.params import part


def make_motor(p, name: str, body_len: float | None = None) -> Model:
    """body_len overrides docs/02 (any NEMA 17 stack length); the name then carries it."""
    m = part(p, name)
    length = m["body_len"] if body_len is None else body_len
    face, pitch, r = m["face"], m["hole_pitch"], m["shaft_d"] / 2
    boss_h, shaft_len, flat = m["boss_h"], m["shaft_len"], m["shaft_flat_depth"]
    xy = cq.Workplane("XY")
    body = xy.rect(face, face).extrude(-length)
    boss = xy.circle(m["boss_d"] / 2).extrude(boss_h)
    shaft = xy.circle(r).extrude(shaft_len)
    holes = (xy.rect(pitch, pitch, forConstruction=True).vertices()
             .circle(m["hole_d"] / 2).extrude(-m["hole_depth"]))
    d_flat = (cq.Workplane("XY").workplane(offset=boss_h)          # flat only above the boss
              .center(r - flat + (flat + 1) / 2, 0).rect(flat + 1, 2 * r + 2).extrude(shaft_len - boss_h))
    return Model(
        name=name if body_len is None else f"{name}_{length:g}",
        shape=body.union(boss).union(shaft).cut(holes).cut(d_flat),
        material="steel / aluminium",
        purchased=True,
        mass_kg=None,                                  # not in docs/02: weigh it
        measure=m.measure,
        refs={"face_center": (0, 0, 0), "shaft_tip": (0, 0, shaft_len), "body_bottom": (0, 0, -length)},
    )


def models(p) -> list[Model]:
    return [make_motor(p, "nema17"), make_motor(p, "nema17_pancake")]


def checks(p) -> list[Row]:
    rows = []
    for model in models(p):
        m = part(p, model.name)
        s, n, ph = model.shape, model.name, lambda key: key in m.measure
        r, half = m["shaft_d"] / 2, m["hole_pitch"] / 2
        bb = s.val().BoundingBox()
        rows += [
            Row(n, "face x", m["face"], bb.xlen),
            Row(n, "face y", m["face"], bb.ylen),
            Row(n, "body length", m["body_len"], -bb.zmin, ph("body_len")),
            Row(n, "pilot boss dia", m["boss_d"], 2 * boundary(s, (0, 0, 1), (15, 0, 1))),
            Row(n, "pilot boss height", m["boss_h"], 0.5 + boundary(s, (8, 0, 0.5), (8, 0, 5))),
            Row(n, "shaft dia", m["shaft_d"], 2 * boundary(s, (0, 0, 10), (-5, 0, 10))),
            Row(n, "shaft flat depth", m["shaft_flat_depth"], r - boundary(s, (0, 0, 10), (5, 0, 10)),
                ph("shaft_flat_depth")),
            Row(n, "shaft length from face", m["shaft_len"], 10 + boundary(s, (0, 0, 10), (0, 0, 40)),
                ph("shaft_len")),
        ]
        for sx in (1, -1):
            for sy in (1, -1):
                cx, cy, z, tag = sx * half, sy * half, -1, f"hole ({sx:+d},{sy:+d})"
                xp = boundary(s, (cx, cy, z), (cx + 3, cy, z))
                xm = boundary(s, (cx, cy, z), (cx - 3, cy, z))
                yp = boundary(s, (cx, cy, z), (cx, cy + 3, z))
                ym = boundary(s, (cx, cy, z), (cx, cy - 3, z))
                rows += [
                    Row(n, f"{tag} centre x", cx, cx + (xp - xm) / 2),
                    Row(n, f"{tag} centre y", cy, cy + (yp - ym) / 2),
                    Row(n, f"{tag} dia", m["hole_d"], xp + xm),
                    Row(n, f"{tag} depth", m["hole_depth"], 1 + boundary(s, (cx, cy, z), (cx, cy, -10))),
                ]
    return rows

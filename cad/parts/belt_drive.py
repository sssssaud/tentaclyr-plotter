"""P5 GT2 belt, P6 20T drive pulley, P7 toothed + smooth idlers. Axis along +Z, bottom face on z=0.

docs/02 gives the outer size (flange OD x length/width), bore, tooth-tip / contact Ø and pitch Ø, but not the
hub / flange / toothed-band split or the set screws. So each is modelled as its clearance envelope: a
flange-OD cylinder with a belt-width groove down to the tip (or contact) Ø, centred (placeholder, MEASURE).
The envelope is never smaller than the real part, so clearance checks stay conservative. Teeth are not
modelled: belt maths uses the pitch circle (refs["pitch_point"]), pitch Ø = teeth x pitch / pi.
The belt is a straight sample strip; Phase 2/5 sweeps the same section along the real belt paths.
"""
import math

import cadquery as cq

from cad.model import Model, Row, boundary
from cad.params import part

BELT_SAMPLE = 100   # mm, display/test sample only: real belt lengths come from the belt paths


def pitch_d(p) -> float:
    mo = p["machine"]["motion"]
    return mo["pulley_teeth"] * mo["belt_pitch"] / math.pi


def _grooved(p, name: str, groove_d: float, height: float) -> Model:
    w = part(p, name)
    band = p["machine"]["frame"]["belt_width"]
    xy = cq.Workplane("XY")
    shape = (
        xy.circle(w["flange_od"] / 2).circle(w["bore"] / 2).extrude(height)
        .cut(xy.workplane(offset=(height - band) / 2)
             .circle(w["flange_od"] / 2 + 1).circle(groove_d / 2).extrude(band))
    )
    return Model(
        name=name,
        shape=shape,
        material="aluminium / steel bearing",
        purchased=True,
        mass_kg=None,                                       # not in docs/02: weigh it
        measure=w.measure,
        refs={"axis_bottom": (0, 0, 0), "band_center": (0, 0, height / 2),
              "pitch_point": (pitch_d(p) / 2, 0, height / 2)},
    )


def make_belt_sample(p) -> Model:
    b, width = part(p, "gt2_belt"), p["machine"]["frame"]["belt_width"]
    return Model(
        name=f"gt2_belt_sample_{BELT_SAMPLE}",
        shape=cq.Workplane("XY").box(BELT_SAMPLE, width, b["thickness"], centered=(False, True, False)),
        material="rubber / glass cord",
        purchased=True,
        mass_kg=None,
        measure=b.measure,
    )


def models(p) -> list[Model]:
    pulley, toothed, smooth = (part(p, n) for n in ("gt2_pulley_20t", "gt2_idler_toothed", "gt2_idler_smooth"))
    return [
        _grooved(p, "gt2_pulley_20t", pulley["tip_d"], pulley["length"]),
        _grooved(p, "gt2_idler_toothed", pulley["tip_d"], toothed["width"]),   # same 20T GT2 tooth form as P6
        _grooved(p, "gt2_idler_smooth", smooth["contact_od"], smooth["width"]),
        make_belt_sample(p),
    ]


def checks(p) -> list[Row]:
    rows, band = [], p["machine"]["frame"]["belt_width"]
    groove_of = {"gt2_pulley_20t": ("tip_d", "gt2_pulley_20t"), "gt2_idler_toothed": ("tip_d", "gt2_pulley_20t"),
                 "gt2_idler_smooth": ("contact_od", "gt2_idler_smooth")}
    for m in models(p):
        s, n = m.shape, m.name
        bb = s.val().BoundingBox()
        if n.startswith("gt2_belt"):
            b = part(p, "gt2_belt")
            rows += [Row(n, "sample length", BELT_SAMPLE, bb.xlen), Row(n, "width", band, bb.ylen),
                     Row(n, "thickness", b["thickness"], bb.zlen, True)]
            continue
        w = part(p, n)
        key, src = groove_of[n]
        groove = part(p, src)[key]
        height = w["length"] if "length" in w else w["width"]
        mid, r_in_groove = height / 2, (groove / 2 + w["flange_od"] / 2) / 2
        up = boundary(s, (r_in_groove, 0, mid), (r_in_groove, 0, height - 0.1))     # ends inside the flange
        down = boundary(s, (r_in_groove, 0, mid), (r_in_groove, 0, 0.1))
        ph = lambda k: k in w.measure
        rows += [
            Row(n, "flange OD x", w["flange_od"], bb.xlen, ph("flange_od")),
            Row(n, "flange OD y", w["flange_od"], bb.ylen, ph("flange_od")),
            Row(n, "length / width", height, bb.zlen, ph("length") or ph("width")),
            Row(n, "bore dia", w["bore"], 2 * boundary(s, (0, 0, 0.5), (w["flange_od"] / 2 - 0.1, 0, 0.5))),
            Row(n, f"belt groove {key} dia", groove,
                2 * (r_in_groove - boundary(s, (r_in_groove, 0, mid), (w["bore"] / 2 + 0.1, 0, mid))),
                ph(key)),
            Row(n, "belt groove width", band, up + down),
            Row(n, "belt groove centre offset", 0, (up - down) / 2, True),
        ]
    return rows

"""Task 2.1 proof: ring, base panel, bed sheets, feet and corner brackets sit where docs/03 + params say."""
import itertools
import math

import pytest

from cad.assembly import frame
from cad.model import gap, overlap
from cad.params import load, part

TOL = 0.01


@pytest.fixture(scope="module")
def p():
    return load()


@pytest.fixture(scope="module")
def placed(p):
    return {pl.name: pl for pl in frame(p)}


def bbox(pl):
    return pl.shape().BoundingBox()


def test_ring_matches_footprint_and_height(p, placed):
    f = p["machine"]["frame"]
    ro = f["ring_outer"]
    boxes = [bbox(placed[n]) for n in ("ring_left", "ring_right", "ring_front", "ring_rear")]
    got = (min(b.xmin for b in boxes), max(b.xmax for b in boxes), min(b.ymin for b in boxes), max(b.ymax for b in boxes))
    assert got == pytest.approx((ro["x0"], ro["x1"], ro["y0"], ro["y1"]), abs=TOL)
    for b in boxes:
        assert (b.zmin, b.zmax) == pytest.approx((0, f["ring_height"]), abs=TOL)


def test_ring_is_square_and_joints_close(placed):
    """docs/07 §4: diagonals within 0.3. Butt joints: cross beams touch both side beams, overlap nothing."""
    boxes = [bbox(placed[n]) for n in ("ring_left", "ring_right", "ring_front", "ring_rear")]
    x0, x1 = min(b.xmin for b in boxes), max(b.xmax for b in boxes)
    y0, y1 = min(b.ymin for b in boxes), max(b.ymax for b in boxes)
    d1, d2 = math.dist((x0, y0), (x1, y1)), math.dist((x1, y0), (x0, y1))
    assert abs(d1 - d2) <= 0.3
    for cross, side in itertools.product(("ring_front", "ring_rear"), ("ring_left", "ring_right")):
        a, b = placed[cross].shape(), placed[side].shape()
        assert gap(a, b) == pytest.approx(0, abs=1e-6)
        assert overlap(a, b) < 1e-6


def test_panel_under_ring_and_bed_surface_height(p, placed):
    ro, b = p["machine"]["frame"]["ring_outer"], part(p, "bed")
    pb = bbox(placed["base_panel"])
    assert (pb.xmin, pb.xmax, pb.ymin, pb.ymax, pb.zmax) == pytest.approx(
        (ro["x0"], ro["x1"], ro["y0"], ro["y1"], 0), abs=TOL)
    assert bbox(placed["bed_vinyl"]).zmax == pytest.approx(b["steel_t"] + b["vinyl_t"], abs=TOL)   # bed surface z 0.9


def test_sheets_fill_the_ring_opening(placed):
    for sheet in ("bed_steel", "bed_vinyl"):
        s = placed[sheet].shape()
        for beam in ("ring_left", "ring_right", "ring_front", "ring_rear"):
            assert gap(s, placed[beam].shape()) == pytest.approx(0, abs=1e-6)       # cut to the opening exactly
            assert overlap(s, placed[beam].shape()) < 1e-6


def test_feet_carry_the_panel(placed):
    panel = placed["base_panel"].shape()
    pb = bbox(placed["base_panel"])
    for i in range(4):
        foot = placed[f"foot_{i}"]
        fb = bbox(foot)
        assert gap(foot.shape(), panel) == pytest.approx(0, abs=1e-6)
        assert fb.zmax == pytest.approx(pb.zmin, abs=TOL)
        assert pb.xmin < fb.xmin and fb.xmax < pb.xmax and pb.ymin < fb.ymin and fb.ymax < pb.ymax


def test_brackets_bridge_each_corner(placed):
    """Every bracket touches one side beam and one cross beam, clears the bed sheets, overlaps nothing."""
    vinyl_top = bbox(placed["bed_vinyl"]).zmax
    brackets = [pl for n, pl in placed.items() if n.startswith("bracket_")]
    assert len(brackets) == 8
    for br in brackets:
        s = br.shape()
        touching = {n for n in ("ring_left", "ring_right", "ring_front", "ring_rear")
                    if gap(s, placed[n].shape()) < 1e-6}
        assert len(touching & {"ring_left", "ring_right"}) == 1 and len(touching & {"ring_front", "ring_rear"}) == 1
        assert bbox(br).zmin > vinyl_top


def test_no_frame_parts_overlap(placed):
    shapes = [(n, pl.shape()) for n, pl in placed.items()]
    for (na, a), (nb, b) in itertools.combinations(shapes, 2):
        ba, bb_ = a.BoundingBox(), b.BoundingBox()
        if ba.xmax < bb_.xmin or bb_.xmax < ba.xmin or ba.ymax < bb_.ymin or bb_.ymax < ba.ymin \
                or ba.zmax < bb_.zmin or bb_.zmax < ba.zmin:
            continue
        assert overlap(a, b) < 1e-6, (na, nb)

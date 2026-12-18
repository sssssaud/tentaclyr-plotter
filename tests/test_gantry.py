"""Task 2.2 proof: rails, beam and carriages at any pose, checked at 5 poses (docs/03 §3-4 heights)."""
import pytest

from cad.assembly import build, carriage_y
from cad.model import gap, overlap
from cad.params import load, part

POSES = [(0, 0, 45), (460, 0, 45), (0, 360, 45), (460, 360, 45), (230, 180, 0)]   # corners pen-up, centre pen-down
TOL = 0.01


@pytest.fixture(scope="module")
def p():
    return load()


@pytest.fixture(scope="module", params=POSES, ids=lambda q: f"pen{q}")
def pose(request, p):
    x, y, z = request.param
    return (x, y, z), {pl.name: pl for pl in build(p, x, y, z)}


def bb(pl):
    return pl.shape().BoundingBox()


def test_height_stack_matches_docs03(p, pose):
    _, a = pose
    f, blk = p["machine"]["frame"], part(p, "mgn12h")
    beam_w = part(p, "ext2020")["section"][0]
    z0 = f["x_beam"]["z0"]
    assert bb(a["y_carriage_left"]).zmax == pytest.approx(f["y_rails"]["mount_z"] + blk["H"], abs=TOL)     # 53
    assert (bb(a["x_beam"]).zmin, bb(a["x_beam"]).zmax) == pytest.approx((z0, z0 + beam_w), abs=TOL)       # 59..79
    zc = z0 + beam_w / 2
    rail_w = part(p, "mgn12_rail")["WR"]
    assert (bb(a["x_rail"]).zmin, bb(a["x_rail"]).zmax) == pytest.approx((zc - rail_w / 2, zc + rail_w / 2), abs=TOL)
    assert (bb(a["x_carriage"]).zmin, bb(a["x_carriage"]).zmax) == pytest.approx(
        (zc - blk["W"] / 2, zc + blk["W"] / 2), abs=TOL)                                                   # 55.5..82.5


def test_carriage_y_range_matches_docs03(p):
    """docs/03 §4: Y-carriage centre = pen Y + 53, so it ranges over 53...413."""
    assert (carriage_y(p, 0), carriage_y(p, p["machine"]["travel"]["y"])) == pytest.approx((53, 413), abs=TOL)


def test_carriages_follow_the_pen(p, pose):
    (x, y, _), a = pose
    cy = y - p["machine"]["frame"]["pen_offset_from_beam_center_y"]      # independent of carriage_y()
    for side in ("left", "right"):
        b = bb(a[f"y_carriage_{side}"])
        assert (b.ymin + b.ymax) / 2 == pytest.approx(cy, abs=TOL)
    b = bb(a["x_carriage"])
    assert (b.xmin + b.xmax) / 2 == pytest.approx(x, abs=TOL)
    beam = bb(a["x_beam"])
    assert (beam.ymin + beam.ymax) / 2 == pytest.approx(cy, abs=TOL)


def test_blocks_stay_on_their_rails(pose):
    _, a = pose
    for blk, rail, axis in (("y_carriage_left", "y_rail_left", "y"), ("y_carriage_right", "y_rail_right", "y"),
                            ("x_carriage", "x_rail", "x")):
        b, r = bb(a[blk]), bb(a[rail])
        lo, hi = (b.ymin, b.ymax) if axis == "y" else (b.xmin, b.xmax)
        rlo, rhi = (r.ymin, r.ymax) if axis == "y" else (r.xmin, r.xmax)
        assert rlo <= lo and hi <= rhi, (blk, lo, hi, rlo, rhi)


def test_beam_ends_land_on_y_carriages(pose):
    _, a = pose
    beam = bb(a["x_beam"])
    left, right = bb(a["y_carriage_left"]), bb(a["y_carriage_right"])
    assert left.xmin <= beam.xmin <= left.xmax and right.xmin <= beam.xmax <= right.xmax


def test_seated_parts_touch_without_overlap(p, pose):
    _, a = pose
    pairs = [("y_carriage_left", "y_rail_left"), ("y_carriage_right", "y_rail_right"),
             ("y_rail_left", "ring_left"), ("y_rail_right", "ring_right"),
             ("x_rail", "x_beam"), ("x_carriage", "x_rail")]
    for m, n in pairs:
        sa, sb = a[m].shape(), a[n].shape()
        assert gap(sa, sb) == pytest.approx(0, abs=1e-6), (m, n)
        assert overlap(sa, sb) < 1e-6, (m, n)
    # the X block rides the rail only: its back clears the beam face by H1
    assert gap(a["x_carriage"].shape(), a["x_beam"].shape()) == pytest.approx(part(p, "mgn12h")["H1"], abs=TOL)


def test_moving_parts_overlap_nothing_fixed(pose):
    _, a = pose
    moving = [pl for pl in a.values() if pl.moves != "fixed"]
    fixed = [pl for pl in a.values() if pl.moves == "fixed"]
    for m in moving:
        bm, sm = bb(m), m.shape()
        for f in fixed:
            bf = bb(f)
            if bm.xmax < bf.xmin or bf.xmax < bm.xmin or bm.ymax < bf.ymin or bf.ymax < bm.ymin \
                    or bm.zmax < bf.zmin or bf.zmax < bm.zmin:
                continue
            assert overlap(sm, f.shape()) < 1e-6, (m.name, f.name)

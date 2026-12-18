"""Task 2.5 proof: belt topology, reference geometry and CoreXY maths (docs/03 §5)."""
import itertools
import math
import random

import pytest

from cad.belts import LOOPS, kinds, motor_coords, path, radii, wheels
from cad.params import load, part


@pytest.fixture(scope="module")
def p():
    return load()


def grid(p, n=5):
    t = p["machine"]["travel"]
    return [(t["x"] * i / (n - 1), t["y"] * j / (n - 1)) for i in range(n) for j in range(n)]


def test_loop_length_is_constant_everywhere(p):
    """A closed CoreXY loop never stretches: clamp-to-clamp length is the same at every pose."""
    for belt in "AB":
        lengths = [path(p, belt, x, y).length for x, y in grid(p)]
        assert max(lengths) - min(lengths) < 1e-9


def test_motor_coordinates_follow_corexy(p):
    """docs/03 §5: da = dy - dx, db = dy + dx."""
    rng = random.Random(7)
    t = p["machine"]["travel"]
    a0, b0 = motor_coords(p, 0, 0)
    for _ in range(20):
        x, y = rng.uniform(0, t["x"]), rng.uniform(0, t["y"])
        a, b = motor_coords(p, x, y)
        assert a - a0 == pytest.approx(y - x, abs=1e-9)
        assert b - b0 == pytest.approx(y + x, abs=1e-9)


def test_golden_rule_runs_that_change_length_stay_parallel_to_their_rail(p):
    """docs/03 §5: every run whose length changes is parallel to X or Y within 0.1 mm over its length."""
    t = p["machine"]["travel"]
    for belt in "AB":
        corners = [path(p, belt, x, y) for x, y in [(0, 0), (t["x"], 0), (0, t["y"]), (t["x"], t["y"])]]
        for i in range(len(corners[0].runs)):
            lengths = [math.dist(c.runs[i][2], c.runs[i][3]) for c in corners]
            if max(lengths) - min(lengths) < 1e-9:
                continue                                   # constant-length run (rear runs): free direction
            for c in corners:
                (sx, sy), (ex, ey) = c.runs[i][2], c.runs[i][3]
                off_axis = min(abs(ex - sx), abs(ey - sy))  # lateral drift vs the nearer axis
                assert off_axis <= 0.1, (belt, c.runs[i][:2], off_axis)


def test_idler_kinds_fit_the_bom(p):
    """Turning the belt like the motor -> teeth touch -> toothed. BOM (docs/02 P7): 6 toothed + 4 smooth."""
    k = kinds()
    idlers = [v for n, v in k.items() if v in ("toothed", "smooth")]
    assert idlers.count("toothed") <= 6 and idlers.count("smooth") <= 4
    assert k["joint_right_A"] == "smooth" and k["joint_left_B"] == "smooth"


def test_smooth_idler_pitch_radius_includes_the_belt_back(p):
    b = part(p, "gt2_belt")
    r = radii(p)
    assert r["smooth"] == pytest.approx(part(p, "gt2_idler_smooth")["contact_od"] / 2 + 0.376, abs=1e-9)
    assert b["thickness"] - b["tooth_h"] - b["pld"] == pytest.approx(0.376, abs=1e-9)


def test_reference_geometry_docs03(p):
    """Joint idlers stacked on one axle at x_i - Dp/2; rear-right idler on that x; front-right idler and motor A
    share x; belt B's right line is exactly x_i; the left side mirrors the right about the ring centre."""
    f = p["machine"]["frame"]
    w = wheels(p, 100, 200)
    dp2 = radii(p)["toothed"]
    xi = f["belt_x_inner"]
    assert w["joint_right_A"].x == w["joint_right_B"].x == pytest.approx(xi - dp2)
    assert w["joint_right_A"].y == w["joint_right_B"].y
    assert w["rear_right"].x == pytest.approx(xi - dp2)
    assert w["front_right"].x == pytest.approx(w["motor_A"].x)
    b_line = next(r for r in path(p, "B", 100, 200).runs if r[:2] == ("rear_right", "joint_right_B"))
    assert b_line[2][0] == pytest.approx(xi) and b_line[3][0] == pytest.approx(xi)
    ro = f["ring_outer"]
    mid = (ro["x0"] + ro["x1"]) / 2
    for r_, l_ in [("joint_right_A", "joint_left_B"), ("front_right", "front_left"), ("rear_right", "rear_left"),
                   ("motor_A", "motor_B")]:
        assert w[l_].x == pytest.approx(2 * mid - w[r_].x) and w[l_].y == w[r_].y


def test_each_belt_stays_on_its_plane(p):
    planes = p["machine"]["frame"]["belt_planes_z"]
    w = wheels(p, 0, 0)
    for belt, loop in LOOPS.items():
        assert {w[n].z for n, _ in loop} == {planes[belt]}


def test_outer_line_passes_outboard_of_the_joint_idlers(p):
    """Belt A's return line x_o clears the right joint idler flanges by >= min_belt (and B's on the left)."""
    mn = p["machine"]["clearances"]["min_belt"]
    flange = part(p, "gt2_idler_toothed")["flange_od"] / 2
    thick = part(p, "gt2_belt")["thickness"]
    for x, y in grid(p, 3):
        w = wheels(p, x, y)
        a = path(p, "A", x, y)
        x_o = next(r for r in a.runs if r[:2] == ("front_right", "motor_A"))[2][0]
        assert x_o - thick - (w["joint_right_A"].x + flange) >= mn
        b = path(p, "B", x, y)
        x_ol = next(r for r in b.runs if r[:2] == ("front_left", "motor_B"))[2][0]
        assert (w["joint_left_B"].x - flange) - (x_ol + thick) >= mn


def test_two_belts_fit_the_5m_purchase(p):
    """docs/02 P5: buy 5 m. Both loops plus 4 clamp tails must fit; report the tail allowance left."""
    total = sum(path(p, b, 0, 0).length for b in "AB")
    assert total < 5000
    assert (5000 - total) / 4 >= 100        # >= 100 mm per clamp end left for tails and trimming


def test_runs_never_cross_between_wheels(p):
    """Stacked planes: on each plane the runs of one belt don't intersect each other (no crossing)."""
    def crosses(s1, e1, s2, e2):
        def orient(a, b, c):
            return (b[0] - a[0]) * (c[1] - a[1]) - (b[1] - a[1]) * (c[0] - a[0])
        d1, d2 = orient(s2, e2, s1), orient(s2, e2, e1)
        d3, d4 = orient(s1, e1, s2), orient(s1, e1, e2)
        return d1 * d2 < 0 and d3 * d4 < 0
    for belt in "AB":
        runs = path(p, belt, 230, 180).runs
        for (_, _, s1, e1), (_, _, s2, e2) in itertools.combinations(runs, 2):
            assert not crosses(s1, e1, s2, e2)

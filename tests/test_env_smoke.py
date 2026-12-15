"""Step 1.1 gate: the CAD -> file -> mesh -> boolean chain the twin relies on works."""
import cadquery as cq
import trimesh

SIDE = 10.0  # test fixture size only, not a machine dimension


def test_cube_round_trips_through_step_and_stl(tmp_path):
    cube = cq.Workplane("XY").box(SIDE, SIDE, SIDE)
    step, stl = tmp_path / "cube.step", tmp_path / "cube.stl"
    cq.exporters.export(cube, str(step))
    cq.exporters.export(cube, str(stl))

    assert abs(cq.importers.importStep(str(step)).val().Volume() - SIDE**3) < 1e-6

    mesh = trimesh.load(str(stl))
    assert mesh.is_watertight
    assert abs(mesh.volume - SIDE**3) < 1e-6


def test_manifold_intersection_volume():
    a = trimesh.creation.box(extents=[SIDE] * 3)
    b = a.copy()
    b.apply_translation([SIDE / 2, 0, 0])  # half overlap
    both = trimesh.boolean.intersection([a, b], engine="manifold")
    assert abs(both.volume - SIDE**3 / 2) < 1e-6

"""Phase 1 gate: every modelled feature, measured from the solid by probing, matches its spec."""
import pytest

from cad.params import load
from cad.parts import MODULES

TOL = 0.01   # mm
P = load()
MODELS = [m for mod in MODULES for m in mod.models(P)]
ROWS = [row for mod in MODULES for row in mod.checks(P)]


@pytest.mark.parametrize("model", MODELS, ids=lambda m: m.name)
def test_model_is_a_valid_solid(model):
    assert model.shape.val().isValid()


@pytest.mark.parametrize("row", ROWS, ids=lambda r: f"{r.part}:{r.feature}")
def test_feature_matches_spec(row):
    assert abs(row.delta) <= TOL, f"spec {row.spec}, model {row.measured:.4f}"


@pytest.mark.parametrize("length", [48, 34.5])
def test_nema17_body_length_is_parametric(length):
    from cad.parts.motors import make_motor
    m = make_motor(P, "nema17", body_len=length)
    assert m.name == f"nema17_{length:g}"
    assert m.shape.val().BoundingBox().zmin == pytest.approx(-length, abs=1e-6)


@pytest.mark.parametrize("length", [123.4, 300])
def test_rails_and_extrusions_take_any_length(length):
    from cad.parts.extrusion import make_extrusion
    from cad.parts.rails import make_rail
    assert make_rail(P, "mgn12_rail", length).shape.val().BoundingBox().xlen == pytest.approx(length, abs=1e-6)
    assert make_extrusion(P, "ext2020", length).shape.val().BoundingBox().zlen == pytest.approx(length, abs=1e-6)

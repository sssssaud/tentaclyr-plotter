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

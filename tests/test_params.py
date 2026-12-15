"""Step 1.2 gate: params load, unknowns fail loudly, parts.yaml matches docs/02."""
import re
from pathlib import Path

import pytest

from cad.params import load, part

DOC = (Path(__file__).resolve().parent.parent / "docs" / "02_purchased_parts.md").read_text()


def numbers(value):
    if value is None or isinstance(value, (bool, str)):
        return []
    if isinstance(value, (int, float)):
        return [value]
    return [n for item in value for n in numbers(item)]


def section(doc_id):
    return re.search(rf"^## {doc_id}\..*?(?=^## |\Z)", DOC, re.M | re.S).group(0)


def appears(n, text):
    s = f"{n:g}"
    pattern = re.escape(s) + (r"0*" if "." in s else r"(?:\.0+)?")
    return re.search(rf"(?<![\d.]){pattern}(?!\d)", text) is not None


def test_all_three_files_load():
    assert set(load()) == {"machine", "media", "parts"}


def test_parts_yaml_matches_docs02():
    """Every non-placeholder number in parts.yaml appears in its own docs/02 section (catches typos)."""
    missing = []
    for name, values in load()["parts"].items():
        if "doc" not in values:
            continue
        text = section(values["doc"])
        for key, value in values.items():
            if key in ("doc", "base", "measure") or key in values.get("measure", []):
                continue
            missing += [f"{name}.{key}={n}" for n in numbers(value) if not appears(n, text)]
    assert not missing, missing


def test_unknown_value_fails_loudly():
    with pytest.raises(ValueError, match="P9 'hole_positions'"):
        part(load(), "camera_module3_wide")["hole_positions"]


def test_pancake_inherits_flange_not_body():
    p = load()
    pancake, nema = part(p, "nema17_pancake"), part(p, "nema17")
    assert pancake["face"] == nema["face"] and pancake["body_len"] < nema["body_len"]
    assert "body_len" in pancake.measure


@pytest.mark.parametrize("block, rail", [("mgn12h", "mgn12_rail"), ("mgn7h", "mgn7_rail")])
def test_rail_block_side_offset_is_consistent(block, rail):
    """Datasheet coherence: N = (block W - rail WR) / 2."""
    parts = load()["parts"]
    assert parts[block]["N"] == (parts[block]["W"] - parts[rail]["WR"]) / 2


def test_params_are_frozen():
    p = load()
    with pytest.raises(TypeError):
        p["machine"]["motion"]["pulley_teeth"] = 16
    assert isinstance(p["parts"]["shim"]["thickness"], tuple)


def test_missing_key_fails_loudly_with_its_path():
    with pytest.raises(KeyError, match=r"'no_such_key' is missing in params\.machine\.motion"):
        load()["machine"]["motion"]["no_such_key"]


def test_null_part_value_is_still_probeable():
    rail = part(load(), "mgn7_rail")
    assert "end" in rail and rail.get("end") is None

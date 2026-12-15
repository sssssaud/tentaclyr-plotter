"""The one loader for params/*.yaml. CAD, sim, node and vision code get every number from here.

Everything comes back frozen (read-only mappings, lists -> tuples): nothing downstream can change a
parameter by accident. A missing key raises KeyError naming the YAML path; a null (not-yet-known) part
value raises ValueError telling you to measure it.
"""
from collections.abc import Mapping
from pathlib import Path

import yaml

PARAMS_DIR = Path(__file__).resolve().parent.parent / "params"
FILES = ("machine", "media", "parts")


def _freeze(value, path: str):
    if isinstance(value, dict):
        return Frozen(value, path)
    if isinstance(value, list):
        return tuple(_freeze(v, f"{path}[{i}]") for i, v in enumerate(value))
    return value


class Frozen(Mapping):
    """Read-only view of one YAML mapping."""

    def __init__(self, data: Mapping, path: str):
        self._path = path
        self._data = {k: _freeze(v, f"{path}.{k}") for k, v in data.items()}

    def __getitem__(self, key):
        try:
            return self._data[key]
        except KeyError:
            raise KeyError(f"'{key}' is missing in {self._path}") from None

    def __contains__(self, key):
        return key in self._data

    def get(self, key, default=None):
        return self._data.get(key, default)          # raw: no KeyError, no null check

    def __iter__(self):
        return iter(self._data)

    def __len__(self):
        return len(self._data)

    def __repr__(self):
        return f"Frozen({self._path}: {self._data!r})"


class Part(Frozen):
    """One purchased part's values. Reading a value docs/02 doesn't give (null) raises."""

    def __getitem__(self, key):
        value = super().__getitem__(key)
        if value is None:
            raise ValueError(
                f"{self.get('doc', '?')} '{key}' is not in docs/02 yet: "
                "measure it, or add it to params/parts.yaml with its source"
            )
        return value

    @property
    def measure(self) -> list[str]:
        """Keys that are placeholders until Saud's caliper reading."""
        return list(self.get("measure", ()))


def load() -> Frozen:
    """machine.yaml, media.yaml and parts.yaml, keyed by file stem."""
    data = {}
    for stem in FILES:
        raw = yaml.safe_load((PARAMS_DIR / f"{stem}.yaml").read_text())
        if not isinstance(raw, dict) or not raw:
            raise ValueError(f"params/{stem}.yaml is empty or not a mapping")
        data[stem] = raw
    return Frozen(data, "params")


def part(params: Mapping, name: str) -> Part:
    """One part, layered over its `base:` part (the pancake motor inherits the NEMA 17 flange)."""
    raw = params["parts"][name]
    base = params["parts"][raw["base"]] if "base" in raw else {}
    merged = {**base, **raw}
    merged["measure"] = sorted(set(base.get("measure", ())) | set(raw.get("measure", ())))
    return Part(merged, f"parts.{name}")

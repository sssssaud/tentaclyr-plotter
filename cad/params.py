"""The one loader for params/*.yaml. CAD and sim code get every number from here."""
from pathlib import Path

import yaml

PARAMS_DIR = Path(__file__).resolve().parent.parent / "params"


class Part(dict):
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
        return list(self.get("measure", []))


def load() -> dict[str, dict]:
    """machine.yaml, media.yaml and parts.yaml, keyed by file stem."""
    return {
        stem: yaml.safe_load((PARAMS_DIR / f"{stem}.yaml").read_text())
        for stem in ("machine", "media", "parts")
    }


def part(params: dict, name: str) -> Part:
    """One part, layered over its `base:` part (the pancake motor inherits the NEMA 17 flange)."""
    raw = params["parts"][name]
    base = params["parts"][raw["base"]] if "base" in raw else {}
    merged = {**base, **raw}
    merged["measure"] = sorted(set(base.get("measure", [])) | set(raw.get("measure", [])))
    return Part(merged)

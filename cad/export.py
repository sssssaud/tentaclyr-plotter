"""Build every part -> out/step/<name>.step + out/drawings/<name>_iso.svg, then print the proof table.

    python3 cad/export.py          # exit 1 if any feature is off by more than TOL
"""
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))      # so `python3 cad/export.py` works from any folder

import cadquery as cq  # noqa: E402

from cad.params import load  # noqa: E402
from cad.parts import MODULES  # noqa: E402

TOL = 0.01                          # mm, same gate as tests/test_parts.py
SVG = {"projectionDir": (1, -1, 0.8), "showHidden": False, "width": 900, "height": 500,
       "marginLeft": 20, "marginTop": 20, "strokeWidth": 0.4}


def main() -> int:
    p = load()
    (ROOT / "out" / "step").mkdir(parents=True, exist_ok=True)
    (ROOT / "out" / "drawings").mkdir(parents=True, exist_ok=True)

    print(f"{'part':<20} {'material':<26} {'mass kg':>8}  MEASURE")
    for mod in MODULES:
        for m in mod.models(p):
            step = ROOT / "out" / "step" / f"{m.name}.step"
            cq.exporters.export(m.shape, str(step))
            # pin the header timestamp: unchanged geometry -> byte-identical file -> clean git diffs
            step.write_text(re.sub(r"(FILE_NAME\('[^']*',)'[^']*'", r"\1'1970-01-01T00:00:00'",
                                   step.read_text(), count=1))
            # OCC picks the view's up-vector itself and draws +Z down for this projectionDir;
            # spinning the part 180° about the view axis turns the picture upright (a rotation, not a mirror).
            upright = m.shape.rotate((0, 0, 0), SVG["projectionDir"], 180)
            cq.exporters.export(upright, str(ROOT / "out" / "drawings" / f"{m.name}_iso.svg"), opt=SVG)
            mass = f"{m.mass_kg:.3f}" if m.mass_kg is not None else "weigh"
            print(f"{m.name:<20} {m.material:<26} {mass:>8}  {', '.join(m.measure) or '-'}")

    rows = [r for mod in MODULES for r in mod.checks(p)]
    bad = [r for r in rows if abs(r.delta) > TOL]
    print(f"\n{'part':<20} {'feature':<34} {'spec':>8} {'model':>9} {'delta':>8}")
    for r in rows:
        flag = "  MEASURE" if r.placeholder else ""
        mark = "  <-- FAIL" if r in bad else ""
        print(f"{r.part:<20} {r.feature:<34} {r.spec:>8.3f} {r.measured:>9.4f} {r.delta:>+8.4f}{flag}{mark}")
    print(f"\n{len(rows) - len(bad)}/{len(rows)} features within {TOL} mm")
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())

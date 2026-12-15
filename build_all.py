"""One command to regenerate everything after a params change:
check_params -> CAD + exports -> virtual tests -> reports -> renders.

    python3 build_all.py          # everything
    python3 build_all.py --fast   # skip renders

Each stage's output goes to out/reports/<stage>.log. Stops at the first failing stage (exit 1).
"""
import argparse
import subprocess
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parent
VENV_PY = ROOT / ".venv" / "bin" / "python"
PY = str(VENV_PY if VENV_PY.exists() else sys.executable)

# (name, command, slow, phase that adds the script). A stage whose script doesn't exist yet is skipped.
STAGES = [
    ("check_params", ["tools/check_params.py"], False, 1),
    ("cad_export", ["cad/export.py"], False, 1),
    ("tests", ["-m", "pytest", "-q"], False, 1),
    ("report", ["sim/report.py"], False, 5),
    ("renders", ["cad/render.py"], True, 4),
]


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--fast", action="store_true", help="skip renders")
    args = ap.parse_args()
    logs = ROOT / "out" / "reports"
    logs.mkdir(parents=True, exist_ok=True)

    for name, cmd, slow, phase in STAGES:
        script = cmd[0] if not cmd[0].startswith("-") else None
        if script and not (ROOT / script).exists():
            print(f"{name:<14} skip (arrives in Phase {phase})")
            continue
        if slow and args.fast:
            print(f"{name:<14} skip (--fast)")
            continue
        t0 = time.monotonic()
        run = subprocess.run([PY, *cmd], cwd=ROOT, capture_output=True, text=True)
        (logs / f"{name}.log").write_text(run.stdout + run.stderr)
        last = (run.stdout.strip().splitlines() or ["(no output)"])[-1]
        print(f"{name:<14} {'ok  ' if run.returncode == 0 else 'FAIL'} {time.monotonic() - t0:5.1f} s  {last}")
        if run.returncode != 0:
            print(f"\nstopped: {name} failed, see out/reports/{name}.log", file=sys.stderr)
            return 1
    print("\nbuild_all: done")
    return 0


if __name__ == "__main__":
    sys.exit(main())

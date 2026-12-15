#!/usr/bin/env bash
# Build (or rebuild) the project venv from requirements.txt, then prove it works. No sudo.
#   bash scripts/setup.sh            # keeps an existing .venv, just syncs the pinned packages
#   bash scripts/setup.sh --clean    # deletes .venv first
set -euo pipefail
cd "$(dirname "$0")/.."

if ! command -v uv >/dev/null; then
    echo "uv not found. Install it into your home (no sudo): curl -LsSf https://astral.sh/uv/install.sh | sh" >&2
    exit 1
fi
[[ "${1:-}" == "--clean" ]] && rm -rf .venv
# CadQuery's OCP wheels lag the newest Python, so the venv is pinned to 3.12 (uv downloads it if needed).
[[ -x .venv/bin/python ]] || uv venv --python 3.12 .venv
uv pip install --python .venv/bin/python -r requirements.txt

.venv/bin/python tools/check_params.py | tail -1
.venv/bin/python -m pytest -q tests/test_env_smoke.py
echo "setup OK: activate with  source .venv/bin/activate"

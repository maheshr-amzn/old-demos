#!/usr/bin/env bash
set -euo pipefail

echo "=== lint-check: activating venv ==="
if [ -d .venv-atx ]; then
    # shellcheck source=/dev/null
    source .venv-atx/bin/activate
else
    PYTHON="${PYTHON:-python3}"
    "$PYTHON" -m venv .venv-atx
    # shellcheck source=/dev/null
    source .venv-atx/bin/activate
fi

echo "=== lint-check: installing ruff ==="
python -m pip install --quiet ruff

echo "=== lint-check: running ruff check ==="
ruff check src tests

echo "=== lint-check: PASSED ==="

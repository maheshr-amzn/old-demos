#!/usr/bin/env bash
set -euo pipefail

COVERAGE_THRESHOLD="${COVERAGE_THRESHOLD:-80}"

echo "=== test-coverage: activating venv ==="
if [ -d .venv-atx ]; then
    # shellcheck source=/dev/null
    source .venv-atx/bin/activate
else
    PYTHON="${PYTHON:-python3}"
    "$PYTHON" -m venv .venv-atx
    # shellcheck source=/dev/null
    source .venv-atx/bin/activate
fi

echo "=== test-coverage: installing dev dependencies ==="
python -m pip install --quiet -e '.[dev]'
python -m pip install --quiet pytest-cov

echo "=== test-coverage: running pytest with coverage (threshold=${COVERAGE_THRESHOLD}%) ==="
pytest --cov=src --cov-report=term --cov-fail-under="$COVERAGE_THRESHOLD" -q

echo "=== test-coverage: PASSED ==="

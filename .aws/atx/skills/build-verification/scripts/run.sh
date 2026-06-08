#!/usr/bin/env bash
set -euo pipefail

PYTHON="${PYTHON:-python3}"

echo "=== build-verification: syntax check all .py files ==="

FAILED=0
while IFS= read -r -d '' pyfile; do
    if ! "$PYTHON" -m py_compile "$pyfile" 2>&1; then
        echo "FAILED: $pyfile"
        FAILED=1
    fi
done < <(find demo scripts -name '*.py' -print0 2>/dev/null)

if [ "$FAILED" -eq 1 ]; then
    echo "=== build-verification: FAILED ==="
    exit 1
fi

echo "=== build-verification: PASSED ==="

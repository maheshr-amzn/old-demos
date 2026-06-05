#!/usr/bin/env bash
set -euo pipefail

PYTHON="${PYTHON:-python3}"

echo "=== build-verification: creating venv ==="
"$PYTHON" -m venv .venv-atx
# shellcheck source=/dev/null
source .venv-atx/bin/activate

echo "=== build-verification: upgrading pip ==="
python -m pip install --upgrade pip wheel --quiet

echo "=== build-verification: installing requirements ==="
if [ -f requirements.txt ]; then
    python -m pip install -r requirements.txt --quiet
fi

if [ -f pyproject.toml ] || [ -f setup.py ] || [ -f setup.cfg ]; then
    echo "=== build-verification: installing package ==="
    python -m pip install -e . --quiet

    echo "=== build-verification: import check ==="
    PKG_NAME=""
    if [ -f pyproject.toml ]; then
        PKG_NAME=$(python -c "
import tomllib, pathlib
data = tomllib.loads(pathlib.Path('pyproject.toml').read_text())
print(data.get('project', {}).get('name', ''))
" 2>/dev/null || true)
    fi

    if [ -z "$PKG_NAME" ] && [ -f setup.cfg ]; then
        PKG_NAME=$(python -c "
import configparser; c = configparser.ConfigParser(); c.read('setup.cfg')
print(c.get('metadata', 'name', fallback=''))
" 2>/dev/null || true)
    fi

    if [ -n "$PKG_NAME" ]; then
        MODULE_NAME="${PKG_NAME//-/_}"
        echo "=== build-verification: importing $MODULE_NAME ==="
        python -c "import ${MODULE_NAME}; print(f'${MODULE_NAME} imported OK')"
    else
        echo "WARNING: Could not determine package name, skipping import check"
    fi
else
    echo "=== build-verification: standalone scripts (no package to install) ==="
    echo "=== build-verification: syntax check via py_compile ==="
    FAIL=0
    while IFS= read -r -d '' pyfile; do
        if ! python -c "import py_compile, sys; py_compile.compile(sys.argv[1], doraise=True)" "$pyfile" 2>/dev/null; then
            echo "FAIL: $pyfile"
            python -c "import py_compile, sys; py_compile.compile(sys.argv[1], doraise=True)" "$pyfile" 2>&1 || true
            FAIL=1
        fi
    done < <(find . -name '*.py' -not -path './.git/*' -not -path './.venv*' -not -path './.aws/*' -print0)
    if [ "$FAIL" -eq 1 ]; then
        echo "=== build-verification: FAILED ==="
        exit 1
    fi
fi

echo "=== build-verification: PASSED ==="

---
name: lint-check
description: Runs ruff linter to verify code style and catch common errors
---

# Lint Check

Run after any source-file modification to ensure code style remains clean.

## When to use

- After modifying any `.py` file under `src/` or `tests/`
- After adding or removing imports
- After refactoring code structure

## How to use

Run: `bash scripts/run.sh`

If the script exits non-zero, fix the lint issues before declaring success.
The output will show the specific violations and their locations.

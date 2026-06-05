---
name: build-verification
description: Verifies the package builds and imports cleanly after a transformation
---

# Build Verification

Run after every transformation that modifies pyproject.toml, requirements.txt,
setup.cfg, or any source file under src/.

## When to use

- After dependency bumps
- After changes to package metadata or entry points
- After source-file modifications that could break imports

## How to use

Run: `bash scripts/run.sh`

If the script exits non-zero, do not declare the transformation complete.
Inspect the output, fix the underlying issue, and re-run the build.

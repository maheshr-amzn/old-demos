---
name: test-coverage
description: Runs pytest with coverage and fails if below threshold
---

# Test Coverage

Run after the build-verification skill passes to confirm tests still pass
and code coverage meets the team's minimum bar.

## When to use

- After any code modification
- After dependency version bumps that could change runtime behavior
- As a final gate before declaring transformation complete

## How to use

Run: `bash scripts/run.sh`

The coverage threshold defaults to 80%. Override by setting the
`COVERAGE_THRESHOLD` environment variable (e.g. `COVERAGE_THRESHOLD=90`).

If the script exits non-zero, either tests are failing or coverage
dropped below the threshold. Fix the issues before proceeding.

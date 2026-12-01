#!/usr/bin/env bash
# Check the Session 6 steps. Run from the project folder: bash steps/check_steps.sh
# Every file compiles, the free demos run, and the recorded outputs still match (no model calls).
set -euo pipefail
cd "$(dirname "$0")/.."
python3 -m py_compile steps/*.py && echo "all steps compile"
for demo in try_bill try_tracer_off; do
  uv run python "steps/$demo.py" | diff - "steps/out_$demo.txt" \
    && echo "$demo: output matches"
done
uv run python steps/try_bundle_intake.py > /dev/null && echo "try_bundle_intake: runs"
uv run python steps/try_docstring_suggestions.py | tail -1
find steps -name __pycache__ -exec rm -rf {} + 2>/dev/null || true

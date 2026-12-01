#!/usr/bin/env bash
# Check the Session 5 steps. Run from the project folder: bash steps/check_steps.sh
# 1. The finished steps equal the package files (comments aside). 2. Every file compiles.
set -euo pipefail
cd "$(dirname "$0")/.."
python3 - <<'PY'
import ast, sys
pairs = [("steps/lc_3_stream.py", "src/autodocs_project/langchain_agent.py"),
         ("steps/compare_1.py", "src/autodocs_project/compare.py")]
ok = True
for step, final in pairs:
    same = (ast.dump(ast.parse(open(step).read())) == ast.dump(ast.parse(open(final).read())))
    print(f"{step} == {final}: {same}")
    ok &= same
sys.exit(0 if ok else 1)
PY
python3 -m py_compile steps/*.py steps/session4_final/*.py && echo "all steps compile"
find steps -name __pycache__ -exec rm -rf {} + 2>/dev/null || true

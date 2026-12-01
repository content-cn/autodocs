#!/usr/bin/env bash
# Check the Session 4 steps. Run from the project folder: bash steps/check_steps.sh
# 1. The finished steps equal the package files (comments aside). 2. Every file compiles.
set -euo pipefail
cd "$(dirname "$0")/.."
python3 - <<'PY'
import ast, sys
pairs = [("repo_tools_1_parse_notes", "repo_tools"), ("writeup_1_facts", "writeup"),
         ("config_1_settings", "config"), ("llm_1_typed_errors", "llm"),
         ("tools_2_failure_injector", "tools"), ("agent_2_limits", "agent"), ("cli_2_cli_limits", "cli")]
ok = True
for step, final in pairs:
    same = (ast.dump(ast.parse(open(f"steps/{step}.py").read()))
            == ast.dump(ast.parse(open(f"src/autodocs_project/{final}.py").read())))
    print(f"{step}.py == {final}.py: {same}")
    ok &= same
sys.exit(0 if ok else 1)
PY
python3 -m py_compile steps/*.py steps/session3_final/*.py && echo "all steps compile"
find steps -name __pycache__ -exec rm -rf {} + 2>/dev/null || true

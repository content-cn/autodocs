#!/usr/bin/env bash
# Record the Session 5 upgrade break: the teammate's 0.3 script on 0.3, after the upgrade, and with
# the quick fix. No model calls. Run from the project folder:
#   bash steps/try_upgrade_break.sh > steps/out_upgrade_break.txt 2>&1
set -u
cd "$(dirname "$0")"
run() { uv run --quiet --isolated --no-project "$@" 2>&1 | sed "s#$HOME#~#g"; }
echo '$ uv run --isolated --no-project --with "langchain==0.3.30" python old_tutorial_agent.py'
run --with "langchain==0.3.30" python old_tutorial_agent.py
echo '$ uv run --isolated --no-project --with "langchain==1.5.0" python old_tutorial_agent.py'
run --with "langchain==1.5.0" python old_tutorial_agent.py
echo '$ uv run --isolated --no-project --with "langchain==1.5.0" --with "langchain-classic==1.0.8" python old_tutorial_agent_classic.py'
run --with "langchain==1.5.0" --with "langchain-classic==1.0.8" python old_tutorial_agent_classic.py

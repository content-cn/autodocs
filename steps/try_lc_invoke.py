"""Demo: one LangChain run on a real branch, with the step 1.2 engine (no streaming)."""

from autodocs_project.cli import GOAL
from autodocs_project.config import API_KEY, MODEL_NAME, SHOPLITE_REPO, WORK_ROOT
from autodocs_project.repo_tools import Workspace, make_repo_tools
from autodocs_project.writeup import Writeup
from lc_2_create_agent import run_langchain_agent

workspace = Workspace(str(SHOPLITE_REPO), "feat/coupon-stacking", "main", WORK_ROOT / "demo")
goal = GOAL.format(branch="feat/coupon-stacking", base="main")
run = run_langchain_agent(API_KEY, MODEL_NAME, goal, make_repo_tools(workspace), Writeup)
print(run.stop_reason, "·", run.steps, "model steps ·", run.tool_calls, "tool calls ·",
      f"${run.cost_usd:.5f}")
print("trace:", run.trace)
print("functions:", [f.function for f in run.writeup.functions] if run.writeup else None)

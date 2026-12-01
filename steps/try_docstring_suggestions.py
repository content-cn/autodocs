"""Demo (free, no model): the agent's docstring edits are suggestions in its own clone.

We play the agent's part by calling its write_docstring tool by hand.
Run: uv run python steps/try_docstring_suggestions.py
"""

from demo_repo import make_bundle, scratch

from autodocs_project.intake import fingerprint, import_bundle
from autodocs_project.repo_tools import Workspace, make_repo_tools
from autodocs_project.tools import run_tool

folder = scratch()
copy = import_bundle(make_bundle(folder), folder / "repos")
before = fingerprint(copy)

workspace = Workspace(str(copy), "feat/discount", "main", folder / "work" / "run")
tools = {tool.name: tool for tool in make_repo_tools(workspace)}


def show(title: str) -> None:
    """Print path::function, status and docstring for every changed function."""
    print(title)
    for key, info in workspace.docstring_status().items():
        print(f"  {key:<22} {info['status']:<10} {info['docstring']!r}")


show("before the agent writes anything:")
run_tool(tools, "write_docstring", {"path": "shop.py", "function_name": "discount",
                                    "docstring": "Take a percentage off a price."})
run_tool(tools, "write_docstring", {"path": "shop.py", "function_name": "tax",
                                    "docstring": "Add 20% tax to a price."})
show("after:")
print("\nthe suggestion as a diff:")
print(workspace.docstring_patch())
print(f"your local copy unchanged: {fingerprint(copy) == before}")

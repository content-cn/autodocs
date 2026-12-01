"""Demo: two tools that fail, one expectedly and one by surprise; neither crashes the run."""

from tools_1_errors_as_data import Tool, ToolError, run_tool


def open_page(path: str) -> str:
    """Return a page's text."""
    raise ToolError(f"{path} is not a file in this repository")


def average(values: list[int]) -> float:
    """Return the average of the values."""
    return sum(values) / len(values)


tools = {t.name: t for t in (Tool.from_function(open_page), Tool.from_function(average))}
print(run_tool(tools, "open_page", {"path": "missing.py"}))
print(run_tool(tools, "average", {"values": []}))
print(run_tool(tools, "average", {"values": [2, 4]}))

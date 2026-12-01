"""Step 11: break show_line on purpose, without a model: what does code catch?"""

import json

from pydantic import BaseModel, ConfigDict, ValidationError

from practice_tools_2 import show_line
from tools_3 import Tool, run_tool

tools = {"show_line": Tool.from_function(show_line)}

# What the model reads: generated from the signature.
print("schema the model reads:")
print(json.dumps(tools["show_line"].args_model.model_json_schema(), indent=1))

# Break 1: the wrong type. Strict mode refuses the string "1" for
# an int, and a missing field is refused too.
print(
    "\n1. wrong type, strict:",
    run_tool(tools, "show_line", {"path": "app/utils.py", "line_number": "1"}),
)
print("   missing field:", run_tool(tools, "show_line", {"path": "app/utils.py"}))


# The same arguments without strict=True, for comparison.
class LaxArgs(BaseModel):
    """The same arguments without strict mode, for comparison."""

    model_config = ConfigDict(extra="ignore")
    path: str
    line_number: int


print(
    "   wrong type, lax: accepted as",
    LaxArgs.model_validate({"path": "app/utils.py", "line_number": "1"}),
)
try:
    LaxArgs.model_validate({"path": 5, "line_number": 1})
except ValidationError as exc:
    print("   lax still refuses a number for a string:", exc.errors()[0]["msg"])


# Break 2: no type hint. Without a hint there is no schema.
def show_line_no_hint(path, line_number: int) -> str:
    """Return one line of a file under practice/."""
    return ""


try:
    Tool.from_function(show_line_no_hint)
except TypeError as exc:
    print("\n2. no type hint:", exc)

# Break 3: the wrong description. The arguments are valid, so
# nothing is caught: line 0 is a number like any other.
print(
    "\n3. wrong description: valid arguments, so nothing is caught:",
    run_tool(tools, "show_line", {"path": "app/utils.py", "line_number": 0}),
)

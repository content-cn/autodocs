"""Tools: an ordinary typed function plus a description the model reads."""

import inspect
import json
from collections.abc import Callable
from dataclasses import dataclass

# CHANGED: ValidationError is what pydantic raises when the
# arguments don't fit the model.
from pydantic import BaseModel, ConfigDict, ValidationError, create_model


# NEW: the base every tool's arguments share. extra="forbid"
# refuses fields the function doesn't take; strict=True refuses
# to turn "1" into 1 behind our back.
class StrictArgs(BaseModel):
    """Base for tool arguments: no extra fields, no silent type coercion."""

    model_config = ConfigDict(extra="forbid", strict=True)


# NEW: a tool is a name, a description, an argument model and
# the function to run.
@dataclass
class Tool:
    """A function the agent may call."""

    name: str
    description: str
    args_model: type[BaseModel]
    function: Callable

    # A classmethod is a second way to build an object: it
    # receives the class (cls) and returns a new instance.
    @classmethod
    def from_function(cls, function: Callable) -> "Tool":
        """Build a Tool: type hints become the schema, the docstring the description."""
        fields = {}
        for name, param in inspect.signature(function).parameters.items():
            # CHANGED: no type hint, no schema. Refuse now.
            if param.annotation is inspect.Parameter.empty:
                raise TypeError(
                    f"{function.__name__}: argument '{name}' needs a type hint"
                )
            # An argument with a default is optional.
            default = (
                ... if param.default is inspect.Parameter.empty else param.default
            )
            fields[name] = (param.annotation, default)

        args_model = create_model(
            f"{function.__name__}_args", __base__=StrictArgs, **fields
        )

        # NEW: the docstring is the only thing the model reads
        # about the tool, so it must exist.
        description = inspect.getdoc(function)
        if not description:
            raise TypeError(
                f"{function.__name__} needs a docstring: it is what the model reads"
            )
        return cls(function.__name__, description, args_model, function)


# NEW: check first, run second. Whatever goes wrong comes back as
# a result the model can read, never as a crash.
def run_tool(tools: dict[str, Tool], name: str, args: dict) -> dict:
    """Validate the arguments, run the tool, and return a result for the model."""
    tool = tools.get(name)
    if tool is None:
        return {
            "error": f"there is no tool called {name}; available: {sorted(tools)}"
        }

    # model_validate checks the dictionary against the model.
    try:
        valid = tool.args_model.model_validate(args)
    except ValidationError as exc:
        problems = [
            f"{'.'.join(map(str, e['loc']))}: {e['msg']}" for e in exc.errors()
        ]
        return {
            "error": f"invalid arguments for {name}: {'; '.join(problems)}"
        }

    # Only now does the function run.
    return {"result": tool.function(**valid.model_dump())}


def count_lines(path: str) -> int:
    """Return the number of lines in one file under practice/ (path like 'app/main.py')."""
    return 7  # a fixed answer, so this step needs no files


if __name__ == "__main__":
    tools = {"count_lines": Tool.from_function(count_lines)}

    # One valid call, one with the wrong type, one with a misspelt name.
    print(run_tool(tools, "count_lines", {"path": "app/main.py"}))
    print(run_tool(tools, "count_lines", {"path": 42}))
    print(run_tool(tools, "count_line", {"path": "app/main.py"}))

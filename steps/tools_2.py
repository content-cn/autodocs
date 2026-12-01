"""Step 3: a Tool built from any typed function, strict about its arguments."""

import inspect
import json
from collections.abc import Callable
from dataclasses import dataclass

from pydantic import BaseModel, ConfigDict, create_model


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


def count_lines(path: str) -> int:
    """Return the number of lines in one file under practice/ (path like 'app/main.py')."""
    return 0


def no_hint(path):
    """A function whose argument has no type hint."""
    return path


if __name__ == "__main__":
    tool = Tool.from_function(count_lines)
    print(tool.name)
    print(json.dumps(tool.args_model.model_json_schema()))

    # NEW: a missing type hint is caught when the tool is built,
    # before any model call.
    try:
        Tool.from_function(no_hint)
    except TypeError as exc:
        print("TypeError:", exc)

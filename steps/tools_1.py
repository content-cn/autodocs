"""Step 2: a typed Python function already describes its own arguments."""

import inspect
import json

from pydantic import create_model


def count_lines(path: str) -> int:
    """Return the number of lines in one file under practice/ (path like 'app/main.py')."""
    # The body doesn't matter yet: only the signature and the
    # docstring are used in this step.
    return 0


# Read the argument names and type hints from the signature.
fields = {}
for name, param in inspect.signature(count_lines).parameters.items():
    # ... means "required".
    fields[name] = (param.annotation, ...)

# Build a pydantic model from them, and ask it for a JSON schema.
args_model = create_model("count_lines_args", **fields)
print(json.dumps(args_model.model_json_schema(), indent=2))

# The docstring is the description the model will read.
print(inspect.getdoc(count_lines))

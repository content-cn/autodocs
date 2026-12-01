"""Step 4: Python reads Python. ast finds a function and its docstring."""

import ast

source = 'def f():\n    """Hi."""\n    return 1\n'
tree = ast.parse(source)
fn = tree.body[0]
print(type(fn).__name__, fn.name, repr(ast.get_docstring(fn)))

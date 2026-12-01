"""Warm-up: Python's parser says exactly where code breaks."""

import ast

try:
    ast.parse('def f(:\n    pass\n')
except SyntaxError as exc:
    print(exc.lineno, exc.msg)

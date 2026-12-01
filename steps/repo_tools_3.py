"""Step 7: the third tool, write_docstring: the first that changes a file."""

import ast
import shutil
import subprocess
from pathlib import Path

from tools import Tool

MAX_DIFF_CHARS = 60_000
MAX_LINES_PER_READ = 300


class Workspace:
    """A fresh clone of the target repo on the branch being documented."""

    def __init__(self, source_repo: str, branch: str, base: str, root: Path):
        """Clone source_repo at branch into root, so edits never touch the original."""
        root = (
            root.resolve()
        )  # absolute, so git's working folder never changes its meaning
        self.branch, self.base, self.root = branch, base, root
        if root.exists():
            shutil.rmtree(root)
        root.parent.mkdir(parents=True, exist_ok=True)
        self.git(
            "clone",
            "--quiet",
            "--branch",
            branch,
            str(Path(source_repo).resolve()),
            str(root),
            cwd=root.parent,
        )
        self.git("fetch", "--quiet", "origin", f"{base}:{base}")

    def git(self, *args: str, cwd: Path | None = None) -> str:
        """Run a git command and return its output."""
        result = subprocess.run(
            ["git", *args],
            cwd=cwd or self.root,
            check=True,
            capture_output=True,
            text=True,
        )
        return result.stdout

    def changed_files(self) -> list[str]:
        """Paths changed on the branch, relative to the repo root."""
        return self.git("diff", "--name-only", f"{self.base}...HEAD").split()

    def resolve(self, path: str) -> Path | None:
        """Turn a repo-relative path into a real path, refusing anything outside the repo."""
        full = (self.root / path).resolve()
        if not full.is_relative_to(self.root.resolve()) or not full.is_file():
            return None
        return full


def make_repo_tools(workspace: Workspace) -> list[Tool]:
    """Build the three tools, bound to one workspace."""

    def read_diff() -> str:
        """Return the branch's full diff against the base branch. Call this first."""
        diff = workspace.git("diff", f"{workspace.base}...HEAD")
        if len(diff) > MAX_DIFF_CHARS:
            return (
                diff[:MAX_DIFF_CHARS] + f"\n[diff cut at {MAX_DIFF_CHARS} characters]"
            )
        return diff

    def open_file(path: str, start_line: int = 1, end_line: int = 200) -> str:
        """Return numbered lines of a branch file (path from the repo root, max 300 lines).
        Use it to read code the diff calls but does not show."""
        full = workspace.resolve(path)
        if full is None:
            return f"error: {path} is not a file in this repository"
        lines = full.read_text().splitlines()
        start = max(start_line, 1)
        end = min(end_line, start + MAX_LINES_PER_READ - 1, len(lines))
        numbered = [f"{n:5d}  {lines[n - 1]}" for n in range(start, end + 1)]
        return f"{path} lines {start}-{end} of {len(lines)}\n" + "\n".join(numbered)

    # NEW: the tool that changes files, with the most checks.
    def write_docstring(path: str, function_name: str, docstring: str) -> str:
        """Replace or add a function's docstring in a file changed on this branch ('Class.method').
        Pass one or two plain sentences; only when the docstring is missing or wrong."""
        if path not in workspace.changed_files():
            return f"error: {path} is not changed on this branch; only changed files are edited"
        full = workspace.resolve(path)
        if full is None:
            return f"error: {path} is not a file in this repository"
        source = full.read_text()
        try:
            tree = ast.parse(source)
        except SyntaxError as exc:
            return f"error: {path} does not parse (line {exc.lineno}: {exc.msg}); not edited"
        node = find_function(tree, function_name)
        if node is None:
            return f"error: no function {function_name} in {path}"
        text = docstring.strip().strip('"')
        if ast.get_docstring(node) == text:
            return (
                f"{function_name} already has exactly this docstring; nothing changed"
            )
        new_source = set_docstring(source, node, text)
        ast.parse(new_source)  # never write a file that no longer parses
        full.write_text(new_source)
        return f"docstring set for {function_name} in {path}"

    # CHANGED: three tools.
    return [Tool.from_function(f) for f in (read_diff, open_file, write_docstring)]


# NEW: find a function, or Class.method, in a syntax tree.
def find_function(tree: ast.Module, name: str) -> ast.FunctionDef | None:
    """Find a top-level function, or Class.method, by name."""
    parts = name.split(".")
    scope = tree.body
    for i, part in enumerate(parts):
        last = i == len(parts) - 1
        wanted = (ast.FunctionDef, ast.AsyncFunctionDef) if last else (ast.ClassDef,)
        match = next(
            (n for n in scope if isinstance(n, wanted) and n.name == part), None
        )
        if match is None:
            return None
        if last:
            return match
        scope = match.body
    return None


# NEW: replace or insert a docstring line in the source.
def set_docstring(source: str, node: ast.FunctionDef, docstring: str) -> str:
    """Return source with the function's docstring replaced or inserted."""
    lines = source.splitlines(keepends=True)
    first = node.body[0]
    indent = " " * first.col_offset
    new_line = f'{indent}"""{docstring}"""\n'
    has_docstring = (
        isinstance(first, ast.Expr)
        and isinstance(first.value, ast.Constant)
        and isinstance(first.value.value, str)
    )
    if has_docstring:
        lines[first.lineno - 1 : first.end_lineno] = [new_line]
    else:
        lines.insert(first.lineno - 1, new_line)
    return "".join(lines)


if __name__ == "__main__":
    from config import SHOPLITE_REPO, WORK_ROOT
    from tools import run_tool

    workspace = Workspace(
        str(SHOPLITE_REPO), "feat/coupon-stacking", "main", WORK_ROOT / "demo"
    )
    tools = {t.name: t for t in make_repo_tools(workspace)}
    # A file that is not changed on the branch is refused.
    print(
        run_tool(
            tools,
            "write_docstring",
            {
                "path": "shoplite/models/order.py",
                "function_name": "Order.total",
                "docstring": "x",
            },
        )
    )
    # A function that does not exist is refused.
    print(
        run_tool(
            tools,
            "write_docstring",
            {
                "path": "shoplite/services/pricing.py",
                "function_name": "no_such_function",
                "docstring": "x",
            },
        )
    )
    # A changed file and a real function: the docstring is written, in the clone.
    print(
        run_tool(
            tools,
            "write_docstring",
            {
                "path": "shoplite/services/coupons.py",
                "function_name": "kind_already_applied",
                "docstring": "Check that two coupons may be used together.",
            },
        )
    )
    print(workspace.git("diff", "--stat"))

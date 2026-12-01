"""Step 6: two read-only tools, bound to one workspace."""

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


# NEW: tools built inside a function, so each one can use the workspace.
def make_repo_tools(workspace: Workspace) -> list[Tool]:
    """Build the read-only tools, bound to one workspace."""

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

    return [Tool.from_function(f) for f in (read_diff, open_file)]


if __name__ == "__main__":
    from config import SHOPLITE_REPO, WORK_ROOT
    from tools import run_tool

    workspace = Workspace(
        str(SHOPLITE_REPO), "feat/coupon-stacking", "main", WORK_ROOT / "demo"
    )
    tools = {t.name: t for t in make_repo_tools(workspace)}
    print(sorted(tools))
    diff = run_tool(tools, "read_diff", {})["result"]
    print(diff.splitlines()[0], f"... ({len(diff):,} characters)")
    print(
        run_tool(
            tools,
            "open_file",
            {"path": "shoplite/services/pricing.py", "end_line": 3},
        )["result"]
    )
    # A path outside the clone comes back as an error result, not a crash.
    print(run_tool(tools, "open_file", {"path": "../secrets.txt"}))

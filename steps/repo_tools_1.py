"""Step 5: a workspace, a fresh clone where the agent may change files."""

import shutil
import subprocess
from pathlib import Path


# NEW: every edit happens in a clone under .work/, never in the original.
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


if __name__ == "__main__":
    from config import SHOPLITE_REPO, WORK_ROOT

    workspace = Workspace(
        str(SHOPLITE_REPO), "feat/coupon-stacking", "main", WORK_ROOT / "demo"
    )
    print(workspace.changed_files())
    print(workspace.resolve("shoplite/services/pricing.py") is not None)
    print(workspace.resolve("../../etc/passwd"))

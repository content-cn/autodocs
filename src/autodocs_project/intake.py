"""Local copies first: a git bundle becomes a repository on this machine before any run.

A bundle is one file holding a repository's branches (made with `git bundle create`). AutoDocs
never reads the uploaded file again after this step, and the run itself clones the local copy
once more, so neither the upload nor the copy is ever edited.
"""

import hashlib
import re
import shutil
import subprocess
from pathlib import Path


class IntakeError(Exception):
    """The bundle cannot be used; the message says why, in plain words."""


def git(*args: str, cwd: Path | None = None) -> str:
    """Run a git command and return its output; a failure becomes an IntakeError."""
    done = subprocess.run(["git", *args], cwd=cwd, capture_output=True, text=True, check=False)
    if done.returncode != 0:
        raise IntakeError((done.stderr or done.stdout).strip() or f"git {args[0]} failed")
    return done.stdout


def bundle_branches(bundle: Path) -> list[str]:
    """The branch names inside a bundle file (also proves it is a readable bundle)."""
    out = git("bundle", "list-heads", str(bundle))
    return sorted(line.split("refs/heads/", 1)[1] for line in out.splitlines()
                  if "refs/heads/" in line)


def import_bundle(bundle: Path, repos_dir: Path) -> Path:
    """Make a local copy of the repository inside a bundle, with every branch as a local branch.

    The copy lives at repos_dir/<bundle name>-<short hash of the file>, so the same file always
    lands in the same place and a different file never overwrites it.
    """
    bundle = Path(bundle).resolve()
    if not bundle.is_file():
        raise IntakeError(f"{bundle} is not a file")
    branches = bundle_branches(bundle)  # IntakeError here means: not a bundle
    if not branches:
        raise IntakeError("the bundle holds no branches; create it with `git bundle create "
                          "my.bundle --all`")
    digest = hashlib.sha256(bundle.read_bytes()).hexdigest()[:8]
    stem = re.sub(r"[^\w.-]+", "_", bundle.stem) or "repo"
    copy = Path(repos_dir).resolve() / f"{stem}-{digest}"
    if copy.exists():
        shutil.rmtree(copy)
    copy.mkdir(parents=True)
    git("init", "--quiet", cwd=copy)
    git("bundle", "verify", str(bundle), cwd=copy)  # a bundle that needs older history fails here
    git("fetch", "--quiet", "--update-head-ok", str(bundle), "refs/heads/*:refs/heads/*", cwd=copy)
    base = default_base(branches)
    git("symbolic-ref", "HEAD", f"refs/heads/{base}", cwd=copy)
    git("checkout", "--quiet", "--force", base, cwd=copy)
    return copy


def list_branches(repo: Path) -> list[str]:
    """Local branch names in a repository."""
    out = git("for-each-ref", "--format=%(refname:short)", "refs/heads", cwd=Path(repo))
    return sorted(out.split())


def default_base(branches: list[str]) -> str:
    """The branch to compare against: main, else master, else the first one."""
    for name in ("main", "master"):
        if name in branches:
            return name
    return branches[0]


def fingerprint(repo: Path) -> str:
    """A short hash of a repository's branches and working tree: proves a run left it alone."""
    refs = git("for-each-ref", "--format=%(refname) %(objectname)", cwd=Path(repo))
    status = git("status", "--porcelain", cwd=Path(repo))
    return hashlib.sha256((refs + status).encode()).hexdigest()[:12]

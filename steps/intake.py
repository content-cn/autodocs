"""Local copy first: a git bundle becomes a repository on this machine before any run."""

import hashlib
import shutil
import subprocess
from pathlib import Path


class IntakeError(Exception):
    """The bundle cannot be used; the message says why in plain words."""


def git(*args: str, cwd: Path | None = None) -> str:
    """Run a git command; a failure becomes an IntakeError."""
    done = subprocess.run(["git", *args], cwd=cwd, capture_output=True, text=True)
    if done.returncode != 0:
        raise IntakeError(done.stderr.strip() or f"git {args[0]} failed")
    return done.stdout


def list_branches(repo: Path) -> list[str]:
    """The local branches of a repository."""
    names = git("for-each-ref", "--format=%(refname:short)", "refs/heads", cwd=repo)
    return sorted(names.split())


def import_bundle(bundle: Path, repos_dir: Path) -> Path:
    """Make a local copy of the repository in a bundle, with all its branches."""
    bundle = Path(bundle).expanduser().resolve()
    if not bundle.is_file():
        raise IntakeError(f"{bundle} is not a file")
    # The folder name includes a fingerprint of the file's content.
    digest = hashlib.sha256(bundle.read_bytes()).hexdigest()[:8]
    copy = Path(repos_dir).resolve() / f"{bundle.stem}-{digest}"
    if copy.exists():
        shutil.rmtree(copy)
    copy.mkdir(parents=True)
    git("init", "--quiet", cwd=copy)
    git("bundle", "verify", str(bundle), cwd=copy)
    git("fetch", "--quiet", "--update-head-ok", str(bundle),
        "refs/heads/*:refs/heads/*", cwd=copy)
    branches = list_branches(copy)
    if not branches:
        raise IntakeError("the bundle holds no branches; create it with --all")
    base = "main" if "main" in branches else branches[0]
    git("checkout", "--quiet", "--force", base, cwd=copy)
    return copy


def state_of(repo: Path) -> str:
    """A short fingerprint of branches and files: proves a run changed nothing."""
    refs = git("for-each-ref", "--format=%(refname) %(objectname)", cwd=repo)
    status = git("status", "--porcelain", cwd=repo)
    return hashlib.sha256((refs + status).encode()).hexdigest()[:12]


if __name__ == "__main__":
    from config import PROJECT_ROOT, REPOS_DIR

    try:
        copy = import_bundle(PROJECT_ROOT / "shoplite.bundle", REPOS_DIR)
        print("local copy:", copy.name)
        print("branches:", ", ".join(list_branches(copy)))
        import_bundle(PROJECT_ROOT / "README.md", REPOS_DIR)
    except IntakeError as exc:
        print("refused:", str(exc).splitlines()[0])

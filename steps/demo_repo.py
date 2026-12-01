"""A tiny repository for the free demos: main, and feat/discount with two changed functions."""

import subprocess
import tempfile
from pathlib import Path

BASE = '''def total(items):
    """Add up the prices."""
    return sum(items)
'''
FEATURE = '''def total(items):
    """Add up the prices."""
    return sum(items)


def discount(price, percent):
    return price - price * percent / 100


def tax(price):
    """Old text."""
    return price * 1.2
'''


def git(repo: Path, *args: str) -> str:
    """Run git in repo."""
    return subprocess.run(["git", *args], cwd=repo, check=True, capture_output=True,
                          text=True).stdout


def make_bundle(folder: Path) -> Path:
    """Build the tiny repository in folder, bundle it, and return the bundle file."""
    repo = folder / "source"
    repo.mkdir()
    git(repo, "init", "-q", "-b", "main")
    git(repo, "config", "user.email", "demo@example.com")
    git(repo, "config", "user.name", "Demo")
    (repo / "shop.py").write_text(BASE)
    git(repo, "add", ".")
    git(repo, "commit", "-qm", "base")
    git(repo, "checkout", "-qb", "feat/discount")
    (repo / "shop.py").write_text(FEATURE)
    git(repo, "commit", "-qam", "discount and tax")
    git(repo, "checkout", "-q", "main")
    bundle = folder / "my-shop.bundle"
    git(repo, "bundle", "create", str(bundle), "--all")
    return bundle


def scratch() -> Path:
    """A fresh temporary folder."""
    return Path(tempfile.mkdtemp(prefix="autodocs-demo-")).resolve()

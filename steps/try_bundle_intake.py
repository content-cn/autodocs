"""Demo (free): a bundle becomes a local copy with every branch, before any run.

Run: uv run python steps/try_bundle_intake.py
"""

from demo_repo import make_bundle, scratch

from autodocs_project.intake import bundle_branches, default_base, import_bundle, list_branches

folder = scratch()
bundle = make_bundle(folder)
print(f"bundle file:        {bundle.name}")
print(f"branches inside:    {bundle_branches(bundle)}")
copy = import_bundle(bundle, folder / "repos")
print(f"local copy:         repos/{copy.name.rsplit('-', 1)[0]}-<hash of the file>")
print(f"local branches:     {list_branches(copy)}")
print(f"compare against:    {default_base(list_branches(copy))}")

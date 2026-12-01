#!/usr/bin/env bash
# Demo (free): gitleaks, run by pre-commit, blocks a commit that adds a key-shaped string.
# Works in a throwaway copy of this project, never in the project itself.
# Run from the project folder: bash steps/try_key_check.sh
# The first run downloads and builds gitleaks (about a minute); later runs take a second.
set -uo pipefail
PROJECT="$(cd "$(dirname "$0")/.." && pwd)"
DEMO="$(mktemp -d)"
trap 'rm -rf "$DEMO"' EXIT
cp "$PROJECT/.gitleaks.toml" "$PROJECT/.pre-commit-config.yaml" "$DEMO/"
cd "$DEMO"
git init -q && git config user.email demo@example.com && git config user.name Demo
uv run --project "$PROJECT" pre-commit install -c .pre-commit-config.yaml || exit 1

# A FAKE key: "AQ." plus 50 random characters, made now. Never use a real key here.
python3 - <<'PY' > settings.py
import secrets, string
alphabet = string.ascii_letters + string.digits + "_-"
print('GEMINI_API_KEY = "AQ.' + "".join(secrets.choice(alphabet) for _ in range(50)) + '"  # fake key')
PY
echo "--- commit a settings file with a fake key (should FAIL) ---"
git add settings.py
uv run --project "$PROJECT" git commit -m "add settings"; echo "(exit code $?)"
git reset -q settings.py && rm settings.py
echo "--- commit a notes file (should PASS) ---"
echo "notes" > NOTES.md && git add NOTES.md
uv run --project "$PROJECT" git commit -m "notes only"; echo "(exit code $?)"

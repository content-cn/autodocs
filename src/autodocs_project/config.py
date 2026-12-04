"""Settings every file shares: the key, the model, the prices and the folders."""

import os
from pathlib import Path

from dotenv import load_dotenv

# Read the .env file into the environment.
load_dotenv()

# A missing key no longer stops the import: the command line checks
# it and says so. Demos that need no model run without it.
API_KEY = os.environ.get("GEMINI_API_KEY", "")
MODEL_NAME = "gemini-3.5-flash-lite"

# Dollars per 1M tokens, from
# https://ai.google.dev/gemini-api/docs/pricing (checked
# 2026-11-13). Output prices include thinking tokens.
PRICES_USD_PER_MILLION = {
    "gemini-3.5-flash-lite": {"input": 0.30, "output": 2.50},
    # until 2026-12-31
    "gemini-3.6-flash": {"input": 0.75, "output": 3.75},
}

# The project folder: the first folder above this file that holds
# shoplite/. So it works from steps/ and from src/ alike.
PROJECT_ROOT = next(
    folder
    for folder in Path(__file__).resolve().parents
    if (folder / "shoplite").is_dir()
)

# The repository to document, where each run's copy is made
# (never the original), and where run records are saved.
SHOPLITE_REPO = PROJECT_ROOT / "shoplite"
WORK_ROOT = PROJECT_ROOT / ".work"
RUNS_DIR = PROJECT_ROOT / "runs"

# The retry policy and the output cap join the other settings (config.py)
"""Settings every step shares: the key, the model, the prices and the folders."""

import os
from pathlib import Path

from dotenv import load_dotenv

# Read the .env file into the environment.
load_dotenv()

# The key and the model name live here once, not in every file.
# CHANGED: a missing key no longer stops the import; the command line
# checks it and says so (tests and demos that need no model run without it).
API_KEY = os.environ.get("GEMINI_API_KEY", "")
MODEL_NAME = "gemini-3.5-flash-lite"

# The rate card. Dollars per 1M tokens, from
# https://ai.google.dev/gemini-api/docs/pricing (checked
# 2026-11-13). Output prices include thinking tokens. Re-check
# before every batch: prices change.
PRICES_USD_PER_MILLION = {
    "gemini-3.5-flash-lite": {"input": 0.30, "output": 2.50},
    # until 2026-12-31
    "gemini-3.6-flash": {"input": 0.75, "output": 3.75},
}

# NEW: the project folder, found by walking up from this file until a
# folder holds shoplite/ (the repository AutoDocs documents). It works
# from steps/ and from src/ alike, as PRACTICE_ROOT did in Session 2.
PROJECT_ROOT = next(
    folder
    for folder in Path(__file__).resolve().parents
    if (folder / "shoplite").is_dir()
)

# NEW: the repository to document, where each run's clone is made
# (never the original), and where run records are saved.
SHOPLITE_REPO = PROJECT_ROOT / "shoplite"
WORK_ROOT = PROJECT_ROOT / ".work"
RUNS_DIR = PROJECT_ROOT / "runs"

# NEW (Session 4): the retry policy and the per-call output cap, in one place. The SDK retries
# these status codes with exponential back-off; 400 (bad request) and 429 (quota) are
# deliberately NOT on the list.
RETRY_STATUS_CODES = [408, 500, 502, 503, 504]
RETRY_ATTEMPTS = 3  # including the first call
REQUEST_TIMEOUT_S = 60  # per attempt: the worst case is about 3 x 60 s plus back-off
MAX_RATE_LIMIT_WAIT_S = 60  # wait out a per-minute 429 only if Google asks for less than this
MAX_OUTPUT_TOKENS = 4096  # hard cap per call; the model never sees it

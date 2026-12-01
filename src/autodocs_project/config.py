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
# CHANGED (Session 6): every model also has a "cached" price, the rate for input the provider
# already processed and can reuse (about a tenth of the input price).
PRICES_USD_PER_MILLION = {
    "gemini-3.5-flash-lite": {"input": 0.30, "cached": 0.03, "output": 2.50},
    # until 2026-12-31
    "gemini-3.6-flash": {"input": 0.75, "cached": 0.075, "output": 3.75},
}

# CHANGED (Session 6): the project folder is the one that holds pyproject.toml, so it is found
# the same way on this machine and inside the Cloud Run image (which has no shoplite/ folder).
PROJECT_ROOT = next(
    folder
    for folder in Path(__file__).resolve().parents
    if (folder / "pyproject.toml").is_file()
)

# The sample repository, where each run's clone is made (never the original), and where run
# records are saved. WORK_ROOT can be moved with AUTODOCS_WORK_DIR (Cloud Run: /tmp/autodocs).
SHOPLITE_REPO = PROJECT_ROOT / "shoplite"
WORK_ROOT = Path(os.environ.get("AUTODOCS_WORK_DIR", PROJECT_ROOT / ".work"))
RUNS_DIR = PROJECT_ROOT / "runs"

# NEW (Session 6): uploaded bundles and the local copies made from them, before any run.
UPLOADS_DIR = WORK_ROOT / "uploads"
REPOS_DIR = WORK_ROOT / "repos"

# NEW (Session 6): the writer model for the final answer, if you want a stronger one than
# MODEL_NAME (empty = the same model writes). Langfuse keys are read by tracing.py; with no keys,
# tracing is off and nothing else changes.
WRITER_MODEL = os.environ.get("AUTODOCS_WRITER_MODEL", "")
LANGFUSE_KEYS_SET = bool(os.environ.get("LANGFUSE_PUBLIC_KEY")
                         and os.environ.get("LANGFUSE_SECRET_KEY"))

# NEW (Session 4): the retry policy and the per-call output cap, in one place. The SDK retries
# these status codes with exponential back-off; 400 (bad request) and 429 (quota) are
# deliberately NOT on the list.
RETRY_STATUS_CODES = [408, 500, 502, 503, 504]
RETRY_ATTEMPTS = 3  # including the first call
REQUEST_TIMEOUT_S = 60  # per attempt: the worst case is about 3 x 60 s plus back-off
MAX_RATE_LIMIT_WAIT_S = 60  # wait out a per-minute 429 only if Google asks for less than this
MAX_OUTPUT_TOKENS = 4096  # hard cap per call; the model never sees it

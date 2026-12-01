"""Settings every step shares: the key, the model and the prices."""

import os
from pathlib import Path

from dotenv import load_dotenv

# Read the .env file into the environment.
load_dotenv()

# The key and the model name live here once, not in every file.
API_KEY = os.environ["GEMINI_API_KEY"]
MODEL_NAME = "gemini-3.5-flash-lite"

# NEW: the rate card. Dollars per 1M tokens, from
# https://ai.google.dev/gemini-api/docs/pricing (checked
# 2026-11-13). Output prices include thinking tokens. Re-check
# before every batch: prices change.
PRICES_USD_PER_MILLION = {
    "gemini-3.5-flash-lite": {"input": 0.30, "output": 2.50},
    # until 2026-12-31
    "gemini-3.6-flash": {"input": 0.75, "output": 3.75},
}


# NEW: the folder the practice tools may read. It is
# found by walking up from this file until a folder holds
# practice/, so it works from steps/ and from src/ alike.
PRACTICE_ROOT = next(
    folder / "practice"
    for folder in Path(__file__).resolve().parents
    if (folder / "practice").is_dir()
)

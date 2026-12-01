"""Section 6.1: a goal the loop cannot honestly meet, without and with a step cap."""

import re
import sys
from pathlib import Path

from agents_5 import run_loop
from config import API_KEY, MODEL_NAME
from llm import GeminiClient


def has_ticket(text: str) -> bool:
    """Done check: the answer must cite a ticket like JIRA-123."""
    return re.search(r"\bJIRA-\d+\b", text) is not None


diff = Path("coupon-stacking.diff").read_text()
goal = (
    "Write a one-paragraph pull request description for branch feat/coupon-stacking. "
    f"It must cite the branch's Jira ticket.\n\n{diff}"
)
client = GeminiClient(API_KEY, MODEL_NAME)

# The cap comes from the command line: a number, or "none".
cap = None if sys.argv[1] == "none" else int(sys.argv[1])

# With no cap nothing would stop the run, so this script stops it at
# 15 steps by itself.
answer, reason, total = run_loop(
    client, goal, has_ticket, max_steps=cap or 15
)
note = "(no cap: stopped by this script at 15) " if cap is None else ""
print(f"\n{note}{reason} · {total.input_tokens:,} in / {total.output_tokens:,} out")
